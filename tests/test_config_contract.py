import json
from pathlib import Path

import pytest

from qec_routing.config import read_config


def study():
    return json.loads(Path("configs/experiments/smoke.json").read_text())


def load(tmp_path, data):
    path = tmp_path / "study.json"
    path.write_text(json.dumps(data))
    return read_config(path)


def test_frozen_study_has_no_mutable_noise_or_channel_lists(tmp_path):
    data = study()
    data["cases"] = [
        dict(
            name="example",
            code="steane",
            prior=0.1,
            noise=[0.1],
            shares=[0.5, 0.25, 0.25],
        )
    ]
    case = load(tmp_path, data).cases[0]
    assert case.noise == (0.1,)
    assert case.shares == (0.5, 0.25, 0.25)
    assert len({case, case}) == 1


@pytest.mark.parametrize("key", ["seeds", "policies", "deadlines_us"])
def test_nested_input_rejected_before_duplicate_check(tmp_path, key):
    data = study()
    data[key] = [[]]
    with pytest.raises(ValueError, match=key):
        load(tmp_path, data)


@pytest.mark.parametrize("bad", [None, {}, {"name": "partial"}])
def test_malformed_case(tmp_path, bad):
    data = study()
    data["cases"] = [bad]
    with pytest.raises(ValueError, match="invalid case fields"):
        load(tmp_path, data)
