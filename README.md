# Native CUDA benchmarks for RTX 4000 Ada

Build and run the CUDA applications in Rodinia 3.1, PolyBench-ACC, Mars, GraphApplications and Tango GPU from external source trees. XMU uses Linux x86-64, GCC 11.4.0, NVIDIA driver 550.163.01 and compute capability 8.9. The texture compatibility patches use CUDA texture objects on both CUDA 11.8 and 12.8.

The Python benchmark runner, workload catalog, and result checks live in `runner/`. Shell scripts for downloading inputs, preparing graph dependencies, and replaying traces live in `scripts/`. CUDA compatibility patches live in `patches/`.

## Build and run

A fresh clone downloads the required suites and input data into the checkout on the first build or check. The downloader verifies each new suite against its pinned source and input fingerprints before making it available to the build. For an existing installation, set `BENCH_ROOT` to the parent containing the directories below.

| Directory | Source |
| --- | --- |
| `rodinia_3.1` | UVA Rodinia 3.1, with the `data` directory. XMU archive `rodinia.tar.bz2`, SHA-256 `faebac7c11ed8f8fcf6bf2d7e85c3086fc2d11f72204d6dfc28dc5b2e8f2acfd`. [UVA distribution](https://www.cs.virginia.edu/~skadron/lava/rodinia/downloads.html) |
| `PolyBench-ACC` | CUDA benchmarks and utilities at revision `70ea4ca`. [Cavazos Lab](https://github.com/cavazos-lab/PolyBench-ACC/tree/70ea4ca9047dc4ec9c3ca79b4c91b3b2cc1510e7) |
| `Mars` | Original CUDA distribution, with `sample_apps/BIN_TMPL`. XMU archive `Mars.zip`, SHA-256 `e92ec02ddf42fe2fd53836cf56cd600edee96489e2466690b4d50e70048d5014`. [HKUST Mars](https://cse.hkust.edu.hk/gpuqp/Mars.html) |
| `GraphBench` | GraphApplications at revision `8b91028`, with its supplied graphs and images. [GraphApplications](https://github.com/qiuminxu/GraphApplications/tree/8b910288c0966af856b23bb24127c3cd43fb7a61) |
| `Tango` | Tango-DNNbench at revision `59db699`, including each model's `GPU/<model>/data` directory. [Tango-DNNbench](https://gitlab.com/Tango-DNNbench/Tango/-/tree/59db69914bf5391b8f39b8b8463482794afe3956) |

Install GNU Make, GCC/G++, Python 3.8+, GNU patch, curl, tar with gzip and bzip2, unzip, sha256sum, flock, the CUDA toolkit and the Boost program-options and iostreams development libraries. Graph GCL and MIS prepare their user-local dependencies under `.graph-deps/` alongside the five suite directories on demand. The setup script uses Bash, curl, tar, sha256sum and flock. It pins oneTBB 2020.3 and two CUSP revisions to match the Thrust headers in CUDA 11.8 and 12.8.

On XMU, clone into an empty directory and select the Ada GPU and toolkit. With `BENCH_ROOT` and `BENCH_DEPS` unset, the checkout holds all downloaded sources, datasets and graph dependencies.

```sh
git clone git@github.com:wang121201/gpgpu-bench.git .
unset BENCH_ROOT BENCH_DEPS
export CUDA_HOME=/usr/local/cuda-12.8
export CUDA_VISIBLE_DEVICES=3
make -j32
make -j32 check-extra
make verify-inputs
```

Use `make prepare` to download all five suites without compiling. Each new suite is staged under `.downloads/`, verified, and installed by a rename. Later invocations reuse existing suite directories. `make verify-inputs` rechecks the installed files. Initial setup requires HTTPS access to the upstream distributions and the pinned graph dependencies.

The default goal is `check`, so `make -j32` also builds and checks the default cases. GNU Make schedules up to 32 independent workload builds. Each workload compiles its translation units in order. Each target then runs its GPU checks one at a time on the selected GPU. For binaries and launchers only, use `make -j32 build`. Plain `make` builds serially. The defaults are `CUDA_HOME=/usr/local/cuda-11.8` and `CUDA_ARCH=sm_89`.

`make list` lists the applications and executable variants. `make check` compiles each from source, runs it, and checks its result. `make check-extra` builds and runs the additional inputs and parameters in `runner/catalog.py`. Both exit nonzero if any selected case fails. Use `CASES` to select suites or individual workloads.

```sh
make check CASES='rodinia/bfs graph/APSP tango/ResNet'
make check-extra CASES='polybench/gemm graph/PR'
make build CASES=mars
```

Each build or check invocation prints a fresh directory under `.build/`. Each case contains a binary, a `run.sh` launcher, and its build log. Checks also keep the runtime output and any CPU reference logs. The launcher accepts replacement arguments and otherwise uses the tested inputs. Keep its artifact directory in place. Only the staged compilation copies receive compatibility patches. External sources, input data, downloaded libraries, binaries, logs and traces stay outside Git. `make verify-inputs` fingerprints 887 external source and input files.

`make clean` removes all generated build and check directories (`.build/build-*` and `.build/check-*`), including their launchers, logs and replay traces. It also clears the checkout’s Python cache. External suite trees, the graph dependency cache and separately named audit directories are preserved.

## Native coverage on XMU

For the results of each executable on both toolkits, its inputs, and optional programs tested separately, see the [per-workload status report](docs/workload-status.md).

| Suite | Default | Additional | What the runs check |
| --- | ---: | ---: | --- |
| Rodinia 3.1 | 28 | 24 | Includes all four CFD binaries, both particle filters and both SRAD versions. BFS checks every distance, Gaussian checks the linear-system residual, and CFD checks all output rows. Other cases use built-in checks, output files or completion markers. Additional cases include 193K CFD, 819,200-point k-means and a 1,024 × 1,024 image using the 9/7 wavelet transform. |
| PolyBench-ACC CUDA | 21 | 21 | Each program reports zero mismatches under its own CPU/GPU comparison at both MINI and SMALL sizes. |
| Mars | 8 | 4 | All eight sample applications return results. MatrixMul compares ten printed CPU/GPU entries and SimilarityScore compares its ten printed scores. The PageView applications use generated web logs. |
| GraphApplications | 10 | 9 | Covers all eight applications, including three connected-component implementations. APSP compares the full 4,096 × 4,096 matrix. CCL compares all labels to its host implementations. PageRank checks one update on 16 and 16,384 nodes. MIS checks independence and maximality. GCO checks for conflicting edges on a generated 1,024-vertex graph in two coloring modes. |
| Tango GPU | 6 | 0 | Runs each model on its supplied input. AlexNet and ResNet compare predicted classes with their CPU implementations. CifarNet compares all nine printed scores. GRU, LSTM and SqueezeNet check the emitted inference result. |

All 73 default cases and 58 additional input or parameter choices passed on the XMU RTX 4000 Ada with both CUDA 11.8.89 and CUDA 12.8.61. K-means also checks two analytically known centroids. These runs establish execution on the reference GPU. Full dataset sweeps, model accuracy, and numerical equivalence for programs with completion-only checks remain unmeasured. The Graph APSP launcher derives a corrected header from the supplied edge list. GCO's two externally hosted example matrices are outside the tested inputs.

## Trace-driven simulation

On CUDA 12.8.61, the patched Rodinia MUMmerGPU matched its exact-match input and replayed the first kernel in Accel-Sim with 2,070 simulated instructions.

Using the CUDA 11.8 baseline, the first kernel of one workload from each suite was captured on Ada and replayed with the XMU Accel-Sim build and RTX 4000 Ada configuration.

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
./scripts/replay-first.sh "$RUN_DIR/mars/MatrixMul/run.sh" "$ACCEL_SIM_ROOT" "$PROFILE"
```

The script uses the XMU tracer's `CUDA_INJECTION64_PATH` interface and checks for a completed single-kernel replay with positive instruction count. Full applications may be much more expensive to simulate. The default Jacobi 1D workload launched 20,000 kernels. Full-application replay and hardware timing accuracy require separate measurements.
