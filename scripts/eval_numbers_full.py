"""Print the geomeans the evaluation quotes over the full loop-level corpus (248 kernels), from the canon DB.

Usage: PYTHONPATH=<hpcagent-bench> python3 scripts/eval_numbers_full.py <canon.db>

Where Numba does not verify a kernel, C autopar (cc_autopar) is that kernel's baseline. Same rule as
scripts/eval_numbers.py otherwise: a kernel an arm (or Numba) did not verify is left out of that
arm's speed-up and counted in its success rate instead. A kernel with no canon row for an arm has not
been run yet and is reported as pending, never as a failure.
"""

import math
import sqlite3
import statistics
import sys

import pandas as pd
from scipy.stats import t as student_t

from hpcagent_bench.stats import canon

FULL_RUN = "loop_level_reasoning-20260918-llrfull"
ARMS = ("dace_cpu", "dace_cpu_canonicalize", "pluto", "dace_gpu_parallel", "dace_gpu_canonicalize", "ppcg_hip")
PAIRS = (
    ("dace_cpu_canonicalize", "dace_cpu"),
    ("dace_cpu_canonicalize", "pluto"),
    ("dace_gpu_canonicalize", "dace_gpu_parallel"),
    ("dace_gpu_canonicalize", "ppcg_hip"),
    ("dace_gpu_canonicalize", "dace_cpu_canonicalize"),
)


def geomean_ci(values: list[float]) -> str:
    logs = [math.log(v) for v in values]
    mean = statistics.mean(logs)
    if len(logs) < 2:
        return f"{math.exp(mean):.2f} n={len(logs)}"
    half = student_t.ppf(0.975, len(logs) - 1) * statistics.stdev(logs) / math.sqrt(len(logs))
    return f"{math.exp(mean):.2f} ({math.exp(mean - half):.2f}--{math.exp(mean + half):.2f}) n={len(logs)}"


def main(db: str) -> None:
    frame = pd.read_sql("select * from canon where run not like 'scicomp%'", sqlite3.connect(db))
    roster = sorted(set(frame.loc[frame["run"] == FULL_RUN, "kernel"]))
    frame = frame[frame["kernel"].isin(roster)]
    times, status = canon.read_times(frame), canon.read_status(frame)
    print(f"{len(roster)} kernels; Numba verifies {len(times['numba'])}")
    times, filled = canon.with_fallback(times, "numba", "cc_autopar")
    print(f"timed against C autopar instead: {sorted(filled)}")
    for arm in ARMS:
        ratios = canon.kernel_speedups(times, "numba", arm)
        run = len(status.get(arm, {}))
        line = f"{arm}: run {run}, pending {len(roster) - run}, success {len(times.get(arm, {}))}"
        if ratios:
            v = list(ratios.values())
            tsvc = [x for k, x in ratios.items() if k.startswith("tsvc_2_")]
            ours = [x for k, x in ratios.items() if not k.startswith("tsvc_2_")]
            line += (f", speed-up {geomean_ci(v)}, W/L/T {sum(x > 1.01 for x in v)}/{sum(x < 0.99 for x in v)}/"
                     f"{sum(0.99 <= x <= 1.01 for x in v)}, >=2x {sum(x >= 2 for x in v)}, "
                     f"TSVC-2 {geomean_ci(tsvc)}, ours {geomean_ci(ours)}")
        print(line)
    for a, b in PAIRS:
        ra, rb = canon.kernel_speedups(times, "numba", a), canon.kernel_speedups(times, "numba", b)
        ratios = [ra[k] / rb[k] for k in sorted(ra.keys() & rb.keys())]
        if ratios:
            print(f"paired {a}/{b}: {geomean_ci(ratios)}, {a} >= {b} on {sum(r >= 1 for r in ratios)} "
                  f"({sum(r >= 0.99 for r in ratios)} in 1% band)")


if __name__ == "__main__":
    main(sys.argv[1])
