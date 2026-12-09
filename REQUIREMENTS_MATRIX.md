# Verification matrix

| Spec area | Implementation / evidence | Verification | Status and boundary |
|---|---|---|---|
| 0–4, 28 research and novelty | docs/research, RESEARCH_LOG.md, docs/upstream/contribution_proposal.md | pinned source, publication and benchmark audit | Scoped to inspected revisions and sources |
| 5, 11, 25 environment and Backline | uv.lock, doctor, docs/research/backline_reproduction.md, scripts/verify_backline.py | Windows resolver and WSL boot attempt; native/tests/check_upstream_steane.cpp linked with official code | Portable environment and responder verified. Linux QNode and adapter/transport timings blocked |
| 6–10 code and noise | workloads.py, architecture.md, study configs | repetition known cases, Stim encoded Steane test, exhaustive Pauli mass reference, batched surface matching X/Z | CPU Steane code capacity and circuit-level d=3,5,7 surface memory; fixed prior, configurable schedules |
| 12–16 transparent policies | routing.py, config.py | causal-clock and fallback tests; paired studies and calibration.csv | Static, random, escalation, weight, EWMA/fixed deadline, drift and Steane confidence evaluated. Oracle omitted |
| 17–19 instrumentation and trials | experiment.py, results/*, six study configs | measured timers, per-shot sums, acquisition metadata, sample checksums | Batch-one CPU service, independent startup and calibration. Hardware placement blocked |
| 20–21 statistics and schema | analysis.py, report_tables.py, docs/architecture.md | independent Wilson/interval tests, complete expected groups, raw schema test and shared labels | Per-seed quantiles, Wilson intervals for stationary memoryless policies, paired block-bootstrap for stationary streams. Mixed schedules analyzed by segment |
| 22–25 CLI, tests and dependencies | pyproject.toml, uv.lock, tests, .github/workflows/cpu.yml | validate, doctor, benchmark, analyze, plot and full local pytest | Python 3.11 verified on Windows. Linux CI configured, remote status unverified |
| 26 figures | plots.py, results/*/*/figures | produced SVG/PNG from saved summaries and quantiles | Tail, timely success, routing, overhead, drift, scaling, confidence and accuracy/latency frontiers. Backline overhead figure blocked |
| 27–35 reporting | README.md, docs/reproduction.md, docs/manuscript.md, PROGRESS.md, DECISIONS.md, LIMITATIONS.md | machine-readable quantities in results/tables.csv and paired.csv; local Git history | CPU report and upstream proposal delivered. See limitations for remaining acceptance blockers |
