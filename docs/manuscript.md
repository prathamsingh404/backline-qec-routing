# Deadline-aware decoder selection on a CPU reference backend for Backline QEC workflows

**Research manuscript draft and final implementation report · 9 December 2026**

## Abstract

A correct logical prediction can arrive too late for its consumer. We measured both failure modes in a paired CPU study of Steane and rotated surface-code decoding. A router observed syndrome weight, a calibrated latency estimate and recent completion costs. In a counterbalanced distance-5 Z-memory experiment with a 15 µs budget, it returned the correct result in time on 27.494% of 100,000 simulated shots. Ordinary matching reached 41.011% and correlated matching reached 6.257%. For Steane, the stronger rule could be precomputed into a lookup table, removing the assumed runtime advantage of switching. A follow-up Linux CPU study verified dispatch through a compiled Backline QNode and measured persistent-session transport separately.

## Research question and prior work

Can an observable per-shot choice improve timely logical success over both fixed choices after paying feature extraction and decision costs? The Backline paper measures fixed hardware paths using a controller clock. The official Ising example compares hierarchical decoding with direct matching and separately measures inference. Decoder Switching already proposes weak-to-strong escalation. The question here concerns the joint distribution of errors and deadline misses under competing policies on the same syndromes. The inspected sources support this narrower question without establishing a field-wide priority claim. [Backline paper, §V and Appendix A](https://arxiv.org/html/2609.09270v1) · [Ising example](https://www.pennylane.ai/demos/backline-ising-decoders) · [Decoder Switching](https://arxiv.org/abs/2510.25222) · [Benchmark coverage](research/benchmark_coverage_matrix.md)

## Engineering and experimental setup

The runner prepares decoder tables or matching graphs at a fixed prior, samples a complete input stream and replays it under each policy. Ground truth is kept outside the policy. Steane uses independent Pauli draws on seven data qubits with perfect checks and a two-bit joint logical label. The surface workload uses four circuit fault parameters set to p and an independently returned Stim memory observable. Ordinary and correlated PyMatching share the same calibration circuit. Repetition is an analytical validation workload. The measured processor was an AMD Ryzen 7 260. All decoder service measurements use synchronous CPU calls and perf_counter_ns. The observed median cost of a back-to-back clock pair was 100 ns in all six archived runs. [Architecture and schema](architecture.md) · [Pinned dependencies](../uv.lock)

The primary endpoint is P(correct and total service time ≤ D). Logical failure is ordinary shotwise label mismatch. Operational failure is the union of logical failure and lateness. A late, incorrect result contributes once to this union. Separate counters preserve both causes. In the portable experiments, queueing, simulator capture, transport and physical feedback are outside the budget. The study fixed the estimators and thresholds before the three-seed sweeps. Each cell used 256 separate calibration shots. The initial trials use seeds 101, 211 and 307 with 10,000 evaluation shots each and a shuffled order of whole policy blocks. We then evaluated the central condition with 100,000 new shots at seed 809 and repeated that same stream with short counterbalanced blocks. These two follow-ups address tail resolution and order sensitivity. Their matching input digests are in metadata. The six studies contain 3,210,000 policy-shot observations. Many observations deliberately reuse a quantum sample.

Stationary memoryless-policy LERs include Wilson 95% intervals. Per-seed descriptive latency quantiles are reported separately; the cross-seed summary averages the per-seed quantiles. Paired timely-success intervals resample aligned contiguous 100-shot blocks 1,000 times on stationary streams. They describe within-record uncertainty. Seed ranges and timing-order sensitivity expose additional variability. Changing-noise streams are summarized by phase. See [reproduction](reproduction.md) and the full [results table](../results/tables.csv).

## Surface-memory results

At d=5, five rounds, Z memory and p=0.008, the 15 µs three-seed sweep produced the following results. Each row uses 30,000 policy observations.

| Path | Logical failures | LER | Missed deadline | Timely logical success | Mean of seed p99 |
|---|---:|---:|---:|---:|---:|
| Ordinary matching | 1,475 | 4.92% | 59.77% | 39.74% | 58.0 µs |
| Correlated matching | 1,242 | 4.14% | 94.62% | 5.37% | 105.9 µs |
| Online deadline router | 1,460 | 4.87% | 75.45% | 24.34% | 82.0 µs |

At 6 µs none of these three paths returned a timely result in the sweep. At 40 µs their timely-success rates were 92.94%, 76.31% and 89.33%, respectively. The deadline router improved on always using correlated matching at the two larger budgets. Ordinary matching remained the better fixed choice for timely success. The routing decision also depends on machine state: at 15 µs the ordinary-matching timely fraction ranged from 26.16% to 47.18% across the three seeds. [Original sweep](../results/deadline_sweep/20261209T170523Z-e2b1cb22/summary.csv)

### Timing-order sensitivity and ablations

In the long-block holdout, the fixed-estimate policy chose ordinary matching on every shot yet achieved 31.804% timely success compared with 23.538% for the static ordinary-matching block. Both produced exactly 4,971 logical failures. This apparent advantage cannot be attributed to decoder selection. We rotated the six policies through blocks of 128 shots, retaining their separate causal histories. Each full cycle placed every policy once in every position. The static-faster ordering then returned, and the following estimates use that repeat.

| Path on the 100,000-shot repeat | LER | Missed deadline | Timely success | Median | p99 | p99.9 |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary matching | 4.971% | 58.447% | 41.011% | 16.4 µs | 65.9 µs | 195.2 µs |
| Correlated matching | 4.097% | 93.734% | 6.257% | 29.4 µs | 121.2 µs | 351.4 µs |
| Weight alone | 4.115% | 83.724% | 16.200% | 29.5 µs | 124.6 µs | 356.7 µs |
| Weight + online deadline | 4.856% | 72.219% | 27.494% | 18.8 µs | 93.7 µs | 275.9 µs |
| Frozen latency estimate | 4.971% | 67.427% | 32.230% | 17.7 µs | 76.2 µs | 236.1 µs |
| Online deadline without weight | 4.667% | 80.336% | 19.490% | 22.0 µs | 102.1 µs | 285.8 µs |

Ordinary matching's LER interval was 4.838–5.107%, and correlated matching's was 3.976–4.222%. For online deadline routing, the paired change in timely success was −13.52 percentage points against ordinary matching (95% block interval −14.71 to −12.38) and +21.24 points against correlated matching (+20.21 to +22.18). The router spent a mean of 1.30 µs extracting the feature and 1.24 µs making its decision, selected correlated matching on approximately 11% of shots, and had 7.49 µs mean absolute decode-time prediction error. Both paths were predicted infeasible on approximately 94% of shots. This is a substantial error scale at a 15 µs budget. A fixed estimate sent every shot down the ordinary path; extra routing machinery then cost timely completions. The no-weight control used the stronger path more often and produced fewer logical failures than the online weight rule, at greater service cost. [Long-block holdout](../results/holdout/20261209T170944Z-a3e99b93/summary.csv) · [Rotated blocks](../results/interleaved/20261209T171224Z-f03ded24/summary.csv) · [Paired intervals](../results/interleaved/20261209T171224Z-f03ded24/paired.csv)

### Noise, distance and code dependence

Holding the d=5 Z-memory calibration prior at 0.008 and raising evaluation p from 0.002 to 0.016 raised ordinary matching LER from approximately 0.11% to 21.18%. With evaluation p fixed at 0.008, ordinary matching's mean per-seed p99 increased from 39.0 µs at d=3 to 132.1 µs at d=7. In the d=3 burst and d=5 ramp studies, calibration stayed at 0.002. The drift rule achieved 65.11% and 39.31% timely success, respectively. Ordinary matching reached 84.90% and 52.64% on those same streams. Phase-specific rows preserve the performance during the high-noise segment and after recovery. These observations concern drift between shots. [Distance and noise measurements](../results/scaling/20261209T170607Z-0429d557/summary.csv) · [Drift measurements](../results/noise_drift/20261209T170646Z-56715705/summary.csv)

For Steane at p=0.08 with conditional X/Y/Z shares 0.15/0.80/0.05, independent CSS had 2,851 failures in 30,000 shots (9.50%, 95% Wilson interval 9.18–9.84%). The joint lookup had 2,276 (7.59%, 7.29–7.89%). At 5 µs, timely success was 90.09% for CSS, 92.01% for joint lookup and 90.56% for the online deadline rule. Precomputing the joint posterior makes the expensive part a one-time setup cost. The measured accuracy improvement therefore gave little reason to route around the joint table. [Steane results](../results/steane/20261209T170709Z-4fc6c195/summary.csv) · [Conditional risk calibration](../results/steane/20261209T170709Z-4fc6c195/calibration.csv)

## Interpretation and limitations

The data support the hypothesis that the logical-error ranking can differ from the timely-success ranking. They also show that switching can recover time relative to unconditional correlated matching. They provide no evidence that this online rule beats both static decoders in the central counterbalanced trial. The latency estimates combine shots of different complexity, only update the chosen decoder and cannot foresee OS scheduling. The improvement of weight selection over indiscriminate strong selection in one ablation does not establish an optimal threshold. The larger run's tail estimates still describe one desktop workload.

A follow-up ran both matching modes through the compiled Linux Backline memcpy placement. On three seeds of distance-3 surface memory at a 3 ms budget, ordinary, correlated and routed timely success were 86.10%, 85.71% and 85.58%. All 55,296 Linux policy observations were replayed. The application-visible QNode and persistent native session have distinct timing boundaries. [Setup, measurements, transport breakdown and figure](backline_cpu.md) · [Limitations](../LIMITATIONS.md)

## Independent Windows process repetitions

Two additional processes replayed the 100,000-shot, 128-shot-block design with seeds 811 and 821. Timely success for ordinary matching, deadline routing and correlated matching was 26.208%, 11.609% and 3.401% at seed 811, and 16.000%, 4.938% and 1.762% at seed 821. The same three-way ordering occurred for seed 809 (41.011%, 27.494%, 6.257%). The sizes of the differences varied considerably. These are successive processes on one laptop with uncontrolled background load, including other development work. They establish repeatability of this ordering in the sampled sessions. [Run archives](../results/interleaved-repeat)

## Reproducibility appendix

Every archived run includes compressed shot records, configuration bytes, source revision, calibration summaries, workload checksums, dependency and hardware metadata, and derived tables. The plotting command regenerates figures from those tables. Run IDs are embedded in the linked paths above. Tests cover all repetition error patterns, Steane single-qubit faults on an independently encoded Stim state, all 16,384 Steane Pauli patterns, X/Z surface-memory batch equivalence, policy causality, infeasible budgets, escalation timing, configuration errors, data serialization and paired analysis. The [reproduction guide](reproduction.md) contains exact commands, including the native responder test. The [requirements matrix](../REQUIREMENTS_MATRIX.md) links the portable and Backline CPU acceptance criteria to their verification evidence.
