# Reproducing the experiments

The measured portable environment used 64-bit CPython 3.11.16, Stim 1.16.0, PyMatching 2.4.0 and the transitive versions in uv.lock. Use a project-local environment. Portable runs need an ordinary CPU. The Linux Backline beta has its own dependencies.

```sh
uv sync --python 3.11 --frozen --extra test
uv run --frozen pytest -q
uv run --frozen qec-routing doctor
uv run --frozen qec-routing validate --config configs/experiments/smoke.json
uv run --frozen qec-routing benchmark --config configs/experiments/smoke.json
```

The last command prints a unique directory under runs/. Use that directory in the analysis and plotting commands. The following example runs the full matrix under PowerShell. On Linux use the equivalent shell loop below.

```powershell
foreach ($study in 'deadline_sweep','scaling','noise_drift','steane','holdout','interleaved') {
    $runDir = uv run --frozen qec-routing benchmark --config "configs/experiments/$study.json"
    uv run --frozen qec-routing analyze --run-dir $runDir
    uv run --frozen qec-routing plot --run-dir $runDir
}
```

```sh
set -eu
for study in deadline_sweep scaling noise_drift steane holdout interleaved
do
    r=$(uv run --frozen qec-routing benchmark --config "configs/experiments/$study.json")
    uv run --frozen qec-routing analyze --run-dir "$r"
    uv run --frozen qec-routing plot --run-dir "$r"
done
```

To reproduce published figures **from the actual measurements**, run analyze and plot on each existing results/STUDY/RUN directory. Each case-N figure corresponds to case N in the saved config, in one-based order. The drift-N and scaling figures use the same summary and the calibration figure uses calibration.csv. The manuscript tables pool event counts across equal-size seeds and average the per-seed latency percentiles. The per-run analysis produces the underlying per-seed numbers. See scripts/report_tables.py for the exact aggregation.

The seeds 101, 211 and 307 denote paired repetitions. Separate SeedSequence streams numbered 10, 20, 30 and 40 initialize warm-up sampling, segment sampling, policy order and randomized routing. Stream 60 initializes paired block resampling. Schedules can model a burst, a ramp or an alternating sequence by listing successive segment probabilities. Stim random streams can change across versions, CPU vector widths and grouping of sampling calls. Compare stored input SHA-256 digests when reproducing labels. Timer values and time-dependent choices vary across executions.

Run `uv run --frozen python scripts/report_tables.py --results results --out results/tables.csv` to regenerate the manuscript aggregation from the archived per-seed tables. To rerun an earlier acquisition implementation, use the source SHA in its metadata and the config saved with that run. For holdout and interleaved, seed 809 replays the same detector and observable bytes. Setting block_shots to 128 rotates the seeded policy order by one position for each successive block. Temporary per-policy spools preserve chronological output for the existing analysis.

## Native reference responder

From the project root on a system with Git and a C++17 compiler, the following checks the actual upstream function with no PennyLane or hardware dependency.

```sh
git clone --depth 1 --branch v0.16.0b2 https://github.com/PennyLaneAI/catalyst.git ../catalyst-beta
c=../catalyst-beta/runtime/lib/transport/common/coproc
c++ -std=c++17 -O2 -I "$c" native/tests/check_upstream_steane.cpp "$c/cpu/steane_decoder_fn.cpp" -o check-steane
./check-steane
```

This direct responder executable passed under MinGW GCC 6.3.0. For actual Linux QNode execution use the [tested Backline CPU instructions](backline_cpu.md).

To verify the archived Windows runs, use the portable environment on the measured Windows host.

```powershell
$studies = Get-ChildItem results -Directory | Where-Object { $_.Name -notlike 'linux-*' }
$runDirs = ($studies | Get-ChildItem -Recurse -Filter metadata.json).Directory.FullName
uv run --frozen python scripts/verify_results.py $runDirs
```

To verify the archived Linux runs, use the Linux environment in the [Backline reproduction guide](backline_cpu.md) and execute `python scripts/verify_results.py results/linux-*/*/` from the project root.

This regenerates the input bytes, compares their digests, runs both reference decoders and checks each selected prediction, ground truth, logical failure, interval sum and deadline flag against the compressed CSV. It also checks the summary counts. A differing Stim stream on another platform can prevent bit-for-bit replay; analyzing the archived bytes remains possible there. The interleaved and holdout figures additionally include a CDF and the no-weight/frozen-estimate ablations.


For the additional Windows sessions, the exact configs are stored inside results/interleaved-repeat/RUN/config.json. Run each config in a separate benchmark process, then analyze and verify its new run directory. The additional Linux data uses different packages. For those results follow [the Linux reproduction guide](backline_cpu.md).
