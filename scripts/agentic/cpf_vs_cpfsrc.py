"""Compare the form as the compiler lowers it with the form as an agent's starting source.

Three numbers the discussion quotes, over the 40 focus kernels:

1. the per-kernel Spearman rank correlation between the speed-up a setup starting from the CPF reaches
   and the speed-up the compiler's own CPU specialization of the same form reaches. The two are timed
   under different protocols, so their ratio means nothing; a rank correlation is unchanged by a
   monotone difference between the protocols, so it is the comparison that survives;
2. the agent's speed-up split by whether the rendered form still carries a Sequential Loop, which says
   whether the agent's gain concentrates where the form stops (it does not);
3. the same split for the compiler's own specialization, for comparison.

The split needs the per-kernel rate CSV that ``scripts/cpf_parallel_rate.py --csv`` writes.

Usage: PYTHONPATH=<hpcagent-bench> python3 scripts/agentic/cpf_vs_cpfsrc.py <audit-dir> <rate.csv> <canon.db>
"""

import csv
import math
import sqlite3
import statistics
import sys

import pandas as pd
from scipy import stats

from hpcagent_bench.stats import canon, population

MODELS = ("oss120b", "qwen38", "kimi27sglang")
#: The observation frames the agentic arms are extracted into, relative to the audit directory.
FRAMES = ("extract_v2clean/llr40_observations.csv", "llr40_frozen_controls_noadhoc.csv",
          "extract_kimi_control_fresh/llr40_observations.csv")


def interval(values: list[float]) -> str:
    """Geometric mean with its 95% log-space t interval."""
    logs = [math.log(v) for v in values]
    mean = statistics.mean(logs)
    if len(logs) < 2:
        return f"{math.exp(mean):.2f} n={len(logs)}"
    half = stats.t.ppf(0.975, len(logs) - 1) * statistics.stdev(logs) / math.sqrt(len(logs))
    return f"{math.exp(mean):.2f} ({math.exp(mean - half):.2f}--{math.exp(mean + half):.2f}) n={len(logs)}"


def agent_speedups(frame: pd.DataFrame, arm: str) -> dict[str, float]:
    """One speed-up per kernel this arm solved, under the arm's own single timing protocol."""
    runs = population.latest_runs(frame[frame.arm == arm])
    stamps = sorted(runs[runs.record == "submission"].timing_reduction.dropna().unique())
    if len(stamps) != 1:
        raise SystemExit(f"{arm} mixes timing reductions {stamps}; it has no single-protocol speed-up")
    one = runs[(runs.record != "submission") | (runs.timing_reduction == stamps[0])]
    answers = population.kernel_answers(one, policy="solved")
    series = (answers if "benchmark" not in answers.columns else answers.set_index("benchmark")).speedup
    return {k: float(v) for k, v in series.items() if v > 0}


def main(audit: str, rate_csv: str, db: str) -> None:
    rate = {row["kernel"]: row for row in csv.DictReader(open(rate_csv))}
    frame = pd.concat([pd.read_csv(f"{audit}/{name}", low_memory=False) for name in FRAMES], ignore_index=True)
    frame["arm"] = frame.arm.astype(str).str.replace(r"-clean$", "", regex=True)
    roster = sorted(set(open(f"{audit}/roster.txt").read().split()))
    frame = frame[frame.benchmark.isin(roster)]

    rows = pd.read_sql("select * from canon where run not like 'scicomp%'", sqlite3.connect(db))
    times, _ = canon.with_fallback(canon.read_times(rows[rows.kernel.isin(roster)]), "numba", "cc_autopar")
    compiler = canon.kernel_speedups(times, "numba", "dace_cpu_canonicalize")

    stops = {k for k in roster if rate.get(k) and int(rate[k]["sequential"])}
    print(f"{len(roster)} focus kernels; the form keeps a Sequential Loop in {len(stops)}")
    for model in MODELS:
        agent = agent_speedups(frame, f"cpf-llr-focus40-{model}-c-cpfsrc-v2")
        shared = [k for k in agent if k in compiler]
        rho, p = stats.spearmanr([agent[k] for k in shared], [compiler[k] for k in shared])
        print(f"{model:14s} n={len(shared)} Spearman rho={rho:.2f} (p={p:.1e})")
        print(f"{'':14s}   form stops: {interval([v for k, v in agent.items() if k in stops])}")
        print(f"{'':14s}   form does not: {interval([v for k, v in agent.items() if k not in stops])}")
    print(f"{'compiler':14s}   form stops: {interval([compiler[k] for k in roster if k in stops])}")
    print(f"{'':14s}   form does not: {interval([compiler[k] for k in roster if k not in stops])}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
