"""Rebuild held-out policy comparisons and matched transport statistics."""
import argparse
import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from qec_routing.analysis import block_interval, write_table
from qec_routing.experiment import derive_seed




def manifest(run):
    meta = json.loads((run/"metadata.json").read_text())
    if meta["status"] != "complete":
        raise ValueError(f"incomplete {run}")
    return meta


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def comparisons(root):
    digests = {}
    for run in sorted((root/"python").iterdir()):
        cfg = json.loads((run/"config.json").read_text())
        session = cfg["seeds"][1]
        for cell in manifest(run)["cells"]:
            digests[session,cell["seed"]] = cell["input_sha256"]
        paired = {(r["seed"],r["deadline_ns"],r["policy"]):r for r in rows(run/"paired.csv")
                  if r["baseline"]=="static_fast"}
        for r in rows(run/"summary.csv"):
            if r["segment"]!="all":
                continue
            p = paired.get((r["seed"],r["deadline_ns"],r["policy"]),{})
            yield dict(backend="python",session=session,seed=r["seed"],budget_ns=r["deadline_ns"],
                       policy=r["policy"],n=r["n"],timely=r["timely"],ler=r["ler"],delta=p.get("delta_timely",0),
                       low=p.get("low",""),high=p.get("high",""))

    for run in sorted((root/"native").iterdir()):
        meta=manifest(run)
        session=meta["seed"]
        for seed,cell in meta["cells"]["5"].items():
            if cell["input_sha256"]!=digests[session,int(seed)]:
                raise ValueError("different native evaluation inputs")
        groups=defaultdict(list)
        with gzip.open(run/"shots.csv.gz","rt") as f:
            for r in csv.DictReader(f):
                budget=int(r["budget_ns"])
                ns=sum(int(r[k]) for k in ("feature_ns","decision_ns","decode_ns","update_ns"))
                correct=r["actual"]==r["prediction"]
                groups[int(r["seed"]),budget,r["policy"]].append(
                    (int(r["shot"]),int(correct and ns<=budget),int(not correct)))
        for (seed,budget,policy),values in groups.items():
            arr=np.asarray(values)
            base=np.asarray(groups[seed,budget,"static_fast"])
            if not all(np.array_equal(x[:,0],np.arange(meta["shots"])) for x in (arr,base)):
                raise ValueError("unpaired native observations")
            diff=arr[:,1]-base[:,1]
            lo,hi=block_interval(diff,derive_seed(seed,60))
            yield dict(backend="native",session=session,seed=seed,budget_ns=budget,policy=policy,
                       n=len(arr),timely=arr[:,1].mean(),ler=arr[:,2].mean(),delta=diff.mean(),
                       low=lo,high=hi)


def runtime(root):
    signatures={}
    for mode in ("current","legacy"):
        for run in sorted((root/mode).iterdir()):
            meta=manifest(run)
            groups=defaultdict(list)
            with gzip.open(run/"shots.csv.gz","rt") as f:
                for r in csv.DictReader(f):
                    groups[int(r["distance"]),r["path"]].append(r)
            for (d,path),data in groups.items():
                key=(meta["seed"],d)
                cells=meta["cells"][str(d)]
                signature=(cells["input_sha256"],[(int(r["shot"]),int(r["role"]),int(r["prediction"]),
                                                   int(r["actual"])) for r in data])
                if signature!=signatures.setdefault(key,signature) or [x[0] for x in signature[1]]!=list(range(meta["shots"])):
                    raise ValueError(f"mismatched runtime inputs or outputs for {key}")
                times=np.array([int(r["ns"]) for r in data])/1000
                yield dict(mode=mode,seed=meta["seed"],distance=d,path=path,n=len(data),
                           detectors=cells["detectors"],median_us=np.median(times),p99_us=np.quantile(times,.99))


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("review-results"))
    root = parser.parse_args().root
    write_table(root/"policy-comparisons.csv",list(comparisons(root)))
    write_table(root/"matched-runtime.csv",list(runtime(root)))
