# CUDA workload status

Tested on the XMU RTX 4000 Ada with CUDA 11.8 and 12.8 on 2026-11-29. All 73 default workloads and all 58 additional input cases built and passed their execution checks on both toolkits.

Use `suite/name` with `make check CASES=...` to run an individual workload.

| Suite | Passed with default and additional inputs | Passed with default input only (no additional case) |
| --- | --- | --- |
| `rodinia` | `backprop`, `bfs`, `dwt2d`, `euler3d`, `euler3d_double`, `gaussian`, `heartwall`, `hotspot`, `hotspot3D`, `kmeans`, `lavaMD`, `leukocyte`, `lud`, `myocyte`, `nn`, `nw`, `particlefilter_float`, `particlefilter_naive`, `pathfinder`, `pre_euler3d`, `pre_euler3d_double`, `srad_v1`, `srad_v2`, `streamcluster` | `b+tree`, `huffman`, `hybridsort`, `mummergpu` |
| `polybench` | `2mm`, `3mm`, `adi`, `atax`, `bicg`, `convolution-2d`, `convolution-3d`, `correlation`, `covariance`, `doitgen`, `fdtd-2d`, `gemm`, `gemver`, `gesummv`, `gramschmidt`, `jacobi-1d-imper`, `jacobi-2d-imper`, `lu`, `mvt`, `syr2k`, `syrk` | — |
| `mars` | `Kmeans`, `MatrixMul`, `SimilarityScore`, `StringMatch` | `InvertedIndex`, `PageViewCount`, `PageViewRank`, `WordCount` |
| `graph` | `AGM`, `CCL-dpl`, `CCL-le`, `CCL-np`, `GCL`, `GCO`, `GCU`, `MIS`, `PR` | `APSP` |
| `tango` | — | `AlexNet`, `CifarNet`, `GRU`, `LSTM`, `ResNet`, `SqueezeNet` |

## Optional programs

| Program | Result on both toolkits |
| --- | --- |
| Mars MapReduce template (`Mars/Template`) | Passed |
| Graph GCL DIMACS driver (`dimacs.cpp`) | Passed |
| Graph GCL interactive viewer (`visclu.cpp`) | Build failed. The SDL 1.x development header was missing. |
