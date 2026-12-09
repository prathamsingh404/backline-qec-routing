"""Prepared, synchronous decoders. Labels are returned separately from inputs."""
from dataclasses import dataclass
from typing import Callable

import numpy as np
import pymatching
import stim


@dataclass(frozen=True)
class Decoders:
    names: tuple[str, str]
    decode: tuple[Callable, Callable]
    weight: Callable
    fast_risk: Callable | None = None


def steane_signature(qubit: int, x: int, z: int) -> int:
    """Pack check columns (1..7) and commutation with logical Z^7, X^7."""
    column = qubit + 1
    return (column * x << 5) | (column * z << 2) | (z << 1) | x


def pauli_probabilities(p, shares):
    return np.array([1 - p, *(p * np.asarray(shares))])  # I, X, Y, Z


def steane_decoders(p, shares):
    # Convolve seven independent faults on the 8-bit syndrome/logical group.
    states = np.arange(256)
    mass = np.zeros(256)
    mass[0] = 1
    for q in range(7):
        signatures = [0, steane_signature(q, 1, 0), steane_signature(q, 1, 1),
                      steane_signature(q, 0, 1)]
        mass = sum(prob * mass[states ^ sig] for prob, sig in
                   zip(pauli_probabilities(p, shares), signatures, strict=True))
    joint = mass.reshape(64, 4)
    css = tuple(int(bool(s >> 3)) | (int(bool(s & 7)) << 1) for s in range(64))
    best = []
    risks = []
    for row, baseline in zip(joint, css, strict=True):
        # Preserve the baseline on numerical ties. Unreachable syndromes get risk 1.
        best.append(baseline if np.isclose(row[baseline], row.max(), atol=0, rtol=1e-12)
                    else int(row.argmax()))
        risks.append(1 - row[baseline] / row.sum() if row.sum() else 1.0)
    return Decoders(("css_lut", "joint_map_lut"), (css.__getitem__, tuple(best).__getitem__),
                    int.bit_count, tuple(risks).__getitem__)


def steane_samples(n, p, shares, rng):
    faults = rng.choice(4, size=(n, 7), p=pauli_probabilities(p, shares))
    packed = np.zeros(n, dtype=np.uint8)
    for q in range(7):
        lut = np.array([0, steane_signature(q, 1, 0), steane_signature(q, 1, 1),
                        steane_signature(q, 0, 1)], dtype=np.uint8)
        packed ^= lut[faults[:, q]]
    return (packed >> 2).tolist(), packed & 3


def repetition_samples(n, p, rng):
    errors = rng.random((n, 3)) < p
    edges = errors[:, :-1] ^ errors[:, 1:]
    return (edges[:, 0].astype(int) + 2 * edges[:, 1]).tolist(), errors[:, 0].astype(int)


def surface_circuit(distance, rounds, basis, p):
    return stim.Circuit.generated(
        f"surface_code:rotated_memory_{basis}", distance=distance, rounds=rounds,
        after_clifford_depolarization=p, before_round_data_depolarization=p,
        after_reset_flip_probability=p, before_measure_flip_probability=p,
    )


def prepare(case):
    if case.code == "steane":
        return steane_decoders(case.prior, case.shares)
    if case.code == "repetition":
        # The min-weight representative touches qubit 0 only for syndrome 01.
        lookup = (0, 1, 0, 0).__getitem__
        return Decoders(("majority_lut", "majority_control"), (lookup, lookup), int.bit_count)
    circuit = surface_circuit(case.distance, case.rounds, case.basis, case.prior)
    model = circuit.detector_error_model(decompose_errors=True)
    plain = pymatching.Matching.from_detector_error_model(model)
    correlated = pymatching.Matching.from_detector_error_model(model, enable_correlations=True)
    return Decoders(("mwpm", "correlated_mwpm"),
                    (lambda s: int(plain.decode(s)[0]),
                     lambda s: int(correlated.decode(s, enable_correlations=True)[0])),
                    np.count_nonzero)


def sample(case, count, p, seed):
    rng = np.random.default_rng(seed)
    if case.code == "repetition":
        return repetition_samples(count, p, rng)
    if case.code == "steane":
        return steane_samples(count, p, case.shares, rng)
    circuit = surface_circuit(case.distance, case.rounds, case.basis, p)
    detectors, observables = circuit.compile_detector_sampler(seed=seed).sample(
        count, separate_observables=True)
    return detectors, observables[:, 0]
