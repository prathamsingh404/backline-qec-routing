"""Compare archived CPU measurements at a common, explicitly selected deadline."""
import argparse
import csv
import gzip
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def plot(root):
    evidence = root / "backline-evidence"
    with gzip.open(evidence / "memcpy.csv.gz","rt") as stream:
        trace = np.genfromtxt(stream,delimiter=",",names=True)
    parts = ["stage_ns","post_ns","collect_ns","total_ns"]
    if len(trace)!=10000 or not np.array_equal(sum(trace[k] for k in parts[:3]),trace["total_ns"]):
        raise ValueError("invalid transport trace")
    fig,(left,right) = plt.subplots(1,2,figsize=(10,4),layout="constrained")
    checksums = []
    for i,(backend,label) in enumerate([("portable_cpu","Python"),("native_matching","Native ABI"),
                                        ("backline_cpu","Backline QNode")]):
        paths = list((root/f"linux-{backend}").glob("*/summary.csv"))
        if len(paths)!=1:
            raise ValueError(f"expected one archived study for {backend}")
        meta = json.loads((paths[0].parent/"metadata.json").read_text())
        checksums.append({(c["seed"],c["deadline_ns"]):c["input_sha256"] for c in meta["cells"]})
        with paths[0].open(newline="") as stream:
            rows = [r for r in csv.DictReader(stream) if r["segment"]=="all"
                    and r["deadline_ns"]=="3000000" and r["policy"]=="static_fast"]
        for j,(key,marker) in enumerate([("median_us","o"),("p99_us","s")]):
            vals = np.array([float(r[key]) for r in rows])
            right.scatter(np.full(len(vals),i+j*0.12),vals,marker=marker,
                          color=["#0072B2","#D55E00"][j],label=key.split("_")[0] if i==0 else None)
    if not checksums[0] == checksums[1] == checksums[2]:
        raise ValueError("input streams differ between backends")
    for key in parts:
        q=np.linspace(.01,.999,200)
        left.plot(np.quantile(trace[key],q)/1000,q,label=key.split("_")[0])
    left.set(xscale="log",xlabel="Call interval (µs)",ylabel="Cumulative fraction",
             title="Steane, persistent memcpy session")
    right.set(yscale="log",ylabel="Measured service time (µs)",xticks=range(3),
              xticklabels=["Python","Native ABI","Backline QNode"],title="Surface memory, ordinary matching")
    left.legend()
    right.legend()
    for ext in ("svg","png"):
        fig.savefig(evidence/f"cpu-latency.{ext}",dpi=160)
    plt.close(fig)
    for key in parts:
        print(key,np.quantile(trace[key],[.5,.99])/1000)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=Path("results"))
    plot(parser.parse_args().results)
