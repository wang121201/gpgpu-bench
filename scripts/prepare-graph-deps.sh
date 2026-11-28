#!/usr/bin/env bash
# Build external, user-local headers and libraries for GraphApplications MIS and GCL.
set -euo pipefail
project=$(cd "$(dirname "$0")/.." && pwd)
dest=${BENCH_DEPS:-${BENCH_ROOT:-$project}/.graph-deps}
mkdir -p "$dest"
dest=$(realpath "$dest")
exec 9>"$dest/.prepare.lock"
flock 9
if [[ -r "$dest/cusp/cusp/graph/maximal_independent_set.h" &&
      -r "$dest/cusp-0.6.1/cusp/graph/maximal_independent_set.h" &&
      -r "$dest/tbb-include/tbb/tbb.h" && -r "$dest/tbb-lib/libtbb.so.2" ]]; then
    exit 0
fi
work=$(mktemp -d "$dest/install-XXXXXXXX")
fetch() {
    local url=$1 digest=$2 path=$3
    curl -fsSL --retry 2 --connect-timeout 30 --max-time 180 "$url" -o "$path.tar.gz"
    echo "$digest  $path.tar.gz" | sha256sum -c -
    mkdir "$path"
    tar xzf "$path.tar.gz" -C "$path" --strip-components=1
}
if [[ ! -e "$dest/cusp" ]]; then
    fetch https://codeload.github.com/cusplibrary/cusplibrary/tar.gz/37fc94113c0b \
        7e5f64e03663469e8febefc71b68001fe565c5c2f9a683e6edb2b5b5fd2f54ae "$work/cusp"
    ln -s "$work/cusp" "$dest/cusp"
fi
if [[ ! -e "$dest/cusp-0.6.1" ]]; then
    fetch https://codeload.github.com/cusplibrary/cusplibrary/tar.gz/refs/tags/v0.6.1 \
        0093e638769907b4b0b76139cf671929d090c4f03f8ab2d731d3fc3cd4d7f654 "$work/cusp-0.6.1"
    ln -s "$work/cusp-0.6.1" "$dest/cusp-0.6.1"
fi
if [[ ! -e "$dest/tbb-lib" ]]; then
    fetch https://codeload.github.com/oneapi-src/oneTBB/tar.gz/refs/tags/v2020.3 \
        ebc4f6aa47972daed1f7bf71d100ae5bf6931c2e3144cf299c8cc7d041dca2f3 "$work/tbb"
    make -C "$work/tbb" -j4 tbb
    libs=("$work"/tbb/build/*_release/libtbb.so.2)
    [[ -f ${libs[0]} ]]
    ln -sfn "$work/tbb/include" "$dest/tbb-include"
    ln -s "$(dirname "${libs[0]}")" "$dest/tbb-lib"
fi
