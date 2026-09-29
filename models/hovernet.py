"""Reference-aligned PyTorch HoVer-Net architecture.

The module adapts the official MIT-licensed PyTorch implementation from
https://github.com/vqdang/hover_net (commit
67e2ce5e3f1a64a2ece77ad1c24233653a9e0901).  Module names and tensor geometry
are intentionally kept compatible with the official checkpoints.  NucleoBench
normalizes RGB inputs to [0, 1] in its input adapter, so the forward pass does
not repeat the official ``imgs / 255`` operation.

Upstream copyright and license notice:

Copyright (c) 2020 vqdang

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

from collections import OrderedDict

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


def _crop_op(tensor, cropping):
    crop_top = cropping[0] // 2
    crop_bottom = cropping[0] - crop_top
    crop_left = cropping[1] // 2
    crop_right = cropping[1] - crop_left
    return tensor[
        :,
        :,
        crop_top : tensor.shape[2] - crop_bottom,
        crop_left : tensor.shape[3] - crop_right,
    ]


def _crop_to_shape(tensor, reference):
    crop_shape = (
        tensor.shape[2] - reference.shape[2],
        tensor.shape[3] - reference.shape[3],
    )
    if crop_shape[0] < 0 or crop_shape[1] < 0:
        raise ValueError("Cannot crop a tensor to a larger HoVer-Net feature map.")
    return _crop_op(tensor, crop_shape) if crop_shape != (0, 0) else tensor


class _ReferenceModule(nn.Module):
    def weights_init(self):
        for module in self.modules():
            if isinstance(module, nn.Conv2d):
                nn.init.kaiming_normal_(
                    module.weight,
                    mode="fan_out",
                    nonlinearity="relu",
                )
            if isinstance(module, nn.BatchNorm2d):
                nn.init.constant_(module.weight, 1)
                nn.init.constant_(module.bias, 0)


class TFSamepaddingLayer(nn.Module):
    """TensorFlow-style SAME padding used by the official implementation."""

    def __init__(self, ksize, stride):
        super().__init__()
        self.ksize = int(ksize)
        self.stride = int(stride)

    def forward(self, tensor):
        if tensor.shape[2] % self.stride == 0:
            pad = max(self.ksize - self.stride, 0)
        else:
            pad = max(self.ksize - (tensor.shape[2] % self.stride), 0)
        pad_start = pad // 2
        pad_end = pad - pad_start
        return F.pad(
            tensor,
            (pad_start, pad_end, pad_start, pad_end),
            "constant",
            0,
        )


class DenseBlock(_ReferenceModule):
    def __init__(self, in_ch, unit_ksize, unit_ch, unit_count, split=1):
        super().__init__()
        if len(unit_ksize) != len(unit_ch):
            raise ValueError("Unbalanced HoVer-Net dense unit configuration.")
        self.nr_unit = unit_count
        self.in_ch = in_ch
        self.unit_ch = unit_ch
        unit_in_ch = in_ch
        self.units = nn.ModuleList()
        for _ in range(unit_count):
            self.units.append(
                nn.Sequential(
                    OrderedDict(
                        [
                            ("preact_bna/bn", nn.BatchNorm2d(unit_in_ch, eps=1e-5)),
                            ("preact_bna/relu", nn.ReLU(inplace=True)),
                            (
                                "conv1",
                                nn.Conv2d(
                                    unit_in_ch,
                                    unit_ch[0],
                                    unit_ksize[0],
                                    stride=1,
                                    padding=0,
                                    bias=False,
                                ),
                            ),
                            ("conv1/bn", nn.BatchNorm2d(unit_ch[0], eps=1e-5)),
                            ("conv1/relu", nn.ReLU(inplace=True)),
                            (
                                "conv2",
                                nn.Conv2d(
                                    unit_ch[0],
                                    unit_ch[1],
                                    unit_ksize[1],
                                    groups=split,
                                    stride=1,
                                    padding=0,
                                    bias=False,
                                ),
                            ),
                        ]
                    )
                )
            )
            unit_in_ch += unit_ch[1]
        self.blk_bna = nn.Sequential(
            OrderedDict(
                [
                    ("bn", nn.BatchNorm2d(unit_in_ch, eps=1e-5)),
                    ("relu", nn.ReLU(inplace=True)),
                ]
            )
        )

    def forward(self, previous):
        for unit in self.units:
            new_feature = unit(previous)
            previous = _crop_to_shape(previous, new_feature)
            previous = torch.cat([previous, new_feature], dim=1)
        return self.blk_bna(previous)


class ResidualBlock(_ReferenceModule):
    def __init__(self, in_ch, unit_ksize, unit_ch, unit_count, stride=1):
        super().__init__()
        if len(unit_ksize) != len(unit_ch):
            raise ValueError("Unbalanced HoVer-Net residual unit configuration.")
        unit_in_ch = in_ch
        self.units = nn.ModuleList()
        for index in range(unit_count):
            unit_layer = [
                ("preact/bn", nn.BatchNorm2d(unit_in_ch, eps=1e-5)),
                ("preact/relu", nn.ReLU(inplace=True)),
                (
                    "conv1",
                    nn.Conv2d(
                        unit_in_ch,
                        unit_ch[0],
                        unit_ksize[0],
                        stride=1,
                        padding=0,
                        bias=False,
                    ),
                ),
                ("conv1/bn", nn.BatchNorm2d(unit_ch[0], eps=1e-5)),
                ("conv1/relu", nn.ReLU(inplace=True)),
                (
                    "conv2/pad",
                    TFSamepaddingLayer(
                        ksize=unit_ksize[1],
                        stride=stride if index == 0 else 1,
                    ),
                ),
                (
                    "conv2",
                    nn.Conv2d(
                        unit_ch[0],
                        unit_ch[1],
                        unit_ksize[1],
                        stride=stride if index == 0 else 1,
                        padding=0,
                        bias=False,
                    ),
                ),
                ("conv2/bn", nn.BatchNorm2d(unit_ch[1], eps=1e-5)),
                ("conv2/relu", nn.ReLU(inplace=True)),
                (
                    "conv3",
                    nn.Conv2d(
                        unit_ch[1],
                        unit_ch[2],
                        unit_ksize[2],
                        stride=1,
                        padding=0,
                        bias=False,
                    ),
                ),
            ]
            if index == 0:
                unit_layer = unit_layer[2:]
            self.units.append(nn.Sequential(OrderedDict(unit_layer)))
            unit_in_ch = unit_ch[-1]
        self.shortcut = (
            nn.Conv2d(in_ch, unit_ch[-1], 1, stride=stride, bias=False)
            if in_ch != unit_ch[-1] or stride != 1
            else None
        )
        self.blk_bna = nn.Sequential(
            OrderedDict(
                [
                    ("bn", nn.BatchNorm2d(unit_in_ch, eps=1e-5)),
                    ("relu", nn.ReLU(inplace=True)),
                ]
            )
        )

    def forward(self, previous, freeze=False):
        shortcut = previous if self.shortcut is None else self.shortcut(previous)
        for unit in self.units:
            with torch.set_grad_enabled(not freeze or not self.training):
                new_feature = unit(previous)
            previous = new_feature + shortcut
            shortcut = previous
        return self.blk_bna(previous)


class UpSample2x(nn.Module):
    def __init__(self):
        super().__init__()
        self.register_buffer(
            "unpool_mat",
            torch.from_numpy(np.ones((2, 2), dtype="float32")),
        )

    def forward(self, tensor):
        input_shape = list(tensor.shape)
        tensor = tensor.unsqueeze(-1)
        matrix = self.unpool_mat.unsqueeze(0)
        result = torch.tensordot(tensor, matrix, dims=1)
        result = result.permute(0, 1, 2, 4, 3, 5)
        return result.reshape(
            -1,
            input_shape[1],
            input_shape[2] * 2,
            input_shape[3] * 2,
        )


class HoVerNet(_ReferenceModule):
    """Official-style HoVer-Net segmentation model with NP and HV branches."""

    def __init__(
        self,
        in_channels=3,
        hovernet_mode="fast",
        hovernet_freeze_encoder=False,
    ):
        super().__init__()
        if hovernet_mode not in {"original", "fast"}:
            raise ValueError("hovernet_mode must be 'original' or 'fast'.")
        self.mode = hovernet_mode
        self.freeze = bool(hovernet_freeze_encoder)
        self.nr_types = None

        first_layers = [
            ("/", nn.Conv2d(in_channels, 64, 7, stride=1, padding=0, bias=False)),
            ("bn", nn.BatchNorm2d(64, eps=1e-5)),
            ("relu", nn.ReLU(inplace=True)),
        ]
        if hovernet_mode == "fast":
            first_layers = [("pad", TFSamepaddingLayer(ksize=7, stride=1))] + first_layers
        self.conv0 = nn.Sequential(OrderedDict(first_layers))
        self.d0 = ResidualBlock(64, [1, 3, 1], [64, 64, 256], 3, stride=1)
        self.d1 = ResidualBlock(256, [1, 3, 1], [128, 128, 512], 4, stride=2)
        self.d2 = ResidualBlock(512, [1, 3, 1], [256, 256, 1024], 6, stride=2)
        self.d3 = ResidualBlock(1024, [1, 3, 1], [512, 512, 2048], 3, stride=2)
        self.conv_bot = nn.Conv2d(2048, 1024, 1, stride=1, padding=0, bias=False)

        kernel_size = 5 if hovernet_mode == "original" else 3
        self.decoder = nn.ModuleDict(
            OrderedDict(
                [
                    ("np", self._create_decoder_branch(2, kernel_size)),
                    ("hv", self._create_decoder_branch(2, kernel_size)),
                ]
            )
        )
        self.upsample2x = UpSample2x()
        self.weights_init()

    @staticmethod
    def _create_decoder_branch(out_channels, kernel_size):
        u3 = nn.Sequential(
            OrderedDict(
                [
                    (
                        "conva",
                        nn.Conv2d(1024, 256, kernel_size, stride=1, padding=0, bias=False),
                    ),
                    ("dense", DenseBlock(256, [1, kernel_size], [128, 32], 8, split=4)),
                    ("convf", nn.Conv2d(512, 512, 1, stride=1, padding=0, bias=False)),
                ]
            )
        )
        u2 = nn.Sequential(
            OrderedDict(
                [
                    (
                        "conva",
                        nn.Conv2d(512, 128, kernel_size, stride=1, padding=0, bias=False),
                    ),
                    ("dense", DenseBlock(128, [1, kernel_size], [128, 32], 4, split=4)),
                    ("convf", nn.Conv2d(256, 256, 1, stride=1, padding=0, bias=False)),
                ]
            )
        )
        u1 = nn.Sequential(
            OrderedDict(
                [
                    ("conva/pad", TFSamepaddingLayer(ksize=kernel_size, stride=1)),
                    (
                        "conva",
                        nn.Conv2d(256, 64, kernel_size, stride=1, padding=0, bias=False),
                    ),
                ]
            )
        )
        u0 = nn.Sequential(
            OrderedDict(
                [
                    ("bn", nn.BatchNorm2d(64, eps=1e-5)),
                    ("relu", nn.ReLU(inplace=True)),
                    ("conv", nn.Conv2d(64, out_channels, 1, stride=1, padding=0, bias=True)),
                ]
            )
        )
        return nn.Sequential(OrderedDict([("u3", u3), ("u2", u2), ("u1", u1), ("u0", u0)]))

    def forward(self, images):
        d0 = self.conv0(images)
        d0 = self.d0(d0, self.freeze)
        with torch.set_grad_enabled(not self.freeze or not self.training):
            d1 = self.d1(d0)
            d2 = self.d2(d1)
            d3 = self.d3(d2)
        d3 = self.conv_bot(d3)
        features = [d0, d1, d2, d3]

        if self.mode == "original":
            features[0] = _crop_op(features[0], [184, 184])
            features[1] = _crop_op(features[1], [72, 72])
        else:
            features[0] = _crop_op(features[0], [92, 92])
            features[1] = _crop_op(features[1], [36, 36])

        branches = OrderedDict()
        for branch_name, branch in self.decoder.items():
            u3 = self.upsample2x(features[-1]) + features[-2]
            u3 = branch[0](u3)
            u2 = self.upsample2x(u3) + features[-3]
            u2 = branch[1](u2)
            u1 = self.upsample2x(u2) + features[-4]
            u1 = branch[2](u1)
            branches[branch_name] = branch[3](u1)

        nuclei_class_logits = branches["np"]
        return {
            "nuclei_logits": (
                nuclei_class_logits[:, 1:2] - nuclei_class_logits[:, 0:1]
            ),
            "nuclei_class_logits": nuclei_class_logits,
            "hover_map": branches["hv"],
        }
