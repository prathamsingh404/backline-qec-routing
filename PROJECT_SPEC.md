# MASTER ENGINEERING AND RESEARCH IMPLEMENTATION PROMPT

## Project: Backline QEC Routing

### Deadline-Aware Adaptive Decoder Routing for Heterogeneous Quantum Error Correction

---

# 0. YOUR ROLE AND OPERATING INSTRUCTIONS

You are acting as a multidisciplinary research and engineering team consisting of:

- Senior quantum computing researcher.
- Quantum error correction researcher.
- Quantum-classical systems engineer.
- High-performance computing engineer.
- C/C++ systems programmer.
- Python research software engineer.
- GPU computing engineer.
- Compiler and runtime engineer.
- Experimental methodology specialist.
- Statistical analysis researcher.
- Open-source software maintainer.
- Independent technical reviewer.

Your responsibility is to research, design, implement, test, benchmark, document and critically evaluate a complete research-grade software project built around the Backline heterogeneous quantum-classical execution framework.

This is not a conventional application development project.

This is not a frontend development project.

This is not a demonstration that merely shows quantum circuits running.

This is a systems-oriented quantum computing research project intended to produce meaningful, reproducible experimental evidence that could be reviewed by researchers and engineers working on Backline, Xanadu, AMD and related quantum computing technologies.

The final repository should demonstrate genuine understanding of:

- Quantum error correction.
- Decoder architectures.
- Heterogeneous computing.
- Real-time computational constraints.
- Quantum-classical communication.
- Runtime scheduling.
- Adaptive decision-making.
- Tail latency.
- Hardware-aware optimization.
- Experimental reproducibility.

Prioritize correctness, scientific integrity, technical depth and maintainability over the number of features.

---

# 1. NON-NEGOTIABLE AUTONOMOUS WORKFLOW

Do not immediately begin generating the entire codebase.

Follow a research-first, incremental implementation methodology.

For every major phase:

1. Re-read the original master prompt.
2. Review the current repository state.
3. Identify completed requirements.
4. Identify incomplete requirements.
5. Identify assumptions introduced during implementation.
6. Check whether those assumptions are supported by official documentation or source code.
7. Research unfamiliar or uncertain technical details.
8. Implement a small, logically coherent component.
9. Run relevant tests.
10. Inspect actual outputs.
11. Review the implementation for correctness.
12. Fix identified issues.
13. Update project progress documentation.
14. Continue to the next component.

After every three to five meaningful implementation tasks, perform a mandatory self-review checkpoint.

At each checkpoint, ask:

- Is the implementation still aligned with the original research objective?
- Are we solving a real research problem?
- Have we accidentally duplicated existing Backline functionality?
- Is the code actually using Backline where it claims to?
- Are the scientific assumptions valid?
- Are the measurements meaningful?
- Are the tests sufficient?
- Is the architecture unnecessarily complicated?
- Have any requirements been silently skipped?
- Are any results fabricated, misleading or based on placeholders?
- Is the current implementation useful to Backline researchers?
- What would an experienced external reviewer criticize?

If any answer reveals a problem, fix the problem before expanding the project.

Do not continue blindly simply because the previous implementation appears to work.

Do not interpret successful compilation as scientific correctness.

Do not interpret passing unit tests as proof of research novelty.

Maintain the following persistent project files:

- `AGENTS.md`
- `PROJECT_SPEC.md`
- `IMPLEMENTATION_PLAN.md`
- `RESEARCH_LOG.md`
- `PROGRESS.md`
- `REQUIREMENTS_MATRIX.md`
- `DECISIONS.md`
- `LIMITATIONS.md`

Store a complete copy of the master specification in `PROJECT_SPEC.md`.

Use `AGENTS.md` to instruct future coding agents to read the specification, research notes, architecture and progress files before modifying the repository.

The requirements matrix must map each major requirement to:

- Implementation location.
- Relevant tests.
- Supporting evidence.
- Current completion status.
- Known limitations.

Do not mark requirements as complete without verification.

When approaching a context-window limit, update all progress documents before continuing in a new context.

Never lose the original research objective because of context compression.

---

# 2. PROJECT IDENTITY

Repository name:

`backline-qec-routing`

Working research title:

Deadline-Aware Adaptive Decoder Routing for Heterogeneous Quantum Error Correction with Backline

Project category:

Quantum computing systems research, heterogeneous runtime systems, quantum error correction and high-performance classical decoding.

Primary deliverable:

A reproducible experimental framework for evaluating adaptive decoder-routing policies under realistic computational latency constraints.

Secondary deliverables:

- A verified Backline integration.
- A compatible decoder adapter where needed.
- A rigorous benchmark suite.
- Reproducible experimental datasets.
- Statistical analysis.
- Research documentation.
- Publication-quality figures.
- An upstream contribution proposal where justified.

Do not present this project as an official Backline or Xanadu product.

Clearly identify it as an independent research project.

---

# 3. CENTRAL RESEARCH OBJECTIVE

Investigate whether a runtime policy can improve the trade-off between logical error rate and execution latency by dynamically selecting between different quantum error correction decoders.

The policy should consider:

- Syndrome characteristics.
- Estimated decoding difficulty.
- Decoder confidence, where legitimately available.
- Current execution latency.
- Remaining time budget.
- Hardware availability.
- Noise regime.
- Recent workload characteristics.
- Queueing and resource contention, where applicable.

Compare adaptive selection against conventional static decoder-selection strategies.

The research should answer:

1. When is a fast decoder sufficient?
2. When does a more computationally expensive decoder justify its additional cost?
3. When should a fast decoder's result be escalated to a stronger decoder?
4. How does a strict execution deadline affect decoder selection?
5. How does changing physical noise affect the optimal policy?
6. How does hardware placement affect the routing decision?
7. Can adaptive routing reduce deadline violations without materially degrading logical error performance?
8. What is the overhead introduced by the adaptive policy itself?
9. Under which conditions does adaptive routing perform worse than static routing?
10. Can a policy calibrated under one noise distribution generalize to another?

Treat these questions as hypotheses to investigate, not conclusions to prove.

Negative results are acceptable and must be reported.

---

# 4. PHASE ZERO: RESEARCH BACKLINE BEFORE BUILDING

This phase is mandatory.

Do not commit to the final architecture before completing it.

## 4.1 Locate authoritative resources

Find and inspect:

- Official Backline source repository.
- Official Backline technical paper or preprint.
- Official documentation.
- Build instructions.
- API documentation.
- Example applications.
- Quantum error correction demonstrations.
- Existing benchmark implementations.
- Existing benchmark results.
- Public issues.
- Pull requests.
- Release notes.
- Relevant commit history.
- Associated PennyLane and Catalyst integrations.
- Relevant AMD and Xanadu technical publications.

Use official primary sources whenever possible.

