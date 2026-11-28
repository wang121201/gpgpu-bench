"""Check the external CUDA source and smoke input fingerprints for XMU."""
import hashlib
import os
import sys
from pathlib import Path

from catalog import SUITES

ROOT = Path(os.environ.get("BENCH_ROOT", Path(__file__).resolve().parent)).resolve()
EXTENSIONS = {".h", ".hh", ".c", ".cu", ".cuh", ".cpp"}
EXPECTED = {
    "rodinia": "c0dc47b062dbfeb8a2e797702bfc1a631fedea965c0d6e16bdafeaa0e158abe0",
    "tango": "d92599ab7540b8207d8205616a4b25acb9eebc34e8d34712504574bc301c247a",
    "polybench": "d1443482048f782e116b95a30a6c9601f230248cc0f8fb9c0abcaae5e7e97b6f",
}

def inputs(suite):
    files = set()
    directories = set()
    for case in SUITES[suite].values():
        source = ROOT / case.directory
        directories.add(source)
        for unit in case.sources.split():
            path = Path(os.path.normpath(source / unit))
            files.add(path)
            directories.add(path.parent)
        for arg in case.args.split():
            if arg.startswith("@"):
                files.add(ROOT / "rodinia_3.1/data" / arg[1:])
        if suite == "tango":
            files.update(path for path in (source / "data").rglob("*") if path.is_file())
    if suite == "rodinia":
        rod = ROOT / "rodinia_3.1"
        meschach = rod / "cuda/leukocyte/meschach_lib"
        directories.add(meschach)
        files.update([meschach / "MACHINES/Linux" / f for f in ("machine.h", "makefile")])
        files.update([rod / "data" / f for f in ("srad/image.pgm", "myocyte/y.txt",
                                                 "myocyte/params.txt", "dwt2d/192.bmp")])
        nn = rod / "cuda/nn"
        files.add(nn / "filelist_4")
        for path in (nn / "filelist_4").read_text().splitlines():
            files.add(Path(os.path.normpath(nn / path)))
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
    for suite in SUITES:
        paths = inputs(suite)
        actual = fingerprint(paths)
        match = actual == EXPECTED[suite]
        print(f"{suite}: {len(paths)} files, {actual} ({'OK' if match else 'CHANGED'})")
        ok = ok and match
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
