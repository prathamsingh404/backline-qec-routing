from itertools import product
from types import SimpleNamespace

import numpy as np
import pytest
import stim
import pymatching

from qec_routing.workloads import prepare, sample, steane_decoders, steane_signature, surface_circuit


def test_repetition_all_error_patterns():
    case = SimpleNamespace(code="repetition")
    decoder = prepare(case).decode[0]
    for a, b, c in product(range(2), repeat=3):
        assert (decoder((a ^ b) | ((b ^ c) << 1)) != a) == (a+b+c >= 2)


def test_steane_stabilizer_and_logical_equivalence():
    pair = steane_decoders(0.02, [1/3]*3)
    for x, z in [(1, 0), (0, 1), (1, 1)]:
        for q in range(7):
            sig = steane_signature(q, x, z)
            for decode in pair.decode:
                assert decode(sig >> 2) == sig & 3
        # Verify the three rows of the Hamming check matrix act trivially.
        for mask in (0b1010101, 0b1100110, 0b1111000):
            assert np.bitwise_xor.reduce([steane_signature(q, x, z) for q in range(7)
                                          if mask >> q & 1]) == 0
        logical = np.bitwise_xor.reduce([steane_signature(q, x, z) for q in range(7)])
        assert logical == x + 2*z
        assert pair.decode[1](0) == 0


def test_joint_map_against_independent_pauli_enumeration():
    # Independent parity-check and Pauli commutation oracle on all 4^7 patterns.
    n = np.arange(4**7)
    faults = (n[:, None] >> (2*np.arange(7))) & 3
    x = (faults == 1) | (faults == 2)
    z = faults >= 2
    checks = np.array([[1,0,1,0,1,0,1],[0,1,1,0,0,1,1],[0,0,0,1,1,1,1]])
    sx = (x @ checks.T % 2) @ [1,2,4]
    sz = (z @ checks.T % 2) @ [1,2,4]
    labels = x.sum(1) % 2 + 2*(z.sum(1) % 2)
    probs = np.array([.9,.015,.08,.005])
    mass = np.bincount((8*sx+sz)*4+labels, weights=probs[faults].prod(1)).reshape(64,4)
    pair = steane_decoders(.1, [.15,.8,.05])
    for s, row in enumerate(mass):
        assert row[pair.decode[1](s)] == pytest.approx(max(row), abs=1e-15)
        assert pair.fast_risk(s) == pytest.approx(1-row[pair.decode[0](s)]/sum(row))


def test_steane_syndrome_against_encoded_stim_state():
    masks = (0b1010101, 0b1100110, 0b1111000)
    stabilizers = [stim.PauliString("".join(pauli if mask >> q & 1 else "_"
                                          for q in range(7)))
                   for pauli in ("X","Z") for mask in masks]
    for q in range(7):
        for fault, x, z in [("x",1,0),("y",1,1),("z",0,1)]:
            sim = stim.TableauSimulator()
            sim.set_state_from_stabilizers(stabilizers + [stim.PauliString("Z"*7)])
            getattr(sim, fault)(q)
            bits = [int(sim.peek_observable_expectation(check) < 0) for check in stabilizers]
            observed = sum(bit << i for i,bit in enumerate(bits))
            assert observed == steane_signature(q,x,z) >> 2


@pytest.mark.parametrize("basis", ["x","z"])
def test_surface_output_matches_batched_reference(basis):
    case = SimpleNamespace(code="surface", prior=.01, distance=3, rounds=3, basis=basis)
    decoders = prepare(case)
    for p in [0, .01]:
        det, obs = sample(case, 120, p, 42)
        assert np.array_equal(det, sample(case, 120, p, 42)[0])
        if p == 0:
            assert not (det.any() or obs.any())
        dem = surface_circuit(3, 3, basis, .01).detector_error_model(decompose_errors=True)
        for mode, decode in enumerate(decoders.decode):
            matching = pymatching.Matching.from_detector_error_model(dem, enable_correlations=bool(mode))
            expected = matching.decode_batch(det, enable_correlations=bool(mode))[:, 0]
            assert np.array_equal([decode(s) for s in det], expected)
