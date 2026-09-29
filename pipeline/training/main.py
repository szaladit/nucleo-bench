import torch

from models.model_factory import get_model_definition
from pipeline.contracts import TrainingResult
from pipeline.training.preflight import check_cuda_training_memory
from pipeline.training.trainer import create_data_loader, save_checkpoint, train_one_epoch


class TrainingService:
    def __init__(self, config, output_paths, resource_monitor_cls, device):
        self.config = config
        self.output_paths = output_paths
        self.resource_monitor_cls = resource_monitor_cls
        self.device = device

    def run(self, model, dataset, model_factory, summarize_values):
        capabilities = get_model_definition(self.config).capabilities
        loader = create_data_loader(
            dataset,
            batch_size=self.config["train_batch_size"],
            shuffle=True,
            include_instance_masks=capabilities.requires_instance_targets,
        )
        check_cuda_training_memory(
            model_factory,
            loader,
            self.config["learning_rate"],
            self.device,
        )
        model = model.to(self.device)
        optimizer = torch.optim.Adam(model.parameters(), lr=self.config["learning_rate"])
        epoch_losses = []

        for epoch in range(self.config["epochs"]):
            if hasattr(model, "freeze") and self.config.get("model") == "hovernet":
                frozen_epochs = int(self.config.get("hovernet_freeze_encoder_epochs", 0))
                model.freeze = epoch < frozen_epochs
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
