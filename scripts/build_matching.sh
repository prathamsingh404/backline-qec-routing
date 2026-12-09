#!/usr/bin/env bash
# Build the fixed-frame responder against pinned PyMatching and its Stim dependency.
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
dest=${1:?usage: bash scripts/build_matching.sh BUILD_DIRECTORY}
mkdir -p "$dest"
cd "$dest"
fetch() {
    local directory=$1 url=$2 revision=$3
    if [[ ! -d $directory/.git ]]; then
        git init -q "$directory"
    fi
    if ! git -C "$directory" cat-file -e "$revision^{commit}" 2>/dev/null; then
        git -C "$directory" fetch --depth 1 "$url" "$revision"
    fi
    git -C "$directory" checkout -q --detach "$revision"
}
fetch matching https://github.com/oscarhiggott/PyMatching.git 6f63b2b9474ba0fa7e511fe52bffdce858a06984
fetch stim-src https://github.com/quantumlib/Stim.git 1320ad7eac7de34d2e9c70daa44fbc6d84174450
fetch googletest https://github.com/google/googletest.git 58d77fa8070e8cec2dc1ed015d66b454c8d78850
cmake -S matching -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DFETCHCONTENT_SOURCE_DIR_STIM="$PWD/stim-src" \
    -DFETCHCONTENT_SOURCE_DIR_GOOGLETEST="$PWD/googletest"
cmake --build build --target libpymatching -j "${BUILD_JOBS:-4}"
g++ -std=c++20 -O2 -mno-avx2 -shared -fPIC -Imatching/src -Istim-src/src \
    "$repo/native/backline_matching.cpp" build/libpymatching.a \
    build/_deps/stim-build/out/libstim.a -pthread -o libqec_matching.so
