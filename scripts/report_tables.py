"""Aggregate archived summary rows. The final column keeps each source run traceable."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
import sys

from qec_routing.analysis import wilson


def aggregate(root):
    for path in sorted(root.glob("*/*/summary.csv")):
        with path.open(newline="",encoding="utf-8") as f:
            groups=defaultdict(list)
            for row in csv.DictReader(f):
                if row["segment"]=="all":
                    groups[row["case"],row["deadline_ns"],row["policy"]].append(row)
        for (case,budget,policy),rows in groups.items():
            n=sum(int(r["n"]) for r in rows)
            failures=sum(int(r["failures"]) for r in rows)
            misses=sum(int(r["misses"]) for r in rows)
            result=dict(study=path.parents[1].name,case=case,deadline_us=int(budget)/1000,
                        policy=policy,n=n,failures=failures,ler=failures/n,misses=misses,
                        miss_rate=misses/n)
            if all(r["ler_low"] for r in rows):
                result["ler_low"],result["ler_high"]=wilson(failures,n)
            else:
                result.update(ler_low="",ler_high="")
            for k in ("timely","median_us","p99_us","p999_us","feature_us","policy_us","strong",
                      "fallback","prediction_mae_us","deadline_prediction_accuracy"):
                result[k]=sum(float(r[k])*int(r["n"]) for r in rows)/n if all(r[k] for r in rows) else ""
            result["timely_min_seed"]=min(float(r["timely"]) for r in rows)
            result["timely_max_seed"]=max(float(r["timely"]) for r in rows)
            result["run_id"]=path.parent.name
            yield result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=Path("results"))
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    rows=list(aggregate(args.results))
    if not rows:
        parser.error("no results/STUDY/RUN/summary.csv files")
    stream=args.out.open("w",newline="",encoding="utf-8") if args.out else sys.stdout
    try:
        writer=csv.DictWriter(stream,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    finally:
        if args.out:
            stream.close()


if __name__=="__main__":
    main()
