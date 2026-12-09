"""Opt-in Linux check for the pinned Steane responder, with one byte per check."""
import argparse
from importlib import import_module
import json
from pathlib import Path
import sys
from time import perf_counter_ns


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--library", type=Path, required=True)
    parser.add_argument("--frontend", choices=("pennylane","pennylane2"), default="pennylane")
    args = parser.parse_args()
    if not sys.platform.startswith("linux") or not args.library.is_file():
        parser.error("requires a Linux Catalyst environment and a built Steane shared library")
    import jax.numpy as jnp
    import numpy as np
    qp = import_module(args.frontend)
    callback = qp.CoprocessorFunction("steane_coprocessor", lib_path=str(args.library.resolve()))
    ctrl = qp.Controller(name="cpu-controller",device=qp.device("lightning.qubit",wires=1))
    cop = qp.Coprocessor(name="steane",coprocessor_fn=callback)
    dev = qp.Backline(controller=ctrl,coprocessors=[cop],transport="memcpy")

    @qp.qjit(capture=True)
    @qp.qnode(dev)
    def check_bit(checks, mask):
        reply = qp.backline.decode(checks, bitpack=False, out_bytes=8)
        qp.cond((reply[0] & mask) != 0, qp.X)(0)
        return qp.expval(qp.Z(0))

    # Columns of the upstream check matrix, in physical qubit order.
    columns = (4,6,7,5,2,3,1)
    for syndrome in range(8):
        bits = jnp.array([(syndrome >> i) & 1 for i in (2,1,0)], dtype=jnp.uint8)
        low_byte = 0
        times = []
        for bit in range(8):
            mask = jnp.uint8(1 << bit)
            start = perf_counter_ns()
            value = float(np.asarray(check_bit(bits,mask)))
            times.append(perf_counter_ns()-start)
            if not np.isclose(abs(value),1):
                raise ValueError(f"invalid readout {value}")
            low_byte |= int(value < 0) << bit
        expected = columns.index(syndrome) if syndrome else 255
        if low_byte != expected:
            raise AssertionError((syndrome,low_byte,expected))
        print(json.dumps(dict(syndrome=syndrome,decoded_low_byte=low_byte,
              decoder="steane_coprocessor",qnode_wall_ns=times,first_includes_jit=syndrome==0)))


if __name__ == "__main__":
    main()
