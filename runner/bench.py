"""Build and exercise native CUDA benchmarks in a fresh output directory."""
import argparse
import ctypes
import classic
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from catalog import SUITES, extra_case
from checks import validate

PROJECT = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get("BENCH_ROOT", PROJECT)).resolve()
CUDA = Path(os.environ.get("CUDA_HOME", "/usr/local/cuda-11.8"))
NVCC = CUDA / "bin/nvcc"
ARCH = os.environ.get("CUDA_ARCH", "sm_89")

def command(argv, cwd, log, timeout=300):
    print("+", *argv, file=log, flush=True)
    subprocess.run(argv, cwd=cwd, stdout=log, stderr=subprocess.STDOUT,
                   timeout=timeout, check=True)

def source_dir(suite, name, case, work, log):
    source = ROOT / case.directory
    if not source.is_dir():
        raise ValueError(f"missing {source}; set BENCH_ROOT to the directory containing the external suites")
    patch_name = "CCL" if suite == "graph" and name.startswith("CCL-") else name
    patch = PROJECT / "patches" / f"{suite}-{patch_name}.patch"
    if not patch.is_file():
        return source
    stage = work / "source"
    # Copy compilation inputs only. Installed sources and weights stay untouched.
    for directory, dirs, files in os.walk(source):
        dirs[:] = [d for d in dirs if not d.startswith(("trace", "checkpoint", ".")) and d != "data"]
        for entry in files:
            file = Path(directory) / entry
            if file.suffix in {".h", ".hh", ".cuh", ".cu", ".c", ".cpp"}:
                dest = stage / file.relative_to(source)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(file.read_bytes().replace(b"\r\n", b"\n"))
    patches = [patch]
    if b'#include "bench_texture.cuh"' in patch.read_bytes():
        patches.append(PROJECT / "patches/cuda-texture-object.patch")
    for change in patches:
        command(["patch", "--batch", "--forward", "--fuzz=0", "-p1", "-i", change], stage, log)
    return stage

def meschach(work, log):
    src = ROOT / "rodinia_3.1/cuda/leukocyte/meschach_lib"
    dst = work / "meschach"
    dst.mkdir()
    for file in src.iterdir():
        if file.suffix in {".h", ".c"}:
            shutil.copy(file, dst)
    for filename in ("makefile", "machine.h"):
        shutil.copy(src / "MACHINES/Linux" / filename, dst / filename)
    command(["make", "-j1", "all"], dst, log)
    return dst

def build(suite, name, case, work, log):
    source = source_dir(suite, name, case, work, log)
    flags = case.flags.split()
    libs = case.libraries.split()
    if suite == "mars" or (suite == "graph" and name in ("APSP", "GCU", "PR")):
        flags.append("-I" + str(ROOT / "rodinia_3.1/cuda/huffman"))
    if suite == "graph" and name in ("APSP", "GCU"):
        flags.append("-I" + str(ROOT / "rodinia_3.1/cuda/hybridsort"))
    deps = Path(os.environ.get("BENCH_DEPS", ROOT / ".graph-deps")).resolve()
    if name == "GCL":
        flags.append("-I" + str(deps / "tbb-include"))
        libdir = str(deps / "tbb-lib")
        libs = ["-L" + libdir, "-Xlinker", "-rpath", "-Xlinker", libdir, *libs]
    if name == "MIS":
        header = (CUDA / "include/cuda.h").read_text()
        version = re.search(r"^#define CUDA_VERSION\s+(\d+)", header, re.M)
        if not version:
            raise ValueError(f"cannot read CUDA_VERSION from {CUDA}/include/cuda.h")
        cusp = "cusp-0.6.1" if int(version[1]) >= 12000 else "cusp"
        flags.append("-I" + str(deps / cusp))
    if suite == "polybench":
        flags += ["-I" + str(ROOT / "PolyBench-ACC/CUDA/utilities")]
    if name == "leukocyte":
        lib = meschach(work, log)
        flags = ["-I" + str(lib)]
        libs.append(str(lib / "meschach.a"))
    objects = []
    for index, unit in enumerate(case.sources.split()):
        file = source / unit
        obj = work / f"{index}.o"
        if file.suffix == ".cu":
            compiler = [NVCC, "-arch=" + ARCH]
        else:
            compiler = ["gcc" if file.suffix == ".c" else "g++", "-fopenmp", "-I" + str(CUDA / "include")]
        command([*compiler, "-O2", *flags, "-c", file, "-o", obj], source, log)
        objects.append(obj)
    binary = work / name
    command([NVCC, "-arch=" + ARCH, *objects, *libs, "-o", binary], source, log)
    return binary

