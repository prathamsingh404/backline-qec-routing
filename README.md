# Backline QEC Routing

This project asks a practical question about quantum error correction. If two decoders have different accuracy and speed, can a small routing rule choose between them and get more correct answers back before a deadline?

The experiments use Steane and rotated surface codes, ordinary and correlated PyMatching, and CPU execution through PennyLane Backline. Every policy gets the same simulated errors. The benchmark records the answer, the decoder it chose, and the time spent extracting features, making the choice, decoding and updating its estimates.

**Ordinary matching was the best choice in the main distance-5 deadline experiment and every cell of the later held-out comparison.** At a 15 µs deadline in the follow-up, ordinary matching in C++ returned **92.12%** of answers correctly and on time. The C++ router reached **88.88%**. The work also produced a matching coprocessor adapter, checks for the upstream Steane example, and measurements through actual Backline CPU transport sessions. [Follow-up report](docs/review-validation.md) · [Original report](docs/manuscript.md)

The repository includes source code, experiment configs, raw compressed records, tables and figures. The original archive has 4,465,296 policy observations across 11 runs. The follow-up adds 864,000 Python policy observations and 432,000 native policy observations, plus separate runtime checks. Policies deliberately reuse the same inputs, so these counts include repeated evaluations of a syndrome.

## Contents

