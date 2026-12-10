# Review checkpoints

Checkpoint: Source audit and environment
Date: 2026-12-09
Current phase: 0–1
Current commit: initial checkout (empty main)

Completed requirements: pinned source audit, independent novelty check and platform diagnostics.
Files created or modified: PROJECT_SPEC.md, project instructions, research documents, plan and decisions.
Tests executed: checked Git refs, release assets, CPU/GPU inventory, WSL startup and beta package resolution.
Observed results: source inspection supports the portable paired study. Linux execution blocked before startup.
Research sources consulted: source_inventory.md and related_work.md.
Assumptions introduced: single host, synchronous CPU dispatch.
Assumptions verified: upstream already measures fixed responders and offers decoder registration.
Unverified assumptions: working version combination for a local compiled QNode.
Problems identified: unavailable WSL disk and no matching native wheel.
Problems corrected: isolated portable results from the Linux integration claim.
Remaining blockers: Linux runtime reproduction.
Original specification alignment: Phase 0 precedes implementation.
Next implementation tasks: validate the three code families and prepared decoder contracts.

Checkpoint: Portable correctness
Date: 2026-12-09
Current phase: 2–3
Current commit: ae2c16e (parent)

Completed requirements: repetition validation, Steane CSS and joint decoding, both surface memory bases.
Files created or modified: pyproject.toml, uv.lock, workloads.py, test_workloads.py.
Tests executed: uv sync --frozen --extra test and python -m pytest -q.
Observed results: five passing tests, including all 16,384 Steane Pauli patterns and both modes of batched reference matching.
Research sources consulted: PyMatching documentation, Stim API and Error Correction Zoo Steane stabilizers.
Assumptions introduced: perfect Steane checks, independent per-qubit draws, four circuit fault knobs sharing p for surface memory.
Assumptions verified: parity labels distinguish degenerate logical classes; Stim emits one observable in each memory basis.
Unverified assumptions: speed advantage of either table.
Problems identified: ties between equiprobable Steane logical classes.
Problems corrected: prefer the CSS choice on a numerical tie.
Remaining blockers: Linux dispatch.
Original specification alignment: correctness precedes timings and policy sweeps.
Next implementation tasks: calibrate, measure and compare paired policies.

Checkpoint: Instrumented policy pilot and integration review
Date: 2026-12-09
Current phase: 4–6
Current commit: d3f78d9 (parent)

Completed requirements: two static baselines, paid escalation, randomized, weight, deadline, calibrated Steane risk and history-based drift policies; cold and steady-state clocks; paired storage and analysis. Prepared an opt-in Linux responder verification script.
Files created or modified: configs/experiments, routing.py, config.py, experiment.py, analysis.py, cli.py, verify_backline.py, test_experiment.py and CPU CI.
Tests executed: paired 200-shot smoke experiment and analysis; 15 tests passed after instrumentation review.
Observed results: pilot static Steane lookup path had sub-microsecond median in this run. Surface decoder medians were around 10–15 microseconds. Deadlines for the larger study were fixed from these scale estimates before evaluation.
Research sources consulted: upstream Steane LUT, callback, placement and explicit decode sources.
Assumptions introduced: classical receipt-to-prediction budget, serial single-shot service, equal-length noise segments, 0.1 EWMA gain, 256 warm-up shots for final evaluation.
Assumptions verified: labels are passed only to the recorder; phase intervals partition total service time; both decoders are charged during escalation.
Unverified assumptions: the prepared optional QNode check on Linux and benefit of deadline selection.
Problems identified: decision and bookkeeping after budget inspection consume time.
Problems corrected: estimated a post-decision reserve from held-out warm-up and exposed predicted completion separately from observed misses.
Remaining blockers: actual Backline execution and runtime overhead.
Original specification alignment: no simulated transport or hidden noise in the portable policy.
Next implementation tasks: run all predeclared seeds, plot and interpret the full matrix.

Checkpoint: Prespecified evaluation, follow-up design and ABI review
Date: 2026-12-09
Current phase: 7–8
Current commit: be9d6f5 (parent)

Completed requirements: four configured studies across three seeds; measured deadline, stationary noise, drift, scaling, calibration and policy ablations.
Files created or modified: results, plots.py, additional holdout configuration, native/tests/check_upstream_steane.cpp and optional Linux verification.
Tests executed: four benchmark/analyze commands, native MinGW build of the official callback, independent Stim stabilizer-state test; 16 Python tests passed.
Observed results: at 15 microseconds ordinary matching had the highest timely success among the two fixed policies and the deadline policy in the distance-five Z sweep.
Research sources consulted: Catalyst v0.16.0b2 Steane callback and PyMatching 2.4.0 wheel contents.
Assumptions introduced: post-hoc tail follow-up with a new seed, 100,000 shots and a no-weight ablation at the middle budget, fixed before running it.
Assumptions verified: reference callback returns the expected physical index on 16 calls and rejects four invalid buffer cases.
Unverified assumptions: portability of measured crossover budgets.
Problems identified: dropouts or duplicated policy groups could evade row-count-only analysis.
Problems corrected: validate configuration digest and complete expected group identities on analysis.
Remaining blockers: Linux runtime and hardware placements.
Original specification alignment: no portable measurement is labeled a Backline timing.
Next implementation tasks: collect held-out tail measurements and finish evidence-linked report.

