# Held-out routing and Backline validation

Ordinary matching returned the most correct answers by the deadline in every tested session and input stream. At 15 µs, the workload-conditioned predictor improved timely success relative to the original online rule, but selected ordinary matching on all 72,000 observations. Computing the extra features and making the decision incurred a cost without changing a single prediction. [Prespecified protocol](review-protocol.md) · [Per-session paired estimates](../review-results/policy-comparisons.csv) · [Printable technical note](../output/pdf/backline-routing-followup.pdf)

## Results

Percentages below are equal-weight means of six cells per deadline: three pinned processes, two input seeds per process, 12,000 shots per seed. Seed 1429 repeats in each session to measure timing variability on identical inputs. Seeds 1433, 1439 and 1447 appear once each. There are four distinct input streams. The comparisons replay the same cases across policies. The Python archive contains 864,000 policy observations and the native archive contains 432,000.

| Implementation and policy | Correct and timely at 6 µs | Correct and timely at 15 µs |
|---|---:|---:|
| Python ordinary matching | 10.65% | 85.58% |
| Python correlated matching | 0.44% | 41.04% |
| Original online deadline estimate | 1.31% | 71.58% |
| Frozen estimate | 2.44% | 67.94% |
| Periodic refresh | 0.23% | 71.84% |
| Weight-conditioned calibration p75 | 1.19% | 80.61% |
| Native ordinary matching | 64.07% | 92.12% |
| Native correlated matching | 12.52% | 59.70% |
| Native deadline router | 52.24% | 88.88% |

**What survived.** At 15 µs the weight-conditioned rule reduced mean absolute decode-time prediction error from 5.01 to 4.25 µs. Its measured feature, decision and update stages averaged 0.779, 0.984 and 0.191 µs. The native prototype greatly reduced those stage durations to 0.074, 0.036 and 0.036 µs. Native timing starts with packed bits, ends inside C++ and excludes the caller's packing and Python dispatch. Static and routed native calls share that same boundary. Assigning the entire improvement across implementations to the router would be incorrect.

**What failed.** Forced refresh reduced prediction error only slightly, to 4.95 µs. Its stronger choice fraction averaged 11.1%, and it remained 13.74 percentage points behind ordinary matching at 15 µs. The native rule selected correlated matching on 11.57% of observations and fell 3.25 points behind its ordinary baseline. Across the six native cells at 15 µs the paired point deficits ranged from 0.18 to 9.89 points. Two 95% paired intervals included zero. All intervals condition on 100-shot blocks in one stream. Machine-state variability was substantial even with affinity and thread limits. Each Python process and each native process used logical CPU 2 in WSL2. CPU affinity does not isolate a physical core from other work. Other project builds could run concurrently. Absolute Python and C++ timings also reflect different sampling sessions and instrumentation.

## Current callback and runtime boundaries

