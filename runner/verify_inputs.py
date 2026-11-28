"""Check the external CUDA source and smoke input fingerprints for XMU."""
import hashlib
import os
import sys
from pathlib import Path

from catalog import SUITES, EXTRA_ARGS

ROOT = Path(os.environ.get("BENCH_ROOT", Path(__file__).resolve().parents[1])).resolve()
EXTENSIONS = {".h", ".hh", ".c", ".cu", ".cuh", ".cpp"}
EXPECTED = {
    "graph": "042eaf28e60cd19001fd45bbd5fde2f99c15a1f1d29d232cdf87dd96c4e8f2e2",
    "mars": "eb685ee88e5d62bd1aa3d5c7905dbbb1ea06dca5610db28b211a853fcc0bdc3e",
    "rodinia": "ee1ef4f2831b1ef87d1ac0e225ccc0bf91c8b87d62ec9c42146bf56988d899b2",
    "tango": "d92599ab7540b8207d8205616a4b25acb9eebc34e8d34712504574bc301c247a",
    "polybench": "d1443482048f782e116b95a30a6c9601f230248cc0f8fb9c0abcaae5e7e97b6f",
}

def inputs(suite):
    files = set()
    directories = set()
    input_roots = {"rodinia": "rodinia_3.1/data", "graph": "GraphBench", "mars": "Mars/sample_apps"}
    for name, case in SUITES[suite].items():
        source = ROOT / case.directory
        directories.add(source)
        for unit in case.sources.split():
            path = Path(os.path.normpath(source / unit))
            files.add(path)
            directories.add(path.parent)
        for arg in (case.args + " " + EXTRA_ARGS.get(suite, {}).get(name, "")).split():
            if arg.startswith("@"):
                path = ROOT / input_roots[suite] / arg[1:]
                if path.is_dir():
                    files.update(file for file in path.rglob("*") if file.is_file())
                else:
                    files.add(path)
        if suite == "tango":
            files.update(path for path in (source / "data").rglob("*") if path.is_file())
    if suite == "rodinia":
        rod = ROOT / "rodinia_3.1"
        meschach = rod / "cuda/leukocyte/meschach_lib"
        directories.add(meschach)
        files.update([meschach / "MACHINES/Linux" / f for f in ("machine.h", "makefile")])
        files.update([rod / "data" / f for f in ("srad/image.pgm", "myocyte/y.txt",
                                                 "myocyte/params.txt", "dwt2d/192.bmp", "dwt2d/rgb.bmp")])
        nn = rod / "cuda/nn"
        files.add(nn / "filelist_4")
        for path in (nn / "filelist_4").read_text().splitlines():
            files.add(Path(os.path.normpath(nn / path)))
    if suite == "graph":
        files.add(ROOT / "GraphBench/APSP/rmat.txt")
    if suite == "polybench":
        directories.add(ROOT / "PolyBench-ACC/CUDA/utilities")
    for directory in directories:
        files.update(path for path in directory.iterdir() if path.suffix in EXTENSIONS and path.is_file())
    return sorted(files)

def fingerprint(files):
    digest = hashlib.sha256()
    for path in files:
        item = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1 << 20), b""):
                item.update(chunk)
        digest.update(path.relative_to(ROOT).as_posix().encode() + b"\0" + item.digest())
    return digest.hexdigest()

def main():
    ok = True
    requested = sys.argv[1:] or SUITES
    for suite in requested:
        if suite not in SUITES:
            print(f"Unknown suite: {suite}", file=sys.stderr)
            return 2
        try:
            paths = inputs(suite)
            actual = fingerprint(paths)
        except OSError as exc:
            print(f"{suite}: {exc}. Set BENCH_ROOT to the directory containing the external suites.", file=sys.stderr)
            return 1
        match = actual == EXPECTED[suite]
        print(f"{suite}: {len(paths)} files, {actual} ({'OK' if match else 'CHANGED'})")
        ok = ok and match
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