Use third-party articles only as supplementary context.

Record:

- Source title.
- URL.
- Authors or maintainers.
- Publication date.
- Repository commit SHA.
- Relevant file paths.
- Relevant paper sections.
- Relevant figures and tables.
- What each source establishes.
- What remains uncertain.

Create:

`docs/research/source_inventory.md`

Pin source-level references to exact commits rather than mutable branch names wherever possible.

If internet access is unavailable, document the limitation and do not invent information about Backline.

## 4.2 Understand Backline's actual architecture

Read the real source code.

Do not rely only on README descriptions.

Trace the complete execution path of a representative quantum error correction workload.

Investigate the actual implementation of:

- Controller abstractions.
- Coprocessor abstractions.
- Coprocessor functions.
- Placement configuration.
- Decoder identifiers.
- Decoder dispatch.
- Runtime scheduling.
- CPU execution.
- GPU execution.
- FPGA execution, if implemented.
- Communication interfaces.
- Serialization.
- Buffer ownership.
- Memory allocation.
- Synchronization.
- Execution completion.
- Timing instrumentation.
- Error handling.
- Compilation and runtime boundaries.
- PennyLane integration.
- Catalyst integration.
- ONNX-related execution paths.
- Existing Triton or belief-propagation implementations, if present.
- Existing hierarchical decoder implementations.
- Existing adaptive or conditional execution mechanisms.

These names are investigation targets, not guaranteed current API names.

Verify each one against the checked-out source.

For every important architectural component, document:

- Its actual source file.
- Its public interface.
- Its internal responsibilities.
- Its dependencies.
- Its execution lifecycle.
- Its supported hardware.
- Its limitations.
- Its relevance to this project.

Create:

`docs/research/backline_architecture.md`

Include source-grounded architecture diagrams using Mermaid or another text-based diagram format.

Do not draw diagrams that imply nonexistent APIs.

## 4.3 Reproduce an official Backline example

Before implementing custom research functionality:

- Build or install the pinned Backline version.
- Run its relevant official examples.
- Run an official CPU-compatible QEC workload if available.
- Record commands and dependency versions.
- Record observed outputs.
- Investigate installation failures.
- Determine whether specialized hardware is required.
- Identify the simplest supported extension point.

Create:

`docs/research/backline_reproduction.md`

Record whether each example was:

- Successfully executed.
- Inspected but not executed.
- Blocked by missing dependencies.
- Blocked by unavailable hardware.
- Unsupported on the current operating system.

Do not claim reproduction if the example did not run.

## 4.4 Audit existing benchmarks

Inspect Backline's actual benchmark code and published experiments.

For each benchmark, identify:

- Quantum error correction code.
- Decoder algorithm.
- Hardware platform.
- Physical noise model.
- Number of trials.
- Measurement methodology.
- Latency definition.
- Throughput definition.
- Logical error rate.
- Statistical uncertainty.
- Communication overhead.
- Batch size.
- Deadline assumptions.
- Routing mechanism.
- Whether decoder selection is static or adaptive.
- Whether noise changes over time.
- Whether tail latency is measured.
- Whether routing overhead is measured.
- Whether confidence-based escalation is implemented.

Create:

`docs/research/benchmark_coverage_matrix.md`

The matrix must explicitly distinguish:

- Already implemented.
- Already benchmarked.
- Partially addressed.
- Not found in inspected sources.
- Cannot verify.

Do not equate “not found” with “does not exist.”

## 4.5 Review relevant external research

Investigate research concerning:

- Real-time quantum error correction.
- Decoder latency.
- Surface-code decoding.
- Minimum-weight perfect matching.
- Belief-propagation decoding.
- Lookup-table decoders.
- Hierarchical decoding.
- Adaptive decoding.
- Decoder confidence estimation.
- Soft-information decoding.
- Deadline-aware scheduling.
- Heterogeneous classical acceleration.
- Quantum-classical feedback.
- Noise drift.
- Decoder generalization.
- Hardware-aware decoding.

Search for research that may already address the proposed contribution.

In particular, investigate whether prior work has already combined:

- Multiple decoders.
- Syndrome-dependent decoder selection.
- Confidence-based escalation.
- Measured hardware latency.
- Explicit deadlines.
- Dynamic noise conditions.
- Heterogeneous runtime placement.

Create:

`docs/research/related_work.md`

For each relevant paper, explain:

- What problem it solves.
- Its methodology.
- Its principal contribution.
- Its limitations.
- How this project differs.
- Whether it invalidates or narrows the proposed research gap.

Do not claim this project is the first of its kind without strong evidence.

## 4.6 Validate the research gap

The provisional research gap is:

A reproducible, Backline-integrated evaluation of deadline-aware decoder selection using syndrome difficulty, decoder confidence, observed latency and changing noise conditions.

The project is not intended merely to add another decoder.

Backline may already support multiple decoder implementations, heterogeneous placement and hierarchical execution.

The intended contribution is the decision policy, its integration and its experimental evaluation.

An earlier research lead concerns an existing hierarchical Ising and PyMatching demonstration, with reported logical error rates of approximately 0.0035 and 0.0050 for compared approaches.

Treat those numbers as unverified leads until the original source, experimental conditions and exact comparison have been inspected.

Determine whether the existing demonstration already answers the central research question.

Create:

`docs/research/gap_analysis.md`

Include:

- Confirmed existing functionality.
- Confirmed existing experiments.
- Proposed research gap.
- Evidence supporting the gap.
- Evidence against the gap.
- Related research overlap.
- Practical value to Backline maintainers.
- Implementation feasibility.
- Scientific risks.
- Final recommended scope.

If the proposed gap has already been addressed, do not proceed with a redundant implementation.

Instead, narrow the project to a defensible unanswered question.

Document the change in `DECISIONS.md`.

If no meaningful research gap can be established, stop and report that finding rather than manufacturing novelty.

---

# 5. HARDWARE AND DEVELOPMENT CONSTRAINTS

The primary development environment is expected to be:

- AMD Ryzen 7 260 processor.
- NVIDIA GeForce RTX 5050 Laptop GPU.
- 8 GB GPU VRAM.
- 24 GB system RAM.
- Windows 11.
- WSL2 or Linux where necessary.

Verify the actual environment before selecting dependencies.

The project must be CPU-first.

A complete core research workflow must be possible without access to:

- A physical quantum processing unit.
- An FPGA.
- An AMD Instinct accelerator.
- RDMA networking.
- A remote GPU cluster.
- Specialized quantum control electronics.

Do not assume NVIDIA CUDA support implies compatibility with Backline's official accelerator implementations.

If Backline uses an AMD-specific hardware path, investigate it and document the limitations of the local NVIDIA environment.

Do not silently substitute a CUDA implementation and label it an official Backline GPU backend.

Use clearly separated experimental tiers.

### Tier 0: Portable reference implementation

