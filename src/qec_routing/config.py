from dataclasses import dataclass, fields, replace
import json
import math
from pathlib import Path

POLICIES = ("static_fast", "static_strong", "random", "syndrome", "deadline",
            "fast_then_strong", "confidence", "drift", "deadline_fixed", "deadline_no_weight",
            "deadline_refresh", "deadline_quantile")


@dataclass(frozen=True)
class Case:
    name: str
    code: str
    noise: tuple[float, ...]
    prior: float
    distance: int = 3
    rounds: int = 1
    basis: str = "z"
    shares: tuple[float, ...] = (1/3, 1/3, 1/3)
    threshold: int = 2
    risk_threshold: float = .10


@dataclass(frozen=True)
class Study:
    shots: int
    warmup: int
    seeds: tuple[int, ...]
    deadlines_us: tuple[float, ...]
    policies: tuple[str, ...]
    cases: tuple[Case, ...]
    block_shots: int | None = None


def require(ok, message):
    if not ok:
        raise ValueError(message)


def probability(x):
    return type(x) in (int, float) and 0 <= x <= 1


def integer(x, minimum=1):
    return type(x) is int and x >= minimum


def read_config(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data.setdefault("block_shots", None)
    require(isinstance(data, dict) and set(data) == {f.name for f in fields(Study)},
            "expected shots, warmup, seeds, deadlines_us, policies and cases")
    for k in ("shots", "warmup"):
        require(integer(data[k]), f"{k} must be a positive integer")
    require(data["block_shots"] is None or
            (integer(data["block_shots"]) and data["block_shots"] <= data["shots"]),
            "block_shots must fit within a trial")
    for k in ("seeds", "deadlines_us", "policies", "cases"):
        require(isinstance(data[k], list) and data[k], f"{k} must be a nonempty list")
    for k in ("seeds", "deadlines_us", "policies"):
        require(all(type(item) in (str, int, float) for item in data[k]), f"invalid {k} entry")
        require(len(set(data[k])) == len(data[k]), f"duplicate {k}")
    require(all(integer(s, 0) and s < 2**32 for s in data["seeds"]), "invalid seed")
    require(all(type(d) in (int,float) and math.isfinite(d) and d >= .001
                for d in data["deadlines_us"]), "deadline must be finite and at least 1 ns")
    require(len({round(d*1000) for d in data["deadlines_us"]}) == len(data["deadlines_us"]),
            "deadlines must be distinct at nanosecond resolution")
    require(set(data["policies"]) <= set(POLICIES), "unknown policy")
    cases = []
    for raw in data["cases"]:
        require(isinstance(raw, dict) and {"name","code","noise","prior"} <= raw.keys()
                and raw.keys() <= {field.name for field in fields(Case)}, "invalid case fields")
        c = Case(**raw)
        require(isinstance(c.name, str) and c.name and c.name not in [x.name for x in cases],
                "each case needs a unique name")
        require(c.code in ("steane", "surface", "repetition"), "unsupported code")
        require(isinstance(c.noise, list) and 0 < len(c.noise) <= data["shots"] and
                all(probability(p) for p in c.noise), "invalid equal-length noise segments")
        require(probability(c.prior) and 0 < c.prior < .5, "prior must be in (0, 0.5)")
        require(integer(c.threshold, 0) and probability(c.risk_threshold), "invalid threshold")
        require(isinstance(c.shares, (list,tuple)) and len(c.shares) == 3 and all(probability(p) for p in c.shares) and
                math.isclose(sum(c.shares), 1, abs_tol=1e-12), "expected X,Y,Z shares summing to 1")
        if c.code == "surface":
            require(c.distance in (3,5,7) and integer(c.rounds) and c.basis in ("x","z"),
                    "unsupported surface geometry")
        else:
            require(not {"rounds","distance","basis"}.intersection(raw),
                    "rounds, distance and basis apply only to surface memory")
        require("shares" not in raw or c.code == "steane", "shares apply only to Steane")
        require("confidence" not in data["policies"] or c.code == "steane",
                "model-based confidence requires Steane")
        cases.append(replace(c,noise=tuple(c.noise),shares=tuple(c.shares)))
    return Study(data["shots"], data["warmup"], tuple(data["seeds"]), tuple(data["deadlines_us"]),
                 tuple(data["policies"]), tuple(cases), data["block_shots"])
