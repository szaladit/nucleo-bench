# 0003 - Task-specific pipeline and release profiles

- Status: accepted
- Date: 2026-09-29

## Context

The thesis assignment requires an independently designed and implemented image-processing system, objective evaluation, and comparison with other methods. It does not require a novel neural architecture or one universal hybrid pipeline. The selected model families use tightly coupled targets, losses, output representations, and instance decoders, so combining their internal components only to produce a nominally custom method would be methodologically weak.

The benchmark is expected to show trade-offs rather than one model dominating accuracy, robustness, runtime, memory use, and integration complexity simultaneously. Deployment tasks also require different outputs: some need only a fast binary nuclei mask, while counting, morphology, or nucleus typing require instance or class-aware results.

## Decision

NucleoBench is the independently designed image-processing system. The final benchmark outcome will be multiple task-specific pipeline profiles selected from controlled evidence rather than one universally best custom pipeline.

Each profile must define:

- intended task and required output contract;
- target data or domain assumptions;
- accuracy and resource priorities or constraints;
- complete preprocessing, model, decoding, and postprocessing configuration;
- benchmark runs and metrics supporting the choice;
- known limitations;
- reproducible release metadata.

Initial profile candidates are fast semantic segmentation, balanced or accuracy-oriented instance segmentation, typed-nuclei segmentation where labels permit it, and generalist or cross-dataset segmentation where sufficient evidence exists.

Every integrated model must be convertible to a common binary semantic result for semantic evaluation. This does not require adding a new trainable semantic head to every model. The framework distinguishes a native semantic prediction from a semantic mask derived from the final instance result. Adding, pruning, or replacing output heads creates a separate model variant that must be trained and benchmarked independently.

Selection uses task constraints and Pareto-style interpretation, not a hand-made global score. A compatible model or pipeline modification is allowed when it addresses a concrete profile requirement and is reevaluated under the benchmark contract.

## Consequences

Comparison reports must preserve semantic, instance, class-aware, model-forward, postprocessing, and end-to-end performance distinctions. A fast semantic profile may skip instance reconstruction, but this only reduces postprocessing cost unless the exported network is also changed.

Release export must evolve from packaging a run to packaging a run plus its task contract, evidence, provenance, and limitations. More profiles are not automatically better; a profile is retained only when it represents a materially different requirement and has sufficient validation.

The thesis contribution can therefore be the modular NucleoBench system, its controlled benchmark methodology, and its validated task-specific releases. It must not claim a novel model architecture unless one is actually designed and evaluated.

## Deferred work

Automatic optimization over arbitrary deployment constraints, clinical validation, regulatory claims, and dynamic third-party model plugins remain outside the mandatory thesis scope.
