"""Native smoke inputs and translation units from the three CUDA suites."""
from dataclasses import dataclass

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

SUITES = {"rodinia": RODINIA, "tango": TANGO, "polybench": POLYBENCH}
