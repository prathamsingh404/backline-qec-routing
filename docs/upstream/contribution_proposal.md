# Proposed upstream contribution

A small, known-answer test for the local CPU Steane example would let a contributor distinguish a functioning compiled responder from a circuit that merely returns plausible samples. Demo 1 already covers construction, dispatch and teardown. Its null-device GHZ samples provide limited information about which physical index the callback returned. The standalone test in native/tests/check_upstream_steane.cpp links to the unmodified official responder and checks all eight input syndromes for both IDs and four invalid argument combinations. The callback is stateless and needs no allocator or new native dependency. This host verified all twenty cases.

The compiled QNode check now passes on all eight Steane syndromes using the beta-1 memcpy transport. The returned physical index was reconstructed from the QNode readouts and compared with the expected check column. This test can be proposed independently of the routing framework. [Run evidence](../../results/backline-evidence/steane.jsonl)

The measured native matching adapter pins PyMatching v2.4.0, prepares ordinary and correlated graphs, validates the frame and returns a prediction with its decoder ID. All 18,432 QNode observations matched independent reference replay. The adapter targets the beta-1 fixed frame. Upstream adoption would require adapting the callback to the target revision and testing those semantics there. [Implementation and measurements](../backline_cpu.md)

The scoped test and replayable policy comparison can be reviewed independently of any core API change. The local results support contributing a known-answer example and paired benchmark. They provide little basis for changing core scheduling on the tested distance-3 workload.

The follow-up built and checked the separate six-argument adapter on the tagged and development Catalyst runtime. See the [measured results and standalone upstream test command](../review-validation.md).