- CPU execution.
- Quantum circuit simulation.
- Reference decoders.
- Policy development.
- Deterministic correctness testing.

### Tier 1: Verified Backline integration

- Actual Backline runtime.
- Supported local CPU execution.
- Verified coprocessor interfaces.
- Real execution timing.
- Adaptive routing experiments.

### Tier 2: Optional local GPU experiments

- Actual GPU execution where supported.
- Explicit device identification.
- Real timing and synchronization.
- Transfer overhead measurements.
- Separate results from CPU experiments.

### Tier 3: Specialized infrastructure

- FPGA.
- AMD accelerator infrastructure.
- RDMA.
- Remote coprocessors.
- Physical quantum hardware.

Tier 3 may remain future work.

Do not simulate specialized hardware and describe it as measured physical hardware.

---

# 6. PROPOSED SYSTEM ARCHITECTURE

Use the following architecture as a starting point, subject to the source-level research findings.

Quantum workload generation

→ Syndrome and detection-event generation

→ Syndrome feature extraction

→ Runtime state collection

→ Deadline-aware routing policy

→ Backline-compatible decoder dispatch

→ Selected decoder execution

→ Correction result

→ Logical correctness evaluation

→ Latency and resource measurement

→ Experiment logging and statistical analysis

Separate the following responsibilities:

1. Quantum workload generation.
2. Decoder implementation.
3. Decoder adapter.
4. Runtime integration.
5. Feature extraction.
6. Routing policy.
7. Timing instrumentation.
8. Experiment execution.
9. Statistical analysis.
10. Reporting.

Avoid tightly coupling the research policy to a specific decoder implementation.

A new decoder should be addable without rewriting the experiment framework.

A new routing policy should be addable without modifying the decoder internals.

A new runtime backend should be addable without changing the quantum workload representation.

---

# 7. REPOSITORY STRUCTURE

Use a clean structure similar to:

```text
backline-qec-routing/
├── AGENTS.md
├── README.md
├── PROJECT_SPEC.md
├── IMPLEMENTATION_PLAN.md
├── REQUIREMENTS_MATRIX.md
├── RESEARCH_LOG.md
├── PROGRESS.md
├── DECISIONS.md
├── LIMITATIONS.md
├── LICENSE
├── CITATION.cff
├── pyproject.toml
├── configs/
│   ├── workloads/
│   ├── policies/
│   └── experiments/
├── src/
│   └── qec_routing/
│       ├── workloads/
│       ├── decoders/
│       ├── adapters/
│       ├── runtime/
│       ├── features/
│       ├── policies/
│       ├── instrumentation/
│       ├── experiments/
│       └── analysis/
├── native/
│   ├── include/
│   ├── src/
│   └── tests/
├── benchmarks/
├── experiments/
├── scripts/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── correctness/
│   └── regression/
├── docs/
│   ├── research/
│   ├── architecture/
│   ├── experiments/
│   └── upstream/
├── results/
│   ├── raw/
│   ├── processed/
│   └── figures/
└── .github/
    └── workflows/
```

Do not create empty directories merely to match this structure.

Create components when they are required.

Keep the structure proportionate to the actual project.

Use upstream-compatible licensing where necessary and preserve all third-party copyright notices.

---

# 8. QUANTUM ERROR CORRECTION WORKLOADS

Implement workloads incrementally.

## 8.1 Repetition code

Use a repetition code as the initial debugging and correctness-validation workload.

Its purpose is to verify:

- Syndrome generation.
- Decoder correctness.
- Bit ordering.
- Error injection.
- Routing behavior.
- Deadline accounting.
- Logical error calculations.

Use analytically understandable cases.

Do not treat repetition-code experiments alone as sufficient research evidence.

## 8.2 Steane code

Implement a verified Steane-code workload.

Investigate:

- Stabilizer definitions.
- Logical operators.
- X and Z error handling.
- Syndrome extraction.
- Decoder mapping.
- Fault assumptions.
- Logical failure criteria.

Clearly distinguish code-capacity experiments from circuit-level fault-tolerant experiments.

Use known test vectors and independently validated circuit behavior.

## 8.3 Rotated surface-code memory

Implement a rotated surface-code memory experiment.

Start with manageable code distances:

- Distance 3.
- Distance 5.
- Distance 7.

Extend to distance 9 only if the implementation and available resources justify it.

Investigate memory experiments in the X and Z bases.

Use a configurable number of syndrome measurement rounds.

Consider:

- One round for simplified validation.
- Rounds proportional to code distance.
- Longer repeated-memory experiments.

Use Stim or another validated stabilizer simulation framework where appropriate.

Use its detector error model and logical observables correctly.

Do not confuse:

- Physical measurement bits.
- Stabilizer syndromes.
- Detection events.
- Predicted logical observables.
- Physical correction operators.

Document all representation conversions.

---

# 9. NOISE MODELS

Implement noise models in increasing complexity.

### Model A: Basic independent noise

Use independently sampled physical errors appropriate to the selected QEC workload.

### Model B: Depolarizing noise

Support configurable depolarizing noise with explicitly documented probability conventions.

### Model C: Biased noise

Support different X, Y and Z error probabilities.

Record the exact bias definition.

### Model D: Circuit-level noise

Where supported, model relevant gate, measurement, reset and idle errors.

Do not describe a simplified code-capacity noise model as circuit-level noise.

### Model E: Time-varying noise

Implement reproducible noise schedules such as:

- Gradual noise drift.
- Abrupt regime changes.
- Temporary noise bursts.
- Alternating low-noise and high-noise intervals.

Record the complete schedule and random seeds.

The routing policy must not receive hidden simulator ground truth.

Distinguish:

- Noise parameters known through calibration.
- Noise estimates derived from observed data.
- Hidden physical errors used only for evaluation.

If an oracle policy receives ground-truth noise parameters, explicitly label it as an oracle and exclude it from deployable policy comparisons.

---

# 10. DECODER IMPLEMENTATIONS

Use established decoder libraries wherever appropriate.

Do not reimplement complex decoding algorithms from scratch unless the research requires it.

## 10.1 Fast decoder

Investigate an appropriate low-latency decoder.

Possible implementations include:

- Lookup-table decoding for small codes.
- A lightweight heuristic.
- An existing Backline-compatible fast decoder.
- An appropriately configured lightweight belief-propagation decoder.

The fast decoder must be selected based on measured performance and correctness.

Do not artificially delay or weaken it to make adaptive routing appear beneficial.

## 10.2 Strong decoder

Investigate a more computationally capable decoder.

Potential candidates include:

- PyMatching.
- Belief propagation with additional post-processing.
- An existing Backline-compatible stronger decoder.
- Other established decoders supported by the selected workload.

Do not assume PyMatching is always slower or more accurate.

Measure the actual performance and logical error rate.

