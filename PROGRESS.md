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
