"""Replay pinned workload streams and independently check every archived decoder result."""
import argparse
import csv
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path

import numpy as np

from qec_routing.config import read_config
from qec_routing.experiment import generate
from qec_routing.workloads import prepare


def verify(run):
    cfg=read_config(run/"config.json")
    meta=json.loads((run/"metadata.json").read_text())
    if meta["config_sha256"] != hashlib.sha256((run/"config.json").read_bytes()).hexdigest():
        raise ValueError(f"{run}: configuration digest mismatch")
    cases={c.name:c for c in cfg.cases}
    manifest={(c["case"],c["seed"],c["deadline_ns"]): c for c in meta["cells"]}
    with (run/"summary.csv").open(newline="", encoding="utf-8") as f:
        summary={(r["case"],int(r["seed"]),int(r["deadline_ns"]),r["policy"]):r
                 for r in csv.DictReader(f) if r["segment"]=="all"}
    count=0
    with gzip.open(run/"shots.csv.gz","rt",newline="") as f:
        for (name,seed),trial in groupby(csv.DictReader(f),lambda r:(r["case"],int(r["seed"]))):
            case=cases[name]
            inputs,labels,segments=generate(case,cfg.shots,seed)
            digest=hashlib.sha256(np.asarray(inputs,dtype=np.uint8).tobytes()+bytes(labels)).hexdigest()
            pair=prepare(case)
            expected=[[decoder(s) for s in inputs] for decoder in pair.decode]
            for (deadline,policy),rows in groupby(trial,lambda r:(int(r["deadline_ns"]),r["policy"])):
                if digest!=manifest[name,seed,deadline]["input_sha256"]:
                    raise ValueError(f"{run}: workload digest differs (check Stim version and SIMD)")
                n=failures=misses=timely=0
                for row in rows:
                    role=int(row["strong"])
                    pred=expected[role][n]
                    fail=pred!=labels[n]
                    total=sum(int(row[k]) for k in ("feature_ns","policy_ns","decode_ns","update_ns"))
                    miss=total>deadline
                    observed=tuple(int(row[k]) for k in ("shot","segment","prediction","actual",
                                                           "logical_failure","total_ns","miss"))
                    if observed!=(n,segments[n],pred,labels[n],fail,total,miss):
                        raise ValueError((run,name,seed,deadline,policy,n,"shot mismatch"))
                    n+=1
                    failures+=fail
                    misses+=miss
                    timely+=not (fail or miss)
                ref=summary.pop((name,seed,deadline,policy))
                if (n,failures,misses)!=(cfg.shots,int(ref["failures"]),int(ref["misses"])) or not np.isclose(timely/n,float(ref["timely"])):
                    raise ValueError((run,name,policy,"aggregate mismatch"))
                count+=n
    wanted=cfg.shots*len(cfg.seeds)*len(cfg.deadlines_us)*len(cfg.policies)*len(cfg.cases)
    if count!=wanted or summary or meta["status"]!="complete":
        raise ValueError(f"{run}: incomplete evidence")
    return count


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("runs",type=Path,nargs="+")
    for directory in parser.parse_args().runs:
        print(f"{directory}: {verify(directory):,} policy-shot records verified",flush=True)
