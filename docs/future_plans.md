# Scope Boundary and Future Plans

This document separates mandatory thesis work from intentionally deferred extensions. It is the working source for the future-work section of the final thesis. At thesis freeze, completed items must be removed from the future-work discussion and any unfinished mandatory item must be reported explicitly rather than silently reclassified as optional.

## Mandatory thesis scope

The following work is part of the thesis and is not considered future work.

### Six model families

Complete the integration of all six selected model families in the shared PyTorch benchmark framework:

1. U-Net;
2. Distance-map U-Net;
3. StarDist (reference-aligned PyTorch integration implemented; native TensorFlow reproduction remains optional);
4. HoVer-Net (reference-aligned PyTorch integration implemented; reproduction validation remains);
5. Cellpose v3 (reference-aligned PyTorch integration implemented; native-pipeline validation remains);
6. CellViT-256 HV (reference-aligned PyTorch integration implemented; typed-label and checkpoint validation remain).

Each integration must preserve the model-native bundle where it defines the method:

- network architecture;
- required target generation;
- model-specific loss functions;
- raw output representation;
- required decoder or instance reconstruction.

The integrations should use versioned, reference-aligned benchmark presets based on documented official configurations where those choices can be transferred faithfully. The primary comparison remains inside the common PyTorch environment; it is a model comparison, not a claim of exact native-pipeline reproduction.

### Verification and benchmark experiments

The thesis must include the tests and experiments needed to make the comparison defensible:

- unit and integration tests for model construction, targets, losses, outputs, decoding, training, evaluation, test, and prediction;
- executable smoke tests for every model family;
- validation of preset loading and provenance;
- controlled evaluation with shared datasets, splits, metrics, artifacts, and hardware-reporting rules;
- semantic and instance-aware evaluation appropriate to each model;
- comparison of accuracy, generalization, stability, runtime, memory use, and integration complexity;
- component compatibility and sensitivity experiments where they support the final design decision;
- multiple random seeds where the available compute budget makes this realistic;
- documentation of deviations from reference-aligned configurations.

The benchmark should answer six main questions:

1. How do the model families perform under a shared protocol?
2. How stable are they across datasets and repeated runs?
3. How sensitive are they to compatible pipeline components and configuration choices?
4. Which components can be combined meaningfully without breaking model-native assumptions?
5. What accuracy, resource, and implementation-complexity trade-offs do they offer?
6. Which validated pipeline best satisfies each explicitly defined task profile?

### Task-specific pipelines and releases

The six-model study must lead to benchmark-supported task-specific pipeline profiles rather than ending with a global ranking table or forcing one artificial universal pipeline. NucleoBench is the independently designed image-processing system; its model integrations and configurable components allow the system to select, validate, and release different pipelines for different requirements.

At minimum, the final study should consider profiles for fast semantic segmentation and instance segmentation. Additional profiles such as accuracy-oriented dense-nuclei segmentation, typed-nuclei segmentation, or cross-dataset generalization should be included only when the available datasets, annotations, compute budget, and evidence make them defensible.

Each retained profile must define:

- the intended task and required semantic, instance, or class-aware output;
- target data or domain assumptions;
- accuracy and resource priorities or constraints;
- the complete selected pipeline configuration;
- the runs and metrics supporting the selection;
- known limitations and cases where the profile should not be used;
- a reproducible inference release.

Compatible preprocessing, model, loss, decoder, or postprocessing modifications may be introduced when they address a concrete profile requirement. Any modified pipeline must be tested and reevaluated under the same benchmark contract. A novel neural architecture or arbitrary hybrid is not mandatory.

### Supporting work required before the final benchmark

- Complete the dataset inventory for CoNSeP, CPM17, PanNuke, MoNuSeg, MoNuSAC, Lizard, and NuInsSeg, including annotations, splits, physical scale, classes, licenses, and access methods.
- Define and enforce the common result contract for semantic masks, instance masks, optional class maps, and metadata.
- Distinguish native semantic predictions from semantic masks derived after instance reconstruction.
- Support dictionary or branch-based outputs, model-specific training targets, and branch-specific losses where required.
- Establish a postprocessing and parameter-tuning policy that avoids test-set leakage.
- Add derived detection precision, recall, and F1 if required by the final analyses.
- Reevaluate relevant older runs when their artifacts lack the current metric set.
- Record MPP or magnification differences and decide whether physical-scale normalization is needed.
- Preserve sufficient configuration, manifest, version, checkpoint, metric, resource, and comparison metadata for later interpretation.
- Define task-profile manifests and extend release metadata with intended use, output contract, supporting evidence, and limitations.
- Measure model-forward, postprocessing, and end-to-end inference time separately where the pipeline permits it.

## Deferred research extensions

### Complete native-pipeline comparison

Reproducing and comparing the six complete official release pipelines is outside the current thesis scope. A later study could run each release in its native environment and preserve its original framework, dependencies, preprocessing, training loop, inference path, and postprocessing.

This would enable questions that the shared PyTorch benchmark deliberately does not answer:

- How closely can published results be reproduced?
- How much of a measured difference comes from the model and how much from its surrounding official pipeline?
- How sensitive are results to PyTorch, TensorFlow, JAX, library-specific kernels, or implementation details?
- What changes when an official implementation is ported into the unified framework?

This work should use pinned repositories, releases, checkpoints, environments, dataset versions, seeds, and metric definitions. Presets may only use the `native_reproduction` fidelity label after this evidence exists.

### Containerized reproducibility

Containerization is not planned for the current thesis. A future version could provide Docker or comparable images for the shared PyTorch environment and isolated native pipelines. This would reduce environment drift and enable repeatable execution on workstations or servers, but would require deliberate CUDA, driver, storage, dataset-license, and image-version management.

