# 0002 - Model definitions and benchmark presets

- Status: accepted
- Date: 2026-09-20

## Context

A benchmark preset needs more meaning than an arbitrary saved configuration. The GUI also needs to grow to model-specific settings without accumulating hard-coded conditions for every new architecture.

## Decision

Each integrated model has a `ModelDefinition` that declares its identity, display name, model class, capabilities, target builder, loss, required decoder, and editable model-configuration schema. The schema is the source for model-specific GUI fields. Only implemented and executable fields belong in it.

Benchmark presets are versioned JSON documents directly under `config/benchmark_presets/`. Their filenames include the model identifier so every preset remains unique without model-specific subdirectories. A preset records:

- stable ID and display name;
- model ID;
- fidelity level;
- paper/repository/release/framework reference metadata;
- effective configuration overrides.

The fidelity values have precise meanings:

- `internal_baseline`: a project baseline, not an official reproduction;
- `reference_aligned`: follows transferable documented official choices inside NucleoBench;
- `native_reproduction`: reserved for a separately verified native reproduction.

Loading one or more preset JSON files creates a Train & Eval configuration for each file and stores its provenance in the saved configuration. The GUI labels presets as unmodified or modified. Multi-file loading is atomic and respects the experiment queue limit.

## Consequences

New model integrations must extend the registry and schema instead of adding model-specific GUI branches. Decoder selection remains an invariant of the model definition. Preset metadata must never overstate reproduction fidelity, and future official presets need pinned sources or release identifiers.
