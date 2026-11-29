# CUDA workload status on XMU

**2026-11-29** · NVIDIA RTX 4000 Ada Generation (`sm_89`) · driver 550.163.01 · CUDA 11.8.89 and 12.8.61 · [tested runner 83a7620](https://github.com/wang121201/gpgpu-bench/commit/83a7620c927529d78cf4ce02f40c74a143ce9de1).

All **66 CUDA application directories** have runner entries. Counting distinct executables gives **73 workloads**. On each toolkit, **73/73 default builds and runs** and **58/58 additional builds and runs** passed. One optional interactive viewer failed to compile. See the optional programs below.

| Suite | CUDA applications | Default executables | Additional profiles |
|---|---:|---:|---:|
| Rodinia 3.1 | 23 | 28 | 24 |
| PolyBench-ACC | 21 | 21 | 21 |
| Mars | 8 | 8 | 4 |
| GraphApplications | 8 | 10 | 9 |
| Tango | 6 | 6 | 0 |

Each toolkit column shows **default / additional**. **Pass** means the binary built, the GPU launcher exited successfully, and the indicated check passed. **—** means the catalog defines only the default profile. A completion check establishes execution for that input. CPU comparisons are identified individually.

Use `make -j32 check CASES=<id>` or `make -j32 check-extra CASES=<id>` to repeat a row. Input names beginning with `@` resolve under the corresponding suite.

## Rodinia 3.1

| Workload ID | Default input or arguments | Additional input or arguments | CUDA 11.8 | CUDA 12.8 | Output checked |
|---|---|---|---|---|---|
| `rodinia/b+tree` | `file @b+tree/mil.txt command @b+tree/command.txt` | — | Pass / — | Pass / — | Completion and nonempty query output |
| `rodinia/backprop` | `65536` | `8192` | Pass / Pass | Pass / Pass | Training completion |
| `rodinia/bfs` | `@bfs/graph65536.txt` | `@bfs/graph4096.txt` | Pass / Pass | Pass / Pass | All vertex distances vs. host BFS |
| `rodinia/dwt2d` | `192.bmp -d 192x192 -f -5 -l 3` | `rgb.bmp -d 1024x1024 -f -9 -l 3` | Pass / Pass | Pass / Pass | Three color-channel output sizes |
| `rodinia/euler3d` | `@cfd/fvcorr.domn.097K` | `@cfd/fvcorr.domn.193K` | Pass / Pass | Pass / Pass | Dimensions and finite values in all three output files |
| `rodinia/euler3d_double` | `@cfd/fvcorr.domn.097K` | `@cfd/fvcorr.domn.193K` | Pass / Pass | Pass / Pass | Dimensions and finite values in all three output files |
| `rodinia/gaussian` | `-f @gaussian/matrix4.txt` | `-f @gaussian/matrix16.txt` | Pass / Pass | Pass / Pass | Linear-system residual |
| `rodinia/heartwall` | `@heartwall/test.avi 2` | `@heartwall/test.avi 4` | Pass / Pass | Pass / Pass | Frame progress and output file |
| `rodinia/hotspot` | `512 2 2 @hotspot/temp_512 @hotspot/power_512 output.out` | `512 2 8 @hotspot/temp_512 @hotspot/power_512 output.out` | Pass / Pass | Pass / Pass | Completion and temperature output |
| `rodinia/hotspot3D` | `64 8 4 @hotspot3D/power_64x8 @hotspot3D/temp_64x8 output.out` | `64 8 8 @hotspot3D/power_64x8 @hotspot3D/temp_64x8 output.out` | Pass / Pass | Pass / Pass | Reported RMS error below 0.001 |
| `rodinia/huffman` | `@huffman/test1024_H2.206587175259.in` | — | Pass / — | Pass / — | Built-in encoded vector comparison |
| `rodinia/hybridsort` | `@hybridsort/500000.txt` | — | Pass / — | Pass / — | Built-in sort verification |
| `rodinia/kmeans` | `-o -i @kmeans/204800.txt` | `-o -i @kmeans/819200.txt` | Pass / Pass | Pass / Pass | Iteration output and two known centroids |
| `rodinia/lavaMD` | `-boxes1d 3` | `-boxes1d 5` | Pass / Pass | Pass / Pass | GPU copy-out and output file |
| `rodinia/leukocyte` | `@leukocyte/testfile.avi 1` | `@leukocyte/testfile.avi 2` | Pass / Pass | Pass / Pass | Positive detected-cell count |
| `rodinia/lud` | `-s 256 -v` | `-s 512 -v` | Pass / Pass | Pass / Pass | Built-in verification output |
| `rodinia/mummergpu` | `reference.fa query.fa` | — | Pass / — | Pass / — | Expected exact sequence match |
| `rodinia/myocyte` | `10 1 0` | `30 1 0` | Pass / Pass | Pass / Pass | Completion and output file |
| `rodinia/nn` | `filelist_4 -r 5 -lat 30 -lng 90` | `filelist_4 -r 10 -lat 35 -lng 85` | Pass / Pass | Pass / Pass | Distance output |
| `rodinia/nw` | `256 10` | `512 10` | Pass / Pass | Pass / Pass | Bottom-right matrix processing marker |
| `rodinia/particlefilter_float` | `-x 64 -y 64 -z 4 -np 1000` | `-x 128 -y 128 -z 8 -np 1024` | Pass / Pass | Pass / Pass | Particle-filter timing marker |
| `rodinia/particlefilter_naive` | `-x 64 -y 64 -z 4 -np 1000` | `-x 128 -y 128 -z 8 -np 1024` | Pass / Pass | Pass / Pass | Particle-filter timing marker |
| `rodinia/pathfinder` | `4096 100 20` | `8192 120 20` | Pass / Pass | Pass / Pass | Target block output |
| `rodinia/pre_euler3d` | `@cfd/fvcorr.domn.097K` | `@cfd/fvcorr.domn.193K` | Pass / Pass | Pass / Pass | Dimensions and finite values in all three output files |
| `rodinia/pre_euler3d_double` | `@cfd/fvcorr.domn.097K` | `@cfd/fvcorr.domn.193K` | Pass / Pass | Pass / Pass | Dimensions and finite values in all three output files |
| `rodinia/srad_v1` | `4 0.5 502 458` | `8 0.5 502 458` | Pass / Pass | Pass / Pass | Completion and output image |
| `rodinia/srad_v2` | `512 512 0 127 0 127 0.5 4` | `1024 1024 0 127 0 127 0.5 8` | Pass / Pass | Pass / Pass | Completion marker |
| `rodinia/streamcluster` | `5 20 32 2048 2048 100 none output.txt 1` | `5 20 64 4096 4096 100 none output.txt 1` | Pass / Pass | Pass / Pass | Kernel timing and output file |

## PolyBench-ACC

| Workload ID | Default input or arguments | Additional input or arguments | CUDA 11.8 | CUDA 12.8 | Output checked |
|---|---|---|---|---|---|
| `polybench/2mm` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/3mm` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/adi` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/atax` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/bicg` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/convolution-2d` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/convolution-3d` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/correlation` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/covariance` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/doitgen` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/fdtd-2d` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/gemm` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/gemver` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/gesummv` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/gramschmidt` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/jacobi-1d-imper` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/jacobi-2d-imper` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/lu` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/mvt` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/syr2k` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |
| `polybench/syrk` | `MINI` | `SMALL` | Pass / Pass | Pass / Pass | Zero reported CPU/GPU mismatches |

## Mars

| Workload ID | Default input or arguments | Additional input or arguments | CUDA 11.8 | CUDA 12.8 | Output checked |
|---|---|---|---|---|---|
| `mars/InvertedIndex` | `@BIN_TMPL/II_BIN/sample` | — | Pass / — | Pass / — | Positive group and record counts |
| `mars/Kmeans` | `1024 3 8` | `4096 3 16` | Pass / Pass | Pass / Pass | Iteration output |
| `mars/MatrixMul` | `32 32` | `64 64` | Pass / Pass | Pass / Pass | Ten CPU/GPU matrix entries |
| `mars/PageViewCount` | `weblog.count` | — | Pass / — | Pass / — | Positive unique IP count |
| `mars/PageViewRank` | `weblog.rank` | — | Pass / — | Pass / — | Count and offset output |
| `mars/SimilarityScore` | `32 32` | `64 64` | Pass / Pass | Pass / Pass | Ten CPU/GPU scores |
| `mars/StringMatch` | `@BIN_TMPL/SM_BIN/sample.txt org` | `@BIN_TMPL/SM_BIN/sample.txt www` | Pass / Pass | Pass / Pass | Match offset and line size |
| `mars/WordCount` | `@BIN_TMPL/WC_BIN/sample` | — | Pass / — | Pass / — | Positive word count |

## GraphApplications

| Workload ID | Default input or arguments | Additional input or arguments | CUDA 11.8 | CUDA 12.8 | Output checked |
|---|---|---|---|---|---|
| `graph/AGM` | `-r -d 0 -a 1 -m 6 @AGM/data/coAuthorsCiteseer.graph.bz2` | `-r -d 0 -a 1 -m 6 @AGM/data/in-2004.graph.bz2` | Pass / Pass | Pass / Pass | Nonempty matching statistics |
| `graph/APSP` | Built-in input | — | Pass / — | Pass / — | Full 4,096 × 4,096 CPU/GPU comparison |
| `graph/CCL-dpl` | `@CCL/data/input.dat` | `@CCL/data/trojan.dat` | Pass / Pass | Pass / Pass | All component labels vs. CPU |
| `graph/CCL-le` | `@CCL/data/input.dat` | `@CCL/data/trojan.dat` | Pass / Pass | Pass / Pass | All component labels vs. CPU |
| `graph/CCL-np` | `@CCL/data/input.dat` | `@CCL/data/trojan.dat` | Pass / Pass | Pass / Pass | All component labels vs. CPU |
| `graph/GCL` | `-a 1 -m 2 @GCL/data/coAuthorsCiteseer.graph.bz2` | `-a 1 -m 2 @GCL/data/belgium.osm.graph.bz2` | Pass / Pass | Pass / Pass | GPU mode and finite clustering statistics |
| `graph/GCO` | `0 0 0 0 0 0 0 2 64 ring.mtx n n` | `0 0 0 0 1 1 0 4 64 ring.mtx n n` | Pass / Pass | Pass / Pass | Zero conflicting edges in both colorings |
| `graph/GCU` | `@GCU/data/flower.txt` | `@GCU/data/person.txt` | Pass / Pass | Pass / Pass | Output cut image |
| `graph/MIS` | `64` | `128` | Pass / Pass | Pass / Pass | Independence and maximality |
| `graph/PR` | `@PR/PageRank/sample.txt pr.in pr.out 16 1` | `@PR/PageRank/s14.edge pr.in pr.out 16384 1` | Pass / Pass | Pass / Pass | One PageRank iteration vs. host calculation |

## Tango

| Workload ID | Default input or arguments | Additional input or arguments | CUDA 11.8 | CUDA 12.8 | Output checked |
|---|---|---|---|---|---|
| `tango/AlexNet` | `1` | — | Pass / — | Pass / — | Predicted class vs. CPU |
| `tango/CifarNet` | `1` | — | Pass / — | Pass / — | Nine output scores vs. CPU |
| `tango/GRU` | Built-in input | — | Pass / — | Pass / — | Inference output |
| `tango/LSTM` | `1` | — | Pass / — | Pass / — | Inference output |
| `tango/ResNet` | `1` | — | Pass / — | Pass / — | Predicted class vs. CPU |
| `tango/SqueezeNet` | `1` | — | Pass / — | Pass / — | Predicted class output |

## Optional programs

These entry points were tested separately from `make list`. For GCL, each driver linked against the clustering objects built with its toolkit when compilation succeeded.

| Source program | Build on 11.8 / 12.8 | Run on 11.8 / 12.8 | Observation |
|---|---|---|---|
| `Mars/Template` | Pass / Pass | Pass / Pass | The MapReduce example produced all 5,000 expected key/value pairs from 10,000 input records. |
| `GraphBench/GCL/dimacs.cpp` | Pass / Pass | Pass / Pass | Ran in CUDA mode on `coAuthorsCiteseer`, wrote one partition label for each of 227,320 vertices, and reported finite modularity. |
| `GraphBench/GCL/visclu.cpp` | **Fail / Fail** | Skipped / Skipped | Both builds stopped at the missing SDL 1.x header `SDL.h`. The standard `graph/GCL` executable passed. |

## Inventory and evidence

The source inventory covers `rodinia_3.1/cuda`, `PolyBench-ACC/CUDA`, `Mars/sample_apps`, `GraphBench`, and `Tango/GPU`. The executable count includes four Rodinia CFD variants, two particle filters, two SRAD versions, and three Graph CCL variants. Input generators, device-information tools, CPU reference utilities, and the Mars data directory `BIN_TMPL` are excluded from the application count.

PolyBench-ACC ships 11 additional application names in its OpenACC, OpenMP, and HMPP trees: `cholesky`, `durbin`, `dynprog`, `fdtd-apml`, `floyd-warshall`, `ludcmp`, `reg_detect`, `seidel-2d`, `symm`, `trisolv`, and `trmm`. The pinned distribution has no CUDA implementation of these applications. Other backend ports, FPGA implementations, arbitrary parameter combinations, and simulator runs were outside this native audit. Both GCO modes used the generated 1,024-vertex graph. Its optional external `hood` and `pwtk` matrices were not tested.

XMU evidence directory: `/home/xmu/nvidiagds/simulators/gpgpu-bench/.build/workload-audit-oCg1rHTE`. Each `<toolkit>-check.log` or `<toolkit>-check-extra.log` records the per-workload outcome and the artifact path for build and execution logs. `inputs.log` records all 887 verified source and input files. The toolkit-specific `dimacs`, `visclu`, and `Template` directories hold the optional program logs.
