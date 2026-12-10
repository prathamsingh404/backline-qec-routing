# Backline QEC Routing

**A reproducible CPU study of deadline-aware decoder selection for quantum error correction.** The repository compares fixed and adaptive decoding policies on identical simulated syndromes. It measures whether each policy returns a correct logical prediction before the deadline, including the time it spends choosing a decoder.

In the main distance-5 surface-code comparison at a **15 µs classical service deadline**, ordinary PyMatching succeeded on time on **41.011%** of shots, deadline-aware routing on **27.494%**, and correlated PyMatching on **6.257%**. Correlated matching had the lowest logical error rate. The project also runs both matching modes through a compiled **PennyLane Backline CPU** placement. The original archive contains **4,465,296 policy observations across 11 runs**, plus a separate measured transport trace. [Research report](docs/manuscript.md) · [Aggregate results](results/tables.csv) · [Backline reproduction](docs/backline_cpu.md)

A [follow-up study](docs/review-validation.md) tested two alternative latency predictors and a native C++ router on fresh held-out inputs. At 15 µs, native ordinary matching returned 92.12% of results correctly and on time; native routing reached 88.88%. The study includes matching over variable-length Catalyst CPU messages and compares direct calls, persistent sessions and compiled QNode invocations on identical inputs.

## Contents

