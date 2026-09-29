# External Model Repositories

Clone the selected upstream research repositories into this directory. Their contents are ignored by the NucleoBench Git repository and should be treated as read-only references.

Suggested directory names:

```text
external/model_repositories/
├── unet/
├── distancemap_unet/
├── stardist/
├── hover_net/
├── cellpose/
└── cellvit/
```

Do not copy upstream code into the NucleoBench implementation without first checking its license and documenting the source. For every selected repository, record its URL, pinned tag or commit, release, license, framework, official configuration, and checkpoint provenance in the project research documentation.

The selected Cellpose reference is the classic CPnet release `v3.1.1.3` at commit `e6eec1537501436c48a2c75d23f2aa61f8d715fd` under BSD-3-Clause. Its implementation notes and fidelity boundary are recorded in `docs/research/cellpose_notes.md`; newer CP-SAM releases are not the same benchmark subject.

The selected CellViT reference is the original repository at commit `05097e18e3d194a65121042f631b5753069f5ee3`. NucleoBench follows the `CellViTHV/ViT256/Best-Setting` shared-decoder configuration; the repository-specific Apache, Commons Clause, and attribution terms are recorded in `THIRD_PARTY_NOTICES.md` and `docs/research/cellvit_notes.md`.
