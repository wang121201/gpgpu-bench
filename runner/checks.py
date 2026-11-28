"""Validate the outputs emitted by the pinned native smoke workloads."""
import math
import classic
import re
from collections import deque
from catalog import SUITES

RODINIA_MARKERS = {
    "backprop": r"Training done", "b+tree": r"Total time:",
    "heartwall": r"frame progress:\s*0 1",
    "hotspot": r"Ending simulation", "huffman": r"PASS! vectors are matching!",
    "hybridsort": r"Checking result\.\.\.PASSED", "kmeans": r"Number of Iteration: [1-9]",
    "lavaMD": r"GPU MEM: COPY OUT", "leukocyte": r"Cells detected: [1-9]\d*",
    "lud": r">>>Verify<<<<", "mummergpu": r"^1\s+1\s+28$",
    "myocyte": r"Total time:", "nn": r"Distance=\d", "nw": r"Processing bottom-right matrix",
    "particlefilter_float": r"PARTICLE FILTER TOOK", "particlefilter_naive": r"PARTICLE FILTER TOOK",
    "pathfinder": r"targetBlock:\[\d+\]", "srad_v1": r"Total time:",
    "srad_v2": r"Computation Done", "streamcluster": r"time kernel = [\d.]+s",
}


TANGO_MARKERS = {
    "AlexNet": r"^INDEX = \d+$", "ResNet": r"^Predicted Class \(index\) = \d+$",
    "SqueezeNet": r"^Prediction: \d+$",
    "LSTM": r"The result for i=0 is [-\d.]+ and i=1 is [-\d.]+",
    "GRU": r"PROCUDT \(1\) [-\d.]+\s+PROCUDT \(2\) [-\d.]+",
    "CifarNet": r"neurons without softmax:\s*(?:^[-+]?\d+\.\d+\s*){9}Device Execution time:",
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def bfs(graph, result):
    raw = iter(map(int, graph.read_text().split()))
    size = next(raw)
    nodes = [(next(raw), next(raw)) for _ in range(size)]
    start = next(raw)
    edges = [(next(raw), next(raw)) for _ in range(next(raw))]
    distance = [-1] * size
    distance[start] = 0
    queue = deque([start])
    while queue:
        node = queue.popleft()
        begin, count = nodes[node]
        for dest, _ in edges[begin:begin+count]:
            if distance[dest] == -1:
                distance[dest] = distance[node] + 1
                queue.append(dest)
    expected = [f"{i}) cost:{value}" for i, value in enumerate(distance)]
    require(result.read_text().splitlines() == expected, "BFS distance mismatch")

def validate(suite, name, report, cwd, data, case=None):
    case = case or SUITES[suite][name]
    require(not re.search(r"file not found|failed to |no CUDA-capable device|illegal memory access|verification failed|dismatch at", report, re.I),
            "application reported an error")
    if suite in ("mars", "graph"):
        classic.validate(suite, name, report, cwd)
    elif suite == "polybench":
        counts = re.findall(r"^(?:Non-Matching CPU-GPU Outputs.*|Number of misses):\s*(\d+)\s*$", report, re.M)
        require(counts == ["0"], "missing or nonzero CPU/GPU comparison")
    elif suite == "tango":
        require(re.search(TANGO_MARKERS[name], report, re.M), "missing inference result")
    elif name == "dwt2d":
        args = case.args.split()
        width, height = map(int, args[2].split("x"))
        for channel in "rgb":
            output = f"{args[0]}.dwt.{channel}"
            require(f"Writing to {output}" in report and (cwd / output).stat().st_size == width * height,
                    f"incomplete wavelet output {output}")
    elif name == "bfs":
        bfs(data / case.args.lstrip("@"), cwd / "result.txt")
    elif name == "gaussian":
        text = re.search(r"The final solution is:\s*\n([^\n]+)", report)
        require(text, "missing solution")
        vector = list(map(float, text[1].split()))
        raw = list(map(float, (data / case.args.split()[-1].lstrip("@")).read_text().split()))
        n = int(raw[0])
        require(len(vector) == n, "incomplete solution")
        for i in range(n):
            dot = sum(raw[1+i*n+j] * vector[j] for j in range(n))
            require(math.isclose(dot, raw[1+n*n+i], abs_tol=0.01), "linear-system residual too large")
    elif name == "hotspot3D":
        match = re.search(r"^Accuracy:\s*(\S+)", report, re.M)
        require(match and 0 <= float(match[1]) < 1e-3, "invalid RMS error")
    elif "euler3d" in name:
        require("Saved solution..." in report, "missing CFD completion")
        for filename, width in [("density", 1), ("momentum", 3), ("density_energy", 1)]:
            with (cwd / filename).open() as stream:
                n, padded = map(int, next(stream).split())
                rows = 0
                for row in stream:
                    values = row.split()
                    require(len(values) == width and all(math.isfinite(float(v)) for v in values),
                            f"invalid {filename} row")
                    rows += 1
                require(0 < n <= padded and rows == n, f"incomplete {filename}")
    else:
        require(re.search(RODINIA_MARKERS[name], report, re.M), "missing completion marker")
        outputs = {
            "b+tree": ["output.txt"],
            "heartwall": ["result.txt"], "hotspot": ["output.out"], "lavaMD": ["result.txt"],
            "myocyte": ["output.txt"], "srad_v1": ["image_out.pgm"], "streamcluster": ["output.txt"],
        }
        for output in outputs.get(name, ()):
            require((cwd / output).stat().st_size > 0, f"empty {output}")