- [Research question](#research-question)
- [Quick start](#quick-start)
- [How it works](#how-it-works)
- [Workloads and decoders](#workloads-and-decoders)
- [Routing policies](#routing-policies)
- [Experimental design and metrics](#experimental-design-and-metrics)
- [Measured results](#measured-results)
- [Running Backline on Linux](#running-backline-on-linux)
- [Reproducing and verifying the results](#reproducing-and-verifying-the-results)
- [Repository map](#repository-map)
- [Limitations](#limitations)
- [Citation and license](#citation-and-license)

## Research question

**Can a policy choose a QEC decoder from the observed syndrome and recent decoder timings, then deliver more correct logical predictions on time than either fixed decoder?** Decoders can trade lower logical error rates for longer or more variable execution times. At a tight service deadline, a method with a better logical error rate can therefore deliver fewer usable results. Policy overhead matters because feature extraction, choice, and state updates consume the same time budget as decoding.

Backline supplies compilation, placement, transport and coprocessor execution. Existing Backline work measures latency for fixed placements and includes a hierarchical Ising-plus-PyMatching example. Decoder-switching research already investigates combining weak and strong decoders. This repository evaluates the narrower question of **paired, per-shot timely logical success** for explicit policies, charging their measured decision cost and retaining the outcomes and latencies needed to audit the comparison. The research gap is scoped to the inspected sources and revisions. [Source inventory](docs/research/source_inventory.md) · [Benchmark coverage](docs/research/benchmark_coverage_matrix.md) · [Related work](docs/research/related_work.md) · [Gap analysis](docs/research/gap_analysis.md)

## Quick start

### Requirements

| Route | Requirements | Verified environment |
| --- | --- | --- |
| Portable benchmark | Git, `uv`, and an ordinary CPU. Use the Python 3.11 environment in `uv.lock`. | Tests ran on Windows and Ubuntu under WSL2. The archived main portable experiments used Windows, CPython 3.11.16, Stim 1.16.0 and PyMatching 2.4.0. |
| Compiled Backline and native callback | x86-64 Linux, Python 3.12 with `venv`, Git, GCC with C++20 support, Clang, LLD, CMake, Ninja, and Linux BLAS/OpenMP libraries. Use the separate pinned beta-1 environment. | Ubuntu 24.04 under WSL2 with CPython 3.12.3 on an AMD Ryzen 7 260. |

Install `uv` using the [official installation guide](https://docs.astral.sh/uv/getting-started/installation/). These commands work in PowerShell and Bash and run the portable path.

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

The portable backend calls Python-facing implementations. The Linux study adds a direct C++ matching callback and a compiled Backline QNode using the same C++ responder. All three accept a prepared syndrome and return a logical prediction. [Architecture and timing boundaries](docs/architecture.md) · [Backline execution path](docs/research/backline_architecture.md)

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
| `drift` | Lowers the weight threshold when recent observed syndrome weight rises above its calibration reference. |

For the deadline policies, projected completion includes elapsed work, the estimated remaining policy cost and the estimated selected decode cost. When the preferred role exceeds the remaining budget, the policy checks the alternative. If neither is projected to fit, it records a fallback and runs the role with the lower estimate. The selected decoder runs to completion. [Policy implementation](src/qec_routing/routing.py) · [Decision and calibration details](docs/architecture.md#routing-and-deadlines)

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

## Reproducing and verifying the results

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

### Verification evidence

- **Portable tests.** The 18 automated tests passed on Windows and Ubuntu. Coverage includes exhaustive repetition and Steane checks, independently generated Steane syndromes, X/Z surface-memory batch equivalence, causal routing, deadline fallback and data analysis. The GitHub workflow runs the portable suite on Windows and Ubuntu. [Tests](tests) · [Workflow](.github/workflows/cpu.yml)
- **Compiled execution.** The official CPU demo and eight Steane known-answer checks ran under Linux. A fresh package installation rebuilt the responder from source and replayed all 144 smoke observations. Native checks exercised invalid inputs, repeated setup and teardown, both decoder IDs, and concurrent calls under AddressSanitizer and UndefinedBehaviorSanitizer. [Linux verification](docs/backline_cpu.md) · [Native tests](native/tests)
- **Archived results.** Independent replay checked 55,296 Linux observations against reference predictions across the three paths. Across the complete archive, all 4,465,296 policy observations were checked, and all 11 committed configuration hashes match their acquisition manifests. [Replay implementation](scripts/verify_results.py) · [Acceptance criteria and evidence](REQUIREMENTS_MATRIX.md)

## Repository map

| Location | Purpose |
| --- | --- |
| [`src/qec_routing/`](src/qec_routing) | Workload generation, decoders, routing, benchmark driver, analysis, plotting and CLI. |
| [`native/`](native) | C++ matching responder, native transport timer, and native correctness checks. |
| [`scripts/`](scripts) | Pinned native build, runtime known-answer check, record replay and aggregate reporting. |
| [`configs/experiments/`](configs/experiments) | Versioned experiment inputs, deadlines, noise schedules and policies. |
| [`results/`](results) | Raw measured records, summaries, figures and transport evidence. |
| [`docs/manuscript.md`](docs/manuscript.md) | Research question, experimental protocol, statistical results and interpretation. |
| [`docs/research/`](docs/research) | Upstream source audit, prior work and benchmark coverage. |
| [`docs/upstream/contribution_proposal.md`](docs/upstream/contribution_proposal.md) | Proposed upstream known-answer test and measured example, with ABI adoption notes. |
| [`PROJECT_SPEC.md`](PROJECT_SPEC.md) · [`REQUIREMENTS_MATRIX.md`](REQUIREMENTS_MATRIX.md) | Project brief and verification evidence for its requirements. |

## Limitations

- The study uses simulated errors and batch-one synchronous execution on one laptop. The reported delays are host service measurements. Physical syndrome acquisition, device feedback and queued decoder workloads require separate experiments.
- Backline measurements cover CPU memcpy. The original QNode study uses the beta-1 callback ABI; the follow-up validates beta 2 and a development Catalyst revision through the native runtime API. GPU, FPGA, RDMA and QPU execution are outside the measured scope.
- Syndrome weight is a heuristic. Only the Steane workload provides prior-conditional model risk. The online latency estimator learns from selected paths and can carry stale estimates for less-used decoders.
- Host load was uncontrolled. The repeated Windows processes show variation in absolute timely-success rates. The paired intervals quantify uncertainty within the recorded streams, and the available samples limit extreme-tail precision.
- The joint endpoint, decoder roles and deadlines should be read alongside each workload's noise model, calibration prior and timing boundary. [Full limitations](LIMITATIONS.md)

## Citation and license

When citing a measurement, include the repository, the source commit in that run's `metadata.json`, the run ID, and the configuration. Use the software citation for the implementation and the research report for experimental context. This independent repository is distributed under the Apache License 2.0. [Software citation](CITATION.cff) · [Research report](docs/manuscript.md) · [License](LICENSE)
