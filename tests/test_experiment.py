import csv
from dataclasses import replace
import gzip
import json
from pathlib import Path
import random

import numpy as np
import pytest

from qec_routing.analysis import analyze, block_interval, wilson
from qec_routing.cli import main
from qec_routing.config import read_config
from qec_routing.experiment import benchmark, generate, HEADER
from qec_routing.routing import Router
from qec_routing.workloads import Decoders

SMOKE = Path(__file__).resolve().parents[1] / "configs/experiments/smoke.json"


@pytest.mark.parametrize("key,value", [("warmup",0),("policies",["oracle"]),
    ("deadlines_us",[float("nan")]),("deadlines_us",[1.0001,1.0002]),
    ("seeds",[1,1]),("shots",False),("policies",["confidence"])])
def test_bad_configs(tmp_path,key,value):
    data=json.loads(SMOKE.read_text())
    data[key]=value
    path=tmp_path/"bad.json"
    path.write_text(json.dumps(data))
    assert main(["validate","--config",str(path)]) == 1


def test_noise_schedule_and_seeds():
    case=replace(read_config(SMOKE).cases[0],noise=[0,.45,0])
    det,actual,segments=generate(case,100,3)
    assert [segments.count(i) for i in range(3)] == [33,33,34]
    assert not any(actual[:33]+actual[-34:])
    assert generate(case,100,3) == (det,actual,segments)
    assert generate(case,100,4)[0] != det


def test_router_only_sees_input_and_completed_history(monkeypatch):
    import qec_routing.routing as routing
    ticks=iter(range(0,10000,10))
    monkeypatch.setattr(routing,"now",lambda:next(ticks))
    calls=[]
    def decode(index):
        def run(s):
            calls.append((index,s))
            return index
        return run
    pair=Decoders(("a","b"),(decode(0),decode(1)),int.bit_count)
    router=Router(pair,"deadline",100,2,.1,[10,90],random.Random(1),0,0,.5)
    # 20 ns already spent. Preferred strong does not fit; fast fits.
    output=router.run(3)
    assert output[0:3] == (0,0,0)
    assert calls == [(0,3)]
    assert output[6] == 30
    router.budget_ns=1
    assert router.run(3)[2] == 1
    router.policy="fast_then_strong"
    out=router.run(3)
    assert calls[-2:] == [(0,3),(1,3)]
    assert out[1] and out[-4] >= out[-5]
    assert out[-2] == sum([out[7],out[8],out[-4],out[-3]])


def test_stats():
    assert wilson(0,100)[1] == pytest.approx(.0369935,abs=1e-6)
    assert block_interval(np.zeros(600),7) == (0,0)
    assert block_interval(np.zeros(30),7) == (None,None)


@pytest.mark.parametrize("block_shots",[None,7])
def test_pipeline_and_stored_schema(tmp_path,block_shots):
    cfg=json.loads(SMOKE.read_text())
    cfg.update(shots=60,warmup=10,block_shots=block_shots)
    path=tmp_path/"config.json"
    path.write_text(json.dumps(cfg))
    run=benchmark(path,tmp_path)
    summary=analyze(run)
    with gzip.open(run/"shots.csv.gz","rt") as f:
        reader=csv.DictReader(f)
        assert tuple(reader.fieldnames) == HEADER
        rows=list(reader)
    assert len(rows)==3*6*60
    assert all(int(r["total_ns"]) == sum(int(r[k]) for k in ("feature_ns","policy_ns","decode_ns","update_ns")) for r in rows)
    assert all(int(r["miss"]) == (int(r["total_ns"]) > int(r["deadline_ns"])) for r in rows)
    assert all(int(r["logical_failure"]) == (r["prediction"]!=r["actual"]) for r in rows)
    assert all(r["p999_us"] is None for r in summary)
    assert len({r["case"] for r in summary})==3
    assert json.loads((run/"metadata.json").read_text())["status"]=="complete"

def test_calibrated_quantile_and_bounded_refresh(monkeypatch):
    from qec_routing import routing
    ticks = iter(range(0, 100000, 10))
    monkeypatch.setattr(routing, "now", lambda: next(ticks))
    pair = Decoders(("fast", "strong"), (lambda s: 0, lambda s: 1), int.bit_count)
    router = Router(pair, "deadline_quantile", 100, 2, .1, [10, 90],
                    random.Random(1), 0, 0, .5, weight_quantiles=((10, 90), (20, 30), (30, 40)))
    assert router.run(3)[0] == 0
    assert router.run(15)[0] == 1
    assert router.estimates == [10, 90]
    router.policy = "deadline_refresh"
    roles = [router.run(0)[0] for _ in range(70)]
    assert [i for i, role in enumerate(roles) if role] == [32, 65]
