#!/usr/bin/env bash
# Fetch the externally distributed sources and inputs used by the native runner.
set -euo pipefail
project=$(cd "$(dirname "$0")/.." && pwd)
root=$(realpath -m "${BENCH_ROOT:-$project}")
python=${PYTHON:-python3}

prepare() (
    suite=$1
    digest=
    case "$suite" in
        rodinia)
            dir=rodinia_3.1
            digest=faebac7c11ed8f8fcf6bf2d7e85c3086fc2d11f72204d6dfc28dc5b2e8f2acfd
            urls=(https://www.cs.virginia.edu/~skadron/lava/rodinia/Packages/rodinia_3.1.tar.bz2
                  https://filedn.com/luEeJVCCazShDlU4ibloXvu/class/rodinia.tar.bz2)
            ;;
        mars)
            dir=Mars
            digest=e92ec02ddf42fe2fd53836cf56cd600edee96489e2466690b4d50e70048d5014
            urls=(https://cse.hkust.edu.hk/catalac/users/wenbin/mars/Mars.zip)
            ;;
        graph)
            dir=GraphBench
            urls=(https://codeload.github.com/qiuminxu/GraphApplications/tar.gz/8b910288c0966af856b23bb24127c3cd43fb7a61)
            ;;
        polybench)
            dir=PolyBench-ACC
            urls=(https://codeload.github.com/cavazos-lab/PolyBench-ACC/tar.gz/70ea4ca9047dc4ec9c3ca79b4c91b3b2cc1510e7)
            ;;
        tango)
            dir=Tango
            urls=('https://gitlab.com/api/v4/projects/Tango-DNNbench%2FTango/repository/archive.tar.gz?sha=59db69914bf5391b8f39b8b8463482794afe3956&path=GPU')
            ;;
        *) echo "Unknown suite: $suite" >&2; exit 2 ;;
    esac
    [[ -d "$root/$dir" ]] && exit 0
    mkdir -p "$root/.downloads"
    exec 9>"$root/.downloads/$suite.lock"
    flock 9
    [[ -d "$root/$dir" ]] && exit 0
    work=$(mktemp -d "$root/.downloads/$suite-XXXXXXXX")
    trap 'rm -rf -- "$work"' EXIT
    for url in "${urls[@]}"; do
        echo "Fetching $suite from $url"
        if ! curl --fail --location --silent --show-error --http1.1 --retry 2 \
                --connect-timeout 20 --speed-limit 1024 --speed-time 90 --max-time 1800 \
                "$url" -o "$work/archive"; then
            continue
        fi
        if [[ -n "$digest" ]] && ! echo "$digest  $work/archive" | sha256sum -c -; then
            echo "Archive checksum mismatch for $url" >&2
            continue
        fi
        if [[ $suite == mars ]]; then
            unzip -q "$work/archive" -d "$work"
        else
            mkdir "$work/$dir"
            tar -xf "$work/archive" --no-same-owner --no-same-permissions --strip-components=1 -C "$work/$dir"
        fi
        BENCH_ROOT="$work" "$python" "$project/runner/verify_inputs.py" "$suite"
        mv -T -- "$work/$dir" "$root/$dir"
        exit 0
    done
    echo "Could not download $suite" >&2
    exit 1
)

if (( $# == 0 )); then set -- rodinia tango polybench mars graph; fi
pids=()
for suite in "$@"; do prepare "$suite" & pids+=("$!"); done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
exit "$status"