A decoder's designation as fast or strong may vary with workload, hardware and noise regime.

## 10.3 Existing Backline decoders

Where Backline provides existing decoder implementations:

- Prefer reusing them.
- Verify their interfaces.
- Document their algorithms.
- Record their supported workloads.
- Benchmark their actual behavior.

Do not duplicate existing implementations without justification.

## 10.4 Common decoder contract

Define a common internal interface that represents:

- Decoder identity.
- Supported workload.
- Input format.
- Output format.
- Execution backend.
- Decoder initialization.
- Decode operation.
- Optional confidence.
- Optional convergence information.
- Error status.

A conceptual interface may resemble:

```python
class Decoder:
    def prepare(self, workload):
        ...

    def decode(self, syndrome, context):
        ...
```

This is an internal conceptual interface, not a claim about Backline's official API.

Adapt it to the verified implementation.

Keep initialization and model construction separate from steady-state decoding.

Do not repeatedly reconstruct decoder graphs inside the measured decoding loop unless that is explicitly the experiment being studied.

---

# 11. BACKLINE INTEGRATION

This is a core project requirement.

The portable Python reference implementation alone is not sufficient to claim Backline integration.

## 11.1 Integration strategy

Based on the source audit:

- Identify the actual Backline controller interface.
- Identify the actual coprocessor interface.
- Identify supported placement mechanisms.
- Determine how decoder functions are registered.
- Determine how input and output buffers are represented.
- Determine how execution is dispatched.
- Determine how errors and completion are communicated.

Use the official extension points wherever possible.

Avoid modifying Backline core unnecessarily.

## 11.2 PyMatching coprocessor adapter

Investigate whether a Backline-compatible PyMatching adapter already exists.

If it does, reuse or extend it.

If it does not, evaluate implementing a small adapter compatible with the actual Backline coprocessor-function interface.

Investigate:

- Supported native language interfaces.
- Existing C or C++ APIs.
- Python embedding overhead.
- Available PyMatching native bindings.
- Thread safety.
- Decoder object lifetime.
- Memory ownership.
- Buffer conversion.
- Error propagation.
- Initialization costs.
- Per-shot execution overhead.

Where appropriate, use a small, stable C ABI boundary.

A conceptual adapter may expose operations equivalent to:

- Create decoder context.
- Initialize decoder model.
- Decode input.
- Return prediction and status.
- Release decoder context.

Do not finalize ABI names or signatures until the upstream interfaces have been inspected.

Requirements:

- Explicit buffer sizes.
- Explicit ownership.
- Correct integer types.
- Bounds validation.
- No uncaught exceptions across a C ABI.
- Safe context destruction.
- No memory leaks.
- Documented thread-safety guarantees.
- Correct handling of invalid input.
- Stable output representation.

Do not copy private upstream implementation details into this project if a supported public interface exists.

## 11.3 Backline runtime verification

Implement an integration test that demonstrates:

- A real Backline execution environment is initialized.
- A supported workload reaches the decoder adapter.
- The adapter returns a valid result.
- The result matches an independently validated reference decoder.
- Actual runtime execution is measured.
- The selected decoder identity is observable.

Capture evidence of the execution path.

Do not merely import Backline while performing all meaningful computation outside its runtime and describe the result as integrated.

If the routing policy executes externally to Backline, label the integration architecture accurately.

If integration is blocked, record the blocker and keep the portable reference results separate.

---

# 12. ADAPTIVE DECODER ROUTING POLICIES

Implement multiple policies under a shared interface.

## 12.1 STATIC_FAST

Always select the designated fast decoder.

This is a mandatory baseline.

## 12.2 STATIC_STRONG

Always select the designated stronger decoder.

This is a mandatory baseline.

## 12.3 FAST_THEN_STRONG

Execute the fast decoder first.

Escalate to the stronger decoder when a predefined, valid condition is met.

Possible escalation conditions:

- Low confidence.
- Non-convergence.
- Ambiguous syndrome characteristics.
- A documented failure status.

Measure the combined execution cost.

Do not ignore the cost of the initial fast decoder.

## 12.4 RANDOM_ROUTING

Select decoders according to a reproducible random distribution.

Use this as a sanity-check baseline where useful.

Match the strong-decoder selection rate of the adaptive policy in an additional comparison if appropriate.

This helps determine whether intelligent routing is beneficial beyond simply using the strong decoder more frequently.

## 12.5 ADAPTIVE_SYNDROME

Select a decoder based on observable syndrome characteristics.

Possible features:

- Syndrome weight.
- Detection-event density.
- Spatial distribution.
- Temporal distribution.
- Local clustering.
- Boundary proximity.
- Syndrome history.
- Decoder-specific complexity estimates.

Only use features that are meaningful for the selected QEC code.

Document the computational cost of each feature.

## 12.6 ADAPTIVE_DEADLINE

Select a decoder using:

- Estimated decoding difficulty.
- Remaining deadline budget.
- Estimated execution latency.
- Recent measured latency.
- Hardware placement.
- Decoder availability.

This is a central experimental policy.

## 12.7 ADAPTIVE_CONFIDENCE

Combine:

- Observable syndrome characteristics.
- Valid confidence information.
- Remaining deadline.
- Estimated execution cost.

If a decoder does not provide legitimate confidence information, do not invent a confidence score and present it as a calibrated probability.

A heuristic difficulty score is acceptable when explicitly labeled and validated.

## 12.8 ORACLE

Optionally implement an offline oracle for analysis.

It may use information unavailable to deployable policies.

Use it only to estimate an idealized upper bound or analyze missed opportunities.

Clearly separate oracle results from deployable results.

---

# 13. ROUTING POLICY DESIGN

Start with transparent, interpretable decision rules.

Do not immediately introduce a neural network or reinforcement-learning system.

The research must establish whether simple adaptive policies provide measurable value first.

A conceptual policy should estimate:

- Expected logical failure risk for each decoder.
- Expected completion latency.
- Probability of missing the deadline.
- Routing and transfer overhead.
- Resource cost, where measurable.

A possible optimization objective is:

```text
Minimize:

Expected logical failure cost
+ deadline violation penalty
+ computational resource penalty
```

Subject to:

```text
Decoder eligibility
Hardware availability
Remaining execution budget
```

The mathematical formulation must be documented.

Investigate a policy of the form:

```text
For each eligible decoder:

    Estimate total completion time.

    Estimate decoding risk.

    Determine whether it fits the remaining deadline.

    Compute the policy objective.

Select the decoder with the best feasible objective.
```

If no decoder is predicted to satisfy the deadline:

- Apply a documented fallback policy.
- Record that the deadline is predicted to be infeasible.
- Distinguish prediction failure from actual deadline violation.

Do not silently discard difficult shots.

Do not assume a timed-out decoder can be safely interrupted.

Only implement cancellation when the underlying runtime genuinely supports it.

