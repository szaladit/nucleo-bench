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
