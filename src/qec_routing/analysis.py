"""Per-repetition statistics and paired moving-block comparisons on chronological shots."""
import csv
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path

import numpy as np

from .config import read_config
from .experiment import HEADER, derive_seed


def wilson(k, n):
    z = 1.959963984540054
    p = k/n
    center = (p+z*z/(2*n))/(1+z*z/n)
    radius = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/(1+z*z/n)
    return max(0.,center-radius), min(1.,center+radius)


def block_interval(values, seed, block=100):
    """Non-overlapping complete contiguous blocks, with a length-weighted end block."""
    n = len(values)
    if n < 5*block:
        return None, None
    starts = np.arange(0,n,block)
    sums = np.add.reduceat(values.astype(float), starts)
    sizes = np.diff(np.append(starts,n))
    draws = np.random.default_rng(seed).integers(len(starts),size=(1000,len(starts)))
    means = sums[draws].sum(axis=1)/sizes[draws].sum(axis=1)
    return tuple(np.quantile(means,[.025,.975]))


def write_table(path, rows):
    if not rows:
        return
    with path.open("w",newline="",encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def stats(rows, key, stationary):
    def col(name):
        return np.fromiter((int(r[name]) for r in rows), dtype=np.int64)
    total = col("total_ns")
    err = col("logical_failure")
    miss = col("miss")
    strong = col("strong")
    success = 1-(err | miss)
    n = len(rows)
    deadline = int(key["deadline_ns"])
    over = total[miss.astype(bool)] - deadline
    independent = key["policy"] in ("static_fast","static_strong","random","syndrome","fast_then_strong")
    low, high = wilson(sum(err), n) if stationary and independent else (None, None)
    targets = [.5,.9,.95,.99,.999]
    pct = np.quantile(total, targets)/1000
    pred_rows = [r for r in rows if r["predicted_decode_ns"]]
    residual = np.array([int(r["decode_ns"])-float(r["predicted_decode_ns"]) for r in pred_rows])
    return dict(**key, n=n, failures=int(sum(err)), ler=err.mean(), ler_low=low, ler_high=high,
        misses=int(sum(miss)), miss_rate=miss.mean(), timely=success.mean(),
        operational_failure=1-success.mean(), mean_us=total.mean()/1000,
        median_us=pct[0], p90_us=pct[1],p95_us=pct[2],p99_us=pct[3],
        p999_us=pct[4] if n>=10000 else None,max_us=total.max()/1000,std_us=total.std()/1000,
        service_shots_s=1e9/total.mean(),overrun_mean_us=over.mean()/1000 if len(over) else None,
        overrun_p99_us=np.quantile(over,.99)/1000 if len(over) else None,
        strong=strong.mean(),escalation=col("escalated").mean(), fallback=col("fallback").mean(),
        feature_us=col("feature_ns").mean()/1000,policy_us=col("policy_ns").mean()/1000,
        decode_us=col("decode_ns").mean()/1000,update_us=col("update_ns").mean()/1000,
        prediction_mae_us=np.abs(residual).mean()/1000 if residual.size else None,
        underprediction=(residual>0).mean() if residual.size else None,
        deadline_prediction_accuracy=np.mean([(float(r["predicted_total_ns"])>deadline)==bool(int(r["miss"]))
                                             for r in pred_rows]) if pred_rows else None)


def analyze(run):
    run = Path(run)
    meta = json.loads((run/"metadata.json").read_text())
    if meta["status"] != "complete" or meta["schema"] != 1:
        raise ValueError("expected a complete schema-1 run")
    if hashlib.sha256((run/"config.json").read_bytes()).hexdigest() != meta["config_sha256"]:
        raise ValueError("stored configuration hash mismatch")
    cfg = read_config(run/"config.json")
    cases = {c.name:c for c in cfg.cases}
    summary, paired, curves, calibration = [], [], [], []
    expected = {(c.name,s,round(d*1000),p) for c in cfg.cases for s in cfg.seeds
                for d in cfg.deadlines_us for p in cfg.policies}
    seen = set()
    with gzip.open(run/"shots.csv.gz","rt", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames) != HEADER:
            raise ValueError("unexpected raw schema")
        cells = groupby(reader, lambda r:(r["case"],int(r["seed"]),int(r["deadline_ns"])))
        for (name, seed, deadline), records in cells:
            case = cases[name]
            outcomes = {}
            actual_ref = None
            for policy, group in groupby(records, lambda r:r["policy"]):
                identity = (name,seed,deadline,policy)
                if identity in seen or identity not in expected:
                    raise ValueError(f"unexpected or duplicated result group {identity}")
                seen.add(identity)
                rows = list(group)
                if len(rows) != cfg.shots or any(int(r["shot"])!=i for i,r in enumerate(rows)):
                    raise ValueError("incomplete or misordered shot sequence")
                key = dict(case=name, seed=seed, deadline_ns=deadline, policy=policy)
                act = [r["actual"] for r in rows]
                if actual_ref is not None and act != actual_ref:
                    raise ValueError("different ground truth across policies")
                actual_ref = act
                summary.append(stats(rows, dict(**key,segment="all",p=None),len(case.noise)==1))
                for seg, sub in groupby(rows, lambda r:int(r["segment"])):
                    summary.append(stats(list(sub),dict(**key,segment=seg,p=case.noise[seg]),True))
                lat = np.array([int(r["total_ns"])/1000 for r in rows])
                for q in [.01,.05,.10,.25,.5,.75,.9,.95,.99,.995,.999,1]:
                    if q == .999 and len(lat)<10000:
                        continue
                    curves.append(dict(**key,q=q,us=np.quantile(lat,q)))
                err = np.array([int(r["logical_failure"]) for r in rows])
                success = 1-(err | (lat > deadline/1000))
                outcomes[policy] = (err,success)
                if policy == "confidence":
                    # Assess the FAST model against the static-fast predictions below.
                    risk = np.array([float(r["fast_risk"]) for r in rows])
            if "confidence" in outcomes and "static_fast" in outcomes:
                failures = outcomes["static_fast"][0]
                for lower,upper in [(0,.01),(.01,.05),(.05,.1),(.1,.25),(.25,.5),(.5,1.001)]:
                    mask=(risk>=lower)&(risk<upper)
                    if mask.any():
                        calibration.append(dict(case=name,seed=seed,deadline_ns=deadline,
                            lower=lower,upper=upper,n=int(mask.sum()),predicted=risk[mask].mean(),
                            observed=failures[mask].mean(),brier=((risk[mask]-failures[mask])**2).mean()))
            for baseline in ("static_fast","static_strong"):
                if baseline not in outcomes:
                    continue
                for policy,(err,success) in outcomes.items():
                    if policy == baseline:
                        continue
                    diff = success-outcomes[baseline][1]
                    lo,hi = block_interval(diff,derive_seed(seed,60)) if len(case.noise)==1 else (None,None)
                    paired.append(dict(case=name,seed=seed,deadline_ns=deadline,policy=policy,
                        baseline=baseline,delta_timely=diff.mean(),low=lo,high=hi,
                        delta_ler=(err-outcomes[baseline][0]).mean(),
                        wins=int(sum(diff>0)),losses=int(sum(diff<0))))
    if seen != expected:
        raise ValueError("raw stream missing configured result groups")
    write_table(run/"summary.csv",summary)
    write_table(run/"paired.csv",paired)
    write_table(run/"quantiles.csv",curves)
    write_table(run/"calibration.csv",calibration)
    return summary