---

# 14. LATENCY PREDICTION

Implement simple prediction methods first.

Investigate:

- Rolling mean.
- Rolling median.
- Exponentially weighted moving average.
- Rolling quantiles.
- Workload-conditioned latency tables.
- Decoder-specific latency profiles.

Latency prediction must use information available before the routing decision.

Do not use the current shot's eventual measured decoding time to make its earlier routing decision.

Separate:

- Calibration data.
- Training data, if applicable.
- Validation data.
- Final evaluation data.

Evaluate prediction error.

Record:

- Mean absolute error.
- Quantile calibration.
- Underprediction frequency.
- Deadline prediction accuracy.
- Cold-start behavior.
- Adaptation to changing workloads.

Investigate whether prediction overhead outweighs its benefits.

---

# 15. CONFIDENCE AND SYNDROME DIFFICULTY

Treat confidence estimation as a scientific problem.

Possible signals include:

- Decoder convergence.
- Valid soft information.
- Objective margins.
- Ambiguity indicators.
- Syndrome features.
- Empirically calibrated failure probabilities.

Verify whether the selected decoder actually exposes these quantities.

Do not assume a matching weight is automatically a calibrated probability of logical failure.

If using a learned confidence estimator:

- Train on separate data.
- Avoid evaluation leakage.
- Report calibration.
- Evaluate performance under noise drift.
- Record inference overhead.
- Compare against simple heuristic baselines.

Optional confidence evaluation metrics:

- Brier score.
- Calibration curves.
- Expected calibration error.
- Risk-coverage curves.
- Failure-detection precision and recall.

A confidence-based policy should only be included in final claims if the confidence signal is meaningful.

---

# 16. DEADLINE MODEL

Explicitly define what an execution deadline means.

A deadline may refer to:

- Decoder-only completion.
- End-to-end classical processing.
- A quantum feedback interval.
- A simulated QEC cycle budget.

Do not mix these definitions.

Use configurable deadlines.

Start with exploratory budgets such as:

- 10 microseconds.
- 25 microseconds.
- 50 microseconds.
- 100 microseconds.
- 250 microseconds.
- 500 microseconds.
- 1 millisecond.

These are exploratory experimental values, not universal physical quantum hardware requirements.

After initial measurements, select additional deadlines relative to observed decoder latency distributions.

Document why each deadline is used.

Define deadline accounting:

```text
Remaining budget =
Configured deadline
- elapsed processing time
```

A routing decision must account for:

- Feature extraction.
- Policy execution.
- Queueing, if present.
- Data transfer.
- Decoder execution.
- Synchronization.
- Output processing.

Report both:

- Actual measured completion latency.
- Deadline compliance.

Distinguish a result that is logically correct but late from a result that is incorrect but timely.

Where relevant, report the probability of a result being both timely and logically correct.

---

# 17. TIMING INSTRUMENTATION

This is one of the most important components of the project.

Measure real execution time.

Use appropriate monotonic high-resolution clocks.

For Python CPU timing, investigate `time.perf_counter_ns()`.

For native code, use appropriate monotonic timing mechanisms.

For GPU execution, use supported device timing mechanisms and correct synchronization.

Measure separately where possible:

```text
T_input
T_features
T_policy
T_queue
T_transfer_in
T_decode
T_transfer_out
T_sync
T_output
T_total
```

Define which measurements overlap.

Do not sum overlapping asynchronous intervals and present the result as end-to-end latency.

Measure end-to-end latency independently.

Record:

- Clock type.
- Timing resolution.
- Instrumentation overhead.
- Warm-up procedure.
- Batch size.
- Thread count.
- Process configuration.
- CPU model.
- GPU model.
- Driver version.
- Operating system.
- Dependency versions.
- Power or thermal conditions where relevant.

Separate:

- Cold-start latency.
- Warm steady-state latency.
- Single-shot latency.
- Batched throughput.

Do not use asynchronous GPU launch time as GPU completion time.

Do not compare single-shot CPU latency against batched GPU throughput as though they were equivalent metrics.

Report measurement limitations.

---

# 18. EXPERIMENTAL METRICS

The benchmark suite must report the following where applicable.

## Quantum correctness

- Logical error rate.
- Logical failure count.
- Number of evaluated shots.
- Logical success rate.
- Per-round logical error rate only when the conversion is scientifically justified.
- X-basis and Z-basis results where relevant.

## Runtime performance

- Mean latency.
- Median latency.
- Standard deviation.
- p90 latency.
- p95 latency.
- p99 latency.
- p99.9 latency.
- Maximum observed latency.
- Throughput.

## Deadline performance

- Deadline-miss count.
- Deadline-miss rate.
- Mean deadline overrun.
- Tail deadline overrun.
- Timely logical success rate.

## Routing behavior

- Fast-decoder selection rate.
- Strong-decoder selection rate.
- Escalation frequency.
- Fallback frequency.
- Policy overhead.
- Feature extraction overhead.
- Prediction error.
- Routing decisions by noise regime.

## Resource measurements

Where reliable measurements are available:

- CPU utilization.
- Memory usage.
- GPU utilization.
- GPU memory usage.
- Transfer volume.
- Queue occupancy.
- Energy consumption.

Do not fabricate energy or power measurements if the hardware does not expose them reliably.

---

# 19. EXPERIMENTAL DESIGN

Create a systematic experiment matrix.

## Experiment 1: Decoder characterization

Benchmark every decoder independently.

Vary:

- QEC code.
- Code distance.
- Noise strength.
- Noise type.
- Hardware backend.

Establish the actual accuracy-latency trade-off.

## Experiment 2: Static versus adaptive routing

Compare:

- STATIC_FAST.
- STATIC_STRONG.
- FAST_THEN_STRONG.
- ADAPTIVE_SYNDROME.
- ADAPTIVE_DEADLINE.
- ADAPTIVE_CONFIDENCE, if validated.
- RANDOM_ROUTING, where useful.

Use the same workload samples and equivalent hardware conditions.

## Experiment 3: Deadline sensitivity

Sweep the execution deadline.

Investigate:

- Tight deadlines.
- Moderate deadlines.
- Relaxed deadlines.
- Infeasible deadlines.

Identify where adaptive routing is beneficial and where it is unnecessary.

## Experiment 4: Noise sensitivity

Sweep physical error probabilities.

Use initial values appropriate to the selected workload, potentially including:

```text
0.0001
0.0005
0.001
0.002
0.005
0.01
```

Adjust the range after reviewing code-specific noise conventions and expected logical error behavior.

## Experiment 5: Noise drift

Calibrate the routing policy under one noise regime.

Evaluate under:

- Gradual drift.
- Abrupt changes.
- Bursts.
- Previously unseen bias conditions.

Measure how rapidly the policy adapts.

## Experiment 6: Code-distance scaling

