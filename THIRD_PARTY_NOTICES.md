# Third-party notices

## Cellpose v3

The following NucleoBench files contain code adapted from Cellpose v3.1.1.3:

- `models/cellpose.py`
- `pipeline/training/cellpose_targets.py`
- `pipeline/postprocessing/cellpose.py`

Upstream repository: <https://github.com/MouseLand/cellpose>

Copyright (c) 2020 Howard Hughes Medical Institute

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.
3. Neither the name of HHMI nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## CellViT

`models/cellvit.py` is a NucleoBench adaptation of the architecture described by the original CellViT repository at commit `05097e18e3d194a65121042f631b5753069f5ee3`.

The upstream repository identifies its original segmentation, training, inference, and postprocessing code as Apache License 2.0 with a Commons Clause restriction prohibiting sale, rental, or commercial exploitation without explicit permission from Fabian Hörst and Jens Kleesiek. It also requires attribution to:

Hörst, F., Rempe, M., Heine, L., Seibold, C., Keyl, J., Baldini, G., Ugurel, S., Siveke, J., Grünwald, B., Egger, J., and Kleesiek, J. (2023). *CellViT: Vision Transformers for precise cell segmentation and classification*. <https://doi.org/10.48550/ARXIV.2306.15350>

The complete upstream license text remains available in `external/model_repositories/cellvit/LICENSE`. HIPT-derived pretrained weights and SAM-derived components have additional terms described there. NucleoBench does not redistribute those weights.
