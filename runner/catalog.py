"""Native smoke inputs and translation units from the CUDA suites."""
from dataclasses import dataclass, replace
from classic import MARS_APPS, MARS_SOURCES

@dataclass(frozen=True)
class Case:
    directory: str
    sources: str
    args: str = ""
    flags: str = ""
    libraries: str = ""

def rod(directory, sources, args, flags="", libraries=""):
    return Case("rodinia_3.1/cuda/" + directory, sources, args, flags, libraries)

RODINIA = {
    "backprop": rod("backprop", "backprop.c facetrain.c imagenet.c backprop_cuda.cu", "65536"),
    "bfs": rod("bfs", "bfs.cu", "@bfs/graph65536.txt"),
    "b+tree": rod("b+tree", "main.c kernel/kernel_gpu_cuda_wrapper.cu kernel/kernel_gpu_cuda_wrapper_2.cu util/timer/timer.c util/num/num.c util/cuda/cuda.cu", "file @b+tree/mil.txt command @b+tree/command.txt"),
    "dwt2d": rod("dwt2d", "main.cu dwt.cu components.cu dwt_cuda/fdwt53.cu dwt_cuda/fdwt97.cu dwt_cuda/common.cu dwt_cuda/rdwt97.cu dwt_cuda/rdwt53.cu", "192.bmp -d 192x192 -f -5 -l 3", "-DOUTPUT -I."),
    "gaussian": rod("gaussian", "gaussian.cu", "-f @gaussian/matrix4.txt"),
    "heartwall": rod("heartwall", "main.cu AVI/avilib.c AVI/avimod.c", "@heartwall/test.avi 2", "-IAVI -DOUTPUT"),
    "hotspot": rod("hotspot", "hotspot.cu", "512 2 2 @hotspot/temp_512 @hotspot/power_512 output.out"),
    "hotspot3D": rod("hotspot3D", "3D.cu", "64 8 4 @hotspot3D/power_64x8 @hotspot3D/temp_64x8 output.out"),
    "huffman": rod("huffman", "main_test_cu.cu stats_logger.cpp vlc_kernel_sm64huff.cu scan.cu pack_kernels.cu cpuencode.cpp", "@huffman/test1024_H2.206587175259.in", "-DTESTING"),
    "hybridsort": rod("hybridsort", "bucketsort.cu mergesort.cu main.cu", "@hybridsort/500000.txt", "-DVERIFY"),
    "kmeans": rod("kmeans", "cluster.c getopt.c kmeans.c kmeans_clustering.c kmeans_cuda.cu rmse.c", "-o -i @kmeans/204800.txt", "", "-lgomp"),
    "lavaMD": rod("lavaMD", "main.c kernel/kernel_gpu_cuda_wrapper.cu util/num/num.c util/timer/timer.c util/device/device.cu", "-boxes1d 3", "-DOUTPUT", "-lgomp"),
    "leukocyte": rod("leukocyte/CUDA", "detect_main.c avilib.c find_ellipse.c find_ellipse_kernel.cu track_ellipse.c track_ellipse_kernel.cu misc_math.c", "@leukocyte/testfile.avi 1", "-I../meschach_lib"),
    "lud": rod("lud/cuda", "lud.cu lud_kernel.cu ../common/common.c", "-s 256 -v", "-I../common"),
    "mummergpu": rod("mummergpu/src", "mummergpu.cu mummergpu_gold.cpp suffix-tree.cpp PoolMalloc.cpp mummergpu_main.cpp", "reference.fa query.fa", "-I. -DUNIX", "-lcuda -lgomp"),
    "myocyte": rod("myocyte", "main.cu", "10 1 0"),
    "nn": rod("nn", "nn_cuda.cu", "filelist_4 -r 5 -lat 30 -lng 90"),
    "nw": rod("nw", "needle.cu", "256 10"),
    "pathfinder": rod("pathfinder", "pathfinder.cu", "4096 100 20"),
    "srad_v1": rod("srad/srad_v1", "main.cu", "4 0.5 502 458"),
    "srad_v2": rod("srad/srad_v2", "srad.cu", "512 512 0 127 0 127 0.5 4"),
    "streamcluster": rod("streamcluster", "streamcluster_cuda_cpu.cpp streamcluster_cuda.cu streamcluster_header.cu", "5 20 32 2048 2048 100 none output.txt 1"),
}
for executable in ("euler3d", "euler3d_double", "pre_euler3d", "pre_euler3d_double"):
    RODINIA[executable] = rod("cfd", executable + ".cu", "@cfd/fvcorr.domn.097K", "-I../hybridsort")
for variant in ("naive", "float"):
    RODINIA["particlefilter_" + variant] = rod("particlefilter", "ex_particle_CUDA_" + variant + "_seq.cu",
                                               "-x 64 -y 64 -z 4 -np 1000")

TANGO = {
    name: Case("Tango/GPU/" + name, src, count)
    for name, src, count in [
        ("AlexNet", "alexnet_host.cu", "1"), ("CifarNet", "CN_cuda.cu", "1"),
        ("GRU", "gru_host.cu", ""), ("LSTM", "lstm.cu", "1"),
        ("ResNet", "resnet_host.cu", "1"), ("SqueezeNet", "SN.cu", "1"),
    ]
}

