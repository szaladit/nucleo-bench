import torch
import torch.nn as nn


class ConvBlock(nn.Module):
    def __init__(self, in_channels, out_channels):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Conv2d(in_channels, out_channels, 3, padding=1),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_channels, out_channels, 3, padding=1),
            nn.ReLU(inplace=True),
        )

    def forward(self, inputs):
        return self.layers(inputs)


class StarDist2D(nn.Module):
    """PyTorch StarDist-style 2D U-Net with probability and radial heads."""

    def __init__(self, in_channels=3, n_rays=32, base_filters=32, depth=3):
        super().__init__()
        if n_rays < 3:
            raise ValueError("StarDist requires at least three rays.")
        if depth < 1:
            raise ValueError("StarDist depth must be at least one.")

        self.n_rays = int(n_rays)
        self.depth = int(depth)
        channels = [int(base_filters) * (2 ** level) for level in range(depth + 1)]
        self.encoder = nn.ModuleList()
        previous_channels = in_channels
        for channel_count in channels:
            self.encoder.append(ConvBlock(previous_channels, channel_count))
            previous_channels = channel_count

        self.pool = nn.MaxPool2d(2)
        self.upconvs = nn.ModuleList()
        self.decoder = nn.ModuleList()
        for level in range(depth - 1, -1, -1):
            self.upconvs.append(
                nn.ConvTranspose2d(channels[level + 1], channels[level], 2, stride=2)
            )
            self.decoder.append(ConvBlock(2 * channels[level], channels[level]))

        self.features = nn.Sequential(
            nn.Conv2d(channels[0], 128, 3, padding=1),
            nn.ReLU(inplace=True),
        )
        self.probability_head = nn.Conv2d(128, 1, 1)
        self.radial_head = nn.Conv2d(128, self.n_rays, 1)

    def forward(self, inputs):
        skips = []
        features = inputs
        for level, block in enumerate(self.encoder):
            features = block(features)
            if level < self.depth:
                skips.append(features)
                features = self.pool(features)

        for upconv, block, skip in zip(self.upconvs, self.decoder, reversed(skips)):
            features = upconv(features)
            features = torch.cat([features, skip], dim=1)
            features = block(features)

        features = self.features(features)
        return {
            "nuclei_logits": self.probability_head(features),
            "radial_distances": self.radial_head(features),
        }
