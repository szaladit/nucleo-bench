"""Cellpose v3 CPnet, adapted from the official BSD-licensed implementation.

Copyright (c) 2020 Howard Hughes Medical Institute.
Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the conditions in the upstream
Cellpose BSD-3-Clause license are retained.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F


def _batch_conv(in_channels, out_channels, kernel_size):
    return nn.Sequential(
        nn.BatchNorm2d(in_channels, eps=1e-5, momentum=0.05),
        nn.ReLU(inplace=True),
        nn.Conv2d(in_channels, out_channels, kernel_size, padding=kernel_size // 2),
    )


def _batch_conv_no_relu(in_channels, out_channels, kernel_size):
    return nn.Sequential(
        nn.BatchNorm2d(in_channels, eps=1e-5, momentum=0.05),
        nn.Conv2d(in_channels, out_channels, kernel_size, padding=kernel_size // 2),
    )


class ResidualDownBlock(nn.Module):
    def __init__(self, in_channels, out_channels, kernel_size):
        super().__init__()
        self.conv = nn.Sequential()
        self.proj = _batch_conv_no_relu(in_channels, out_channels, 1)
        for index in range(4):
            source_channels = in_channels if index == 0 else out_channels
            self.conv.add_module(
                f"conv_{index}",
                _batch_conv(source_channels, out_channels, kernel_size),
            )

    def forward(self, values):
        values = self.proj(values) + self.conv[1](self.conv[0](values))
        return values + self.conv[3](self.conv[2](values))


class Downsample(nn.Module):
    def __init__(self, channels, kernel_size):
        super().__init__()
        self.maxpool = nn.MaxPool2d(2, stride=2)
        self.down = nn.Sequential()
        for index in range(len(channels) - 1):
            self.down.add_module(
                f"res_down_{index}",
                ResidualDownBlock(channels[index], channels[index + 1], kernel_size),
            )

    def forward(self, values):
        features = []
        for index, block in enumerate(self.down):
            source = values if index == 0 else self.maxpool(features[index - 1])
            features.append(block(source))
        return features


class StyleConv(nn.Module):
    def __init__(self, in_channels, out_channels, style_channels, kernel_size):
        super().__init__()
        self.concatenation = False
        self.conv = _batch_conv(in_channels, out_channels, kernel_size)
        self.full = nn.Linear(style_channels, out_channels)

    def forward(self, style, values, skip=None):
        if skip is not None:
            values = values + skip
        style_features = self.full(style).unsqueeze(-1).unsqueeze(-1)
        return self.conv(values + style_features)


class ResidualUpBlock(nn.Module):
    def __init__(self, in_channels, out_channels, style_channels, kernel_size):
        super().__init__()
        self.conv = nn.Sequential()
        self.conv.add_module("conv_0", _batch_conv(in_channels, out_channels, kernel_size))
        for index in range(1, 4):
            self.conv.add_module(
                f"conv_{index}",
                StyleConv(out_channels, out_channels, style_channels, kernel_size),
            )
        self.proj = _batch_conv_no_relu(in_channels, out_channels, 1)

    def forward(self, values, skip, style):
        values = self.proj(values) + self.conv[1](
            style,
            self.conv[0](values),
            skip=skip,
        )
        return values + self.conv[3](style, self.conv[2](style, values))


class Upsample(nn.Module):
    def __init__(self, channels, kernel_size):
        super().__init__()
        self.upsampling = nn.Upsample(scale_factor=2, mode="nearest")
        self.up = nn.Sequential()
        for index in range(1, len(channels)):
            self.up.add_module(
                f"res_up_{index - 1}",
                ResidualUpBlock(
                    channels[index],
                    channels[index - 1],
                    channels[-1],
                    kernel_size,
                ),
            )

    def forward(self, style, features):
        values = self.up[-1](features[-1], features[-1], style)
        for index in range(len(self.up) - 2, -1, -1):
            values = self.upsampling(values)
            values = self.up[index](values, features[index], style)
        return values


class CellposeCPNet(nn.Module):
    """Classic Cellpose v3 residual CPnet with Y/X flow and cell logits."""

    def __init__(
        self,
        in_channels=3,
        cellpose_base_channels=32,
        cellpose_style_enabled=True,
        cellpose_mean_diameter=30.0,
    ):
        super().__init__()
        base = int(cellpose_base_channels)
        channels = [int(in_channels), base, base * 2, base * 4, base * 8]
        self.nchan = channels[0]
        self.nbase = channels
        self.nout = 3
        self.sz = 3
        self.residual_on = True
        self.style_on = bool(cellpose_style_enabled)
        self.concatenation = False
        self.conv_3D = False
        self.mkldnn = False
        self.downsample = Downsample(channels, self.sz)
        decoder_channels = channels[1:] + [channels[-1]]
        self.upsample = Upsample(decoder_channels, self.sz)
        self.output = _batch_conv(decoder_channels[0], self.nout, 1)
        self.diam_mean = nn.Parameter(
            torch.tensor([float(cellpose_mean_diameter)]),
            requires_grad=False,
        )
        self.diam_labels = nn.Parameter(
            torch.tensor([float(cellpose_mean_diameter)]),
            requires_grad=False,
        )

    def forward(self, images):
        features = self.downsample(images)
        style = F.avg_pool2d(
            features[-1],
            kernel_size=features[-1].shape[2:],
        ).flatten(1)
        style = style / torch.sum(style ** 2, dim=1, keepdim=True).sqrt()
        decoder_style = style if self.style_on else torch.zeros_like(style)
        output = self.output(self.upsample(decoder_style, features))
        return {
            "flow_map": output[:, :2],
            "nuclei_logits": output[:, 2:3],
            "style_vector": style,
        }
