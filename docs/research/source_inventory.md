# Source inventory

Inspected 2026-12-09. The December Backline checkout and the two November beta tags are separate revisions.

| Source | Material inspected | What it establishes |
|---|---|---|
| [Xanadu / PennyLaneAI Backline, Dec 4](https://github.com/PennyLaneAI/backline/tree/7cf53dffd52a6ba8d7a8720e661daa1e7b711faa) | INSTALL.md, demos 1–5 inventory, local demo and placement, benchmarks/bench.py, data/main-text and appendix guides | Linux deployments, four installation tiers, separate benchmark timing path |
| [PennyLane beta](https://github.com/PennyLaneAI/pennylane/tree/890fe14364085fdaaa6a4dfaf3973d969c3b216e/pennylane/backline) | placement.py, device.py, functions.py, decode.py, onnx.py, decoders/triton | Frontend, buffer handling and extension interfaces |
| [Catalyst beta](https://github.com/PennyLaneAI/catalyst/tree/60832953cd728876053e27671561e5d2ef493f41/runtime/lib/transport) | memcpy/MessageWorker.cpp, common/coproc/cpu/steane_decoder_fn.cpp, SteaneLut.hpp, compiler LowerDecodeToTransport | Worker lifecycle and correction encoding |
| [Backline paper, Sept 2026](https://arxiv.org/html/2609.09270v1) | §§IV–V, Fig. 6, Table III and Appendix A | FPGA-clock echo and decoder round trips on VPK120 and CPU/MI210, including tail and warm-up scope |
| [Official Ising walkthrough](https://www.pennylane.ai/demos/backline-ising-decoders) | Accuracy and Performance sections | Fixed neural pre-decoding plus controller matching, CPU/GPU placement, single and batched timings |
| [PR 23](https://github.com/PennyLaneAI/backline/pull/23), [PR 22](https://github.com/PennyLaneAI/backline/pull/22), [Catalyst release](https://github.com/PennyLaneAI/catalyst/releases/tag/v0.16.0b2) | Recent merged changes and release metadata | Demo imports switched to pennylane2 after the beta tags. Wheel availability requires separate verification. |
| [AMD engineering overview](https://www.amd.com/en/developer/resources/technical-articles/2026/unlocking-real-time-speed-for-the-quantum-ecosystem.html) | GPU/FPGA deployment walkthrough | Vendor context for the reference system |

These sources establish specific implementations and experiments. Coverage outside the inspected revisions is uncertain.
