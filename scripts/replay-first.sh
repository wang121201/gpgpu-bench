#!/usr/bin/env bash
# Capture and replay launch 1 from a native run.sh using XMU's Accel-Sim tools.
set -euo pipefail
if (( $# != 3 )); then
    echo "Usage: $0 RUN.SH ACCEL_SIM_ROOT PROFILE_WITH_BINARY_AND_CONFIGS" >&2
    exit 2
fi
run=$(realpath "$1")
tracer="$(realpath "$2")/util/tracer_nvbit/tracer_tool"
profile=$(realpath "$3")
for tool in "$run" "$tracer/traces-processing/post-traces-processing" "$profile/accel-sim.out"; do
    [[ -x $tool ]] || { echo "Missing executable: $tool" >&2; exit 1; }
done
for input in "$tracer/tracer_tool.so" "$profile/gpgpusim.config" "$profile/trace.config"; do
    [[ -r $input ]] || { echo "Missing input: $input" >&2; exit 1; }
done

out=$(mktemp -d "$(dirname "$run")/replay-XXXXXXXX")
echo "Replay artifacts: $out"
export PATH="${CUDA_HOME:-/usr/local/cuda-11.8}/bin:$PATH"
USER_DEFINED_FOLDERS=1 TRACES_FOLDER="$out" DYNAMIC_KERNEL_RANGE=1 TERMINATE_UPON_LIMIT=1 \
    CUDA_INJECTION64_PATH="$tracer/tracer_tool.so" "$run" > "$out/capture.log" 2>&1
"$tracer/traces-processing/post-traces-processing" "$out/traces" -j 1 --text > "$out/post.log" 2>&1
list="$out/traces/kernelslist.g"
awk '/^kernel/ { n++ } END { exit n != 1 }' "$list" || { echo "Expected one traced kernel in $list" >&2; exit 1; }

cd "$out"
"$profile/accel-sim.out" -config "$profile/gpgpusim.config" -config "$profile/trace.config" \
    -trace "$list" > replay.log 2>&1
awk '/^kernel_name =/ { print; kernels++ }
     /^gpu_tot_sim_insn =/ { print; instructions = $3 }
     /GPGPU-Sim: \*\*\* exit detected/ { completed = 1 }
     END { exit !(kernels == 1 && instructions > 0 && completed) }' replay.log
