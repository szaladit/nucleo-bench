import os
import tempfile
import unittest

import numpy as np
import torch

from config.benchmark_presets import load_benchmark_preset
from models.model_factory import create_model, get_model_definition
from pipeline.contracts import (
    DecodedPredictionArtifact,
    EvaluationResult,
    PredictionRecord,
    RawPredictionArtifact,
    TrainingResult,
)
from pipeline.decoding import create_decoder
from pipeline.inference.image import predict_tiled_image
from pipeline.inference.runner import decode_dataset_predictions, run_batch_inference
from pipeline.evaluation.main import EvaluationService
from pipeline.evaluation.threshold_selection import select_best_threshold
from pipeline.postprocessing.postprocessor import (
    get_available_postprocessor_names,
    get_postprocessor,
    postprocess_prediction,
    resolve_postprocessing_name,
)
from pipeline.postprocessing.hovernet import hovernet_to_instances
from pipeline.postprocessing.cellpose import cellpose_to_instances
from pipeline.postprocessing.stardist import stardist_to_instances
from pipeline.preprocessing.preprocess_dataset import preprocess_dataset
from pipeline.training.hovernet_targets import build_hovernet_targets
from pipeline.training.cellpose_targets import build_cellpose_targets
from pipeline.training.stardist_targets import build_stardist_targets
from pipeline.training.trainer import compute_loss
from datasets.dataset_parsers.preprocessed_parser import PreprocessedParser
from pipeline.runner import PipelineRunner
from pipeline.tiling import (
    create_tiling_plan,
    get_available_tiling_strategy_names,
)
from pipeline.tuning import ParameterSearch, SearchSpace
from utils.run_paths import get_postprocessing_code
from utils.project_header import HEADER_WIDTH, format_project_header, get_header_name


class FakeResourceMonitor:
    def __init__(self, path, **kwargs):
        self.path = path

    def start(self):
        pass

    def sample(self, step):
        pass

    def stop(self, step):
        pass


class TinyDataset:
    has_instance_masks = True

    def __init__(self):
        self.images = [
            np.full((4, 4, 3), 255, dtype=np.uint8),
            np.zeros((4, 4, 3), dtype=np.uint8),
        ]
        self.masks = [
            np.ones((4, 4), dtype=np.uint8),
            np.zeros((4, 4), dtype=np.uint8),
        ]

    def __len__(self):
        return len(self.images)

    def __getitem__(self, index):
        return self.images[index], self.masks[index]

    def load_instance_mask(self, index):
        return self.masks[index].astype(np.uint16)


class TinyModel(torch.nn.Module):
    def forward(self, images):
        return (images[:, :1] - 0.5) * 20.0


class TinyTypedDataset:
    has_instance_masks = True

    def __len__(self):
        return 1

    def __getitem__(self, index):
        image = np.zeros((16, 16, 3), dtype=np.uint8)
        mask = np.zeros((16, 16), dtype=np.uint8)
        mask[2:7, 2:7] = 1
        mask[9:14, 9:14] = 1
        return image, mask

    def load_instance_mask(self, index):
        instances = np.zeros((16, 16), dtype=np.uint16)
        instances[2:7, 2:7] = 1
        instances[9:14, 9:14] = 2
        return instances

    def load_type_mask(self, index):
        types = np.zeros((16, 16), dtype=np.uint8)
        types[2:7, 2:7] = 1
        types[9:14, 9:14] = 2
        return types


class TinyTrainModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.output = torch.nn.Conv2d(3, 1, kernel_size=1)

    def forward(self, images):
        return self.output(images)


class TinyHoVerModel(torch.nn.Module):
    def forward(self, images):
        batch_size = images.shape[0]
        return {
            "nuclei_logits": torch.full(
                (batch_size, 1, 164, 164),
                10.0,
                device=images.device,
            ),
            "hover_map": torch.zeros(
                (batch_size, 2, 164, 164),
                device=images.device,
            ),
        }


