"""Input setup and output checks for Mars and GraphApplications."""
import math
import re

MARS_APPS = {
    "InvertedIndex": "@BIN_TMPL/II_BIN/sample", "Kmeans": "1024 3 8",
    "MatrixMul": "32 32", "PageViewCount": "weblog.count", "PageViewRank": "weblog.rank",
    "SimilarityScore": "32 32", "StringMatch": "@BIN_TMPL/SM_BIN/sample.txt org",
    "WordCount": "@BIN_TMPL/WC_BIN/sample",
}
MARS_SOURCES = "main.cu MarsLib.cu MarsScan.cu MarsSort.cu MarsUtils.cpp"

def prepare(suite, name, args, root, cwd):
    base = root / ("Mars/sample_apps" if suite == "mars" else "GraphBench")
    for i, value in enumerate(args):
        if value.startswith("@"):
            path = base / value[1:]
            if not path.exists():
                raise ValueError(f"missing input {path}")
            args[i] = str(path)
    if name in ("PageViewCount", "PageViewRank"):
        with (cwd / args[0]).open("w") as stream:
            for i in range(1024):
                url = f"http://www.example.org/{i % 67}.html"
                value = f"192.0.2.{i % 97}\t{i % 1000}" if name == "PageViewCount" else str(i)
                print(url, value, sep="\t", file=stream)
    elif name == "APSP":
        # The shipped header describes 1024 vertices, but this edge list uses IDs up to 4095.
        with (base / "APSP/rmat.txt").open() as stream:
            next(stream)
            edges = [line for line in stream if line.strip()]
        for edge in edges:
            u, v, weight = edge.split()
            if not (0 <= int(u) < 4096 and 0 <= int(v) < 4096 and math.isfinite(float(weight))):
                raise ValueError("invalid APSP edge")
        with (cwd / "rmat.txt").open("w") as stream:
            print(4096, 4096, len(edges), sep="\t", file=stream)
            stream.writelines(edges)
    elif name == "PR":
        (cwd / "edges").symlink_to(args[0])
    elif name == "GCU":
        (cwd / "result_sponge").mkdir()
    elif name == "GCO":
        n = 1024
        edges = sorted({tuple(sorted((i + 1, (i + step) % n + 1))) for i in range(n) for step in (1, 3, 17)})
        with (cwd / "ring.mtx").open("w") as stream:
            print("%%MatrixMarket matrix coordinate pattern symmetric", file=stream)
            print(n, n, len(edges), file=stream)
            for i, j in edges:
                print(i, j, file=stream)
    return args