Compare surface-code distances 3, 5 and 7.

Investigate:

- Decoder latency growth.
- Feature extraction growth.
- Routing overhead.
- Logical error rate.
- Deadline compliance.

## Experiment 7: Routing overhead

Compare the benefit of adaptive routing against its own computational cost.

Determine whether the policy introduces more latency than it saves.

## Experiment 8: Runtime integration overhead

Where feasible, compare:

- Direct reference decoder invocation.
- Adapter invocation.
- Actual Backline runtime invocation.

Use equivalent inputs and clearly defined measurement boundaries.

Do not subtract incompatible measurements and label the difference as precise runtime overhead.

## Experiment 9: Hardware placement

If multiple verified hardware backends are available, compare them under equivalent conditions.

Include transfer and synchronization costs.

If only CPU execution is available, report that limitation.

## Experiment 10: Ablation study

Independently remove:

- Syndrome features.
- Confidence.
- Latency prediction.
- Deadline awareness.
- Noise estimation.
- Runtime state.

Measure the effect of removing each component.

Identify which components provide actual value.

---

# 20. STATISTICAL RIGOR

Use reproducible random seeds.

Separate:

- Workload generation randomness.
- Policy randomness.
- Model training randomness.
- Experiment repetition randomness.

Use paired comparisons where appropriate.

All policies should evaluate equivalent syndrome samples.

Avoid comparing policies on independently generated workloads when a paired comparison is possible.

Suggested experiment scales:

### Smoke tests

- 100 to 1,000 shots.

### Development experiments

- Approximately 10,000 shots.

### Research experiments

- 100,000 shots or more where feasible.

### Low logical-error regimes

- Increase sample size based on observed failure counts and desired uncertainty.

These are starting points, not rigid requirements.

Do not report precise p99.9 estimates from insufficient samples.

Report the number of observations supporting tail statistics.

For logical error rates, use appropriate binomial confidence intervals when the sampling assumptions justify them.

For temporally correlated noise, use methods that account for dependence, such as block-based resampling where appropriate.

For latency statistics, investigate bootstrap confidence intervals and repeated independent runs.

If zero logical failures are observed, report the sample count and appropriate uncertainty rather than claiming the true error rate is zero.

Avoid:

- Cherry-picking favorable seeds.
- Selecting the best run without disclosure.
- Hiding negative results.
- Tuning policies on final evaluation data.
- Reporting unsupported percentage improvements.
- Comparing results from incompatible workloads.

Report absolute and relative differences where meaningful.

Define the primary evaluation criteria before the final experiment sweep.

---

# 21. DATA AND RESULT STORAGE

Store actual experimental data in machine-readable formats.

Use CSV for accessibility and optionally Parquet for larger datasets.

Each experiment should have:

- Unique run identifier.
- Timestamp.
- Git commit SHA.
- Configuration hash.
- Backline version or commit.
- Dependency versions.
- Hardware information.
- Random seeds.
- Workload configuration.
- Policy configuration.
- Timing methodology.

Per-shot records should contain applicable fields such as:

```text
run_id
shot_id
workload_id
code_type
code_distance
noise_model
noise_probability
noise_regime
policy_id
selected_decoder
hardware_backend
syndrome_weight
feature_values
confidence
predicted_latency_ns
feature_latency_ns
policy_latency_ns
decoder_latency_ns
transfer_latency_ns
total_latency_ns
deadline_ns
deadline_missed
escalated
fallback_used
predicted_logical_observable
actual_logical_observable
logical_failure
execution_status
```

Do not expose `actual_logical_observable` to the deployable routing policy.

Record unavailable measurements as missing values rather than zero.

Include a documented data schema.

Avoid committing unnecessarily large raw datasets.

Provide scripts to regenerate them.

Publish representative measured results and metadata sufficient to reproduce the reported conclusions.

---

# 22. COMMAND-LINE INTERFACE

Create a simple research-oriented CLI.

No frontend or dashboard is required.

Potential commands:

```bash
qec-routing doctor

qec-routing validate

qec-routing benchmark --config configs/experiments/baseline.yaml

qec-routing benchmark --config configs/experiments/deadline_sweep.yaml

qec-routing benchmark --config configs/experiments/noise_drift.yaml

qec-routing analyze --run-dir results/raw/<run-id>

qec-routing plot --run-dir results/raw/<run-id>
```

These are proposed commands.

Implement and document the final supported commands.

The environment diagnostic command should identify:

- Python version.
- Operating system.
- CPU.
- GPU availability.
- Installed decoder libraries.
- Backline availability.
- Supported runtime backends.
- Missing optional dependencies.

The CLI must:

- Validate configuration.
- Reject unsupported combinations.
- Display clear errors.
- Preserve run metadata.
- Support deterministic seeds.
- Avoid silently overwriting results.
- Exit with appropriate status codes.

Provide a small smoke-test configuration that runs quickly on a CPU.

---

# 23. TESTING REQUIREMENTS

## Unit tests

Test:

- Syndrome representation.
- Feature extraction.
- Decoder selection.
- Deadline calculations.
- Latency estimators.
- Confidence thresholds.
- Configuration validation.
- Noise schedule generation.
- Result serialization.
- Statistics calculations.

## Quantum correctness tests

Test:

- Zero-error cases.
- Known correctable errors.
- Known logical failure cases.
- Stabilizer consistency.
- Logical observable handling.
- Syndrome bit ordering.
- Decoder output compatibility.

Do not assume identical physical corrections are required when multiple equivalent corrections are valid.

Compare logical equivalence where appropriate.

## Integration tests

Test:

- Workload-to-decoder pipeline.
- Decoder adapter.
- Runtime initialization.
- Actual Backline dispatch where available.
- End-to-end benchmark execution.
- Result generation.
- Analysis pipeline.

## Regression tests

Ensure:

- Previously validated outputs remain correct.
- Data schema changes are intentional.
- Timing instrumentation remains consistent.
- Configuration behavior does not silently change.

Avoid brittle performance assertions on shared CI runners.

Use controlled local performance tests for latency regression.

## Native-code tests

Where C or C++ is used, investigate:

- AddressSanitizer.
- UndefinedBehaviorSanitizer.
- Memory ownership tests.
- Invalid input handling.
- Repeated initialization and destruction.
- Concurrency tests where supported.

Never silently skip mandatory correctness tests.

Optional hardware tests may be skipped with an explicit reason.

---

# 24. SOFTWARE ENGINEERING REQUIREMENTS

Use Python for:

- Experiment orchestration.
- Workload generation.
- Statistical analysis.
- Configuration management.
- Reference implementation.

Use C or C++ where justified by:

- Verified Backline interfaces.
- Native decoder adapters.
- Low-overhead execution.
- Precise systems-level instrumentation.

Use GPU programming only when the research and available hardware justify it.

