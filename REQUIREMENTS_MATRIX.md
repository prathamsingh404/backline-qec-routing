# Verification matrix

| Spec area | Implementation / evidence | Verification | Status and boundary |
|---|---|---|---|
| 0–4, 28 research and novelty | docs/research, RESEARCH_LOG.md, docs/upstream/contribution_proposal.md | pinned source, publication and benchmark audit | Scoped to inspected revisions and sources |
| 5, 11, 25 environment and Backline | backline_cpu.py, native/backline_matching.cpp, scripts/verify_backline.py | official Linux demo, eight known answers and complete reference replay | Verified CPU memcpy QNode, matched beta-1 release, up to 64 detector bits |
| 6–10 code and noise | workloads.py, architecture.md, study configs | repetition known cases, Stim encoded Steane test, exhaustive Pauli mass reference, batched surface matching X/Z | CPU Steane code capacity and circuit-level d=3,5,7 surface memory; fixed prior, configurable schedules |
| 12–16 transparent policies | routing.py, config.py | causal-clock and fallback tests; paired studies and calibration.csv | Static, random, escalation, weight, EWMA/fixed deadline, drift and Steane confidence evaluated. Oracle omitted |
| 17–19 measurements | experiment.py, native/measure_memcpy.cpp, results | matched native/Python/QNode trials and persistent Steane transport trace | CPU timing verified. Specialized placements remain optional |
| 20–21 statistics and schema | analysis.py, report_tables.py, docs/architecture.md | independent Wilson/interval tests, complete expected groups, raw schema test and shared labels | Per-seed quantiles, Wilson intervals for stationary memoryless policies, paired block-bootstrap for stationary streams. Mixed schedules analyzed by segment |
| 22–25 engineering | CLI, uv.lock, pinned Linux packages, tests and CI workflow | tests on Windows and Ubuntu, native sanitizer harness and replay | Local execution verified. [Hosted portable test runs](https://github.com/prathamsingh404/backline-qec-routing/actions/workflows/cpu.yml) |
| 26 figures | plots.py and scripts/plot_backline.py | SVG/PNG from recorded measurements | Includes runtime comparison and native API timing boundaries |
| 27–35 reporting | README, reproduction guide, manuscript, progress and limitations | results/tables.csv, paired.csv, Linux evidence | Local CPU deliverables verified and upstream proposal prepared |