class TinyCellposeModel(torch.nn.Module):
    def forward(self, images):
        batch_size, _, height, width = images.shape
        flows = torch.empty(
            (batch_size, 2, height, width),
            device=images.device,
        )
        flows[:, 0] = 5.0
        flows[:, 1] = -5.0
        return {
            "nuclei_logits": torch.zeros(
                (batch_size, 1, height, width),
                device=images.device,
            ),
            "flow_map": flows,
        }


class TinyCenterValidModel(torch.nn.Module):
    def forward(self, images):
        batch_size = images.shape[0]
        return torch.full(
            (batch_size, 1, 6, 6),
            10.0,
            device=images.device,
        )


def build_output_paths(root):
    return {
        "eval_metrics": os.path.join(root, "eval_metrics.csv"),
        "eval_resource_usage": os.path.join(root, "eval_resource_usage.csv"),
        "eval_visuals_dir": os.path.join(root, "eval_visuals"),
        "test_metrics": os.path.join(root, "test_metrics.csv"),
        "test_resource_usage": os.path.join(root, "test_resource_usage.csv"),
        "test_visuals_dir": os.path.join(root, "test_visuals"),
        "threshold_search": os.path.join(root, "threshold_search.csv"),
        "train_metrics": os.path.join(root, "train_metrics.csv"),
        "train_resource_usage": os.path.join(root, "train_resource_usage.csv"),
        "checkpoint": os.path.join(root, "checkpoint.pth"),
    }


def build_config(model="unet"):
    return {
        "model": model,
        "postprocessing": "connected_components",
        "eval_batch_size": 2,
        "train_batch_size": 2,
        "resource_sample_interval": 1,
        "save_eval_visuals": False,
        "eval_visuals_limit": 0,
        "instance_min_size": 0,
    }