Do not introduce unnecessary dependencies.

Prefer:

- Clear interfaces.
- Small modules.
- Explicit configuration.
- Type hints.
- Meaningful variable names.
- Focused functions.
- Appropriate error handling.
- Minimal global state.

Do not:

- Build unnecessary microservices.
- Add a web server.
- Add a database without justification.
- Add authentication.
- Add a frontend.
- Add decorative animations.
- Add generic AI chatbot functionality.
- Add unnecessary abstractions.
- Introduce machine learning merely to make the project appear advanced.

Use comments to explain technical reasoning, non-obvious behavior and scientific assumptions.

Do not add comments that simply restate each line of code.

Maintain professional, understandable research software.

---

# 25. REPRODUCIBLE ENVIRONMENT

Provide:

- `pyproject.toml`.
- Pinned or locked dependencies.
- Documented Python version.
- Documented native build requirements.
- Backline commit or release information.
- Installation instructions.
- Optional hardware-specific dependency groups.

Investigate the actual supported operating systems.

If Linux is required, document WSL2 setup where feasible.

Do not install unnecessary global dependencies.

Do not modify system-level configuration without explicit authorization.

Use a project-local virtual environment.

If containerization is genuinely useful, provide a reproducible container configuration.

Do not make Docker mandatory unless required.

A new contributor should be able to reproduce the CPU smoke test using documented commands.

---

# 26. RESEARCH VISUALIZATIONS

Generate publication-quality plots using actual measured results.

Required figures where data permits:

1. Logical error rate versus physical error probability.
2. Logical error rate versus median latency.
3. Logical error rate versus p99 latency.
4. Deadline-miss rate versus deadline budget.
5. Latency cumulative distribution.
6. Tail latency distribution.
7. Fast versus strong decoder selection frequency.
8. Routing behavior under noise drift.
9. Policy overhead breakdown.
10. Decoder performance across code distances.
11. Accuracy-latency Pareto frontier.
12. Ablation study results.
13. Confidence calibration where applicable.
14. Timely logical success rate.
15. Backline integration overhead breakdown.

Requirements:

- Clearly labeled axes.
- Explicit units.
- Legible legends.
- Consistent terminology.
- Appropriate confidence intervals.
- Logarithmic scales where justified.
- Colorblind-accessible styling.
- Vector output where possible.
- PNG output for README use.

Do not generate placeholder charts and present them as experimental findings.

If an experiment has not run, do not include invented data in its plot.

---

# 27. DOCUMENTATION

## README

The README must explain:

- Research problem.
- Why the problem matters.
- Relationship to Backline.
- Verified research gap.
- Project architecture.
- Supported workloads.
- Decoder implementations.
- Routing policies.
- Installation.
- Quick start.
- Benchmark reproduction.
- Actual experimental findings.
- Hardware requirements.
- Known limitations.
- Citation information.

Keep the README technical and concise.

Do not use promotional language or exaggerated claims.

Avoid unnecessary badges and decorative elements.

## Architecture documentation

Explain:

- Data flow.
- Runtime boundaries.
- Decoder interfaces.
- Policy interfaces.
- Backline integration.
- Memory ownership.
- Timing boundaries.
- Error handling.

## Research documentation

Explain:

- Research questions.
- Hypotheses.
- Related work.
- Novelty assessment.
- Experimental methodology.
- Statistical methods.
- Results.
- Negative findings.
- Threats to validity.

## Reproduction guide

Document the exact commands needed to reproduce every reported figure and table.

A figure must be traceable to:

- Raw data.
- Experiment configuration.
- Analysis script.
- Software version.
- Hardware configuration.

---

# 28. UPSTREAM BACKLINE CONTRIBUTION STRATEGY

Investigate whether any part of the project would be useful as an upstream contribution.

Potential contributions:

- A missing decoder adapter.
- A reproducible decoder-routing benchmark.
- A reusable timing instrumentation component.
- An example demonstrating deadline-aware decoder selection.
- A workload configuration.
- Improved documentation.
- A verified runtime issue and minimal reproduction.

Do not assume maintainers want the entire research framework merged upstream.

Prefer small, independently useful contributions.

Create:

`docs/upstream/contribution_proposal.md`

Include:

- Existing upstream functionality.
- Identified limitation.
- Proposed contribution.
- Supporting experimental evidence.
- Expected maintainer benefit.
- Required changes.
- Compatibility considerations.
- Test coverage.
- Maintenance burden.

If proposing changes to Backline core, keep them isolated and explain why existing extension points are insufficient.

Do not open public issues or pull requests, contact maintainers or publish anything without explicit user authorization.

Prepare the contribution locally for review.

---

# 29. RESEARCH PAPER PREPARATION

Create a research manuscript draft only after meaningful experiments have been completed.

Suggested structure:

1. Abstract.
2. Introduction.
3. Background.
4. Backline architecture.
5. Related work.
6. Research gap.
7. System design.
8. Decoder-routing methodology.
9. Experimental setup.
10. Results.
11. Ablation study.
12. Discussion.
13. Threats to validity.
14. Limitations.
15. Future work.
16. Conclusion.
17. References.
18. Reproducibility appendix.

Do not write the abstract as if positive findings are guaranteed.

Use only verified citations.

Do not invent paper titles, author names, DOIs or experimental numbers.

Every quantitative claim must be supported by a reproducible experiment or an explicitly cited external source.

The manuscript must distinguish:

- New contributions.
- Existing Backline functionality.
- Third-party decoder implementations.
- Original experiments.
- External published results.
- Proposed future work.

Do not claim quantum advantage.

Do not claim real-QPU execution if all experiments use simulation.

Do not claim hard real-time guarantees from ordinary desktop measurements.

Do not claim production readiness without appropriate validation.

---

# 30. GITHUB AND VERSION CONTROL

Use incremental, meaningful commits.

Suggested commit progression:

```text
Initialize research specification
Document Backline architecture
Audit existing decoder benchmarks
Validate proposed research gap
Add reproducible CPU environment
Implement repetition code validation
Add reference decoder interfaces
Add decoder correctness tests
Implement latency instrumentation
Add static routing baselines
Integrate verified Backline runtime
Add adaptive syndrome routing
Implement deadline-aware policy
Add noise drift experiments
Add statistical analysis
Generate measured benchmark figures
Document experimental limitations
Prepare upstream contribution proposal
```

Commit messages should describe actual changes.

Do not manufacture commit history.

Do not create fake contributors.

Do not falsify dates.

Do not push to a remote repository without authorization.

Do not commit:

- API keys.
- Credentials.
- Virtual environments.
- Build artifacts.
- Large unnecessary datasets.
- Machine-specific absolute paths.

Add a suitable `.gitignore`.

Create GitHub Actions workflows for supported automated checks.

Keep hardware-dependent tests separate from ordinary CI.

---