def launcher(suite, name, case, work, binary):
    source = ROOT / case.directory
    cwd = work / "run" / case.directory
    cwd.mkdir(parents=True)
    args = case.args.split()
    if suite == "rodinia":
        data = ROOT / "rodinia_3.1/data"
        (work / "run/rodinia_3.1/data").symlink_to(data, target_is_directory=True)
        for i, arg in enumerate(args):
            if arg.startswith("@"):
                file = data / arg[1:]
                if not file.is_file():
                    raise ValueError(f"missing input {file}")
                args[i] = str(file)
        if name == "nn":
            shutil.copyfile(source / "filelist_4", cwd / "filelist_4")
        if name == "mummergpu":
            seq = "ACGTTGCAAGTCGATCCGTATGCACTGA"
            (cwd / "reference.fa").write_text(">reference\n" + seq + "\n")
            (cwd / "query.fa").write_text(">query\n" + seq + "\n")
    elif suite in ("graph", "mars"):
        args = classic.prepare(suite, name, args, ROOT, cwd)
    elif suite == "tango":
        if not (source / "data").is_dir():
            raise ValueError(f"missing inputs in {source}/data")
        (cwd / "data").symlink_to(source / "data", target_is_directory=True)
    script = work / "run.sh"
    script.write_text("#!/bin/sh\nset -eu\ncd " + shlex.quote(str(cwd)) +
                      "\nif [ \"$#\" -eq 0 ]; then set -- " + shlex.join(args) + "; fi\nexec " + shlex.quote(str(binary)) + ' "$@"\n')
    script.chmod(0o755)
    return script, cwd

