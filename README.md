# GPGPU benchmarks

Build and run CUDA workloads from five benchmark suites on an NVIDIA RTX 4000 Ada. The first build downloads the required sources and datasets. [Workload status](docs/workload-status.md)

## Quick start

On Linux, install CUDA 11.8 or 12.8, GCC/G++, GNU Make, Python 3.8+, and the Boost program-options and iostreams development libraries. Setup also uses Bash, curl, tar, gzip, bzip2, unzip, patch, flock, and GNU coreutils.

```sh
git clone git@github.com:wang121201/gpgpu-bench.git
cd gpgpu-bench
export CUDA_HOME=/usr/local/cuda-12.8
make -j32
```

`make -j32` builds and runs the default workloads. To reuse existing downloads, set `BENCH_ROOT` to the directory containing the suites.

| Command | Purpose |
| --- | --- |
| `make list` | List workload IDs |
| `make check CASES=rodinia/bfs` | Build and run one workload |
| `make -j32 check-extra` | Run additional input cases |
| `make -j32 build` | Build binaries and launchers only |
| `make clean` | Remove generated builds and keep downloaded inputs |

For Accel-Sim replay, pass a workload’s generated `run.sh`, the Accel-Sim root, and the profile directory to [scripts/replay-first.sh](scripts/replay-first.sh).

## Benchmark sources

| Directory | Project |
| --- | --- |
| `rodinia_3.1` | [Rodinia 3.1](https://www.cs.virginia.edu/~skadron/lava/rodinia/downloads.html) |
| `PolyBench-ACC` | [PolyBench-ACC](https://github.com/cavazos-lab/PolyBench-ACC) |
| `Mars` | [Mars](https://cse.hkust.edu.hk/gpuqp/Mars.html) |
| `GraphBench` | [GraphApplications](https://github.com/qiuminxu/GraphApplications) |
| `Tango` | [Tango](https://gitlab.com/Tango-DNNbench/Tango) |
