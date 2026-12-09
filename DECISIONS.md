# Decisions

For the Linux integration use Backline revision 7d9f366 with the upstream beta-1 wheels and Python 3.12 in a separate WSL2 distribution. Use a circuit that fits the release's eight-byte detector payload. Keep the same native responder and replayed inputs for direct and QNode calls. Record persistent-session transport timings in a separate Steane experiment because its workload and timing boundaries differ.

Use a CPU-first paired experiment. Existing work covers switching and hierarchical decoding. The question here is whether observable features and historical costs improve timely logical success after paying decision overhead on two different workloads. Existing implementations support a richer comparison than an intentionally weakened decoder: compare independent CSS recovery with joint coset maximum likelihood for Steane, and ordinary with correlated PyMatching for surface memory. Treat fast/strong as policy role names until measured. Both Steane rules can be tabulated. Charge each only its actual lookup cost.

Use Python 3.11 in a local virtual environment. Run Linux Backline checks separately. Leave the broken registered WSL disk and system configuration untouched.

The held-out fixed-estimate policy chose ordinary MWPM on every shot and still beat its static comparator in a different long timing block. This observation challenges a causal reading of the timing difference. Repeat the same 100,000 inputs and six policies with 128-shot blocks. Rotate the initial seeded order by one place per block and preserve each policy's history. Analyze this sensitivity run separately from the prespecified three-seed sweep.