class PipelineComponentTests(unittest.TestCase):
    def test_cellvit_reference_preset_pins_vit256_binary_hv_profile(self):
        preset_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "config",
            "benchmark_presets",
            "cellvit_vit256_binary_hv_reference_aligned.json",
        )
        preset = load_benchmark_preset(preset_path)

        self.assertEqual(preset.model, "cellvit")
        self.assertEqual(preset.config["cellvit_embed_dim"], 384)
        self.assertEqual(preset.config["cellvit_depth"], 12)
        self.assertEqual(preset.config["cellvit_num_heads"], 6)
        self.assertEqual(preset.config["postprocessing"], "cellvit")

    def test_cellpose_reference_preset_pins_classic_cpnet(self):
        preset_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "config",
            "benchmark_presets",
            "cellpose_v3_reference_aligned.json",
        )
        preset = load_benchmark_preset(preset_path)

        self.assertEqual(preset.model, "cellpose")
        self.assertEqual(preset.config["cellpose_base_channels"], 32)
        self.assertEqual(preset.config["cellpose_flow_loss_weight"], 0.5)
        self.assertEqual(preset.config["postprocessing"], "cellpose")

    def test_stardist_reference_preset_uses_reference_training_schedule(self):
        preset_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "config",
            "benchmark_presets",
            "stardist_reference_aligned.json",
        )
        preset = load_benchmark_preset(preset_path)

        self.assertEqual(preset.config["epochs"], 400)
        self.assertEqual(preset.config["train_batch_size"], 4)
        self.assertEqual(preset.config["train_steps_per_epoch"], 100)
        self.assertEqual(preset.config["training_seed"], 42)
        self.assertEqual(preset.config["learning_rate"], 3e-4)

    def test_hovernet_reference_preset_preserves_original_geometry_and_schedule(self):
        preset_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "config",
            "benchmark_presets",
            "hovernet_consep_reference_aligned.json",
        )
        preset = load_benchmark_preset(preset_path)

        self.assertEqual(preset.config["hovernet_mode"], "original")
        self.assertEqual(preset.config["tiling_strategy"], "center_valid")
        self.assertEqual(preset.config["tile_size"], 270)
        self.assertEqual(preset.config["tile_output_size"], 80)
        self.assertEqual(preset.config["hovernet_freeze_encoder_epochs"], 50)
        self.assertEqual(preset.config["epochs"], 100)

    def test_project_header_uses_configured_version(self):
        self.assertEqual(get_header_name(), "NucleoBenchVx.y")
        lines = format_project_header().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(all(len(line) == HEADER_WIDTH for line in lines))
        self.assertIn("NucleoBenchVx.y", lines[1])

    def test_model_capabilities_are_declared_separately_from_postprocessing(self):
        unet = get_model_definition("unet").capabilities
        distance = get_model_definition("distancemap_unet").capabilities

        self.assertFalse(unet.requires_instance_targets)
        self.assertTrue(distance.requires_instance_targets)
        self.assertTrue(distance.provides_distance_map)
        stardist = get_model_definition("stardist")
        self.assertTrue(stardist.capabilities.requires_instance_targets)
        self.assertTrue(stardist.capabilities.provides_star_distances)
        self.assertEqual(stardist.decoder_name, "stardist")
        self.assertEqual(stardist.target_builder_name, "stardist_2d")
        hovernet = get_model_definition("hovernet")
        self.assertTrue(hovernet.capabilities.requires_instance_targets)
        self.assertTrue(hovernet.capabilities.provides_hover_map)
        self.assertEqual(hovernet.decoder_name, "hovernet")
        self.assertEqual(hovernet.target_builder_name, "hovernet_np_hv")
        cellpose = get_model_definition("cellpose")
        self.assertTrue(cellpose.capabilities.requires_instance_targets)
        self.assertTrue(cellpose.capabilities.provides_flow_map)
        self.assertEqual(cellpose.decoder_name, "cellpose")
        self.assertEqual(cellpose.target_builder_name, "cellpose_diffusion_flows")
        cellvit = get_model_definition("cellvit")
        self.assertTrue(cellvit.capabilities.requires_instance_targets)
        self.assertTrue(cellvit.capabilities.provides_hover_map)
        self.assertTrue(cellvit.capabilities.provides_nuclei_types)
        self.assertEqual(cellvit.decoder_name, "cellvit")
        self.assertEqual(cellvit.target_builder_name, "cellvit_instance_hv")

    def test_model_definition_declares_native_bundle_and_gui_schema(self):
        definition = get_model_definition("distancemap_unet")

        self.assertEqual(definition.target_builder_name, "instance_distance_map")
        self.assertEqual(definition.loss_name, "bce_plus_distance_mse")
        self.assertEqual(definition.decoder_name, "distance_unet")
        self.assertEqual(
            [field.key for field in definition.config_fields],
            ["in_channels", "out_channels", "distance_loss_weight"],
        )

    def test_model_definition_selects_decoder_automatically(self):
        self.assertEqual(create_decoder("unet").name, "unet")
        self.assertEqual(create_decoder("distancemap_unet").name, "distance_unet")
        self.assertEqual(create_decoder("stardist").name, "stardist")
        self.assertEqual(create_decoder("hovernet").name, "hovernet")
        self.assertEqual(create_decoder("cellpose").name, "cellpose")
        self.assertEqual(create_decoder("cellvit").name, "cellvit")

    def test_cellvit_model_loss_decoder_and_postprocessing(self):
        model = create_model({
            "model": "cellvit",
            "cellvit_embed_dim": 32,
            "cellvit_depth": 4,
            "cellvit_num_heads": 4,
            "cellvit_num_nuclei_classes": 3,
            "cellvit_decoder_scale": 0.125,
            "cellvit_attention_drop_rate": 0.0,
            "cellvit_drop_path_rate": 0.0,
        })
        images = torch.randn(1, 3, 32, 32)
        instances = torch.zeros(1, 1, 32, 32)
        instances[:, :, 4:13, 4:13] = 1
        instances[:, :, 19:28, 19:28] = 2
        target = (instances > 0).float()
        prediction = model(images)

        self.assertEqual(tuple(prediction["cellvit_binary_logits"].shape), (1, 2, 32, 32))
        self.assertEqual(tuple(prediction["nuclei_logits"].shape), (1, 1, 32, 32))
        self.assertEqual(tuple(prediction["hover_map"].shape), (1, 2, 32, 32))
        self.assertEqual(tuple(prediction["nuclei_type_logits"].shape), (1, 3, 32, 32))
        self.assertEqual(tuple(prediction["tissue_logits"].shape), (1, 1))
        type_masks = torch.zeros(1, 1, 32, 32)
        type_masks[:, :, 4:13, 4:13] = 1
        type_masks[:, :, 19:28, 19:28] = 2
        loss = compute_loss(
            prediction,
            target,
            instance_masks=instances,
            type_masks=type_masks,
            cellvit_type_ce_weight=0.5,
            cellvit_type_dice_weight=0.2,
        )
        self.assertTrue(torch.isfinite(loss))
        loss.backward()

        nuclei_target, hover_target = build_hovernet_targets(
            target,
            instances,
            (32, 32),
            min_size=0,
        )
        foreground = nuclei_target[0].numpy().astype(bool)
        binary_logits = np.stack([
            np.where(foreground, -10.0, 10.0),
            np.where(foreground, 10.0, -10.0),
        ])
        type_labels = type_masks[0, 0].numpy().astype(np.int64)
        type_logits = np.stack([
            np.where(type_labels == class_id, 10.0, -10.0)
            for class_id in range(3)
        ])
        artifact = RawPredictionArtifact(
            index=0,
            outputs={
                "nuclei_logits": binary_logits[1] - binary_logits[0],
                "hover_map": hover_target[0].numpy(),
                "nuclei_type_logits": type_logits,
            },
        )
        decoded = create_decoder("cellvit").decode(artifact)
        self.assertEqual(decoded.nuclei_type_map.shape, (32, 32, 3))
        processed = get_postprocessor("cellvit").process(
            decoded,
            0.5,
            {
                "cellvit_marker_threshold": 0.4,
                "cellvit_min_size": 3,
                "cellvit_sobel_kernel_size": 11,
            },
        )
        self.assertEqual(processed.semantic_mask.shape, (32, 32))
        self.assertGreaterEqual(int(processed.instance_mask.max()), 2)

    def test_cellvit_configuration_rejects_incompatible_transformer_geometry(self):
        config = {
            "model": "cellvit",
            "cellvit_embed_dim": 30,
            "cellvit_num_heads": 8,
        }
        with self.assertRaisesRegex(ValueError, "divisible"):
            create_model(config)

        config = {
            "model": "cellvit",
            "cellvit_depth": 6,
        }
        with self.assertRaisesRegex(ValueError, "four skip levels"):
            create_model(config)

        config = {
            "model": "cellvit",
            "tile_size": 250,
        }
        with self.assertRaisesRegex(ValueError, "divisible by 16"):
            create_model(config)

    def test_preprocessing_preserves_optional_nuclei_type_masks(self):
        with tempfile.TemporaryDirectory() as output_dir:
            preprocess_dataset(
                TinyTypedDataset(),
                output_dir,
                variants=["original"],
                show_progress=False,
            )
            dataset = PreprocessedParser(output_dir)

            type_mask = dataset.load_type_mask(0)
            self.assertIsNotNone(type_mask)
            self.assertEqual(set(np.unique(type_mask)), {0, 1, 2})
            np.testing.assert_array_equal(
                type_mask,
                TinyTypedDataset().load_type_mask(0),
            )

    def test_cellpose_model_targets_loss_decoder_and_dynamics(self):
        model = create_model({
            "model": "cellpose",
            "cellpose_base_channels": 8,
        })
        images = torch.randn(1, 3, 32, 32)
        instances = torch.zeros(1, 1, 32, 32)
        instances[:, :, 4:12, 4:12] = 1
        instances[:, :, 19:28, 19:28] = 2
        target = (instances > 0).float()
        probability_target, flow_target = build_cellpose_targets(target, instances)
        prediction = model(images)

        self.assertEqual(tuple(prediction["nuclei_logits"].shape), (1, 1, 32, 32))
        self.assertEqual(tuple(prediction["flow_map"].shape), (1, 2, 32, 32))
        self.assertEqual(tuple(probability_target.shape), (1, 1, 32, 32))
        self.assertEqual(tuple(flow_target.shape), (1, 2, 32, 32))
        self.assertLessEqual(float(flow_target.abs().max()), 1.0)
        loss = compute_loss(prediction, target, instance_masks=instances)
        self.assertTrue(torch.isfinite(loss))
        loss.backward()

        artifact = RawPredictionArtifact(
            index=0,
            outputs={
                "nuclei_logits": np.where(
                    probability_target[0, 0].numpy() > 0,
                    10.0,
                    -10.0,
                ),
                "flow_map": (5.0 * flow_target[0]).numpy(),
            },
        )
        decoded = create_decoder("cellpose").decode(artifact)
        self.assertEqual(decoded.flow_map.shape, (32, 32, 2))
        labels = cellpose_to_instances(
            decoded.probability_map,
            decoded.flow_map,
            cell_probability_threshold=0.5,
            flow_threshold=0.0,
            iterations=100,
            min_size=4,
        )
        self.assertEqual(int(labels.max()), 2)

    def test_cellpose_flow_survives_tiled_inference(self):
        image = np.zeros((9, 11, 3), dtype=np.uint8)
        decoded = predict_tiled_image(
            TinyCellposeModel(),
            image,
            torch.device("cpu"),
            {
                "model": "cellpose",
                "tiling_strategy": "overlap_average",
            },
            tile_size=8,
            stride=6,
            batch_size=2,
        )

        self.assertEqual(decoded.probability_map.shape, (9, 11))
        self.assertEqual(decoded.flow_map.shape, (9, 11, 2))
        np.testing.assert_allclose(decoded.probability_map, 0.5)
        np.testing.assert_allclose(decoded.flow_map[..., 0], 5.0)
        np.testing.assert_allclose(decoded.flow_map[..., 1], -5.0)

    def test_hovernet_model_preserves_official_fast_output_geometry(self):
        model = create_model({
            "model": "hovernet",
            "hovernet_mode": "fast",
        }).eval()
        with torch.no_grad():
            prediction = model(torch.zeros(1, 3, 256, 256))

        self.assertEqual(tuple(prediction["nuclei_class_logits"].shape), (1, 2, 164, 164))
        self.assertEqual(tuple(prediction["nuclei_logits"].shape), (1, 1, 164, 164))
        self.assertEqual(tuple(prediction["hover_map"].shape), (1, 2, 164, 164))

    def test_hovernet_targets_loss_decoder_and_postprocessing(self):
        instances = torch.zeros(1, 1, 256, 256)
        instances[:, :, 80:125, 70:115] = 1
        instances[:, :, 130:175, 135:180] = 2
        target = (instances > 0).float()
        nuclei_target, hover_target = build_hovernet_targets(
            target,
            instances,
            (164, 164),
        )
        self.assertEqual(tuple(nuclei_target.shape), (1, 164, 164))
        self.assertEqual(tuple(hover_target.shape), (1, 2, 164, 164))
        self.assertGreaterEqual(float(hover_target.min()), -1.0)
        self.assertLessEqual(float(hover_target.max()), 1.0)

        prediction = {
            "nuclei_logits": torch.randn(1, 1, 164, 164, requires_grad=True),
            "nuclei_class_logits": torch.randn(1, 2, 164, 164, requires_grad=True),
            "hover_map": torch.randn(1, 2, 164, 164, requires_grad=True),
        }
        loss = compute_loss(prediction, target, instance_masks=instances)
        self.assertTrue(torch.isfinite(loss))
        loss.backward()

        artifact = RawPredictionArtifact(
            index=0,
            outputs={
                "nuclei_logits": np.where(nuclei_target[0].numpy() > 0, 10.0, -10.0),
                "hover_map": hover_target[0].numpy(),
            },
        )
        decoded = create_decoder("hovernet").decode(artifact)
        self.assertEqual(decoded.hover_map.shape, (164, 164, 2))
        labels = hovernet_to_instances(
            decoded.probability_map,
            decoded.hover_map,
            probability_threshold=0.5,
        )
        self.assertEqual(int(labels.max()), 2)

    def test_hovernet_evaluation_crops_targets_to_native_output(self):
        artifact = RawPredictionArtifact(
            index=0,
            outputs={
                "nuclei_logits": np.zeros((2, 2), dtype=np.float32),
                "hover_map": np.zeros((2, 2, 2), dtype=np.float32),
            },
        )
        artifact.outputs["hover_map"] = np.moveaxis(
            artifact.outputs["hover_map"],
            -1,
            0,
        )
        records = decode_dataset_predictions([artifact], TinyDataset(), "hovernet")

        self.assertEqual(records[0].target_mask.shape, (2, 2))
        self.assertEqual(records[0].instance_target.shape, (2, 2))
        self.assertEqual(records[0].hover_map.shape, (2, 2, 2))

    def test_hovernet_tiled_prediction_restores_original_image_shape(self):
        image = np.zeros((200, 210, 3), dtype=np.uint8)
        decoded = predict_tiled_image(
            TinyHoVerModel(),
            image,
            torch.device("cpu"),
            {
                "model": "hovernet",
                "hovernet_mode": "fast",
                "tiling_strategy": "center_valid",
                "tile_output_size": 164,
                "tile_padding_mode": "reflect",
            },
            tile_size=256,
            stride=164,
            batch_size=2,
        )

        self.assertEqual(decoded.probability_map.shape, (200, 210))
        self.assertEqual(decoded.hover_map.shape, (200, 210, 2))
        self.assertGreater(float(decoded.probability_map.min()), 0.99)

    def test_tiling_registry_exposes_overlap_and_center_valid_strategies(self):
        self.assertEqual(
            get_available_tiling_strategy_names(),
            ["center_valid", "overlap_average"],
        )
        overlap = create_tiling_plan({
            "tiling_strategy": "overlap_average",
            "tile_size": 8,
            "tile_stride": 4,
            "tile_output_size": 8,
        })
        center = create_tiling_plan({
            "tiling_strategy": "center_valid",
            "tile_size": 10,
            "tile_stride": 6,
            "tile_output_size": 6,
        })
        self.assertEqual(overlap.margin, 0)
        self.assertEqual(center.margin, 2)
        prepared = center.prepare_image(np.zeros((13, 15, 3), dtype=np.uint8))
        coordinates = center.coordinates(prepared.shape)
        self.assertEqual(sorted({coord[0] for coord in coordinates}), [0, 6, 12])
        self.assertEqual(sorted({coord[1] for coord in coordinates}), [0, 6, 12])

    def test_center_valid_tiling_is_model_agnostic(self):
        image = np.zeros((13, 15, 3), dtype=np.uint8)
        decoded = predict_tiled_image(
            TinyCenterValidModel(),
            image,
            torch.device("cpu"),
            {
                "model": "unet",
                "tiling_strategy": "center_valid",
                "tile_output_size": 6,
                "tile_padding_mode": "reflect",
            },
            tile_size=10,
            stride=6,
            batch_size=2,
        )

        self.assertEqual(decoded.probability_map.shape, (13, 15))
        self.assertGreater(float(decoded.probability_map.min()), 0.99)

    def test_overlap_average_tiling_preserves_existing_full_tile_behavior(self):
        image = np.full((13, 15, 3), 255, dtype=np.uint8)
        decoded = predict_tiled_image(
            TinyModel(),
            image,
            torch.device("cpu"),
            {
                "model": "unet",
                "tiling_strategy": "overlap_average",
                "tile_output_size": 8,
                "tile_padding_mode": "constant",
            },
            tile_size=8,
            stride=4,
            batch_size=2,
        )

        self.assertEqual(decoded.probability_map.shape, (13, 15))
        self.assertGreater(float(decoded.probability_map.min()), 0.99)

    def test_center_valid_tiling_rejects_output_gaps(self):
        with self.assertRaisesRegex(ValueError, "avoid gaps"):
            create_tiling_plan({
                "tiling_strategy": "center_valid",
                "tile_size": 10,
                "tile_stride": 7,
                "tile_output_size": 6,
            })

    def test_stardist_model_targets_loss_and_decoder(self):
        model = create_model({
            "model": "stardist",
            "in_channels": 3,
            "n_rays": 8,
            "base_filters": 4,
            "depth": 2,
        })
        images = torch.randn(1, 3, 16, 16)
        instances = torch.zeros(1, 1, 16, 16)
        instances[:, :, 4:12, 4:12] = 1
        target = (instances > 0).float()
        prediction = model(images)

        self.assertEqual(tuple(prediction["nuclei_logits"].shape), (1, 1, 16, 16))
        self.assertEqual(tuple(prediction["radial_distances"].shape), (1, 8, 16, 16))
        probability_target, radial_target = build_stardist_targets(target, instances, 8)
        self.assertEqual(tuple(probability_target.shape), (1, 1, 16, 16))
        self.assertEqual(tuple(radial_target.shape), (1, 8, 16, 16))
        self.assertGreater(float(radial_target[0, :, 8, 8].min()), 3.0)
        loss = compute_loss(prediction, target, instance_masks=instances)
        self.assertTrue(torch.isfinite(loss))
        loss.backward()

        artifacts = run_batch_inference(model, images, torch.device("cpu"))
        decoded = create_decoder("stardist").decode(artifacts[0])
        self.assertEqual(decoded.star_distances.shape, (16, 16, 8))
        self.assertGreaterEqual(float(decoded.star_distances.min()), 1e-3)

    def test_stardist_postprocessing_reconstructs_and_suppresses_polygons(self):
        probability = np.zeros((24, 24), dtype=np.float32)
        probability[12, 12] = 0.95
        probability[12, 13] = 0.9
        distances = np.full((24, 24, 16), 5.0, dtype=np.float32)
        labels = stardist_to_instances(
            probability,
            distances,
            probability_threshold=0.5,
            nms_threshold=0.4,
            boundary_exclusion=0,
        )

        self.assertEqual(int(labels.max()), 1)
        self.assertGreater(np.count_nonzero(labels), 50)

    def test_inference_keeps_logits_raw_until_decoder(self):
        images = torch.ones((1, 3, 2, 2), dtype=torch.float32)
        artifacts = run_batch_inference(TinyModel(), images, torch.device("cpu"))

        self.assertIsInstance(artifacts[0], RawPredictionArtifact)
        np.testing.assert_allclose(artifacts[0].outputs["nuclei_logits"], 10.0)
        decoded = create_decoder("unet").decode(artifacts[0])
        self.assertIsInstance(decoded, DecodedPredictionArtifact)
        self.assertGreater(float(decoded.probability_map.min()), 0.99)

    def test_generic_parameter_search_supports_multiple_parameters(self):
        search = ParameterSearch(
            SearchSpace({"threshold": [0.3, 0.5], "min_size": [0, 8]}),
            lambda parameters: (
                parameters["threshold"] - parameters["min_size"] / 100.0,
                {},
            ),
        )

        best, results = search.run()
        self.assertEqual(best.parameters, {"threshold": 0.5, "min_size": 0})
        self.assertEqual(len(results), 4)

    def test_postprocessing_registry_and_legacy_defaults(self):
        self.assertEqual(
            get_available_postprocessor_names(),
            ["cellpose", "cellvit", "connected_components", "hovernet", "stardist", "watershed"],
        )
        self.assertEqual(resolve_postprocessing_name({"model": "unet"}), "connected_components")
        self.assertEqual(resolve_postprocessing_name({"model": "distancemap_unet"}), "watershed")
        self.assertEqual(resolve_postprocessing_name({"model": "stardist"}), "stardist")
        self.assertEqual(resolve_postprocessing_name({"model": "hovernet"}), "hovernet")
        self.assertEqual(resolve_postprocessing_name({"model": "cellpose"}), "cellpose")
        self.assertEqual(resolve_postprocessing_name({"model": "cellvit"}), "cellvit")
        self.assertEqual(
            resolve_postprocessing_name({"model": "unet", "postprocessing": "watershed"}),
            "watershed",
        )
        self.assertEqual(get_postprocessing_code({"model": "unet", "postprocessing": "watershed"}), "W")

    def test_postprocessor_produces_semantic_and_instance_masks(self):
        target = np.array([[1, 1], [0, 0]], dtype=np.uint8)
        record = PredictionRecord(
            index=0,
            probability_map=np.array([[0.9, 0.8], [0.2, 0.1]], dtype=np.float32),
            target_mask=target,
            instance_target=target,
        )
        processed = postprocess_prediction(
            record,
            0.5,
            get_postprocessor("connected_components"),
            build_config(),
        )

        np.testing.assert_array_equal(processed.semantic_mask, target)
        self.assertIsNotNone(processed.instance_mask)
        self.assertEqual(int(processed.instance_mask.max()), 1)

    def test_threshold_selector_uses_prediction_records(self):
        target = np.array([[1, 0], [1, 0]], dtype=np.uint8)
        records = [PredictionRecord(
            index=0,
            probability_map=np.array([[0.9, 0.1], [0.8, 0.2]], dtype=np.float32),
            target_mask=target,
        )]
        threshold, evaluated = select_best_threshold(
            records,
            ["dice", "iou"],
            "dice",
            get_postprocessor("connected_components"),
            build_config(),
        )

        self.assertIn(threshold, evaluated)
        self.assertGreater(evaluated[threshold]["scores"]["dice"][0], 0.99)

    def test_shared_service_returns_evaluation_result_for_fixed_test_threshold(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            result = EvaluationService(FakeResourceMonitor).run(
                TinyModel(),
                TinyDataset(),
                torch.device("cpu"),
                build_output_paths(temp_dir),
                build_config(),
                prediction_threshold=0.5,
                output_role="test",
            )

            self.assertIsInstance(result, EvaluationResult)
            self.assertEqual(result.output_role, "test")
            self.assertEqual(result.prediction_threshold, 0.5)
            self.assertGreater(result.metrics["dice_mean"], 0.99)
            metrics_path = os.path.join(temp_dir, "test_metrics.csv")
            self.assertTrue(os.path.exists(metrics_path))
            with open(metrics_path, encoding="utf-8") as metrics_file:
                self.assertEqual(
                    metrics_file.readline().strip(),
                    "index,dice,iou,aji,pq,sq,dq,tp,fp,fn",
                )
            self.assertFalse(os.path.exists(os.path.join(temp_dir, "threshold_search.csv")))

    def test_shared_service_rejects_test_without_eval_selected_threshold(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaisesRegex(ValueError, "selected during evaluation"):
                EvaluationService(FakeResourceMonitor).run(
                    TinyModel(),
                    TinyDataset(),
                    torch.device("cpu"),
                    build_output_paths(temp_dir),
                    build_config(),
                    output_role="test",
                )

    def test_pipeline_runner_training_stage_returns_training_result(self):
        config = build_config()
        config.update({
            "train_dataset": "tiny",
            "epochs": 1,
            "learning_rate": 1e-3,
            "distance_loss_weight": 1.0,
        })
        with tempfile.TemporaryDirectory() as temp_dir:
            runner = PipelineRunner(
                config,
                output_paths=build_output_paths(temp_dir),
                resource_monitor_cls=FakeResourceMonitor,
            )
            runner.device = torch.device("cpu")
            runner.load_dataset = lambda dataset_name, role: TinyDataset()

            _, result = runner.train(TinyTrainModel())

            self.assertIsInstance(result, TrainingResult)
            self.assertEqual(len(result.epoch_losses), 1)
            self.assertTrue(os.path.exists(result.checkpoint_path))
            self.assertTrue(os.path.exists(os.path.join(temp_dir, "train_metrics.csv")))


if __name__ == "__main__":
    unittest.main()
