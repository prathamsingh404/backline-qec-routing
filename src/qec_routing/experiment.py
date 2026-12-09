import csv
from contextlib import ExitStack
from datetime import datetime, timezone
import gzip
import hashlib
from importlib import metadata, util
import json
import os
from pathlib import Path
import platform
import random
import shutil
import subprocess
from tempfile import TemporaryFile
from time import get_clock_info, perf_counter_ns as now
from uuid import uuid4

import numpy as np

from .config import read_config
from .routing import Router
from .workloads import prepare, sample

HEADER = ("case", "seed", "deadline_ns", "policy", "shot", "segment", "strong", "escalated",
          "fallback", "weight", "fast_risk", "predicted_decode_ns", "predicted_total_ns", "feature_ns", "policy_ns",
          "first_decode_ns", "decode_ns", "update_ns", "total_ns", "prediction", "actual",
          "logical_failure", "miss")


def command(args, cwd=None):
    try:
        return subprocess.check_output(args, stderr=subprocess.DEVNULL, cwd=cwd,
                                       text=True, timeout=5).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def environment():
    packages = {}
    for lib in ("numpy", "scipy", "stim", "pymatching", "matplotlib", "pennylane-catalyst",
                "pennylane", "pennylane-lightning", "jax", "jaxlib"):
        try:
            packages[lib] = metadata.version(lib)
        except metadata.PackageNotFoundError:
            packages[lib] = None
    gpu = command(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"])
    cpu = platform.processor()
    if platform.system() == "Linux" and Path("/proc/cpuinfo").exists():
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                cpu = line.partition(":")[2].strip()
                break
    if os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
            cpu = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    return dict(python=platform.python_version(), os=platform.platform(), cpu=cpu,
                logical_cpus=os.cpu_count(),
                affinity=sorted(os.sched_getaffinity(0)) if hasattr(os,"sched_getaffinity") else None, nvidia_gpu=gpu, versions=packages,
                backend="portable_cpu", backline_verified=False,
                catalyst_importable=util.find_spec("catalyst") is not None,
                thread_env={k:os.getenv(k) for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS",
                                                       "MKL_NUM_THREADS")})


def derive_seed(seed, stream, segment=0):
    return int(np.random.SeedSequence([seed, stream, segment]).generate_state(1)[0])


def save_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def calibration(case, pair, size, seed):
    inputs, _ = sample(case, size, case.prior, derive_seed(seed, 10))
    costs = [[], []]
    weights = []
    for i, s in enumerate(inputs):
        weights.append(int(pair.weight(s)))
        for index in (i % 2, 1-i % 2):
            start = now()
            pair.decode[index](s)
            costs[index].append(now()-start)
    medians = [float(np.median(x)) for x in costs]
    # Replay the decision path without final evaluation data. Estimate the gap between
    # actual completion and the probe's elapsed-at-decision plus actual decode time.
    probe = Router(pair, "deadline", 10**9, case.threshold, case.risk_threshold,
                   medians.copy(), random.Random(0), 0., 0., 0.)
    reserves = []
    for s in inputs:
        result = probe.run(s)
        elapsed_at_decision = result[6] - result[5]
        reserves.append(result[-2] - elapsed_at_decision - result[-4])
    # Only calibration shots enter these distributions.
    bins = (np.asarray(weights) >= 4).astype(int) + (np.asarray(weights) >= 10)
    quantiles = []
    for group in range(3):
        selected = bins == group
        quantiles.append([float(np.quantile(np.asarray(x)[selected] if selected.sum() >= 8 else x, .75))
                          for x in costs])
    return dict(weight_quantiles=quantiles, medians=medians, reserve_ns=float(np.median(reserves)),
                first_calls=[x[0] for x in costs], mean_weight=float(np.mean(weights)),
                random_fraction=float(np.mean(np.array(weights) >= case.threshold)))


def generate(case, size, seed):
    inputs, labels, segments = [], [], []
    for i, p in enumerate(case.noise):
        n = size*(i+1)//len(case.noise) - size*i//len(case.noise)
        det, obs = sample(case, n, p, derive_seed(seed, 20, i))
        inputs.extend(det)
        labels.extend(map(int, obs))
        segments.extend([i]*n)
    return inputs, labels, segments


