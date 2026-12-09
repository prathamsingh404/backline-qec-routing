# Portable decoder and policy interfaces

The portable interface described here also drives the Linux surface-memory comparison. In that study each selected decode packs the syndrome and calls either the native matching responder directly or a compiled Backline QNode using CPU memcpy. The measured service interval includes the selected call and the return of its logical result. The [Linux runtime study](backline_cpu.md) describes the frame, decoder IDs, timing boundaries and validated circuit.

The experiment prepares two callables per code, an observable weight function and an optional model-based risk lookup. Each decoder accepts one syndrome and returns a logical class as an integer. There is one synchronous CPU available. The prepared object owns the tables or graph for the entire trial. Exceptions fail the run and preserve its partial data and failed status. Analysis accepts complete runs only.

**Repetition.** Three independent bit faults represent an encoded bit with perfect parity checks. Syndrome bit 0 is the parity of qubits 0 and 1, bit 1 the parity of qubits 1 and 2. The target is whether a reference qubit (0) flipped. The minimum-weight recovery fails exactly when at least two bits flipped. The second role intentionally uses the same lookup as an equality control.

**Steane.** The two check matrices have binary columns 1 through 7. A single Pauli draw on each qubit is I, X, Y or Z with probabilities 1−p, p·sX, p·sY and p·sZ. Equal shares give depolarizing noise. Syndrome s packs the three checks triggered by X components into its upper three bits and those triggered by Z components into its lower three. Logical class is parity(X) + 2·parity(Z), given transversal Z and X representatives. For a fixed syndrome, two errors with equal parities differ by a stabilizer. An error in either logical component counts as one shot failure. The independent CSS rule corrects the unique single-qubit column in each nonzero sector. The joint rule sums the probability of each of the 64×4 syndrome/class combinations over seven qubits, then selects the modal class given the syndrome. Both tables are built at initialization. Conditional CSS failure risk is exact under the assumed code-capacity prior. A separate Stim encoded state verifies every single-qubit syndrome. [Steane code](https://errorcorrectionzoo.org/c/steane)

**Surface memory.** Stim's rotated X or Z memory circuit returns detection events and a single, separate logical flip. Each generation segment sets the after-Clifford and before-round-data depolarizing parameters, the reset error and the measurement flip to p. Here p is a circuit noise parameter repeated at several locations. It is a different experiment from a per-qubit Steane Pauli draw. Two PyMatching graphs use a decomposed detector error model built at the fixed calibration prior. One applies ordinary matching, the other enables correlations at graph construction and at decode. They predict the same observable. Each evaluation input is the complete shot of distance-dependent length. There is no division by rounds in the reported LER. [Stim](https://github.com/quantumlib/Stim) · [PyMatching](https://github.com/oscarhiggott/PyMatching/tree/6f63b2b9474ba0fa7e511fe52bffdce858a06984)

## Routing and deadlines

All policies receive a syndrome. Only the evaluator accesses its label and the active simulator probability. Static baselines directly call their prepared decoder. The syndrome rule selects strong for weight ≥ the configured threshold. The two-pass rule always pays for the fast decode, then applies that same ambiguity criterion to escalate. Random routing uses the weight rule's strong fraction on the calibration sample. Drift lowers the threshold by one when the recent EWMA of observed weight exceeds its calibration mean by one.

The deadline rule prefers the weight-selected decoder. Let E be elapsed time, R the estimated remaining policy/bookkeeping overhead and L[j] the estimated decoder service time. Decoder j is eligible if E + R + L[j] ≤ D. If the preferred one exceeds the budget, use the other if feasible. If neither fits, record a fallback and select the lower estimated latency. Every shot runs to completion. This is a constrained heuristic. It has no queue, cancellation or hardware-availability predictor.

Calibration uses separate pseudorandom streams and alternates decoder timing order. R comes from replaying the decision path on calibration inputs. L starts at the decoder median, then an EWMA updates only the selected decoder (gain 0.1). An unselected estimate can grow stale. The fixed variant removes this update. The no-weight ablation prefers strong whenever it fits. The confidence variant uses conditional CSS risk in place of weight, with the same budget gate. Surface matching exposes no calibrated probability in this implementation.

## Timing

The start timestamp follows arrival of an already generated syndrome and entry into Router.run. The end follows extraction, decision, synchronous decode, production of the integer logical result and the policy history update. The result is available at that point. All policy variants use the same clock boundaries; even a static choice pays the shared Python dispatch and timestamps. Timer pair cost is measured separately and retained in metadata. Feature and policy intervals include timer and branch overhead. Decode includes both passes when escalating. The first-pass timer is nested. Only feature + policy + decode + update partition total.

Workload sampling, graph/table construction, controller I/O, outer Python call overhead, logging and the logical comparison are outside this local service budget. No transport or waiting queue exists in this backend. Effective service throughput is 1 / mean measured service time for serial batch-one calls. File-generation throughput, batch decode throughput and QEC cycle times require different experiments. Setup and first-call clocks are recorded separately from steady-state service.

## Results schema (version 1)

| File / fields | Meaning |
|---|---|
| config.json | Byte-for-byte study configuration and complete equal-length chronological noise schedule |
| metadata.json | UTC run ID/time, git revision and tracked status, SHA-256 of config, platform and packages, decoder order, setup and calibration timings, initial estimates, sample checksum, policy order and run status |
| shots.csv.gz: case, seed, deadline_ns, policy, shot, segment | Together with the run ID these identify one observation. All policies replay identical input and label arrays. A segment is an evaluation annotation. |
| strong, escalated, fallback | Final decoder role, two-pass escalation, predicted infeasibility of both choices |
| weight, fast_risk | Observable difficulty or prior-conditional risk, populated only if used |
| predicted_decode_ns, predicted_total_ns | Pre-decode estimate for the selected decoder and predicted completion including elapsed and reserve |
| feature_ns, policy_ns, first_decode_ns, decode_ns, update_ns, total_ns | Host clock intervals in nanoseconds. Empty first-decode means a single pass. |
| prediction, actual, logical_failure, miss | Logical class produced, ground truth, inequality indicator and strict total_ns > deadline_ns |
| summary.csv | Per seed/condition and noise segment, plus a whole-stream row. Rates in [0,1], latency in µs. Timely success counts the intersection of correct and on-time. Its complement is the study-defined operational failure. |
| paired.csv | Shotwise wins/losses and absolute differences against each fixed baseline. Positive delta_timely favors the named policy. |
| calibration.csv, quantiles.csv | Risk-bin observed frequency and Brier score when available; empirical latency quantiles for plotting |
| figures | PNG and SVG with policy color mapping. Quantile figures average per-seed quantiles. Error bars on deadline panels span the seed range. The dashed frontier uses only measured policy points. |

Missing fields are blank. Completed files contain successful decoder calls. Exceptions leave the run marked failed. There are no fabricated zero-duration transfers, GPU times or power readings.