POLYBENCH = {}
for group, entries in [
    ("datamining", "correlation covariance"),
    ("linear-algebra/kernels", "2mm 3mm atax bicg doitgen gemm gemver gesummv mvt syr2k syrk"),
    ("linear-algebra/solvers", "gramschmidt lu"),
    ("stencils", "adi convolution-2d:2DConvolution convolution-3d:3DConvolution fdtd-2d:fdtd2d jacobi-1d-imper:jacobi1D jacobi-2d-imper:jacobi2D"),
]:
    for entry in entries.split():
        name, _, stem = entry.partition(":")
        POLYBENCH[name] = Case(f"PolyBench-ACC/CUDA/{group}/{name}", (stem or name) + ".cu",
                               flags="-DMINI_DATASET")

MARS = {n: Case("Mars/sample_apps/" + n, MARS_SOURCES, args, "-D__OUTPUT__") for n, args in MARS_APPS.items()}
GRAPH = {
    "AGM": Case("GraphBench/AGM", "graph.cu matchcpu.cu matchgpu.cu match.cpp", "-r -d 0 -a 1 -m 6 @AGM/data/coAuthorsCiteseer.graph.bz2", "-I.", "-lboost_iostreams -lboost_program_options -lcuda"),
    "APSP": Case("GraphBench/APSP", "apsp.cu apsp_gold.cpp", flags="-DVERIFY"),
    "GCL": Case("GraphBench/GCL", "clustercuda.cu clu.cpp cluster.cpp clustertbb.cpp vis.cpp coarsen.cpp coarsentbb.cpp graph.cpp match.cpp matchtbb.cpp", "-a 1 -m 2 @GCL/data/coAuthorsCiteseer.graph.bz2", "-I. -DNDEBUG", "-ltbb -lboost_iostreams -lboost_program_options -lcuda"),
    "GCO": Case("GraphBench/GCO", "graphColoring.cu graphDriver.cpp", "0 0 0 0 0 0 0 2 64 ring.mtx n n"),
    "GCU": Case("GraphBench/GCU", "Example.cu", "@GCU/data/flower.txt"),
    "MIS": Case("GraphBench/MIS", "maximal_independent_set.cu", "64", "-std=c++17"),
    "PR": Case("GraphBench/PR", MARS_SOURCES, "@PR/PageRank/sample.txt pr.in pr.out 16 1"),
}
for variant in ("le", "np", "dpl"):
    GRAPH["CCL-" + variant] = Case("GraphBench/CCL", "ccl_" + variant + ".cu", "@CCL/data/input.dat")

SUITES = {"rodinia": RODINIA, "tango": TANGO, "polybench": POLYBENCH, "mars": MARS, "graph": GRAPH}

# A second input or parameter set for workloads with a useful bounded alternative.
EXTRA_ARGS = {
    "rodinia": {
        "backprop": "8192", "bfs": "@bfs/graph4096.txt",
        "dwt2d": "rgb.bmp -d 1024x1024 -f -9 -l 3",
        "gaussian": "-f @gaussian/matrix16.txt", "heartwall": "@heartwall/test.avi 4",
        "hotspot": "512 2 8 @hotspot/temp_512 @hotspot/power_512 output.out",
        "hotspot3D": "64 8 8 @hotspot3D/power_64x8 @hotspot3D/temp_64x8 output.out",
        "kmeans": "-o -i @kmeans/819200.txt", "lavaMD": "-boxes1d 5",
        "leukocyte": "@leukocyte/testfile.avi 2", "lud": "-s 512 -v",
        "myocyte": "30 1 0", "nn": "filelist_4 -r 10 -lat 35 -lng 85", "nw": "512 10",
        "pathfinder": "8192 120 20", "srad_v1": "8 0.5 502 458",
        "srad_v2": "1024 1024 0 127 0 127 0.5 8",
        "streamcluster": "5 20 64 4096 4096 100 none output.txt 1",
    },
    "mars": {"Kmeans": "4096 3 16", "MatrixMul": "64 64", "SimilarityScore": "64 64",
             "StringMatch": "@BIN_TMPL/SM_BIN/sample.txt www"},
    "graph": {
        "AGM": "-r -d 0 -a 1 -m 6 @AGM/data/in-2004.graph.bz2",
        "GCL": "-a 1 -m 2 @GCL/data/belgium.osm.graph.bz2",
        "GCO": "0 0 0 0 1 1 0 4 64 ring.mtx n n",
        "GCU": "@GCU/data/person.txt", "MIS": "128",
        "PR": "@PR/PageRank/s14.edge pr.in pr.out 16384 1",
    },
}
for name in RODINIA:
    if "euler3d" in name:
        EXTRA_ARGS["rodinia"][name] = "@cfd/fvcorr.domn.193K"
    if name.startswith("particlefilter_"):
        EXTRA_ARGS["rodinia"][name] = "-x 128 -y 128 -z 8 -np 1024"
for name in GRAPH:
    if name.startswith("CCL-"):
        EXTRA_ARGS["graph"][name] = "@CCL/data/trojan.dat"

def extra_case(suite, name, case):
    if suite == "polybench":
        return replace(case, flags="-DSMALL_DATASET")
    args = EXTRA_ARGS.get(suite, {}).get(name)
    return replace(case, args=args) if args else None
