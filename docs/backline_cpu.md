# Measured Backline CPU integration

The Linux study ran on Ubuntu 24.04 under WSL2 with Python 3.12.3. The official CPU demo ran on Backline revision `7d9f3660f3a647e513974629209e633eeacad2a7`, whose installation guide specifies the available beta-1 wheels. The original source audit describes beta 2. The two callback ABIs differ. In beta 1 the first eight frame bytes hold detector bits and the next four hold the decoder ID. This experiment supports rotated surface memory with up to 64 detectors. Its d=3, three-round Z-memory circuit uses 24.

The Python router chooses a decoder using the current detectors and previous timing observations. The compiled PennyLane QNode sends that ID and the packed detectors to the C++ matching responder through the Catalyst memcpy transport. The responder owns the two prepared graphs, calls PyMatching's sparse blossom implementation, and returns the logical prediction and the executed ID. Two simulated readouts expose the prediction and an integrity check covering the echoed ID and reply validity. Direct native calls use the same shared library and frame layout. All three backends include the application-visible call in their service times.

| Path at the 3 ms budget | Ordinary matching median | Ordinary matching p99 | Timely success, ordinary / correlated / routed |
|---|---:|---:|---:|
| Linux Python reference | 4.9 µs | 26.3 µs | 95.25% / 95.31% / 95.31% |
| Direct native callback | 4.1 µs | 17.3 µs | 95.25% / 95.31% / 95.31% |
| Compiled Backline QNode | 1,913.1 µs | 4,685.9 µs | 86.10% / 85.71% / 85.58% |

Each backend executed 18,432 observations across three independent input seeds, two deadlines and three policies. Every backend saw the same inputs. The table averages the three per-seed quantiles; each policy/deadline cell has 3,072 observations. At the 1 ms budget the compiled ordinary and deadline policies returned zero timely successes, and the static correlated policy returned one. Individual QNode invocations include Python argument handling, runtime session and circuit execution, transport, the responder and the simulated readouts. These measurements describe a host-driven invocation per shot. A controller loop inside one compiled invocation would have different costs. [Archived summaries](../results/tables.csv)

An independent native experiment kept a single Steane controller/coprocessor session open and timed the public stage, post and collect calls. Every returned index was checked. After 256 warm-up rounds the 10,000 measured rounds had median total 0.323 µs and p99 0.437 µs. The stage, post and collect medians were 0.042, 0.229 and 0.052 µs. A backend can perform work synchronously inside post. The call breakdown identifies where time was charged at the API boundary. The Steane responder and the surface matching QNode solve different tasks, so subtracting these values would give a misleading estimate of pure transport cost. [Native trace](../results/backline-evidence/memcpy.csv.gz)

![Native transport call distributions and matched surface decoder execution paths](../results/backline-evidence/cpu-latency.png)

## Linux reproduction

An independent installation of the pinned packages passed `pip check`. In a new build directory the script fetched the three source revisions, compiled the responder and ran a smaller compiled-circuit trial. All 144 observations in that trial passed reference replay. The 55,296 observations reported above come from the full archived configuration.

Use x86-64 Linux with Python 3.12, venv, Git, GCC with C++20 support, Clang, LLD, CMake, Ninja and the standard Linux BLAS/OpenMP libraries. Start in the project root. Keep the following environment active for all commands. A separate environment preserves the portable study's locked dependencies.

```bash
set -euo pipefail
repo=$PWD
work=$(mktemp -d)
python3.12 -m venv "$work/venv"
source "$work/venv/bin/activate"
pip install -r results/backline-evidence/linux-packages.txt \
    -f https://github.com/PennyLaneAI/pennylane/releases/expanded_assets/v0.46.0b1 \
    -f https://github.com/PennyLaneAI/pennylane-lightning/releases/expanded_assets/v0.46.0b1 \
    -f https://github.com/PennyLaneAI/catalyst/releases/expanded_assets/v0.16.0b1
export PYTHONPATH="$repo/src" JAX_PLATFORMS=cpu OMP_NUM_THREADS=1
export CATALYST_ROOT="$work/catalyst-root"
lib=$(python -c 'import catalyst,pathlib; print(pathlib.Path(catalyst.__file__).parent/"lib")')
mkdir -p "$CATALYST_ROOT/runtime/build"
ln -s "$lib" "$CATALYST_ROOT/runtime/build/lib"
git clone https://github.com/PennyLaneAI/backline.git "$work/backline"
git -C "$work/backline" checkout 7d9f3660f3a647e513974629209e633eeacad2a7
python "$work/backline/demos/demo_1_local_cpu_to_local_cpu_memcpy.py"
python scripts/verify_backline.py --library "$lib/libsteane_coprocessor_cpu.so"
bash scripts/build_matching.sh "$work/matching-build"
for backend in portable_cpu native_matching backline_cpu; do
    args=()
    if [[ $backend != portable_cpu ]]; then args=(--library "$work/matching-build/libqec_matching.so"); fi
    r=$(python -m qec_routing.cli benchmark --config configs/experiments/backline_cpu.json \
        --backend "$backend" "${args[@]}" --out "runs/linux-$backend")
    python -m qec_routing.cli analyze --run-dir "$r"
    python scripts/verify_results.py "$r"
    python -m qec_routing.cli plot --run-dir "$r"
done
```

The adapter serializes graph access, checks detector count, buffer sizes and role, and rejects invalid replies. Configuration replaces a model only after construction succeeds. The lifecycle test covers failed configuration, repeated release, concurrent calls and both roles. Build the test with the same archives as the adapter.

```bash
b="$work/matching-build"
g++ -std=c++20 -O1 -g -mno-avx2 -fsanitize=address,undefined -fno-omit-frame-pointer \
    -I"$b/matching/src" -I"$b/stim-src/src" native/backline_matching.cpp native/tests/check_matching.cpp \
    "$b/build/libpymatching.a" "$b/build/_deps/stim-build/out/libstim.a" -pthread -o "$work/check"
ASAN_OPTIONS=detect_leaks=1 UBSAN_OPTIONS=halt_on_error=1 "$work/check"
curl -fsSL https://raw.githubusercontent.com/PennyLaneAI/catalyst/v0.16.0b1/runtime/include/TransportCAPI.h \
    -o "$work/TransportCAPI.h"
g++ -std=c++17 -O2 -I"$work" native/measure_memcpy.cpp -L"$lib" -lrt_transport \
    -Wl,-rpath,"$lib" -ldl -o "$work/measure_memcpy"
"$work/measure_memcpy" "$lib" > "$work/memcpy.csv"
python scripts/plot_backline.py --results results
```

The final command regenerates the comparison figure from the archived measurements and checks the component sums and shared input hashes. Sanitizers instrument the project adapter and test harness. The upstream static archives were compiled in release mode.
