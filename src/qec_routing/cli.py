import argparse
import json
from pathlib import Path
import sys

from .analysis import analyze
from .config import read_config
from .experiment import benchmark, environment


def main(argv=None):
    parser = argparse.ArgumentParser(prog="qec-routing")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("doctor")
    for action in ("validate","benchmark"):
        op = sub.add_parser(action)
        op.add_argument("--config", type=Path, required=True)
        if action == "benchmark":
            op.add_argument("--out", type=Path, default=Path("runs"))
            op.add_argument("--backend", choices=("portable_cpu","native_matching","backline_cpu"),
                            default="portable_cpu")
            op.add_argument("--library", type=Path)
    for action in ("analyze","plot"):
        sub.add_parser(action).add_argument("--run-dir",type=Path,required=True)
    args = parser.parse_args(argv)
    try:
        if args.action == "doctor":
            print(json.dumps(environment(),indent=2))
        elif args.action == "validate":
            config = read_config(args.config)
            print(f"Valid configuration with {len(config.cases)} case(s)")
        elif args.action == "benchmark":
            print(benchmark(args.config,args.out,args.backend,args.library))
        elif args.action == "analyze":
            print(f"Wrote {len(analyze(args.run_dir))} summary rows to {args.run_dir}")
        else:
            from .plots import plot
            plot(args.run_dir)
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print(f"qec-routing: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