The Backline installation guide at revision `7cf53df` pins Catalyst `60832953` (0.16.0b2) and PennyLane beta 2. In this callback the role is a separate argument; a session-specific initializer loads the detector error model and owns its graphs through teardown. The worker supports eight-byte padded BL16 frames and length-bearing BLV frames. The current PennyLane development tree exposes the frontend under `pennylane2/backline`. The public Catalyst callback header at development revision `1491c61b` has the same SHA-256 as the release header, `2420b4be4ec3753989f661a99a7f275515d6bfa5734f0a82d0d9ac68f83cbf6a`. The separate beta-1 plugin retains its original fixed-frame signature. [Installation guide](https://github.com/PennyLaneAI/backline/blob/7cf53dffd52a6ba8d7a8720e661daa1e7b711faa/INSTALL.md) · [Current frontend](https://github.com/PennyLaneAI/pennylane/tree/28150d654afc079f8ff863387346217053dfe60d/pennylane2/backline) · [ABI definition](https://github.com/PennyLaneAI/catalyst/blob/60832953cd728876053e27671561e5d2ef493f41/runtime/include/TransportABI.h)

Both beta 2 and the inspected Catalyst development revision executed the adapter through the real CPU controller, coprocessor and memcpy transport using packed inputs of 3, 15 and 42 bytes (24, 120 and 336 detectors). The independent reference checked the selected decoder and prediction on every shot. The development-revision smoke covered 768 direct/transport observations. Full frontend QNode execution was validated on beta 1; the beta-2 and development-revision checks exercised the native runtime API. GitHub release metadata for the inspected beta-2 tags listed zero wheel assets during the audit.

For the three timed sessions per ABI, distance-3 comparisons used seed 1481, 1483 or 1487, 512 shots and alternating decoder IDs. The report generator checks equal input digests and exact agreement in shot order, role, prediction and label across paths and versions. At beta 1 the per-session host-call medians ranged from **3.11–3.46 µs direct**, **3.10–3.83 µs persistent** and **1.23–1.76 ms through the compiled QNode**. Beta-2 medians ranged from **2.54–3.50 µs direct** and **3.15–3.88 µs persistent**. These host-call times include their respective argument handling and result checks. The QNode also executes simulated readouts. The benchmark warms each path outside the clock and keeps each persistent session open across its 32-shot block. These are matched-workload distributions; subtracting them would not isolate a pure wire or compiler cost. [Per-session medians and tails](../review-results/matched-runtime.csv)

## Reproduce

Start in the project root in the Python 3.12 Linux environment documented in the [original runtime guide](backline_cpu.md). The code that acquired the Python trials is `e5f762b`. The native and matched-runtime acquisition is `a401764`. Use a new writable output directory. The two ABIs must run in separate processes. BL16 and BLV in the current path use the compiled runtime libraries in the build directory; the legacy QNode uses the matched beta-1 wheels.

```bash
set -eu
export PYTHONPATH="$PWD/src" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 JAX_PLATFORMS=cpu
work=$(mktemp -d)
out="$work/review-results"
for i in 1 2 3; do
    r=$(taskset -c 2 python -m qec_routing.cli benchmark --config "configs/experiments/review-$i.json" --out "$out/python")
    python -m qec_routing.cli analyze --run-dir "$r"
    python scripts/verify_results.py "$r"
done
git init -q "$work/catalyst"
git -C "$work/catalyst" fetch --depth 1 https://github.com/PennyLaneAI/catalyst.git 60832953cd728876053e27671561e5d2ef493f41
git -C "$work/catalyst" checkout -q --detach FETCH_HEAD
bash scripts/build_matching.sh "$work/matching"
cmake -S native/review -B "$work/build" -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCATALYST_SOURCE="$work/catalyst" -DMATCHING_BUILD="$work/matching"
cmake --build "$work/build" -j4
ctest --test-dir "$work/build" --output-on-failure
b="$work/build/lib"
timers="$b/libreview_timers.so"
for seed in 1433 1439 1447; do
    taskset -c 2 python scripts/review_runtime.py --mode native --adapter "$b/libmatching_b2.so" \
        --runtime "$b" --timers "$timers" --shots 12000 --seed "$seed" --out "$out/native/$seed"
done
legacy=$(python -c 'import catalyst,pathlib; print(pathlib.Path(catalyst.__file__).parent/"lib")')
for seed in 1481 1483 1487; do
    taskset -c 2,4 python scripts/review_runtime.py --mode current --adapter "$b/libmatching_b2.so" \
        --runtime "$b" --timers "$timers" --seed "$seed" --out "$out/current/$seed"
    taskset -c 2,4 python scripts/review_runtime.py --mode legacy --adapter "$work/matching/libqec_matching.so" \
        --runtime "$legacy" --timers "$timers" --seed "$seed" --out "$out/legacy/$seed"
done
python scripts/report_review.py --root "$out"
python -m pytest -q
```

The [hosted integration check](https://github.com/prathamsingh404/backline-qec-routing/actions/runs/48521494412) passed on Ubuntu. The optional Linux CI job builds the tagged native runtime and checks a compiled beta-1 QNode. For a development-revision smoke, repeat the Catalyst fetch and build with `1491c61be81b7e4e3b541811eeb8e38350aec5db` and run the current-mode command with `--shots 128 --seed 1481`. The archive's `environment.versions` records installed Python distributions; `mode` and the loaded native library identify the runtime path. [Integration workflow](../.github/workflows/backline-integration.yml) · [Development smoke](../review-results/head)

## Smallest upstream proposal

Propose the standalone Steane known-answer test and its test registration. It checks the physical output index for all eight possible syndromes, both role IDs, and four invalid buffer calls against the unmodified upstream CPU responder. It can run without Python, PyMatching, or the research benchmark. From the project root with a checked-out Catalyst source tree:

```bash
c="$work/catalyst/runtime/lib/transport/common/coproc"
g++ -std=c++17 -DQEC_CHECK_CATALYST_ABI -I"$work/catalyst/runtime/include" -I"$c" \
    native/tests/check_upstream_steane.cpp "$c/cpu/steane_decoder_fn.cpp" -o "$work/check-steane"
"$work/check-steane"
```

The larger PyMatching adapter and measured example can receive separate feedback if maintainers want that dependency. No upstream PR has been submitted.