- [Research question](#research-question)
- [Quick start](#quick-start)
- [How it works](#how-it-works)
- [Workloads and decoders](#workloads-and-decoders)
- [Routing policies](#routing-policies)
- [Experimental design and metrics](#experimental-design-and-metrics)
- [Measured results](#measured-results)
  - [Held-out follow-up](#held-out-follow-up)
- [Running Backline on Linux](#running-backline-on-linux)
- [Reproducing and verifying the results](#reproducing-and-verifying-the-results)
- [A small upstream contribution](#a-small-upstream-contribution)
- [Repository map](#repository-map)
- [Limitations](#limitations)
- [Citation and license](#citation-and-license)

## Research question

A decoder reads error signals, or syndromes, and predicts which logical correction is needed. A more accurate decoder can take longer to answer. The routing rule tries to reserve the slower decoder for shots where its extra work is useful, while meeting a service deadline.

The difficult part is paying for that choice. Reading the syndrome, predicting the runtime and updating the policy all take time. The main measure here is the fraction of shots where the answer is both correct and on time.

Backline supplies compilation, placement, transport and coprocessor execution. Existing Backline work measures latency for fixed placements and includes a hierarchical Ising-plus-PyMatching example. Decoder-switching research already investigates combining weak and strong decoders. Here, each policy is tested on the same shots and charged for the time it spends choosing. The raw outcomes and timings are saved so the comparison can be checked. The source audit records which implementations and benchmarks informed the experiment. [Source inventory](docs/research/source_inventory.md) · [Benchmark coverage](docs/research/benchmark_coverage_matrix.md) · [Related work](docs/research/related_work.md) · [Gap analysis](docs/research/gap_analysis.md)

## Quick start

### Requirements

| Route | Requirements | Verified environment |
| --- | --- | --- |
| Portable benchmark | Git, `uv`, and an ordinary CPU. Use the Python 3.11 environment in `uv.lock`. | Tests ran on Windows and Ubuntu under WSL2. The archived main portable experiments used Windows, CPython 3.11.16, Stim 1.16.0 and PyMatching 2.4.0. |
| Compiled Backline and native callback | x86-64 Linux, Python 3.12 with `venv`, Git, GCC with C++20 support, Clang, LLD, CMake, Ninja, and Linux BLAS/OpenMP libraries. Use the separate pinned beta-1 environment. | Ubuntu 24.04 under WSL2 with CPython 3.12.3 on an AMD Ryzen 7 260. |

Start with the portable benchmark. Install `uv` using its official instructions, then run the commands below in PowerShell or Bash. [Install uv](https://docs.astral.sh/uv/getting-started/installation/)

```sh
git clone https://github.com/prathamsingh404/backline-qec-routing.git
cd backline-qec-routing
uv sync --python 3.11 --frozen --extra test
uv run --frozen pytest -q
uv run --frozen qec-routing doctor
uv run --frozen qec-routing validate --config configs/experiments/smoke.json
uv run --frozen qec-routing benchmark --config configs/experiments/smoke.json
```

The benchmark prints the path to a fresh run directory under `runs/`. Replace `RUN_DIR` below with that printed path, keeping the quotes. The smoke study produces **3,600 policy observations** across repetition, Steane and surface memory.

```sh
uv run --frozen qec-routing analyze --run-dir "RUN_DIR"
uv run --frozen qec-routing plot --run-dir "RUN_DIR"
uv run --frozen python scripts/verify_results.py "RUN_DIR"
```

| Command | What it does |
| --- | --- |
| `qec-routing doctor` | Reports the detected platform, package versions and runtime information. |
| `qec-routing validate --config FILE` | Checks cases, shot counts, seeds, deadlines and policy compatibility. |
| `qec-routing benchmark --config FILE` | Prepares decoders, calibrates, runs each trial and writes raw records. `--out` chooses the parent directory. |
| `qec-routing analyze --run-dir DIR` | Derives summary rows, paired comparisons, and supporting statistics from a complete run. |
| `qec-routing plot --run-dir DIR` | Writes PNG and SVG figures from the analyzed run. |
| `python scripts/verify_results.py DIR` | Regenerates the input streams, checks their hashes and independently checks logical and timing records. |

[Full reproduction commands](docs/reproduction.md) · [Linux-specific setup](docs/backline_cpu.md)

## How it works

```mermaid
flowchart LR
    A["Generate syndrome and logical label"] --> B["Replay syndrome under each policy"]
    B --> C["Choose decoder using syndrome and policy history"]
    C --> D["Decode using prepared tables or matching graphs"]
    D --> E["Return prediction and update policy state"]
    E --> F["Score logical correctness and elapsed time"]
    A -->|"Logical label to evaluator only"| F
    F --> G["Archive records, summaries and figures"]
```

1. **Prepare** the two decoder implementations and calibrate service-time estimates on a separate stream. The decoder model stays fixed at the configured prior for the trial.
2. **Replay** the same detector and logical-observable bytes for every policy in a case, seed and budget. A policy sees the syndrome and its own history. The evaluator holds the true logical label and the simulator's active noise probability.
3. **Time and score** each synchronous call. The service clock starts when the prepared syndrome enters the router and ends after the logical prediction and policy update. Feature extraction, policy logic, decoding and state updates are measured inside that interval. Simulator sampling, model construction, offline calibration and CSV output are measured separately or sit outside the service interval.
4. **Archive** the shot records, configuration and runtime metadata. The analyzer computes logical failure and deadline failure jointly, with per-policy and per-segment summaries.

The portable backend calls Python-facing implementations. The Linux experiments add direct C++ calls, persistent Backline CPU sessions and a compiled QNode. All three accept a prepared syndrome and return a logical prediction. [Architecture and timing boundaries](docs/architecture.md) · [Backline execution path](docs/research/backline_architecture.md)

## Workloads and decoders

| Workload | Input and noise | Decoder comparison | Logical scoring |
| --- | --- | --- | --- |
| Three-bit repetition | Two perfect parity checks under independent bit flips. | Minimum-weight lookup in both roles as an equality control. | Whether the predicted logical bit matches the error class. Exhaustive validation covers all eight physical error patterns. |
| Seven-qubit Steane | Six perfect checks under code-capacity Pauli noise. Supports equal or biased X/Y/Z shares. | Separate CSS corrections versus a joint maximum-likelihood lookup over logical classes. Both tables are built before measurement. | Two logical components are scored together. Any component mismatch counts as one failed shot. |
| Rotated surface-code memory | Stim-generated X or Z memory at distances 3, 5 and 7 in the portable runner. Circuit noise includes depolarization, reset faults and measurement flips. | Ordinary minimum-weight perfect matching versus correlated PyMatching, prepared from the same decomposed detector error model. | One predicted logical flip per shot, compared with the observable sampled independently from the detectors. |

The benchmark accepts successive noise probabilities to model shifts between shots, including bursts and ramps. Steane's per-qubit Pauli probability and surface memory's circuit noise parameter describe different models. The compiled Backline experiment used distance-3 Z memory with three rounds and 24 detector bits. [Workload implementation](src/qec_routing/workloads.py) · [Configurations](configs/experiments) · [Limits of the evidence](LIMITATIONS.md)

## Routing policies

| Configuration name | Decision rule |
| --- | --- |
| `static_fast` | Always uses the first decoder role. For surface memory this is ordinary matching. |
| `static_strong` | Always uses the second role. For surface memory this is correlated matching. |
| `random` | Randomly selects the stronger role with the probability estimated from the weight rule's calibration choices. |
| `syndrome` | Selects the stronger role when the detector count reaches the configured threshold. |
| `fast_then_strong` | Runs the first decoder, then pays for a second decode if the weight threshold calls for escalation. |
| `deadline` | Prefers the weight-selected role and checks whether the projected service time fits. Updates the selected decoder's latency estimate after the call. |
| `deadline_fixed` | Uses the deadline policy with the initial calibrated latency estimates held fixed. |
| `deadline_no_weight` | Prefers the stronger role whenever projected completion fits, with no syndrome-weight calculation. |
| `confidence` | Applies the deadline rule using the prior-conditional CSS failure risk. Available for Steane. |
| `deadline_refresh` | Uses the online deadline rule, forcing a call to the least recently used decoder after 32 intervening decisions to refresh its estimate. That call is charged to the policy. |
| `deadline_quantile` | Uses the calibration p75 for each decoder in syndrome-weight bins 0–3, 4–9 and 10+. Bins with fewer than eight samples use the pooled p75. |
| `drift` | Lowers the weight threshold when recent observed syndrome weight rises above its calibration reference. |

For the deadline policies, projected completion includes elapsed work, the estimated remaining policy cost and the estimated selected decode cost. When the preferred role exceeds the remaining budget, the policy checks the alternative. If neither is projected to fit, it records a fallback and runs the role with the lower estimate. The selected decoder runs to completion. The refresh policy can override the preferred choice when its sampling interval expires. [Policy implementation](src/qec_routing/routing.py) · [Decision and calibration details](docs/architecture.md#routing-and-deadlines)

## Experimental design and metrics

| Metric | Definition |
| --- | --- |
| Logical error rate (LER) | Fraction of observations whose predicted logical class differs from ground truth, regardless of latency. |
| Deadline miss rate | Fraction whose measured service time strictly exceeds the configured deadline. |
| Timely logical success | Fraction whose prediction is correct **and** whose service time is at or below the deadline. The primary endpoint. |
| Operational failure | Fraction that is late, incorrect, or both. Each observation contributes at most once. |
| Service latency | Median, tail quantiles and other statistics for synchronous batch-one calls. Multi-seed tables average the individual seed quantiles. |
| Routing overhead | Measured time in feature extraction and policy decisions, with decode and policy updates recorded separately. |
| Paired effect | Difference in timely success between policies on aligned shots, alongside counts of which policy succeeds alone. |

The initial studies use seeds 101, 211 and 307 and separate calibration streams. The 100,000-shot seed-809 holdout and interleaved study share their evaluation inputs. The interleaved replay rotates the order of six policies across 128-shot blocks, maintaining separate history for each policy. This probes timing-order effects seen when timing an entire policy in one block. Stationary memoryless-policy LERs have Wilson intervals. Paired block-bootstrap intervals preserve aligned shots and describe uncertainty within the measured streams. [Statistics and design details](docs/manuscript.md) · [Run configuration](configs/experiments/interleaved.json)

## Measured results

### Held-out follow-up

The first results left two questions. Were the latency estimates too crude, and was Python taking too much of the deadline? The follow-up tested both. Its config and decision rules were written down before collecting the new timings.

Each timing process ran 12,000 shots at each seed, at deadlines of 6 and 15 µs. The order of policy execution rotated after every 64 shots. There were three Python processes and three native processes, all pinned to Linux logical CPU 2 with numerical library threads limited to one. Seed 1429 was repeated across sessions to check timing variation on the same inputs. Each session also used one new seed, 1433, 1439 or 1447. The table averages the six equal-size cells per deadline. [Protocol](docs/review-protocol.md) · [Raw follow-up data](review-results)

| Implementation and policy | Correct and on time at 6 µs | Correct and on time at 15 µs |
| --- | ---: | ---: |
| Python ordinary matching | 10.65% | 85.58% |
| Python correlated matching | 0.44% | 41.04% |
| Python original online estimate | 1.31% | 71.58% |
| Python frozen estimate | 2.44% | 67.94% |
| Python periodic refresh | 0.23% | 71.84% |
| Python weight-conditioned p75 estimate | 1.19% | 80.61% |
| C++ ordinary matching | 64.07% | 92.12% |
| C++ correlated matching | 12.52% | 59.70% |
| C++ deadline router | 52.24% | 88.88% |

The weight-conditioned rule was the best of the new Python alternatives at 15 µs. It reduced mean absolute prediction error from 5.01 to 4.25 µs, but selected ordinary matching on every one of its 72,000 evaluated decisions. It therefore produced the same logical predictions as the ordinary baseline and spent extra time deciding.

The native router made its decision in an average of 0.036 µs. It selected correlated matching on about 11.57% of shots and still lost 3.25 percentage points to its native ordinary baseline at 15 µs. Across the six cells the deficits ranged from 0.18 to 9.89 points. Two paired 95% intervals included zero. Ordinary matching had the higher point estimate in every cell.

These comparisons use each implementation's own static baseline. The native timer starts with packed detector bits and stops inside C++. The Python benchmark includes its own dispatch and feature costs. Differences across the two implementations include those timing boundaries, separate calibration runs and host conditions. [Per-session effects and intervals](review-results/policy-comparisons.csv) · [Full interpretation](docs/review-validation.md)

### Distance-5 surface memory on Windows

The main interleaved study used distance 5, five rounds, Z memory, circuit noise parameter `p = 0.008`, and 100,000 shots **per policy** at a 15 µs deadline.

| Policy | LER | Missed deadline | Correct and on time | Median | p99 | p99.9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ordinary matching | 4.971% | 58.447% | **41.011%** | 16.4 µs | 65.9 µs | 195.2 µs |
| Correlated matching | **4.097%** | 93.734% | 6.257% | 29.4 µs | 121.2 µs | 351.4 µs |
| Syndrome weight alone | 4.115% | 83.724% | 16.200% | 29.5 µs | 124.6 µs | 356.7 µs |
| Weight and online deadline | 4.856% | 72.219% | 27.494% | 18.8 µs | 93.7 µs | 275.9 µs |
| Frozen latency estimate | 4.971% | 67.427% | 32.230% | 17.7 µs | 76.2 µs | 236.1 µs |
| Online deadline without weight | 4.667% | 80.336% | 19.490% | 22.0 µs | 102.1 µs | 285.8 µs |

Online routing gained **21.24 percentage points** in timely success over correlated matching (95% paired block interval **+20.21 to +22.18**). It lost **13.52 points** against ordinary matching (interval **−14.71 to −12.38**). The router spent a mean **1.30 µs** on feature extraction and **1.24 µs** on the decision. Its mean absolute decode-time prediction error was **7.49 µs**, close to half the budget. [Summary](results/interleaved/20261209T171224Z-f03ded24/summary.csv) · [Paired intervals](results/interleaved/20261209T171224Z-f03ded24/paired.csv)

Two more 100,000-shot Windows processes reproduced the ordinary → online deadline → correlated timely-success order. Their absolute rates varied. At seed 811 the rates were **26.208% / 11.609% / 3.401%** and at seed 821 they were **16.000% / 4.938% / 1.762%**. In the earlier whole-block holdout, the fixed-estimate policy selected the same decoder for every shot as ordinary matching but recorded a higher timely rate. That difference motivated the counterbalanced design. [Repeat archives](results/interleaved-repeat) · [Holdout summary](results/holdout/20261209T170944Z-a3e99b93/summary.csv)

![Distance-5 Z-memory deadline sweep showing timely success, latency, routing frequency and overhead](results/deadline_sweep/20261209T170523Z-e2b1cb22/figures/case-1.png)

The figure shows the initial three-seed deadline sweep with 10,000 shots per seed. Its deadline bars span the observed seed range. The table above uses the separate 100,000-shot counterbalanced run.

### Steane, scaling and noise drift

- **Steane under biased Pauli noise.** At `p = 0.08` with conditional X/Y/Z shares 0.15/0.80/0.05, the joint lookup reduced logical failures from **2,851** to **2,276** in 30,000 shots. At 5 µs it reached **92.01%** timely success, compared with **90.09%** for independent CSS and **90.56%** for online deadline routing. The exact joint posterior is precomputed, making its steady-state use a lookup. [Steane summary](results/steane/20261209T170709Z-4fc6c195/summary.csv)
- **Surface-code scaling.** At `p = 0.008`, ordinary matching's mean per-seed p99 rose from **39.0 µs** at distance 3 to **132.1 µs** at distance 7 in the measured Z-memory scaling cases. [Scaling summary](results/scaling/20261209T170607Z-0429d557/summary.csv)
- **Changing noise.** In the distance-3 burst and distance-5 ramp cases the drift policy achieved **65.11%** and **39.31%** timely success, compared with **84.90%** and **52.64%** for ordinary matching. The archive includes per-segment results. [Drift summary](results/noise_drift/20261209T170646Z-56715705/summary.csv)

### Compiled Backline CPU execution on Linux

The Linux comparison replayed the same distance-3 surface-memory inputs through three paths. At the **3 ms** deadline, each policy/backend cell contained **3,072 observations over three seeds**.

| Execution path | Ordinary median | Ordinary p99 | Ordinary timely | Correlated timely | Routed timely |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct Python reference | 4.9 µs | 26.3 µs | 95.25% | 95.31% | 95.31% |
| Direct C++ callback | 4.1 µs | 17.3 µs | 95.25% | 95.31% | 95.31% |
| Compiled Backline QNode | 1,913.1 µs | 4,685.9 µs | 86.10% | 85.71% | 85.58% |

At 1 ms, the compiled QNode recorded one timely success for correlated matching, and zero for ordinary matching and deadline routing. The measured QNode call includes the frontend, transport and responder, circuit execution and readout. A separate persistent native Steane session measured **0.323 µs median** and **0.437 µs p99** over 10,000 checked stage/post/collect round trips after 256 warm-up calls. These are different workloads and timing boundaries. [Linux results and timing boundaries](docs/backline_cpu.md) · [Persistent-session trace](results/backline-evidence/memcpy.csv.gz)

![Persistent Steane memcpy round-trip latency and ordinary matching service times across three Linux execution paths](results/backline-evidence/cpu-latency.png)

## Running Backline on Linux

### Reproduce the beta-1 QNode study

Use the separate Python 3.12 environment in the [Linux reproduction guide](docs/backline_cpu.md#linux-reproduction). It pins Backline revision `7d9f3660f3a647e513974629209e633eeacad2a7`, PennyLane and Lightning `0.46.0b1`, and Catalyst `0.16.0b1`. The guide installs the matched packages, runs the official CPU example and verifies all eight Steane replies through the compiled path. [Pinned package list](results/backline-evidence/linux-packages.txt) · [Known-answer output](results/backline-evidence/steane.jsonl)

With that environment activated and `CATALYST_ROOT` configured as described in the guide, use Bash from the repository root.

```bash
bash scripts/build_matching.sh build/backline-matching
run_dir=$(python -m qec_routing.cli benchmark \
  --config configs/experiments/backline_cpu.json \
  --backend backline_cpu \
  --library build/backline-matching/libqec_matching.so \
  --out runs/linux-backline_cpu)
python -m qec_routing.cli analyze --run-dir "$run_dir"
python scripts/verify_results.py "$run_dir"
python -m qec_routing.cli plot --run-dir "$run_dir"
```

The Linux beta-1 ABI carries eight bytes of detector bits followed by a four-byte decoder ID. ID 0 uses the ordinary graph and ID 1 uses the correlated graph. The native responder returns the logical prediction and the executed ID. The compiled circuit checks the response through a pair of simulated readouts, including the decoder-ID echo. This legacy beta-1 path supports at most 64 detectors and one binary logical observable. `--backend native_matching` calls the same shared library directly. `--backend portable_cpu` uses Python and takes no `--library` option. [Responder source](native/backline_matching.cpp) · [Compiled dispatch](src/qec_routing/backline_cpu.py) · [Linux benchmark configuration](configs/experiments/backline_cpu.json)

### Beta-2 adapter and variable-length messages

The follow-up uses a separate six-argument callback for Catalyst beta 2. Each session loads its own detector error model and owns both matching graphs. The decoder ID arrives as a separate argument. The implementation validates the input length, detector indices, role and output capacity before returning a logical prediction and an echoed role.

The adapter passed reference checks using the actual CPU controller, coprocessor and memcpy plugins at these payload sizes:

| Surface memory | Detectors | Packed request | Frame |
| --- | ---: | ---: | --- |
| Distance 3, three rounds | 24 | 3 bytes | BL16, padded to eight bytes |
| Distance 5, five rounds | 120 | 15 bytes | BLV |
| Distance 7, seven rounds | 336 | 42 bytes | BLV |

The build was checked against Catalyst release revision `60832953` and development revision `1491c61b`. The full QNode experiment uses the matched beta-1 frontend. The newer checks call Catalyst's native runtime API directly. [Adapter](native/review/matching.cpp) · [Contract tests](native/review/check_adapter.cpp) · [Version audit](docs/review-validation.md#current-callback-and-runtime-boundaries)

### Direct calls, persistent sessions and QNode calls

The follow-up also timed the same distance-3 inputs and alternating decoder IDs through each path. There were three sessions per ABI, with seeds 1481, 1483 and 1487 and 512 shots per path.

| Path | Range of session medians |
| --- | ---: |
| Beta-1 direct callback | 3.11–3.46 µs |
| Beta-1 persistent memcpy session | 3.10–3.83 µs |
| Beta-1 compiled QNode invocation | 1.23–1.76 ms |
| Beta-2 direct callback | 2.54–3.50 µs |
| Beta-2 persistent memcpy session | 3.15–3.88 µs |

Each persistent session spans its 32-shot timing block. Warm-up calls happen outside the measurement. Each returned role, prediction and label is compared across paths. The QNode measurement includes argument handling, circuit execution and simulated readouts. These numbers describe the cost seen at the chosen API boundary. [Per-session medians and p99](review-results/matched-runtime.csv) · [Measurement code](scripts/review_runtime.py)

### Build the newer runtime example

Use x86-64 Linux and the matching Python environment described in the follow-up guide. The following Bash commands build the native example from pinned sources. Run them from the repository root.

```bash
set -eu
work=$(mktemp -d)
bash scripts/build_matching.sh "$work/matching"

git init -q "$work/catalyst"
git -C "$work/catalyst" fetch --depth 1 \
  https://github.com/PennyLaneAI/catalyst.git \
  60832953cd728876053e27671561e5d2ef493f41
git -C "$work/catalyst" checkout -q --detach FETCH_HEAD

cmake -S native/review -B "$work/build" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCATALYST_SOURCE="$work/catalyst" \
  -DMATCHING_BUILD="$work/matching"
cmake --build "$work/build" -j4
ctest --test-dir "$work/build" --output-on-failure

lib="$work/build/lib"
uv run --frozen python scripts/review_runtime.py --mode current \
  --adapter "$lib/libmatching_b2.so" \
  --runtime "$lib" \
  --timers "$lib/libreview_timers.so" \
  --shots 128 \
  --out "$work/runtime-check"
```

The last command checks both matching roles against Python reference predictions at all three distances. A successful run finishes with `status: complete` in its `metadata.json`. The old and new libraries must run in separate processes. For the native routing experiment, use `--mode native` and the held-out seeds and shot counts in the protocol. [Complete follow-up commands](docs/review-validation.md#reproduce)

## Reproducing and verifying the results

### Write a small experiment

Save the following as `runs/my-study.json`, creating `runs/` first. This example runs three policies on 1,000 surface-memory shots at two deadlines.

```json
{
  "shots": 1000,
  "warmup": 128,
  "seeds": [1709],
  "deadlines_us": [6, 15],
  "policies": ["static_fast", "static_strong", "deadline"],
  "block_shots": 64,
  "cases": [
    {
      "name": "z3-example",
      "code": "surface",
      "distance": 3,
      "rounds": 3,
      "basis": "z",
      "prior": 0.008,
      "noise": [0.008],
      "threshold": 3
    }
  ]
}
```

```sh
uv run --frozen qec-routing validate --config runs/my-study.json
uv run --frozen qec-routing benchmark --config runs/my-study.json
```

`shots` is the number of evaluation inputs per seed and case. `warmup` supplies a separate calibration stream. `prior` fixes the decoder model, while `noise` supplies the probabilities used to generate successive equal-length segments. For example, `[0.002, 0.016, 0.002]` models a burst between quieter periods. `threshold` is the count of active detectors at which the weight rule prefers the second decoder.

The runner evaluates every combination of case, seed, deadline and policy. The example produces 6,000 policy observations. `block_shots` determines how frequently execution order rotates. Both static roles and every adaptive policy replay the same evaluation inputs. Validate a new config before starting a long run. [Configuration checks](src/qec_routing/config.py)

### Choose a study

| Study | Configuration and evidence |
| --- | --- |
| Smoke checks | [Configuration](configs/experiments/smoke.json) |
| Deadline sensitivity and policy comparisons | [Configuration](configs/experiments/deadline_sweep.json) · [Archive](results/deadline_sweep) |
| Noise, distance and memory-basis scaling | [Configuration](configs/experiments/scaling.json) · [Archive](results/scaling) |
| Noise bursts and ramps | [Configuration](configs/experiments/noise_drift.json) · [Archive](results/noise_drift) |
| Steane accuracy and confidence calibration | [Configuration](configs/experiments/steane.json) · [Archive](results/steane) |
| Long-block holdout and timing-order sensitivity | [Holdout](configs/experiments/holdout.json) · [Interleaved](configs/experiments/interleaved.json) · [Main run](results/interleaved/20261209T171224Z-f03ded24) · [Additional processes](results/interleaved-repeat) |
| Linux backend comparison | [Configuration](configs/experiments/backline_cpu.json) · [Python](results/linux-portable_cpu) · [Native](results/linux-native_matching) · [Backline](results/linux-backline_cpu) |

Run the same commands as in the quick start with the selected config. Use the archived `config.json` for a particular run and read its `metadata.json` for the acquisition commit, dependency versions, platform, seeds and input checksums. The reproduction guide includes commands for the complete portable matrix and archive verification on the measured environments. [Reproduction guide](docs/reproduction.md)

### Read the archive

| File | Contents |
| --- | --- |
| `config.json` | Exact configuration bytes used by the run. |
| `metadata.json` | Source commit, tracked working-tree status at acquisition, host and dependencies, clock details, calibration information, run status and input checksums. |
| `shots.csv.gz` | One record per policy and shot, with the chosen role, prediction and label, measured time intervals, logical failure and deadline outcome. |
| `summary.csv` | Per-case, seed, policy and deadline statistics, with whole-stream and applicable segment summaries. |
| `paired.csv` | Paired wins, losses and differences against the fixed baselines. |
| `quantiles.csv`, `calibration.csv` | Latency quantiles and, where available, model-risk calibration. |
| `figures/` | Derived plots in PNG and SVG. |
| `results/tables.csv` | Aggregate results with the source run ID on every row. |

To regenerate the aggregate table from the archived per-run summaries, create the output directory if needed.

```sh
uv run --frozen python -c "from pathlib import Path; Path('runs').mkdir(exist_ok=True)"
uv run --frozen python scripts/report_tables.py --results results --out runs/reproduced-tables.csv
```

Analysis and plotting reconstruct results from the recorded observations. Independent replay also regenerates the detector and logical-observable streams, so it requires compatible Stim sampling behavior. Platform, CPU vector width and library changes can affect the byte hashes. Timing and timing-dependent choices vary between acquisitions.

### Rebuild the follow-up tables

Run the report script with the original Linux Python 3.12 environment from the runtime guide active. It checks equal input hashes and matching outputs across the measured paths, then writes the two follow-up CSV tables.

```bash
PYTHONPATH=src python scripts/report_review.py --root review-results
```

The three Python follow-up runs use the regular run format. The native and runtime records have their own columns and are read by `report_review.py`. Their metadata identifies the loaded adapter by SHA-256. The installed Python package versions describe the environment; the runtime mode identifies which native library was used.

### Tests and CI

- **Portable tests.** The 19 automated tests passed on Windows and Ubuntu. Coverage includes exhaustive repetition and Steane checks, independently generated Steane syndromes, X/Z surface-memory batch equivalence, causal routing, deadline fallback and data analysis. The GitHub workflow runs the portable suite on Windows and Ubuntu. [Tests](tests) · [Workflow](.github/workflows/cpu.yml)
- **Compiled execution.** The official CPU demo and eight Steane known-answer checks ran under Linux. A fresh package installation rebuilt the responder from source and replayed all 144 smoke observations. Native checks exercised invalid inputs, repeated setup and teardown, both decoder IDs, and concurrent calls under AddressSanitizer and UndefinedBehaviorSanitizer. [Linux verification](docs/backline_cpu.md) · [Native tests](native/tests)
- **Archived results.** Independent replay checked 55,296 Linux observations against reference predictions across the three paths. In the original archive, all 4,465,296 policy observations were checked, and all 11 committed configuration hashes match their acquisition manifests. [Replay implementation](scripts/verify_results.py) · [Acceptance criteria and evidence](REQUIREMENTS_MATRIX.md)

The optional `Backline CPU integration` workflow is available under **Actions → Backline CPU integration → Run workflow**. It builds the pinned matching library and Catalyst CPU plugins, runs the native checks, tests BL16 and BLV messages, and installs the beta-1 wheels for a compiled QNode check. The workflow passed on Ubuntu. The regular portable workflow runs on pushes and pull requests on Windows and Ubuntu. [Integration workflow](.github/workflows/backline-integration.yml) · [Successful integration run](https://github.com/prathamsingh404/backline-qec-routing/actions/runs/48521494412)

### If a run fails

- A workload digest mismatch during replay means the regenerated input bytes differ from the recorded stream. Check the run's Stim version, platform and CPU vector behavior. The summary and plotting commands read the archived records directly.
- The beta-1 adapter needs its matched Catalyst wheel. Use the dedicated Linux environment in the runtime guide when running the compiled example.
- The native driver creates a new output directory for each run. Give `--out` a fresh path when rerunning it.
- CPU numbers for `taskset` depend on the host. The follow-up used logical CPU 2 and, for runtime sessions, CPUs 2 and 4. Check the CPUs available to your process before copying those affinity settings.
- Each failed benchmark retains its configuration and a failed status in `metadata.json`. Read that error before attempting to analyze the directory.

## A small upstream contribution

The smallest candidate is the Steane CPU known-answer test. It checks every three-bit syndrome for both decoder IDs and verifies four invalid-buffer cases against the upstream function. The CMake version also checks the callback type against `TransportABI.h`. This can be reviewed independently of the routing experiments.

The PyMatching adapter is a larger candidate because it brings an extra dependency and a graph lifecycle to maintain. Its current version keeps the model in a session context and has contract tests for payload length, decoder IDs and buffer sizes. The proposal document describes the scope for a maintainer discussion. [Steane test](native/tests/check_upstream_steane.cpp) · [Matching adapter](native/review/matching.cpp) · [Contribution proposal](docs/upstream/contribution_proposal.md)

## Repository map

| Location | Purpose |
| --- | --- |
| [`src/qec_routing/`](src/qec_routing) | Workload generation, decoders, routing, benchmark driver, analysis, plotting and CLI. |
| [`native/`](native) | C++ matching responder, native transport timer, and native correctness checks. |
| [`scripts/`](scripts) | Pinned native build, runtime known-answer check, record replay and aggregate reporting. |
| [`configs/experiments/`](configs/experiments) | Versioned experiment inputs, deadlines, noise schedules and policies. |
| [`results/`](results) | Original measured records, summaries, figures and transport evidence. |
| [`review-results/`](review-results) | Held-out Python and native routing runs, matched runtime measurements, and derived comparisons. |
| [`native/review/`](native/review) | Beta-2 adapter, native routing timer, CPU runtime build and contract checks. |
| [`docs/review-validation.md`](docs/review-validation.md) | Follow-up results, ABI checks, timing boundaries and reproduction commands. |
| [`output/pdf/backline-routing-followup.pdf`](output/pdf/backline-routing-followup.pdf) | One-page technical note with the main follow-up findings. |
| [`docs/manuscript.md`](docs/manuscript.md) | Research question, experimental protocol, statistical results and interpretation. |
| [`docs/research/`](docs/research) | Upstream source audit, prior work and benchmark coverage. |
| [`docs/upstream/contribution_proposal.md`](docs/upstream/contribution_proposal.md) | Proposed upstream known-answer test and measured example, with ABI adoption notes. |
| [`PROJECT_SPEC.md`](PROJECT_SPEC.md) · [`REQUIREMENTS_MATRIX.md`](REQUIREMENTS_MATRIX.md) | Project brief and verification evidence for its requirements. |

## Limitations

- The study uses simulated errors and batch-one synchronous execution on one laptop. The reported delays are host service measurements. Physical syndrome acquisition, device feedback and queued decoder workloads require separate experiments.
- Backline measurements cover CPU memcpy. The original QNode study uses the beta-1 callback ABI; the follow-up validates beta 2 and a development Catalyst revision through the native runtime API. GPU, FPGA, RDMA and QPU execution are outside the measured scope.
- Syndrome weight is a heuristic. Only Steane has a model-based risk estimate. The follow-up tests periodic sampling to refresh old latency estimates, but the cost of those probes also falls inside the deadline.
- Host load was uncontrolled in the original Windows trials. The Linux follow-up pins CPU affinity and limits library threads, but other work can still compete for the physical core. The paired intervals quantify uncertainty within the recorded streams, and the available samples limit extreme-tail precision.
- The joint endpoint, decoder roles and deadlines should be read alongside each workload's noise model, calibration prior and timing boundary. [Full limitations](LIMITATIONS.md)

## Citation and license

When citing a measurement, include the repository, the source commit in that run's `metadata.json`, the run ID, and the configuration. Use the software citation for the implementation and the research report for experimental context. This independent repository is distributed under the Apache License 2.0. [Software citation](CITATION.cff) · [Research report](docs/manuscript.md) · [License](LICENSE)

## Checking a study before running it

Run `uv run --frozen qec-routing validate --config configs/experiments/smoke.json` from the repository root. The bundled smoke configuration should report three cases. Validation checks the case fields and input values without collecting decoder timings. If a study fails validation, compare its case keys with the smoke file and check that each share is numeric and the three shares sum to one.

Run `uv run --frozen pytest -q tests/test_config_contract.py` to check malformed inputs and confirm that changing the input lists after parsing cannot silently change the study.

## Checking a completed smoke run

After a benchmark, run `qec-routing analyze --run-dir RUN_DIR` and `python scripts/verify_results.py RUN_DIR` on the same directory. The smoke study produced 36 summary rows and the independent replay checked 3,600 policy-shot records. These counts check completeness. They do not establish a routing advantage.
