# Native CUDA benchmarks for RTX 4000 Ada

Build and run Rodinia 3.1, Tango GPU, and PolyBench-ACC CUDA from external source trees. The reference environment is Linux x86-64, CUDA 11.8.89, GCC 11.4.0, and NVIDIA driver 550.163.01. The Makefile defaults to `sm_89` and `/usr/local/cuda-11.8`. Rodinia uses legacy CUDA interfaces, including texture references. Keep this toolchain for comparable binaries and traces.

## Reproduce the native run

Install or unpack the following directories under one parent. Point `BENCH_ROOT` to that parent, or put the directories beside the Makefile. GNU Make, Python 3.8+, GNU patch, gcc/g++, and the CUDA toolkit are required.

| Directory | Reference source |
| --- | --- |
| `rodinia_3.1` | [UVA Rodinia 3.1](https://www.cs.virginia.edu/~skadron/lava/rodinia/downloads.html). The XMU archive is `rodinia.tar.bz2`, SHA-256 `faebac7c11ed8f8fcf6bf2d7e85c3086fc2d11f72204d6dfc28dc5b2e8f2acfd`. |
| `Tango` | [Tango-DNNbench at 59db699](https://gitlab.com/Tango-DNNbench/Tango/-/tree/59db69914bf5391b8f39b8b8463482794afe3956). Include each model's `GPU/<model>/data` directory. |
| `PolyBench-ACC` | [Cavazos Lab at 70ea4ca](https://github.com/cavazos-lab/PolyBench-ACC/tree/70ea4ca9047dc4ec9c3ca79b4c91b3b2cc1510e7). Uses the CUDA implementations and the suite's `MINI_DATASET` dimensions. |

```sh
export BENCH_ROOT=/path/to/benchmark-suites
export CUDA_VISIBLE_DEVICES=0
make verify-inputs
make list
make check
```

`make check` builds each binary from source, runs the selected input on a visible GPU, checks its output, and exits nonzero on failure. Each invocation prints a fresh artifact directory under `.build/`. Each case contains its compiler log, binary, executable `run.sh`, runtime log, and output directory. The launcher sets the working directory and input arguments required by that benchmark. It can be invoked from another directory. Keep its build directory in place.

```sh
make check CASES='rodinia/bfs tango/GRU polybench/gemm'
make build CASES=tango
```

`make build` produces binaries and launchers for later execution. `make verify-inputs` checks SHA-256 fingerprints of 295 Rodinia, 380 Tango, and 45 PolyBench source or input files. All 720 matched the archive or upstream Git objects listed above. Rodinia mummergpu receives a small host C++ patch in its private build directory. Its generated 28-base exact-match input has a known answer. Leukocyte rebuilds Meschach from source with its bundled Linux configuration. CFD uses the helper headers supplied with Rodinia.

## Qualification on XMU

On 2026-11-28, `make check` passed 55 of 55 execution cases on an NVIDIA RTX 4000 Ada Generation. A second execution of each binary under Nsight Systems 2024.6.2 recorded at least one GPU kernel with positive duration and passed the same output checks.

| Suite | Native cases | Checks |
| --- | ---: | --- |
| Rodinia 3.1 | 28 | Includes four CFD executables and both particle filters. BFS compares every distance to a CPU traversal. Gaussian checks the linear-system residual. Huffman, hybridsort, and LUD exercise their own verifiers. Other cases use their documented results, output files, or completion markers. |
| Tango GPU | 6 | All four CNNs and both recurrent models produced their expected form of inference output. Classification accuracy across a labeled dataset is outside this smoke run. |
| PolyBench-ACC CUDA | 21 | All 21 programs reported zero CPU/GPU mismatches under their original per-program thresholds. |

## Trace-driven simulation

The first launch of Rodinia Gaussian, Tango GRU, and PolyBench Jacobi 1D was captured on Ada and replayed with the XMU Accel-Sim build and matching RTX 4000 Ada profile. The three replays completed with 4,738, 106,000, and 20,447 simulated instructions respectively. This establishes first-launch trace and opcode compatibility for those three cases. Full-application replay and hardware timing accuracy require separate tests.

```sh
# Set RUN_DIR to the artifact directory printed by make check.
ACCEL_SIM_ROOT=/path/to/accelsim2.0
PROFILE="$ACCEL_SIM_ROOT/util/tuner/tune_rtx4000ada/stable"
./replay-first.sh "$RUN_DIR/rodinia/gaussian/run.sh" "$ACCEL_SIM_ROOT" "$PROFILE"
```

The script uses the XMU tracer's `CUDA_INJECTION64_PATH` interface, groups one launch into a text trace, and requires a completed replay with positive instruction count. It writes a fresh replay directory beside the launcher. Native smoke inputs can still be expensive to simulate end to end. For example, the PolyBench Jacobi 1D input launched 20,000 kernels on XMU.