def measure_cell(stream, case, seed, deadline, order, pair, cal, inputs, labels, segments,
                 block_shots):
    routers = {p: Router(pair, p, deadline, case.threshold, case.risk_threshold,
                         cal["medians"].copy(), random.Random(derive_seed(seed,40)),
                         cal["mean_weight"], cal["mean_weight"], cal["random_fraction"],
                         cal["reserve_ns"], cal["weight_quantiles"]) for p in order}
    # Separate spools keep the raw format grouped while rotating actual execution.
    with ExitStack() as stack:
        spools = {}
        if block_shots is not None:
            for policy in order:
                spools[policy] = stack.enter_context(TemporaryFile(mode="w+t", newline="",
                                                                   encoding="utf-8"))
        writers = {p:csv.writer(spools.get(p,stream)) for p in order}
        size = block_shots or len(inputs)
        for block,start in enumerate(range(0,len(inputs),size)):
            offset = block % len(order)
            for policy in order[offset:] + order[:offset]:
                router = routers[policy]
                writer = writers[policy]
                for i in range(start,min(start+size,len(inputs))):
                    metrics = router.run(inputs[i])
                    actual = labels[i]
                    writer.writerow((case.name, seed, deadline, policy, i, segments[i],
                        *metrics, actual, int(metrics[-1] != actual), int(metrics[-2] > deadline)))
        for spool in spools.values():
            spool.seek(0)
            shutil.copyfileobj(spool,stream)


def benchmark(config_path, root, backend="portable_cpu", library=None):
    cfg = read_config(config_path)
    if backend not in ("portable_cpu", "native_matching", "backline_cpu"):
        raise ValueError("unknown backend")
    if (library is None) != (backend == "portable_cpu"):
        raise ValueError("supply a responder library for native_matching and backline_cpu")
    timestamp = datetime.now(timezone.utc)
    run = Path(root) / (timestamp.strftime("%Y%m%dT%H%M%SZ-") + uuid4().hex[:8])
    run.mkdir(parents=True)
    config_bytes = Path(config_path).read_bytes()
    (run / "config.json").write_bytes(config_bytes)
    source = Path(__file__).resolve().parent
    meta = dict(schema=1, run_id=run.name, timestamp=timestamp.isoformat(),
                config_sha256=hashlib.sha256(config_bytes).hexdigest(),
                git=command(["git","rev-parse","HEAD"], source),
                git_status=command(["git","status","--porcelain","--untracked-files=no"], source),
                environment=environment(), clock=vars(get_clock_info("perf_counter")),
                study_backline_revision="7cf53dffd52a6ba8d7a8720e661daa1e7b711faa",
                batch_size=1, status="running", cells=[])
    intervals = []
    for _ in range(1000):
        start = now()
        intervals.append(now()-start)
    meta["timer_pair_median_ns"] = float(np.median(intervals))
    meta["environment"]["backend"] = backend
    if library is not None:
        meta["responder_sha256"] = hashlib.sha256(library.read_bytes()).hexdigest()
        meta["execution_backline_revision"] = "7d9f3660f3a647e513974629209e633eeacad2a7"
    save_json(run/"metadata.json", meta)
    try:
        with gzip.open(run/"shots.csv.gz", "wt", encoding="utf-8", newline="", compresslevel=3) as stream:
            writer = csv.writer(stream)
            writer.writerow(HEADER)
            for case in cfg.cases:
                for seed in cfg.seeds:
                    with ExitStack() as trial:
                        start = now()
                        if library is None:
                            pair = prepare(case)
                        else:
                            from .backline_cpu import prepare_matching
                            pair = trial.enter_context(prepare_matching(case, library, backend))
                        setup_ns = now()-start
                        cal = calibration(case, pair, cfg.warmup, seed)
                        inputs, labels, segments = generate(case, cfg.shots, seed)
                        digest = hashlib.sha256(np.asarray(inputs, dtype=np.uint8).tobytes()
                                                + bytes(labels)).hexdigest()
                        for budget in cfg.deadlines_us:
                            deadline = round(budget*1000)
                            order = list(cfg.policies)
                            random.Random(derive_seed(seed, 30, deadline)).shuffle(order)
                            meta["cells"].append(dict(case=case.name, seed=seed, deadline_ns=deadline,
                                input_sha256=digest, decoders=pair.names, setup_ns=setup_ns,
                                calibration=cal, order=order, block_shots=cfg.block_shots))
                            measure_cell(stream,case,seed,deadline,order,pair,cal,inputs,labels,
                                         segments,cfg.block_shots)
        meta["status"] = "complete"
        meta["environment"]["backline_verified"] = backend == "backline_cpu"
    except BaseException as exc:
        meta.update(status="failed", error=type(exc).__name__ + ": " + str(exc))
        raise
    finally:
        save_json(run/"metadata.json", meta)
    return run