### External pipeline and framework adapters

Automatic recognition of an arbitrary downloaded research pipeline is not considered realistic. A future extension could instead define an explicit adapter or plugin contract. An adapter could translate a NucleoBench request into an external CLI invocation and import predictions, metrics, logs, and provenance into the common run format.

This could support TensorFlow, JAX, standalone executables, or model-specific research frameworks without forcing them into the core PyTorch process.

### Generalized workflow graphs

The current execution model follows the explicit preprocessing, training, evaluation, test, and prediction use cases. A future workflow engine could investigate pipelines with additional stages, branching, repeated steps, or a configurable execution order. Such flexibility should use typed artifact contracts and dependency validation rather than allowing arbitrary stage reordering that produces invalid experiments.

### Integration into another software product

Embedding or invoking the CLI from another application is deferred. A later integration layer could expose stable commands or an API for starting jobs, reporting progress, cancellation, machine-readable artifacts, and errors. Possible consumers include a WSI viewer, laboratory system, research platform, or hospital service. The current CLI and desktop GUI are not yet a supported third-party integration interface.

### Extended experiments

Additional studies may include:

- broader cross-dataset training and external validation;
- systematic framework-sensitivity experiments;
- larger multi-seed studies with confidence intervals;
- stain-normalization, augmentation, loss, resolution, tiling, and postprocessing ablations beyond those needed for the selected task profiles;
- ensemble or hybrid inference using multiple models;
- nucleus classification when dataset labels are sufficiently compatible;
- WSI-scale inference, stitching, border handling, throughput, and end-to-end latency;
- Pareto-front analysis across accuracy, speed, VRAM, model size, and integration effort.

## Productization

### User profiles and access control

The application is currently a single-user local research tool. The sidebar displays a fixed portrait for the current developer; this is a visual placeholder, not an implemented account.

A future product could add:

- account creation, authentication, and sign-out;
- profile name and uploaded avatar;
- per-user settings and saved workspace state;
- administrator and regular-user roles;
- permission-based access to datasets, models, runs, presets, and reports;
- ownership, sharing, auditing, retention, and deletion rules;
- secure credential and personal-data storage;
- an explicit offline/local mode for restricted research environments.

Authentication and authorization should only be introduced together with a concrete deployment, threat, privacy, and data-governance model.

### Licensing and distribution

Product licensing is deferred. Before commercial or institutional distribution, the project would need:

- a license for the NucleoBench application;
- an inventory of third-party code, model-weight, and dataset licenses;
- rules for redistributing checkpoints, presets, example data, and derived artifacts;
- attribution and notice handling;
- a release and update policy;
- clarification of research-only versus commercial-use restrictions;
- legal and institutional review where medical or patient-related data is involved.

### Service-based deployment

Potential deployments include a local GPU workstation, an institutional GPU server, a central inference service, or a cloud backend connected to a pathology viewer. This would require job scheduling, remote progress reporting, secure transport, access control, monitoring, failure recovery, storage policies, and WSI-oriented result delivery.

Clinical deployment, diagnostic claims, regulatory validation, and hospital-system integration are separate projects and are not implied by the thesis benchmark.

## Deferred engineering plans

### SWRS to design, source code, and unit-test traceability

Recorded on 2026-11-30 as a future implementation plan. This entry authorizes recording the idea only; the directory migration, requirement links, design documents, and additional tests have not been implemented by this note.

The intended traceability chain is:

`Excel SWRS identifier → component design document → source function(s) → unit test(s)`

Each component/module should keep its source code, unit tests, and design documents together in `src`, `tst`, and `req` subdirectories. Every Python source file should have a corresponding unit-test file and a design document. The proposed structure, retaining the example test filenames as supplied, is:

```text
Module/
    src/
        unit1.py
        unit2.py
    tst/
        unit1_UT.cpp
        unit2.UT.cpp
    req/
        unit1_DD.md
        unit2_DD.md
```

The `.cpp` test extensions and the differing `_UT` / `.UT` separators are provisional examples. Before implementation, agree on the test language and consistent filenames for the Python code, the module boundaries, and migration of imports and existing tests.

An SWRS may map to multiple design documents, functions, and tests; a document, function, or test may support multiple SWRS records. Each unit design document should identify the applicable SWRS IDs, describe the unit's responsibility and relevant behavior, and explicitly map those IDs to source function names and corresponding test names or cases. A file-level test counterpart alone does not establish that every requirement or behavior has been verified.

The Excel SWRS records should link to the relevant Markdown design files in each component's `req` directory. Prefer repository-relative paths so that a complete checkout can be moved to another machine without changing absolute drive paths. Markdown rendering and direct navigation to a heading from Excel depend on the receiving application and must be checked before promising section-level navigation. Record the SWRS ID in the design document as the stable requirement reference rather than relying solely on an Excel row number.

The later implementation should decide where design-document links belong in the workbook, how multiple document links are represented, and how to check for missing SWRS mappings, missing file counterparts, and broken references. Keep the existing higher/lower-level requirement relationships distinct from design and test evidence. Test results remain separate evidence from the mere existence of a link.

## Guidance for the thesis future-work section

The final thesis section should be derived from the deferred research and productization sections above. For every retained item, explain:

1. the limitation of the completed thesis that motivates it;
2. the proposed technical or methodological extension;
3. the expected scientific or practical value;
4. the main implementation or validation risk.

The mandatory six-model benchmark, its tests, and the benchmark-supported task-specific pipeline and release profiles belong in the methodology, implementation, and results chapters. They must not be presented as future work merely because they were unfinished at an intermediate development stage.
