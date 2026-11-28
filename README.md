# Native CUDA benchmarks for RTX 4000 Ada

Build and run the CUDA applications in Rodinia 3.1, PolyBench-ACC, Mars, GraphApplications and Tango GPU from external source trees. The XMU reference environment uses Linux x86-64, CUDA 11.8.89, GCC 11.4.0, NVIDIA driver 550.163.01 and compute capability 8.9. CUDA 11.8 supports the legacy texture references these workloads use.

## Build and run

Place the following directories under one parent and set `BENCH_ROOT` to its absolute path. On XMU the parent is `~/nvidiagds/simulators/gpgpu-bench`. The checkout containing this Makefile can live separately.

| Directory | Source |
| --- | --- |
| `rodinia_3.1` | UVA Rodinia 3.1, with the `data` directory. XMU archive `rodinia.tar.bz2`, SHA-256 `faebac7c11ed8f8fcf6bf2d7e85c3086fc2d11f72204d6dfc28dc5b2e8f2acfd`. [UVA distribution](https://www.cs.virginia.edu/~skadron/lava/rodinia/downloads.html) |
| `PolyBench-ACC` | CUDA benchmarks and utilities at revision `70ea4ca`. [Cavazos Lab](https://github.com/cavazos-lab/PolyBench-ACC/tree/70ea4ca9047dc4ec9c3ca79b4c91b3b2cc1510e7) |
| `Mars` | Original CUDA distribution, with `sample_apps/BIN_TMPL`. XMU archive `Mars.zip`, SHA-256 `e92ec02ddf42fe2fd53836cf56cd600edee96489e2466690b4d50e70048d5014`. [HKUST Mars](https://cse.hkust.edu.hk/gpuqp/Mars.html) |
| `GraphBench` | GraphApplications at revision `8b91028`, with its supplied graphs and images. [GraphApplications](https://github.com/qiuminxu/GraphApplications/tree/8b910288c0966af856b23bb24127c3cd43fb7a61) |
| `Tango` | Tango-DNNbench at revision `59db699`, including each model's `GPU/<model>/data` directory. [Tango-DNNbench](https://gitlab.com/Tango-DNNbench/Tango/-/tree/59db69914bf5391b8f39b8b8463482794afe3956) |

Install GNU Make, GCC/G++, Python 3.8+, GNU patch, the CUDA toolkit and the Boost program-options and iostreams development libraries. The graph dependency target downloads checksum-pinned CUSP headers and builds oneTBB 2020.3 under `$BENCH_ROOT/.graph-deps` using Bash, curl, tar, sha256sum and flock. It reuses an existing installation. The Makefile defaults to `CUDA_HOME=/usr/local/cuda-11.8` and `CUDA_ARCH=sm_89`.

```sh
# XMU
export BENCH_ROOT="$HOME/nvidiagds/simulators/gpgpu-bench"
cd "$BENCH_ROOT/codex-native"
export CUDA_VISIBLE_DEVICES=3
make graph-deps
make verify-inputs
make check
make check-extra
```

`make list` lists the applications and executable variants. `make check` compiles each from source, runs it, and checks its result. `make check-extra` builds and runs the additional inputs and parameters in `catalog.py`. Both exit nonzero if any selected case fails. Use `CASES` to select suites or individual workloads.

```sh
make check CASES='rodinia/bfs graph/APSP tango/ResNet'
make check-extra CASES='polybench/gemm graph/PR'
make build CASES=mars
```

Each invocation prints a fresh directory under `.build/`. Each case contains a binary, a `run.sh` launcher, and its build log. Checks also keep the runtime output and any CPU reference logs. The launcher accepts replacement arguments and otherwise uses the tested inputs. Keep its artifact directory in place. Only the staged compilation copies receive compatibility patches. External sources, input data, downloaded libraries, binaries, logs and traces stay outside Git. `make verify-inputs` fingerprints 887 external source and input files.

`make clean` removes all generated build and check directories (`.build/build-*` and `.build/check-*`), including their launchers, logs and replay traces. It also clears the checkout’s Python cache. External suite trees, the graph dependency cache and separately named audit directories are preserved.

## Native coverage on XMU

| Suite | Default | Additional | What the runs check |
| --- | ---: | ---: | --- |
| Rodinia 3.1 | 28 | 24 | Includes all four CFD binaries, both particle filters and both SRAD versions. BFS checks every distance, Gaussian checks the linear-system residual, and CFD checks all output rows. Other cases use built-in checks, output files or completion markers. Additional cases include 193K CFD, 819,200-point k-means and a 1,024 × 1,024 image using the 9/7 wavelet transform. |
| PolyBench-ACC CUDA | 21 | 21 | Each program reports zero mismatches under its own CPU/GPU comparison at both MINI and SMALL sizes. |
| Mars | 8 | 4 | All eight sample applications return results. MatrixMul compares ten printed CPU/GPU entries and SimilarityScore compares its ten printed scores. The PageView applications use generated web logs. |
| GraphApplications | 10 | 9 | Covers all eight applications, including three connected-component implementations. APSP compares the full 4,096 × 4,096 matrix. CCL compares all labels to its host implementations. PageRank checks one update on 16 and 16,384 nodes. MIS checks independence and maximality. GCO checks for conflicting edges on a generated 1,024-vertex graph in two coloring modes. |
| Tango GPU | 6 | 0 | Runs each model on its supplied input. AlexNet and ResNet compare predicted classes with their CPU implementations. CifarNet compares all nine printed scores. GRU, LSTM and SqueezeNet check the emitted inference result. |

The default baseline covers 73 application/variant cases. The additional profiles cover 58 input or parameter choices. These runs establish execution on the reference GPU. Full dataset sweeps, model accuracy, and numerical equivalence for programs with completion-only checks remain unmeasured. The Graph APSP launcher derives a corrected header from the supplied edge list. GCO's two externally hosted example matrices are outside the tested inputs.

## Trace-driven simulation

The first kernel of one workload from each suite was captured on Ada and replayed with the XMU Accel-Sim build and RTX 4000 Ada configuration.

| Workload | Retired simulated instructions |
| --- | ---: |
| Rodinia Gaussian | 4,738 |
| PolyBench Jacobi 1D | 20,447 |
| Mars MatrixMul | 32,768 |
| Graph PageRank | 3,310 |
| Tango GRU | 106,000 |

```sh
# RUN_DIR is the absolute directory printed by make check.
ACCEL_SIM_ROOT="$HOME/nvidiagds/simulators/accelsim2.0"
PROFILE="$ACCEL_SIM_ROOT/util/tuner/tune_rtx4000ada/stable"
./replay-first.sh "$RUN_DIR/mars/MatrixMul/run.sh" "$ACCEL_SIM_ROOT" "$PROFILE"
```

The script uses the XMU tracer's `CUDA_INJECTION64_PATH` interface and checks for a completed single-kernel replay with positive instruction count. Full applications may be much more expensive to simulate. The default Jacobi 1D workload launched 20,000 kernels. Full-application replay and hardware timing accuracy require separate measurements.
