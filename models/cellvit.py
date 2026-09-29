"""Reference-aligned CellViT-HV with a ViT-256 style encoder."""

import math

import torch
import torch.nn as nn
import torch.nn.functional as F


class DropPath(nn.Module):
    def __init__(self, probability=0.0):
        super().__init__()
        self.probability = float(probability)

    def forward(self, values):
        if self.probability == 0.0 or not self.training:
            return values
        keep = 1.0 - self.probability
        shape = (values.shape[0],) + (1,) * (values.ndim - 1)
        mask = keep + torch.rand(shape, dtype=values.dtype, device=values.device)
        return values * mask.floor() / keep


class Mlp(nn.Module):
    def __init__(self, dimension, ratio, dropout):
        super().__init__()
        hidden = int(dimension * ratio)
        self.fc1 = nn.Linear(dimension, hidden)
        self.act = nn.GELU()
        self.fc2 = nn.Linear(hidden, dimension)
        self.drop = nn.Dropout(dropout)

    def forward(self, values):
        values = self.drop(self.act(self.fc1(values)))
        return self.drop(self.fc2(values))


class Attention(nn.Module):
    def __init__(self, dimension, num_heads, qkv_bias, attention_dropout, dropout):
        super().__init__()
        if dimension % num_heads != 0:
            raise ValueError("CellViT embed dimension must be divisible by num_heads.")
        self.num_heads = int(num_heads)
        self.scale = (dimension // self.num_heads) ** -0.5
        self.qkv = nn.Linear(dimension, dimension * 3, bias=bool(qkv_bias))
        self.attn_drop = nn.Dropout(attention_dropout)
        self.proj = nn.Linear(dimension, dimension)
        self.proj_drop = nn.Dropout(dropout)

    def forward(self, values):
        batch, tokens, dimension = values.shape
        qkv = self.qkv(values).reshape(
            batch,
            tokens,
            3,
            self.num_heads,
            dimension // self.num_heads,
        ).permute(2, 0, 3, 1, 4)
        query, key, value = qkv.unbind(0)
        attention = (query @ key.transpose(-2, -1)) * self.scale
        attention = self.attn_drop(attention.softmax(dim=-1))
        values = (attention @ value).transpose(1, 2).reshape(batch, tokens, dimension)
        return self.proj_drop(self.proj(values))


class TransformerBlock(nn.Module):
    def __init__(
        self,
        dimension,
        num_heads,
        mlp_ratio,
        qkv_bias,
        dropout,
        attention_dropout,
        drop_path,
    ):
        super().__init__()
        self.norm1 = nn.LayerNorm(dimension, eps=1e-6)
        self.attn = Attention(
            dimension,
            num_heads,
            qkv_bias,
            attention_dropout,
            dropout,
        )
        self.drop_path = DropPath(drop_path) if drop_path > 0 else nn.Identity()
        self.norm2 = nn.LayerNorm(dimension, eps=1e-6)
        self.mlp = Mlp(dimension, mlp_ratio, dropout)

    def forward(self, values):
        values = values + self.drop_path(self.attn(self.norm1(values)))
        return values + self.drop_path(self.mlp(self.norm2(values)))


class PatchEmbed(nn.Module):
    def __init__(self, input_channels, embed_dim, patch_size):
        super().__init__()
        self.patch_size = int(patch_size)
        self.proj = nn.Conv2d(
            input_channels,
            embed_dim,
            kernel_size=self.patch_size,
            stride=self.patch_size,
        )

    def forward(self, images):
        return self.proj(images).flatten(2).transpose(1, 2)


class CellViTEncoder(nn.Module):
    def __init__(
        self,
        input_channels,
        embed_dim,
        depth,
        num_heads,
        extract_layers,
        num_tissue_classes,
        patch_size=16,
        mlp_ratio=4.0,
        qkv_bias=True,
        dropout=0.0,
        attention_dropout=0.0,
        drop_path_rate=0.0,
        positional_image_size=224,
    ):
        super().__init__()
        self.patch_embed = PatchEmbed(input_channels, embed_dim, patch_size)
        patch_count = (int(positional_image_size) // int(patch_size)) ** 2
        self.cls_token = nn.Parameter(torch.zeros(1, 1, embed_dim))
        self.pos_embed = nn.Parameter(torch.zeros(1, patch_count + 1, embed_dim))
        self.pos_drop = nn.Dropout(dropout)
        drop_paths = torch.linspace(0, float(drop_path_rate), int(depth)).tolist()
        self.blocks = nn.ModuleList([
            TransformerBlock(
                embed_dim,
                num_heads,
                mlp_ratio,
                qkv_bias,
                dropout,
                attention_dropout,
                drop_paths[index],
            )
            for index in range(int(depth))
        ])
        self.norm = nn.LayerNorm(embed_dim, eps=1e-6)
        self.head = nn.Linear(embed_dim, num_tissue_classes)
        self.extract_layers = tuple(int(layer) for layer in extract_layers)
        nn.init.trunc_normal_(self.pos_embed, std=0.02)
        nn.init.trunc_normal_(self.cls_token, std=0.02)
        self.apply(self._initialize)

    @staticmethod
    def _initialize(module):
        if isinstance(module, nn.Linear):
            nn.init.trunc_normal_(module.weight, std=0.02)
            if module.bias is not None:
                nn.init.zeros_(module.bias)
        elif isinstance(module, nn.LayerNorm):
            nn.init.ones_(module.weight)
            nn.init.zeros_(module.bias)

    def _position_encoding(self, token_height, token_width):
        patch_positions = self.pos_embed[:, 1:]
        source_size = int(math.sqrt(patch_positions.shape[1]))
        if (token_height, token_width) == (source_size, source_size):
            return self.pos_embed
        patch_positions = patch_positions.reshape(
            1,
            source_size,
            source_size,
            patch_positions.shape[-1],
        ).permute(0, 3, 1, 2)
        source_float = math.sqrt(patch_positions.shape[-2] * patch_positions.shape[-1])
        target_height = token_height + 0.1
        target_width = token_width + 0.1
        patch_positions = F.interpolate(
            patch_positions,
            scale_factor=(target_height / source_float, target_width / source_float),
            mode="bicubic",
        )
        if patch_positions.shape[-2:] != (token_height, token_width):
            raise RuntimeError("CellViT positional interpolation produced an invalid shape.")
        patch_positions = patch_positions.permute(0, 2, 3, 1).reshape(
            1,
            token_height * token_width,
            -1,
        )
        return torch.cat([self.pos_embed[:, :1], patch_positions], dim=1)

    def forward(self, images):
        token_height = images.shape[-2] // self.patch_embed.patch_size
        token_width = images.shape[-1] // self.patch_embed.patch_size
        values = self.patch_embed(images)
        class_token = self.cls_token.expand(images.shape[0], -1, -1)
        values = torch.cat([class_token, values], dim=1)
        values = self.pos_drop(values + self._position_encoding(token_height, token_width))
        extracted = []
        for depth, block in enumerate(self.blocks, start=1):
            values = block(values)
            if depth in self.extract_layers:
                extracted.append(values)
        if len(extracted) != 4:
            raise RuntimeError("CellViT requires exactly four extracted transformer layers.")
        normalized = self.norm(values)
        return self.head(normalized[:, 0]), extracted


class Conv2DBlock(nn.Module):
    def __init__(self, input_channels, output_channels, kernel_size=3, dropout=0.0):
        super().__init__()
        self.block = nn.Sequential(
            nn.Conv2d(
                input_channels,
                output_channels,
                kernel_size,
                padding=(kernel_size - 1) // 2,
            ),
            nn.BatchNorm2d(output_channels),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
        )

    def forward(self, values):
        return self.block(values)


class Deconv2DBlock(nn.Module):
    def __init__(self, input_channels, output_channels, dropout=0.0):
        super().__init__()
        self.block = nn.Sequential(
            nn.ConvTranspose2d(input_channels, output_channels, 2, stride=2),
            nn.Conv2d(output_channels, output_channels, 3, padding=1),
            nn.BatchNorm2d(output_channels),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
        )

    def forward(self, values):
        return self.block(values)


class SharedDecoder(nn.Module):
    def __init__(self, input_channels, embed_dim, dropout, scale):
        super().__init__()

        def scaled(value):
            return max(8, int(round(value * float(scale))))

        skip_11 = scaled(256 if embed_dim < 512 else 512)
        skip_12 = scaled(128 if embed_dim < 512 else 256)
        bottleneck = scaled(312 if embed_dim < 512 else 512)
        level_2 = scaled(256)
        level_1 = scaled(128)
        final = scaled(64)
        input_skip = scaled(32)

        self.decoder0_skip = nn.Sequential(
            Conv2DBlock(input_channels, input_skip, 3, dropout),
            Conv2DBlock(input_skip, final, 3, dropout),
        )
        self.decoder1_skip = nn.Sequential(
            Deconv2DBlock(embed_dim, skip_11, dropout),
            Deconv2DBlock(skip_11, skip_12, dropout),
            Deconv2DBlock(skip_12, level_1, dropout),
        )
        self.decoder2_skip = nn.Sequential(
            Deconv2DBlock(embed_dim, skip_11, dropout),
            Deconv2DBlock(skip_11, level_2, dropout),
        )
        self.decoder3_skip = nn.Sequential(
            Deconv2DBlock(embed_dim, bottleneck, dropout),
        )
        self.bottleneck_upsampler = nn.ConvTranspose2d(
            embed_dim,
            bottleneck,
            2,
            stride=2,
        )
        self.decoder3_upsampler = nn.Sequential(
            Conv2DBlock(bottleneck * 2, bottleneck, dropout=dropout),
            Conv2DBlock(bottleneck, bottleneck, dropout=dropout),
            Conv2DBlock(bottleneck, bottleneck, dropout=dropout),
            nn.ConvTranspose2d(bottleneck, level_2, 2, stride=2),
        )
        self.decoder2_upsampler = nn.Sequential(
            Conv2DBlock(level_2 * 2, level_2, dropout=dropout),
            Conv2DBlock(level_2, level_2, dropout=dropout),
            nn.ConvTranspose2d(level_2, level_1, 2, stride=2),
        )
        self.decoder1_upsampler = nn.Sequential(
            Conv2DBlock(level_1 * 2, level_1, dropout=dropout),
            Conv2DBlock(level_1, level_1, dropout=dropout),
            nn.ConvTranspose2d(level_1, final, 2, stride=2),
        )
        self.decoder0_header = nn.Sequential(
            Conv2DBlock(final * 2, final, dropout=dropout),
            Conv2DBlock(final, final, dropout=dropout),
        )
        self.output_channels = final

    def forward(self, image, features, token_shape):
        maps = [
            values[:, 1:].transpose(1, 2).reshape(
                image.shape[0],
                values.shape[-1],
                token_shape[0],
                token_shape[1],
            )
            for values in features
        ]
        z1, z2, z3, z4 = maps
        branch_4 = self.bottleneck_upsampler(z4)
        branch_3 = self.decoder3_upsampler(
            torch.cat([self.decoder3_skip(z3), branch_4], dim=1)
        )
        branch_2 = self.decoder2_upsampler(
            torch.cat([self.decoder2_skip(z2), branch_3], dim=1)
        )
        branch_1 = self.decoder1_upsampler(
            torch.cat([self.decoder1_skip(z1), branch_2], dim=1)
        )
        return self.decoder0_header(
            torch.cat([self.decoder0_skip(image), branch_1], dim=1)
        )


class CellViT(nn.Module):
    """CellViT-256 shared-decoder variant with binary, HV and type heads."""

    def __init__(
        self,
        in_channels=3,
        cellvit_embed_dim=384,
        cellvit_depth=12,
        cellvit_num_heads=6,
        cellvit_num_nuclei_classes=2,
        cellvit_num_tissue_classes=1,
        cellvit_mlp_ratio=4.0,
        cellvit_drop_rate=0.0,
        cellvit_attention_drop_rate=0.1,
        cellvit_drop_path_rate=0.1,
        cellvit_decoder_scale=1.0,
    ):
        super().__init__()
        depth = int(cellvit_depth)
        if depth < 4:
            raise ValueError("CellViT depth must be at least four.")
        extract_layers = tuple(max(1, round(depth * fraction / 4)) for fraction in range(1, 5))
        if len(set(extract_layers)) != 4:
            raise ValueError("CellViT depth must permit four distinct skip layers.")
        self.patch_size = 16
        self.num_nuclei_classes = int(cellvit_num_nuclei_classes)
        self.num_tissue_classes = int(cellvit_num_tissue_classes)
        self.encoder = CellViTEncoder(
            input_channels=int(in_channels),
            embed_dim=int(cellvit_embed_dim),
            depth=depth,
            num_heads=int(cellvit_num_heads),
            extract_layers=extract_layers,
            num_tissue_classes=self.num_tissue_classes,
            patch_size=self.patch_size,
            mlp_ratio=float(cellvit_mlp_ratio),
            dropout=float(cellvit_drop_rate),
            attention_dropout=float(cellvit_attention_drop_rate),
            drop_path_rate=float(cellvit_drop_path_rate),
        )
        self.decoder = SharedDecoder(
            int(in_channels),
            int(cellvit_embed_dim),
            float(cellvit_drop_rate),
            float(cellvit_decoder_scale),
        )
        self.nuclei_binary_map_decoder = nn.Conv2d(self.decoder.output_channels, 2, 1)
        self.hv_map_decoder = nn.Conv2d(self.decoder.output_channels, 2, 1)
        self.nuclei_type_maps_decoder = nn.Conv2d(
            self.decoder.output_channels,
            self.num_nuclei_classes,
            1,
        )

    def set_encoder_frozen(self, frozen):
        for name, parameter in self.encoder.named_parameters():
            parameter.requires_grad = not frozen or name.startswith("head.")

    def forward(self, images):
        if images.shape[-2] % self.patch_size or images.shape[-1] % self.patch_size:
            raise ValueError("CellViT input height and width must be divisible by 16.")
        tissue_logits, features = self.encoder(images)
        decoded = self.decoder(
            images,
            features,
            (images.shape[-2] // self.patch_size, images.shape[-1] // self.patch_size),
        )
        binary_logits = self.nuclei_binary_map_decoder(decoded)
        type_logits = self.nuclei_type_maps_decoder(decoded)
        return {
            "nuclei_logits": (binary_logits[:, 1:2] - binary_logits[:, 0:1]),
            "cellvit_binary_logits": binary_logits,
            "hover_map": self.hv_map_decoder(decoded),
            "nuclei_type_logits": type_logits,
            "tissue_logits": tissue_logits,
        }
