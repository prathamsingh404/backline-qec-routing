# Backline execution path

```mermaid
flowchart TD
  A[Demo 1 encoded GHZ QNode] --> B[Backline device and placement]
  B --> C[Catalyst QEC and transport passes]
  C --> D[Local CPU controller session]
  D --> E[Memcpy request ring]
  E --> F[MessageWorker invokes bound Steane function]
  F --> G[Reply slot]
  G --> D
```

In demo 1 the device is null.qubit, with a local CPU coprocessor bound to the steane_coprocessor symbol and a shared library. Placement describes node hardware, transport and optional executor deployment. qjit captures and compiles the circuit. For an encoded gate, LowerDecodeToTransport lowers a correction round and InjectTransportSession establishes its lifecycle. Explicit backline.decode instead resolves a named session, optionally packs bits, stages bytes and a decoder ID, posts the work and waits for the reply. IDs select functions within an endpoint. The endpoint itself comes from placement. GPU Triton and ONNX functions have their own preparation paths. Remote executors and RDMA require additional deployment and fabric setup. [PennyLane](https://github.com/PennyLaneAI/pennylane/tree/890fe14364085fdaaa6a4dfaf3973d969c3b216e/pennylane/backline) · [Compiler passes](https://github.com/PennyLaneAI/catalyst/tree/60832953cd728876053e27671561e5d2ef493f41/mlir/lib/Transport/Transforms)

MessageWorker owns the request/reply storage. It binds a callback/context before starting its worker thread, polls a sequence number, passes borrowed buffers and lengths to the callback, checks the returned length or error sentinel and seals the reply. Stop joins the worker. The Steane symbol reads three check bytes in most-significant-check-first order and writes a signed 64-bit qubit index (-1 for no correction). Its X and Z tables coincide, so this particular symbol ignores the decoder ID. A portable logical prediction cannot be substituted directly for that physical index. [Worker](https://github.com/PennyLaneAI/catalyst/blob/60832953cd728876053e27671561e5d2ef493f41/runtime/lib/transport/memcpy/MessageWorker.cpp) · [Reference responder](https://github.com/PennyLaneAI/catalyst/blob/60832953cd728876053e27671561e5d2ef493f41/runtime/lib/transport/common/coproc/cpu/steane_decoder_fn.cpp)

The benchmark driver uses runtime_call to time a fixed round trip inside the target clock domain. The portable study times synchronous host calls from receipt of a sampled syndrome to a usable logical prediction. Each boundary answers a separate question.
