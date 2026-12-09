# Backline QEC Routing

When a decoder has a deadline, how often does switching produce a correct logical result in time? This independent research repository compares decoder choices on identical simulated syndromes and charges for the routing decision itself. The same surface-memory inputs also run through a compiled Backline CPU circuit, allowing a direct comparison with portable Python and native C++ decoding.

**On the measured laptop, ordinary PyMatching had the highest timely success of the six policies in the counterbalanced distance-5 experiment.** At a 15 µs classical service budget, deadline routing improved timely success over always using correlated matching, but lost 13.52 percentage points against ordinary matching. Correlated matching gave the lowest logical error rate. Each policy processed the same 100,000 simulated Z-memory shots, with 128-shot timing blocks rotated across policies.

| Measured CPU path | Logical failures | Deadline misses | Correct and on time | Median | p99 |
|---|---:|---:|---:|---:|---:|
| Ordinary matching | 4,971 | 58.45% | 41.01% | 16.4 µs | 65.9 µs |
| Correlated matching | 4,097 | 93.73% | 6.26% | 29.4 µs | 121.2 µs |
| Deadline routing | 4,856 | 72.22% | 27.49% | 18.8 µs | 93.7 µs |

The time boundary starts with a prepared syndrome and ends with a usable logical prediction and updated policy state. The measurements contain Python dispatch, feature extraction, routing and synchronous decode. Repeated trials, tails, noise drift, ablations and uncertainty are in the [research report](docs/manuscript.md) and [measured tables](results/tables.csv).

![Deadline sweep for distance-5 Z memory, showing timing and accuracy for all seven policies](results/deadline_sweep/20261209T170523Z-e2b1cb22/figures/case-1.png)

The figure uses the first three seeds, 10,000 shots per seed. Its deadline-panel bars span the observed seed range. The table uses the separate, larger counterbalanced run.

## Run on a CPU

```sh
uv sync --python 3.11 --frozen --extra test
uv run --frozen pytest -q
uv run --frozen qec-routing doctor
uv run --frozen qec-routing benchmark --config configs/experiments/smoke.json
```

The benchmark prints its new run directory. Supply that path to `qec-routing analyze --run-dir PATH`, then `qec-routing plot --run-dir PATH`. Configuration validation is also available through `qec-routing validate --config FILE`. See [reproduction commands](docs/reproduction.md) for the study matrix, C++ check and figure regeneration.

## What ran

- Three-bit repetition validates bit order and logical scoring. Steane compares independent CSS lookup with an exact joint logical-class lookup. Rotated surface memory uses Stim and ordinary/correlated PyMatching at distances 3, 5 and 7. Both X and Z memory are supported.
- Static, randomized, weight, paid escalation, deadline, drift and Steane model-risk policies share prepared decoders. An ablation freezes latency estimates and another removes the weight feature. The runner stores every shot, the unchanged configuration, runtime metadata, seeds and an input checksum.
- A compiled Backline CPU QNode now dispatches ordinary and correlated PyMatching through a native callback. Linux replay verified all 55,296 observations across three execution paths. At distance 3 and a 3 ms deadline the QNode returned timely correct results on 86.10% of shots with ordinary matching and 85.58% with deadline routing. [Runtime study and reproduction](docs/backline_cpu.md) · [Source audit](docs/research/backline_architecture.md)

## Repository guide

[Architecture, timing and schema](docs/architecture.md) · [Research report](docs/manuscript.md) · [Limitations](LIMITATIONS.md) · [Requirements and evidence](REQUIREMENTS_MATRIX.md) · [Local upstream proposal](docs/upstream/contribution_proposal.md)

Cite the source revision and measured run ID alongside [the software citation](CITATION.cff). The project uses [Apache-2.0](LICENSE).