def compare_host(suite, name, case, work, cwd, gpu):
    if suite == "rodinia" and name == "kmeans":
        # Distinct cluster means catch a failed device constant-memory update.
        points = work / "two-clusters.txt"
        with points.open("w") as stream:
            for i in range(256):
                value = 10 * (i % 2) + 2 * ((i // 2) % 2)
                print(i, value, value, file=stream)
        output = work / "two-clusters.log"
        with output.open("w") as log:
            command([work / name, "-o", "-m", "2", "-n", "2", "-i", points], cwd, log)
        rows = re.findall(r"^[01]: ([^\n]+)$", output.read_text(), re.M)
        centres = sorted(tuple(map(float, row.split())) for row in rows)
        if centres != [(1.0, 1.0), (11.0, 11.0)]:
            raise ValueError(f"incorrect two-cluster centroids: {centres}")
        return
    cc_cases = {"AlexNet", "ResNet", "CifarNet"}
    if not (name.startswith("CCL-") or (suite == "tango" and name in cc_cases)):
        return
    src = work / "source"
    if not src.is_dir():
        src = ROOT / case.directory
    ref = work / "cpu-reference"
    if name.startswith("CCL-"):
        cmd = ["g++", "-O2", src / case.sources.replace(".cu", ".cpp")]
        args = [str(ROOT / "GraphBench" / case.args[1:])]
    elif name == "CifarNet":
        cmd = ["g++", "-O2", "-x", "c++", src / "CN_cpp.cu"]
        args = ["1"]
    else:
        cmd = [NVCC, "-O2", "-arch=" + ARCH, "-DCPU", src / case.sources]
        args = ["1"]
    with (work / "cpu-build.log").open("w") as log:
        command([*cmd, "-o", ref], cwd, log)
    output = work / "cpu.log"
    with output.open("w") as log:
        command(["env", "CUDA_VISIBLE_DEVICES=", ref, *args], cwd, log)
    classic.compare_cpu_output(name, output.read_text(), gpu)


def check_gpu(parser):
    try:
        runtime = ctypes.CDLL(str(CUDA / "lib64/libcudart.so"))
        count = ctypes.c_int()
        status = runtime.cudaGetDeviceCount(ctypes.byref(count))
        if status or count.value == 0:
            parser.error(f"no visible CUDA device (cudaGetDeviceCount status {status})")
    except OSError as exc:
        parser.error(str(exc))

def compile_one(key):
    suite, name = key.split("/")
    case = SUITES[suite][name]
    if os.environ["BENCH_ACTION"] == "check-extra":
        case = extra_case(suite, name, case)
    work = Path(os.environ["BENCH_RUN"]) / suite / name
    work.mkdir(parents=True)
    log_path = work / "build.log"
    try:
        with log_path.open("w") as log:
            binary = build(suite, name, case, work, log)
        launcher(suite, name, case, work, binary)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"FAIL {key}  {exc} (see {log_path})", flush=True)
        return 1
    return 0


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "_compile":
        return compile_one(sys.argv[2])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "check", "check-extra", "list"])
    parser.add_argument("cases", nargs="*", help="suite or suite/case")
    opts = parser.parse_args()
    selected = []
    for suite, cases in SUITES.items():
        for name, case in cases.items():
            key = f"{suite}/{name}"
            if not opts.cases or suite in opts.cases or key in opts.cases:
                if opts.action == "check-extra":
                    case = extra_case(suite, name, case)
                    if case is None:
                        if key in opts.cases:
                            parser.error(f"no additional profile for {key}")
                        continue
                selected.append((suite, name, case))
    available = set(SUITES) | {f"{s}/{n}" for s, cases in SUITES.items() for n in cases}
    if set(opts.cases) - available:
        parser.error("unknown selection: " + ", ".join(sorted(set(opts.cases) - available)))
    if not selected:
        parser.error("no cases match this profile and selection")
    if opts.action == "list":
        for s, n, _ in selected:
            print(f"{s}/{n}")
        return 0
    if not NVCC.is_file():
        parser.error(f"nvcc missing from {CUDA}/bin; set CUDA_HOME")
    if opts.action in ("check", "check-extra"):
        check_gpu(parser)
    suites = {suite for suite, _, _ in selected}
    if "mars" in suites or any(suite == "graph" and name in ("APSP", "GCU", "PR") for suite, name, _ in selected):
        suites.add("rodinia")  # These applications include headers bundled with Rodinia.
    env = dict(os.environ, BENCH_ROOT=str(ROOT), PYTHON=sys.executable)
    prepared = subprocess.run([PROJECT / "scripts/prepare-inputs.sh", *sorted(suites)], env=env)
    if prepared.returncode:
        return 1
    base = PROJECT / ".build"
    base.mkdir(exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix=opts.action + "-", dir=base))
    print(f"Artifacts: {run}", flush=True)
    keys = [f"compile/{suite}/{name}" for suite, name, _ in selected]
    env.update(BENCH_ACTION=opts.action, BENCH_RUN=str(run))
    # Pass GNU Make's inherited jobserver descriptors to the compilation submake.
    compiled = subprocess.run([os.environ.get("MAKE", "make"), "--no-print-directory",
                               "-k", "PYTHON=" + sys.executable, *keys], cwd=PROJECT, env=env,
                              close_fds=False)
    failures = 0
    for suite, name, case in selected:
        work = run / suite / name
        script = work / "run.sh"
        if not script.is_file():
            failures += 1
            continue
        cwd = work / "run" / case.directory
        try:
            if opts.action in ("check", "check-extra"):
                output = work / "run.log"
                with output.open("w") as runlog:
                    command([script], cwd, runlog)
                report = output.read_text(errors="replace")
                validate(suite, name, report, cwd, ROOT / "rodinia_3.1/data", case)
                compare_host(suite, name, case, work, cwd, report)
            print(f"PASS {suite}/{name}", flush=True)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            print(f"FAIL {suite}/{name}  {exc}", flush=True)
            failures += 1
    print(f"{len(selected) - failures}/{len(selected)} passed", flush=True)
    return int(bool(failures or compiled.returncode))

if __name__ == "__main__":
    sys.exit(main())
