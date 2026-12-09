"""Figures summarize every seed, with units and a fixed policy color map."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from .config import POLICIES, read_config

COLORS = dict(zip(POLICIES, ["#0072B2","#D55E00","#999999","#009E73","#CC79A7",
                             "#56B4E9","#8064A2","#A06530","#303030","#B47B00","#8C564B","#007F70"],strict=True))


def read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def values(rows, field):
    return np.array([float(r[field]) for r in rows])


def mean(rows, field):
    return values(rows,field).mean()


def save(fig, directory, name):
    for ext in ("png","svg"):
        fig.savefig(directory/f"{name}.{ext}", dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot(run):
    run = Path(run)
    cfg = read_config(run/"config.json")
    stats = read(run/"summary.csv")
    quantiles = read(run/"quantiles.csv")
    out = run/"figures"
    out.mkdir(exist_ok=True)
    for index,case in enumerate(cfg.cases):
        all_rows = [r for r in stats if r["case"]==case.name and r["segment"]=="all"]
        budgets = sorted({int(r["deadline_ns"]) for r in all_rows})
        middle = budgets[len(budgets)//2]
        chosen = [r for r in all_rows if int(r["deadline_ns"])==middle]
        fig, axes = plt.subplots(2,3,figsize=(12,7),layout="constrained")
        ax_miss,ax_success,ax_tail,ax_rate,ax_cost,ax_trade=axes.flat
        trade=[]
        for j,policy in enumerate(cfg.policies):
            color=COLORS[policy]
            cells=[r for r in all_rows if r["policy"]==policy]
            at=[r for r in chosen if r["policy"]==policy]
            for ax,field in [(ax_miss,"miss_rate"),(ax_success,"timely")]:
                y=[values([r for r in cells if int(r["deadline_ns"])==b],field) for b in budgets]
                means=[a.mean() for a in y]
                ax.errorbar(np.array(budgets)/1000,means,yerr=[[max(0,m-a.min()) for m,a in zip(means,y)],
                    [max(0,a.max()-m) for m,a in zip(means,y)]],color=color,marker="o",ms=3,capsize=2)
            qs=[r for r in quantiles if r["case"]==case.name and r["policy"]==policy
                and int(r["deadline_ns"])==middle and float(r["q"])<1]
            levels=sorted({float(r["q"]) for r in qs})
            xs=[mean([r for r in qs if float(r["q"])==q],"us") for q in levels]
            ax_tail.plot(xs,1-np.array(levels),color=color,marker=".",ms=3)
            ax_rate.bar(j,mean(at,"strong"),color=color)
            ax_cost.bar(j,mean(at,"feature_us"),color=color,alpha=.45)
            ax_cost.bar(j,mean(at,"policy_us"),bottom=mean(at,"feature_us"),color=color)
            x=mean(at,"p99_us")
            y=mean(at,"ler")
            ax_trade.scatter(x,y,color=color,s=26)
            trade.append((x,y))
        frontier=[]
        for x,y in sorted(trade):
            if not frontier or y < frontier[-1][1]:
                frontier.append((x,y))
        ax_trade.plot(*zip(*frontier),ls="--",lw=1,color=".45")
        ax_miss.set(xlabel="Deadline (µs)",ylabel="Fraction late")
        ax_success.set(xlabel="Deadline (µs)",ylabel="Timely logical success")
        ax_tail.set(xlabel="Classical service latency (µs)",ylabel="Exceedance fraction",
                    xscale="log",yscale="log")
        ax_rate.set(ylabel="Fraction using strong decoder",ylim=(0,1.05))
        ax_cost.set(ylabel="Mean feature + decision cost (µs)")
        for ax in (ax_rate,ax_cost):
            ax.set_xticks(range(len(cfg.policies)),[str(i+1) for i in range(len(cfg.policies))])
            ax.set_xlabel("Policy (legend number)")
        ax_trade.set(xlabel="p99 latency (µs)",ylabel="Logical error rate")
        for ax in axes.flat:
            ax.grid(axis="y",alpha=.2)
        fig.suptitle(f"{case.name}  •  {cfg.shots:,} shots per seed  •  "
                     f"{middle/1000:g} µs for tail, routing, cost and frontier",fontsize=13)
        handles=[Line2D([],[],color=COLORS[p],marker="o",lw=0,label=f"{i+1}  {p}")
                 for i,p in enumerate(cfg.policies)]
        fig.legend(handles=handles,loc="outside lower center",ncols=min(4,len(handles)),frameon=False)
        save(fig,out,f"case-{index+1}")
        if "deadline_no_weight" in cfg.policies:
            fig,axes=plt.subplots(1,2,figsize=(10,3.8),layout="constrained")
            for j,policy in enumerate(cfg.policies):
                at=[r for r in chosen if r["policy"]==policy]
                qs=[r for r in quantiles if r["case"]==case.name and r["policy"]==policy
                    and int(r["deadline_ns"])==middle]
                levels=sorted({float(r["q"]) for r in qs})
                latency=[mean([r for r in qs if float(r["q"])==q],"us") for q in levels]
                axes[0].plot(latency,levels,color=COLORS[policy],marker=".",ms=3)
                axes[1].barh(j,mean(at,"timely"),color=COLORS[policy])
            axes[0].axvline(middle/1000,ls=":",color=".35")
            axes[0].set(xlabel="Classical service latency (µs)",ylabel="Cumulative fraction",
                        xscale="log",ylim=(0,1.02))
            axes[1].set(xlabel="Timely logical success",yticks=range(len(cfg.policies)),
                        yticklabels=cfg.policies)
            axes[1].invert_yaxis()
            fig.suptitle(f"{case.name}  •  decoder and policy ablations at {middle/1000:g} µs")
            save(fig,out,f"ablation-{index+1}")
        if len(case.noise)>1:
            fig,axes=plt.subplots(1,3,figsize=(11,3.5),layout="constrained")
            for policy in cfg.policies:
                seg=[r for r in stats if r["case"]==case.name and r["policy"]==policy
                     and int(r["deadline_ns"])==middle and r["segment"]!="all"]
                for ax,field,title in zip(axes,("strong","ler","timely"),
                    ("Fraction using strong decoder","Logical error rate","Timely logical success")):
                    ax.plot(range(len(case.noise)),[mean([r for r in seg if int(r["segment"])==i],field)
                            for i in range(len(case.noise))],color=COLORS[policy],marker=".",label=policy)
                    ax.set(xlabel="Noise segments in time order (p)",ylabel=title,
                           xticks=range(len(case.noise)),xticklabels=[f"{p:g}" for p in case.noise])
            fig.legend(handles=handles,loc="outside lower center",ncols=3,frameon=False)
            fig.suptitle(f"{case.name}  •  {middle/1000:g} µs budget")
            save(fig,out,f"drift-{index+1}")
    if len(cfg.cases)>1 and all(c.code=="surface" for c in cfg.cases):
        reference=cfg.cases[0]
        if all(len(c.noise)==1 for c in cfg.cases):
            fig,axes=plt.subplots(1,3,figsize=(11,3.5),layout="constrained")
            for policy in cfg.policies:
                rows=[r for r in stats if r["segment"]=="all" and r["policy"]==policy
                      and int(r["deadline_ns"])==middle]
                for c in cfg.cases:
                    group=[r for r in rows if r["case"]==c.name]
                    if c.basis==reference.basis and c.noise==reference.noise:
                        axes[0].scatter(c.distance,mean(group,"p99_us"),color=COLORS[policy])
                    if c.basis=="z" and c.distance==5:
                        axes[1].scatter(c.noise[0],mean(group,"ler"),color=COLORS[policy])
                    axes[2].scatter(mean(group,"median_us"),mean(group,"ler"),color=COLORS[policy])
            axes[0].set(xlabel="Code distance",ylabel="p99 latency (µs)")
            axes[1].set(xlabel="Circuit noise parameter p (d=5, Z)",ylabel="Logical error rate")
            axes[2].set(xlabel="Median latency (µs)",ylabel="Logical error rate")
            fig.legend(handles=handles,loc="outside lower center",ncols=3,frameon=False)
            save(fig,out,"scaling")
    if (run/"calibration.csv").exists():
        fig,ax=plt.subplots(figsize=(4,4),layout="constrained")
        for row in read(run/"calibration.csv"):
            ax.scatter(float(row["predicted"]),float(row["observed"]),s=18,color=COLORS["confidence"],alpha=.65)
        ax.plot([0,1],[0,1],color=".4",ls="--")
        ax.set(xlabel="Mean model risk within bin",ylabel="Observed CSS failure fraction",
               title="Steane fast-decoder calibration")
        save(fig,out,"calibration")