def validate(suite, name, text, cwd):
    patterns = {
        "InvertedIndex": r"# of Groups: [1-9]\d*, # of records:[1-9]\d*",
        "Kmeans": r"==========iter:\d+==========", "PageViewCount": r"[1-9]\d* unique ip accesses",
        "PageViewRank": r"count: \d+, offset: \d+", "StringMatch": r"line_offset:\d+, line_size:\d+",
        "WordCount": r"# of words:[1-9]\d*", "APSP": r"Total Errors = 0\b",
        "AGM": r"(?m)^6\s+\d+\s+[1-9]\d*\s", "GCL": r"GPU parallel CUDA mode",
        "GCO": r"Parallel Conflict check", "GCU": r"Cut energy: \d+",
        "PR": r"(?i)(page.?rank|converged)", "MIS": r"maximal independent set \(marked with Xs\)",
    }
    if name in ("MatrixMul", "SimilarityScore"):
        def values(label):
            return [(float(x), int(i), int(j)) for x, i, j in re.findall(
                label + r":\s*([0-9.eE+-]+)\s*-\s*\((\d+), (\d+)\)", text)]
        cpu, gpu = values("CPU"), values("GPU")
        if len(cpu) != 10 or len(gpu) != 10:
            raise ValueError("missing CPU/GPU records")
        if name == "MatrixMul":
            if cpu != gpu:
                raise ValueError("matrix product sample differs")
        elif any(not math.isclose(a[0], b[0], abs_tol=1e-5) for a, b in zip(cpu, gpu)):
            raise ValueError("sorted similarity scores differ")
    elif name.startswith("CCL-"):
        rows = text.splitlines()
        # Each run log also includes a command line and a timing line.
        rows = [line for line in rows if re.fullmatch(r"[0-9 -]+", line)]
        if len(rows) < 3 or sum(len(r.split()) for r in rows[2:]) != int(rows[0]):
            raise ValueError("incomplete connected component labels")
    elif not re.search(patterns[name], text):
        raise ValueError(f"{name}: missing result")
    if name == "GCL":
        rows = [line.split() for line in text.splitlines() if "\t" in line and len(line.split()) == 9]
        if not rows or any(int(v) <= 0 for v in rows[-1][1:3]) or not all(math.isfinite(float(v)) for v in rows[-1][3:]):
            raise ValueError("missing clustering result")
    if name == "PR":
        # One PageRank iteration from the uniform initial vector, using the suite's dangling-node rule.
        edges = {}
        for line in (cwd / "edges").read_text().splitlines():
            if line and not line.startswith("#"):
                src, dst = map(int, line.split())
                edges.setdefault(src, []).append(dst)
        initial = {int(i): float(v.lstrip("v")) for i,v in
                   (row.split() for row in (cwd / "pr.in").read_text().splitlines())}
        ranks = {int(i): float(v.lstrip("v")) for i,v in
                 (row.split() for row in (cwd / "pr.out").read_text().splitlines())}
        expected = dict.fromkeys(initial, 0.15 / len(initial))
        for src, dests in edges.items():
            for dst in dests:
                expected[dst] += 0.85 * initial[src] / len(dests)
        if ranks.keys() != expected.keys() or any(not math.isclose(ranks[i], expected[i], abs_tol=1e-6) for i in ranks):
            raise ValueError("incorrect first PageRank iteration")
    if name == "MIS":
        grid = [line.strip() for line in text.splitlines() if re.fullmatch(r"\s*[X0]+", line)]
        n = len(grid)
        if not n or any(len(row) != n for row in grid):
            raise ValueError("incomplete MIS grid")
        for i in range(n):
            for j in range(n):
                adjacent = any(grid[x][y] == "X" for x, y in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)) if 0 <= x < n and 0 <= y < n)
                if (grid[i][j] == "X") == adjacent:
                    raise ValueError("set is not maximal and independent")
    if name == "GCU" and (cwd / "result_sponge/flower_cuda_test.pgm").stat().st_size < 20:
        raise ValueError("empty cut image")

    if name == "GCO":
        errors = re.findall(r"Color errors for graph\s*:\s*(\d+)", text)
        if len(errors) < 2 or any(int(n) for n in errors):
            raise ValueError("CPU or GPU coloring contains a conflicting edge")


def compare_cpu_output(name, cpu, gpu):
    if name.startswith("CCL-"):
        def labels(text):
            return [row.split() for row in text.splitlines() if re.fullmatch(r"[0-9 -]+", row)]
        match = labels(cpu) == labels(gpu)
    elif name == "CifarNet":
        a = list(map(float, cpu.strip().splitlines()[-1].split()))
        scores = re.search(r"without softmax:\s*([\s\d.+-]+)Device Execution", gpu)
        b = list(map(float, scores[1].split())) if scores else []
        match = len(a) == len(b) == 9 and all(math.isclose(x, y, abs_tol=1e-6) for x,y in zip(a,b))
    else:
        if name == "AlexNet":
            a = re.findall(r"MAX from FC layer = (\d+)", cpu)
            b = re.findall(r"INDEX = (\d+)", gpu)
        else:
            pattern = r"Predicted Class \(index\) = (\d+)"
            a, b = re.findall(pattern, cpu), re.findall(pattern, gpu)
        match = bool(a and b) and a[-1] == b[-1]
    if not match:
        raise ValueError(f"{name} host reference disagrees with CUDA output")