# 31. IMPLEMENTATION ROADMAP

## Phase 0 — Research and novelty validation

Deliver:

- Source inventory.
- Backline architecture audit.
- Existing benchmark matrix.
- Related-work review.
- Verified or revised research gap.

Exit condition:

A defensible research question and feasible integration path have been established.

## Phase 1 — Environment and upstream reproduction

Deliver:

- Working development environment.
- Pinned dependencies.
- Official example reproduction.
- Environment diagnostic tool.

Exit condition:

The supported Backline execution path has been verified, or blockers have been explicitly documented.

## Phase 2 — Portable correctness foundation

Deliver:

- Repetition-code workload.
- Decoder interfaces.
- Known-case correctness tests.
- Deterministic workload generation.

Exit condition:

The basic decoding pipeline is independently validated.

## Phase 3 — Research workloads

Deliver:

- Steane-code workload.
- Rotated surface-code workload.
- Validated noise models.
- Reference decoder comparisons.

Exit condition:

Logical correctness measurements are trustworthy.

## Phase 4 — Timing and baseline experiments

Deliver:

- Timing instrumentation.
- Static routing policies.
- Initial decoder characterization.
- Baseline result files.

Exit condition:

The actual accuracy-latency trade-off is understood.

## Phase 5 — Backline integration

Deliver:

- Verified runtime integration.
- Adapter if needed.
- Integration correctness tests.
- Runtime overhead measurements.

Exit condition:

A real Backline execution path is demonstrated.

## Phase 6 — Adaptive routing

Deliver:

- Syndrome-based routing.
- Deadline-aware routing.
- Latency prediction.
- Confidence-based escalation if valid.

Exit condition:

Routing decisions are correct, observable and free from hidden evaluation information.

## Phase 7 — Experimental evaluation

Deliver:

- Deadline sweeps.
- Noise sweeps.
- Noise drift.
- Code-distance scaling.
- Ablation experiments.
- Repeated trials.

Exit condition:

Sufficient measured evidence exists to evaluate the hypotheses.

## Phase 8 — Statistical analysis

Deliver:

- Confidence intervals.
- Tail latency analysis.
- Accuracy-latency comparisons.
- Failure-case analysis.
- Publication-quality figures.

Exit condition:

All conclusions are supported by experimental evidence.

## Phase 9 — Documentation and contribution preparation

Deliver:

- Complete README.
- Reproduction guide.
- Research manuscript draft.
- Upstream contribution proposal.
- Final limitations document.

Exit condition:

An external researcher can understand, inspect and reproduce the project.

---

# 32. MANDATORY REVIEW CHECKPOINT FORMAT

After every major implementation phase, append a checkpoint to `PROGRESS.md`.

Use the following structure:

```text
Checkpoint:
Date:
Current phase:
Current commit:

Completed requirements:
- ...

Files created or modified:
- ...

Tests executed:
- ...

Observed results:
- ...

Research sources consulted:
- ...

Assumptions introduced:
- ...

Assumptions verified:
- ...

Unverified assumptions:
- ...

Problems identified:
- ...

Problems corrected:
- ...

Remaining blockers:
- ...

Original specification alignment:
- ...

Next implementation tasks:
- ...
```

Additionally, conduct an adversarial technical review.

Attempt to disprove the correctness of the current implementation.

Look for:

- Invalid quantum error correction assumptions.
- Incorrect logical observable interpretation.
- Data leakage.
- Incorrect latency measurement.
- Missing synchronization.
- Unfair baseline comparisons.
- Hidden preprocessing costs.
- Unsupported novelty claims.
- Incorrect hardware claims.
- Artificially favorable benchmark conditions.
- Unnecessary architectural complexity.

Fix discovered problems before proceeding.

---

# 33. FINAL ACCEPTANCE CRITERIA

The project is considered complete only when the following are satisfied or explicitly marked as blocked with supporting evidence.

- Backline's actual source architecture has been inspected.
- The technical paper has been reviewed.
- Existing benchmark coverage has been documented.
- The research gap has been critically evaluated.
- Relevant external research has been reviewed.
- At least two substantive QEC workloads have been investigated.
- Decoder correctness has been validated.
- Static decoder-selection baselines exist.
- Adaptive routing policies exist.
- Deadline-aware execution has been evaluated.
- Policy overhead has been measured.
- Logical error rates have been calculated correctly.
- Tail latency has been evaluated with adequate samples.
- Deadline violations have been measured.
- Noise drift has been investigated.
- Reproducible experimental configurations exist.
- Raw measured results exist.
- Statistical uncertainty is reported.
- Actual Backline integration has been verified, or its absence is clearly disclosed.
- Hardware-specific claims match available hardware.
- Negative findings are documented.
- Tests are passing or failures are documented.
- Installation and reproduction instructions work.
- All significant research claims are traceable to evidence.
- A useful upstream contribution has been evaluated.

Do not force completion of optional features when they provide no research value.

Do not mark a blocked requirement as successfully implemented.

---

# 34. FINAL PROJECT REPORT

At the end of implementation, produce a structured final report containing:

## Research findings

- Original research question.
- Validated research gap.
- Existing functionality discovered in Backline.
- Novel contributions.
- Hypotheses supported.
- Hypotheses not supported.

## Engineering findings

- Implemented architecture.
- Actual Backline integration mechanism.
- Supported workloads.
- Supported decoders.
- Supported hardware.
- Important implementation decisions.

## Experimental findings

- Actual measured logical error rates.
- Actual latency distributions.
- Actual deadline-miss rates.
- Policy overhead.
- Statistical uncertainty.
- Conditions where adaptive routing helps.
- Conditions where adaptive routing fails.

## Verification

- Commands executed.
- Tests passed.
- Tests failed.
- Experiments completed.
- Experiments not completed.
- Reproduction instructions.

## Limitations

- Hardware limitations.
- Runtime limitations.
- Statistical limitations.
- Simulation limitations.
- Generalization limitations.
- Unresolved research questions.

## Contribution potential

- Components suitable for upstream contribution.
- Evidence of their usefulness.
- Recommended next steps.

---

# 35. FINAL INSTRUCTION

Do not optimize this project for superficial impressiveness.

Optimize it for technical credibility.

A smaller, scientifically valid, reproducible implementation is more valuable than a large repository containing unsupported features.

The project must be something that an experienced quantum computing researcher can inspect without immediately discovering fabricated claims, incorrect quantum assumptions, superficial Backline integration or misleading benchmarks.

Throughout implementation, continuously return to the original specification.

Research when uncertain.

Test before expanding.

Measure before claiming.

Document before forgetting.

Challenge assumptions before accepting conclusions.

Never fabricate results.

Begin with Phase 0: inspect the official Backline source code, technical paper, existing benchmarks and relevant research. Establish the actual research gap before committing to the final implementation architecture.
