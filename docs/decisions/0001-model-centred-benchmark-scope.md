# 0001 - Model-centred benchmark scope

- Status: accepted
- Date: 2026-09-20

## Context

The target methods are U-Net, Distance-map U-Net, StarDist, HoVer-Net, Cellpose, and CellViT. Their official releases use different frameworks and package model architecture, target generation, losses, decoding, preprocessing, and training choices in different ways. Reproducing six complete native software stacks would make framework and implementation differences inseparable from the model comparison and would greatly expand the thesis scope.

## Decision

The primary benchmark compares the six model families inside one PyTorch framework. Shared infrastructure includes dataset handling, split policy, evaluation, metrics, artifacts, logging, and comparison. The integration should follow documented official configuration choices where they can be transferred faithfully.

The model-native bundle is preserved whenever it defines the method:

- network architecture;
- required training targets;
- model-specific loss;
- raw output representation;
- required decoder or instance reconstruction.

These dependencies are not treated as arbitrary interchangeable settings. Controlled experiments may vary compatible preprocessing, optimization, or postprocessing components, but must record the deviation from the reference-aligned preset.

## Consequences

Results describe implementations of model families under the NucleoBench protocol. They must not be presented as exact reproductions of numbers reported by official releases unless a separate reproduction study supports that claim. Similar Dice values alone do not establish exact reproduction because datasets, splits, preprocessing, random seeds, library kernels, and metric implementations can differ.

The main questions are comparative performance, stability/generalization, sensitivity to shared components, component compatibility, and accuracy/resource/integration trade-offs.

## Deferred work

A deep reproduction case study remains a future extension. It may run selected official pipelines in their native environments and quantify the effect of framework and implementation choices against the PyTorch integration.

