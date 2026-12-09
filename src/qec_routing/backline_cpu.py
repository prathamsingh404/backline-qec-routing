"""Linux CPU experiment using the fixed-frame Catalyst beta-1 callback ABI."""
from contextlib import contextmanager
import ctypes as ct
from importlib.metadata import version
from threading import Lock

import numpy as np

from .workloads import Decoders, surface_circuit


_active = Lock()


def compiled_decode(path):
    import pennylane as qp

    callback = qp.CoprocessorFunction("matching_coprocessor", lib_path=str(path))
    controller = qp.Controller(name="controller", device=qp.device("lightning.qubit", wires=2))
    cop = qp.Coprocessor(name="matching", coprocessor_fn=callback)
    placement = qp.Backline(controller=controller, coprocessors=[cop], transport="memcpy")

    @qp.qjit(capture=True)
    @qp.qnode(placement)
    def run(payload, role):
        reply = qp.backline.decode(payload, decoder_id=role, bitpack=False, out_bytes=8)
        qp.cond(reply[0] == 1, qp.X)(0)
        qp.cond((reply[0] > 1) | (reply[1] != role), qp.X)(1)
        return qp.expval(qp.Z(0)), qp.expval(qp.Z(1))

    def decode(payload, role):
        prediction, valid = run(payload, np.uint32(role))
        prediction = float(prediction)
        if not (0.99 <= float(valid) <= 1.01 and 0.99 <= abs(prediction) <= 1.01):
            raise RuntimeError("unexpected matching responder readout")
        return int(prediction < 0)

    return decode


@contextmanager
def prepare_matching(case, path, backend):
    if version("pennylane-catalyst") != "0.16.0b1":
        raise ValueError("the fixed-frame CPU adapter requires Catalyst 0.16.0b1")
    if case.code != "surface":
        raise ValueError("the matching responder accepts surface-memory cases")
    dem = surface_circuit(case.distance, case.rounds, case.basis, case.prior).detector_error_model(
        decompose_errors=True)
    if dem.num_detectors > 64:
        raise ValueError("this Catalyst release transports at most 64 detector bits per shot")
    path = path.resolve(strict=True)
    lib = ct.CDLL(str(path))
    lib.matching_prepare.argtypes = [ct.c_char_p]
    lib.matching_release.argtypes = []
    lib.matching_release.restype = None
    fn = lib.matching_coprocessor
    fn.argtypes = [ct.c_void_p, ct.c_size_t, ct.c_void_p, ct.c_size_t, ct.c_void_p]
    fn.restype = ct.c_size_t

    def direct(payload, role):
        frame = payload.tobytes() + role.to_bytes(4, "little") + bytes(4)
        reply = (ct.c_uint8 * 8)()
        if fn(frame, len(frame), reply, 8, None) != 2 or reply[0] > 1 or reply[1] != role:
            raise RuntimeError("unexpected direct matching reply")
        return int(reply[0])

    with _active:
        if lib.matching_prepare(str(dem).encode()):
            raise ValueError("native matching graph construction failed")
        try:
            dispatch = compiled_decode(path) if backend == "backline_cpu" else direct

            def decoder(role):
                def run(syndrome):
                    payload = np.zeros(8, dtype=np.uint8)
                    packed = np.packbits(syndrome, bitorder="little")
                    payload[:len(packed)] = packed
                    return dispatch(payload, role)
                return run

            yield Decoders(("mwpm", "correlated_mwpm"), (decoder(0), decoder(1)), np.count_nonzero)
        finally:
            lib.matching_release()
