# Upstream coverage

| Inspected experiment | Work, hardware and trials | Timing and accuracy | Per-shot adaptive choice, deadline or drift |
|---|---|---|---|
| Paper Fig. 6 / Table III | VPK120 to CPU/GPU echo, CPU/GPU Steane LUT, GPU qLDPC BP-OSD. Software loop, one million iterations per cell. | FPGA clock, one 8-byte request/reply, first round excluded. Quantiles through p99.9 and maximum. LER and binomial intervals absent. | Fixed responder already benchmarked. Policy overhead and confidence escalation not found. |
| Paper Appendix A | Same five responders, hardware-paced back-to-back (one million) and randomly spaced (10,000) | Cadence and round-trip distributions, no per-shot logical labels. Throughput depends on pacing. | Arrival variability already benchmarked. Physical noise drift not found. |
| Demo 1 and remote demos | Encoded circuit and placement changes, local memcpy, verbs and remote hardware | Implemented functional demos. Demo 1 samples ten times on null.qubit. | Static placement. No paired deadline policy evaluation found. |
| Ising plus PyMatching | d=5, five rounds, X memory, neural pre-decoder and matching, CPU or MI210 | Published sample LER 0.0035 vs 0.0050. 5,000-shot runtime average excludes matching. Standalone ONNX median/p99 includes batch-size comparisons. No paired interval reported for the LER difference. | Hierarchy already implemented and benchmarked. Per-shot deadline selection not found. |
| Newer HSB/GH200 experiments | Additional backends and published traces | Additional hardware coverage, local reproduction unavailable. | Cannot verify general coverage beyond inspected artifacts. |

Noise strength, confidence, batching and throughput are unspecified where the cited measurement does not define them. Sources and pins are in [the inventory](source_inventory.md).
