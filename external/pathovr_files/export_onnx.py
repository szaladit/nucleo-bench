"""A StarDist 2D_versatile_he halo exportja ONNX-ba a GPU-s futtatashoz.

Csak FEJLESZTESKOR kell (TensorFlow-t igenyel); a szolgaltatas maga mar csak
a kesz .onnx fajlt hasznalja, ONNX Runtime + DirectML-lel, TensorFlow nelkul.

    python tools/export_onnx.py            (a models/2D_versatile_he mappaba ir)

A halo egyszeru U-Net (Conv2D 'same' + ReLU, MaxPool 2x2, UpSampling2D nearest,
Concatenate), ezert a grafot retegrol retegre epitjuk fel a Keras sulyokbol -
kulso konvertalo (tf2onnx) nelkul, ami a TensorFlow 2.21 / Keras 3 parost nem
kezeli. A grafba kerul az elofeldolgozas is, hogy a CPU-n ne kelljen:

    bemenet  image    uint8   (1, H, W, 3)   - nyers keppontok, H es W 16 tobbszorose
             channels int64   (3,)           - csatornasorrend (RGB: 0,1,2; a SAC BGR-t ad: 2,1,0)
             lo       float32 (1,)           - normalizalas: (x - lo) * scale
             scale    float32 (1,)
    kimenet  prob     float32 (1, H/2, W/2)
             dist     float16 (1, H/2, W/2, 32) - mar a CPU-nak kenyelmes NHWC-ben

A szamitas FP16-ban fut (a GPU-n gyorsabb, a talalatok gyakorlatilag nem
valtoznak: 6839 helyett 6837 sejtmag egy suru 2048 px-es teruleten). A vegen
osszeveti a Keras kimenetevel.
"""
import os
import sys

import numpy as np
import onnx
from onnx import TensorProto, helper, numpy_helper

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_NAME = "2D_versatile_he"
OUTPUT_NAME = "stardist_he_gpu.onnx"


def build(keras_model):
    nodes = []
    inits = []
    names = {}

    def const(name, array):
        inits.append(numpy_helper.from_array(array, name))
        return name

    # --- elofeldolgozas: csatornasorrend, normalizalas, NCHW, FP16 ---
    nodes.append(helper.make_node("Gather", ["image", "channels"], ["image_ordered"], axis=3))
    nodes.append(helper.make_node("Cast", ["image_ordered"], ["image_f32"], to=TensorProto.FLOAT))
    nodes.append(helper.make_node("Sub", ["image_f32", "lo"], ["image_shifted"]))
    nodes.append(helper.make_node("Mul", ["image_shifted", "scale"], ["image_norm"]))
    nodes.append(helper.make_node("Transpose", ["image_norm"], ["image_nchw"], perm=[0, 3, 1, 2]))
    nodes.append(helper.make_node("Cast", ["image_nchw"], ["net_input"], to=TensorProto.FLOAT16))

    for layer in keras_model.layers:
        kind = type(layer).__name__
        out = layer.output
        if kind == "InputLayer":
            names[id(out)] = "net_input"
            continue
        inputs = layer.input if isinstance(layer.input, list) else [layer.input]
        in_names = [names[id(t)] for t in inputs]
        name = layer.name
        if kind == "Conv2D":
            kernel, bias = layer.get_weights()
            weight = np.transpose(kernel, (3, 2, 0, 1)).astype(np.float16)
            kh, kw = weight.shape[2], weight.shape[3]
            conv_out = name + "_conv"
            nodes.append(helper.make_node(
                "Conv", [in_names[0], const(name + "_W", weight), const(name + "_B", bias.astype(np.float16))],
                [conv_out], kernel_shape=[kh, kw], pads=[kh // 2, kw // 2, kh // 2, kw // 2]))
            activation = layer.get_config()["activation"]
            op = {"relu": "Relu", "sigmoid": "Sigmoid", "linear": "Identity"}[activation]
            nodes.append(helper.make_node(op, [conv_out], [name]))
        elif kind == "MaxPooling2D":
            nodes.append(helper.make_node("MaxPool", in_names, [name], kernel_shape=[2, 2], strides=[2, 2]))
        elif kind == "UpSampling2D":
            scales = const(name + "_scales", np.array([1, 1, 2, 2], dtype=np.float32))
            nodes.append(helper.make_node("Resize", [in_names[0], "", scales], [name], mode="nearest"))
        elif kind == "Concatenate":
            nodes.append(helper.make_node("Concat", in_names, [name], axis=1))
        else:
            raise ValueError("Ismeretlen reteg: " + kind)
        names[id(out)] = name

    # --- kimenetek: prob float32 (1, h, w), dist float16 NHWC ---
    nodes.append(helper.make_node("Cast", ["prob"], ["prob_f32"], to=TensorProto.FLOAT))
    nodes.append(helper.make_node("Squeeze", ["prob_f32", const("squeeze_axes", np.array([1], dtype=np.int64))],
                                  ["prob_out"]))
    nodes.append(helper.make_node("Transpose", ["dist"], ["dist_out"], perm=[0, 2, 3, 1]))

    graph = helper.make_graph(
        nodes, "stardist_2d_versatile_he_gpu",
        [helper.make_tensor_value_info("image", TensorProto.UINT8, [1, "H", "W", 3]),
         helper.make_tensor_value_info("channels", TensorProto.INT64, [3]),
         helper.make_tensor_value_info("lo", TensorProto.FLOAT, [1]),
         helper.make_tensor_value_info("scale", TensorProto.FLOAT, [1])],
        [helper.make_tensor_value_info("prob_out", TensorProto.FLOAT, [1, "h", "w"]),
         helper.make_tensor_value_info("dist_out", TensorProto.FLOAT16, [1, "h", "w", 32])],
        inits)
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 17)])
    model.ir_version = 8
    onnx.checker.check_model(model)
    return model


def main():
    from stardist.models import StarDist2D
    import onnxruntime as ort

    model_dir = os.path.join(PROJECT, "models")
    stardist = StarDist2D(None, name=MODEL_NAME, basedir=model_dir)
    onnx_model = build(stardist.keras_model)
    out_path = os.path.join(model_dir, MODEL_NAME, OUTPUT_NAME)
    onnx.save(onnx_model, out_path)
    print("Mentve:", out_path)

    # Ellenorzes a Keras kimenetevel (veletlen kep, normalizalas a grafban)
    rng = np.random.RandomState(0)
    image = rng.randint(0, 256, size=(1, 256, 320, 3)).astype(np.uint8)
    lo, hi = 20.0, 240.0
    ref_prob, ref_dist = stardist.keras_model.predict((image.astype(np.float32) - lo) / (hi - lo), verbose=0)
    session = ort.InferenceSession(out_path, providers=["CPUExecutionProvider"])
    prob, dist = session.run(None, {
        "image": image,
        "channels": np.array([0, 1, 2], dtype=np.int64),
        "lo": np.array([lo], dtype=np.float32),
        "scale": np.array([1.0 / (hi - lo)], dtype=np.float32),
    })
    print("max |prob - keras|: %.4f" % np.abs(prob - ref_prob[..., 0]).max())
    print("max |dist - keras|: %.4f (dist tartomany: 0..%.1f)" % (
        np.abs(dist.astype(np.float32) - ref_dist).max(), ref_dist.max()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
