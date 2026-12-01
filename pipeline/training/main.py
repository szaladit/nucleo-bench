import json
from pathlib import Path

import torch

from models.model_factory import get_model_definition
from pipeline.contracts import TrainingResult
from pipeline.training.preflight import check_cuda_training_memory
from pipeline.training.trainer import create_data_loader, save_checkpoint, train_one_epoch
from pipeline.training.settings import apply_training_defaults
from pipeline.training.reproducibility import seed_training, training_environment


class TrainingService:
    def __init__(self, config, output_paths, resource_monitor_cls, device):
        self.config = config
        self.output_paths = output_paths
        self.resource_monitor_cls = resource_monitor_cls
        self.device = device

    def run(self, model, dataset, model_factory, summarize_values):
        apply_training_defaults(self.config)
        seed = self.config["training_seed"]
        seed_training(seed)
        capabilities = get_model_definition(self.config).capabilities
        loader = create_data_loader(
            dataset,
            batch_size=self.config["train_batch_size"],
            shuffle=True,
            steps_per_epoch=self.config["train_steps_per_epoch"],
            training_seed=seed,
            include_instance_masks=capabilities.requires_instance_targets,
            include_type_masks=(
                self.config.get("model") == "cellvit"
                and (
                    float(self.config.get("cellvit_type_ce_weight", 0.0)) > 0
                    or float(self.config.get("cellvit_type_dice_weight", 0.0)) > 0
                )
            ),
        )
        check_cuda_training_memory(
            model_factory,
            loader,
            self.config["learning_rate"],
            self.device,
        )
        # The dummy preflight model and batch must not change actual training RNGs.
        seed_training(seed)
        loader.generator.manual_seed(seed)
        environment = training_environment(self.config, len(dataset), len(loader), self.device)
        environment_path = Path(self.output_paths["checkpoint"]).parent / "training_environment.json"
        environment_path.parent.mkdir(parents=True, exist_ok=True)
        environment_path.write_text(json.dumps(environment, indent=2), encoding="utf-8")
        print(f"Training seed: {seed}; batches per epoch: {len(loader)}")
        model = model.to(self.device)
        if self.config.get("model") == "cellvit":
            optimizer = torch.optim.AdamW(
                model.parameters(),
                lr=self.config["learning_rate"],
                betas=(
                    float(self.config.get("cellvit_adam_beta1", 0.85)),
                    float(self.config.get("cellvit_adam_beta2", 0.95)),
                ),
                weight_decay=float(self.config.get("cellvit_weight_decay", 1e-4)),
            )
        else:
            optimizer = torch.optim.Adam(
                model.parameters(),
                lr=self.config["learning_rate"],
            )
        epoch_losses = []

        for epoch in range(self.config["epochs"]):
            if hasattr(loader.batch_sampler, "set_epoch"):
                loader.batch_sampler.set_epoch(epoch)
            if hasattr(model, "freeze") and self.config.get("model") == "hovernet":
                frozen_epochs = int(self.config.get("hovernet_freeze_encoder_epochs", 0))
                model.freeze = epoch < frozen_epochs
            if hasattr(model, "set_encoder_frozen") and self.config.get("model") == "cellvit":
                frozen_epochs = int(self.config.get("cellvit_freeze_encoder_epochs", 0))
                model.set_encoder_frozen(epoch < frozen_epochs)
            if epoch > 0:
                print()
            print("Training Started:")
            print(f"Train dataset size: {len(dataset)} samples")
            print(f"Epoch: {epoch + 1}")
            epoch_losses.append(train_one_epoch(
                model,
                loader,
                optimizer,
                self.device,
                epoch + 1,
                self.output_paths,
                self.resource_monitor_cls,
                self.config["resource_sample_interval"],
                distance_loss_weight=self.config.get("distance_loss_weight", 1.0),
                stardist_probability_loss_weight=self.config.get(
                    "stardist_probability_loss_weight", 1.0
                ),
                stardist_distance_loss_weight=self.config.get(
                    "stardist_distance_loss_weight", 0.2
                ),
                stardist_background_reg=self.config.get("stardist_background_reg", 1e-4),
                hovernet_np_ce_weight=self.config.get("hovernet_np_ce_weight", 1.0),
                hovernet_np_dice_weight=self.config.get("hovernet_np_dice_weight", 1.0),
                hovernet_hv_mse_weight=self.config.get("hovernet_hv_mse_weight", 1.0),
                hovernet_hv_msge_weight=self.config.get("hovernet_hv_msge_weight", 1.0),
                hovernet_target_min_size=self.config.get("hovernet_target_min_size", 30),
                cellpose_flow_loss_weight=self.config.get(
                    "cellpose_flow_loss_weight", 0.5
                ),
                cellpose_probability_loss_weight=self.config.get(
                    "cellpose_probability_loss_weight", 1.0
                ),
                cellvit_binary_ce_weight=self.config.get(
                    "cellvit_binary_ce_weight", 1.0
                ),
                cellvit_binary_dice_weight=self.config.get(
                    "cellvit_binary_dice_weight", 1.0
                ),
                cellvit_hv_mse_weight=self.config.get("cellvit_hv_mse_weight", 2.5),
                cellvit_hv_msge_weight=self.config.get("cellvit_hv_msge_weight", 8.0),
                cellvit_type_ce_weight=self.config.get("cellvit_type_ce_weight", 0.0),
                cellvit_type_dice_weight=self.config.get(
                    "cellvit_type_dice_weight", 0.0
                ),
            ))

        print()
        save_checkpoint(
            model,
            optimizer,
            self.config["epochs"],
            self.output_paths["checkpoint"],
        )
        print("Saved checkpoint:", self.output_paths["checkpoint"])
        return model, TrainingResult(
            checkpoint_path=self.output_paths["checkpoint"],
            epoch_losses=epoch_losses,
            loss_stats=summarize_values(epoch_losses),
        )