Checkpoint: Counterbalanced sensitivity, independent replay and clean-checkout reproduction
Date: 2026-12-09
Current phase: 8–9, final local review
Current commit: 434b15b (archived evidence and report)

Completed requirements: six CPU studies, 18 measured figures in PNG/SVG, manuscript and upstream proposal, independent raw-record verification, installation and smoke reproduction.
Files created or modified: results, scripts/verify_results.py, scripts/report_tables.py, README.md, docs/manuscript.md, docs/reproduction.md, docs/architecture.md, LIMITATIONS.md and REQUIREMENTS_MATRIX.md.
Tests executed: uv sync from lock, all 18 pytest cases in the workspace and a fresh local clone, smoke benchmark/analyze/plot, native C++ responder checks, full archived replay and reanalysis of the 100,000-shot interleaved run from the clone.
Observed results: all 3,210,000 policy-shot records passed input checksum, fresh decoder prediction, label, latency-sum, deadline and aggregate checks. The separate smoke run added 3,600 verified records. At 15 microseconds, counterbalanced timely success was 41.011% ordinary, 27.494% online deadline and 6.257% correlated matching.
Research sources consulted: source inventory, pinned Stim/PyMatching API, direct Catalyst responder and the six archived measurement manifests.
Assumptions introduced: a follow-up rotates six policies through blocks of 128 after a long-block timing anomaly. All benchmark streams remained single-shot and serial. Apache-2.0 selected for the independent project.
Assumptions verified: the two larger runs have identical input hashes. The timing advantage of the fixed policy that always chose ordinary matching disappeared under rotation.
Unverified assumptions: generalization to other host loads, native dispatch, nonzero transport cost and a live feedback loop.
Problems identified: whole-policy timing blocks can yield an apparent improvement even when two policies make identical decoder choices.
Problems corrected: retained that counterexample, implemented counterbalanced replay, checked both run archives and separated the follow-up from prespecified results.
Remaining blockers: Linux Backline demo/QNode execution, PyMatching coprocessor integration and heterogeneous hardware measurements.
Original specification alignment: portable scientific claims are scoped to actual measurements; blocked integration criteria are explicitly marked.
Next implementation tasks: Linux verification of the prepared known-answer check when a supported environment becomes available.

## Linux CPU integration and final reproduction

Date: 2026-12-09

Acquisition commit: `87802c18fe85e1144f2044043f18e3d896c84d3a`. The three Linux run manifests record clean source trees.

Completed requirements: actual Backline CPU execution, two native matching modes, a paired three-backend comparison, measured transport calls, repeated Windows processes, archived results and reproduction instructions.

Files and research sources: [Linux implementation and tagged upstream dependencies](docs/backline_cpu.md), [experimental report](docs/manuscript.md), [evidence matrix](REQUIREMENTS_MATRIX.md) and [proposal](docs/upstream/contribution_proposal.md).

Tests executed: Linux official demo and eight Steane known answers, C++ lifecycle and concurrent decode tests with address and undefined-behavior sanitizers, Windows and Linux pytest, independent clean Linux dependency install and source build, compiled QNode smoke and reference replay. Each of the two Windows repeats passed all 600,000 record checks.

Observed results: reference replay passed for 55,296 Linux policy observations. At 3 ms ordinary, correlated and routed QNode execution returned a correct result on time on 86.10%, 85.71% and 85.58% of shots. The persistent Steane transport trace contains 10,000 checked rounds after warm-up. The full archive contains 4,465,296 policy observations in 11 runs, excluding smoke tests and the transport trace.

Assumptions and corrections: the matched Linux beta-1 dependencies use an eight-byte detector payload. Acquisition used distance 3 and the host selected the decoder before each QNode call. Direct Python, direct native and QNode trials share input hashes. Compiled call latency includes frontend and simulated readout time. Running the official demo alone cannot establish decoder accuracy, so the expected replies and logical predictions were tested separately.

Remaining scope: the CPU acceptance items are complete. Heterogeneous hardware, physical qubit feedback and cross-host timing generalization are outside the measured scope. Public CI and maintainer review await authorization to publish.

### Source-review checkpoint 1

Inspected the acquisition code, source audit, original reports, current installation instructions and tagged callback headers. Prespecified held-out sessions and implemented refresh and weight-conditioned p75 estimators. Re-read the specification and inspected the original stage timings (1.30, 1.24, 20.79 and 0.57 microseconds for feature, decision, decode and update). All 19 portable tests passed, including forced exploration and fixed quantile tests.

### Source-review checkpoint 2

Built the beta-2 backend from pinned upstream transport sources, compiled the session-context adapter against TransportABI.h, and ran all 20 checks of the independent Steane test via CTest. Inspected the three new pinned Linux runs and replayed 288,000 policy observations per process. Re-read the acceptance criteria and reran the portable tests. Variable-frame runtime tests and matched path timing follow.

### Source-review checkpoint 3

Three native routing processes and six ABI timing processes finished. Matched-input verification checked roles, predictions, labels and input hashes across paths. Rebuilt the same adapter and actual transports against Catalyst development revision 1491c61b and checked all three distances. Both native contract tests passed on the tagged and development sources. Verified the legacy native regression, all 19 portable tests and the hosted opt-in integration workflow. Re-read the specification and checked all six paired cells per budget. Ordinary matching led every point comparison; two native intervals at 15 microseconds included zero. Archived the follow-up separately and rendered the one-page technical note.
