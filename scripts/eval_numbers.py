"""Print every number the evaluation's compiler subsections quote, from a per-kernel figure CSV.

Usage: python3 scripts/eval_numbers.py ics25template/figs/llr40_cpu-kernels.csv [kernel ...]

The CSV is the one plot_llr40_compilers.py writes beside its figure. A row whose arm time
(denominator_ms) is empty is a kernel the arm never answered: the figure draws it as an X at 1x, and
this script leaves it out of every speed-up and reports it in the success rate instead.
"""

import csv
import math
import statistics
import sys

from scipy.stats import t as student_t


def geomean_ci(values: list[float]) -> tuple[float, float, float]:
    """Geometric mean with its 95% t interval in log space."""
    logs = [math.log(v) for v in values]
    mean = statistics.mean(logs)
    if len(logs) < 2:
        return math.exp(mean), math.nan, math.nan
    half = student_t.ppf(0.975, len(logs) - 1) * statistics.stdev(logs) / math.sqrt(len(logs))
    return math.exp(mean), math.exp(mean - half), math.exp(mean + half)


def fmt(ci: tuple[float, float, float]) -> str:
    return f"{ci[0]:.3f} [{ci[1]:.2f}, {ci[2]:.2f}]"


def main(path: str, kernels: list[str]) -> None:
    speedup: dict[str, dict[str, float]] = {}
    answered: dict[str, set[str]] = {}
    for row in csv.DictReader(open(path)):
        speedup.setdefault(row["framework"], {})[row["kernel"]] = float(row["speedup"])
        answered.setdefault(row["framework"], set())
        if row["denominator_ms"]:
            answered[row["framework"]].add(row["kernel"])
    cpf = next(f for f in speedup if f.endswith("_canonicalize"))
    for arm, per_kernel in speedup.items():
        solved = sorted(answered[arm])
        v = {k: per_kernel[k] for k in solved}
        wins = sum(x > 1.01 for x in v.values())
        losses = sum(x < 0.99 for x in v.values())
        tsvc = [x for k, x in v.items() if k.startswith("tsvc_2_")]
        authored = [x for k, x in v.items() if not k.startswith("tsvc_2_")]
        print(f"{arm}: success {len(solved)}/{len(per_kernel)}, speed-up over solved {fmt(geomean_ci(list(v.values())))}, "
              f"W/L/T {wins}/{losses}/{len(v) - wins - losses}, >=2x {sum(x >= 2 for x in v.values())}, "
              f"TSVC-2 {geomean_ci(tsvc)[0]:.3f} ({len(tsvc)}), authored {geomean_ci(authored)[0]:.3f} ({len(authored)})")
    for arm in speedup:
        if arm == cpf:
            continue
        common = sorted(answered[arm] & answered[cpf])
        ratios = [speedup[cpf][k] / speedup[arm][k] for k in common]
        at_least = sum(r >= 1 for r in ratios)
        banded = sum(r >= 0.99 for r in ratios)
        print(f"paired {cpf}/{arm} over {len(common)}: {fmt(geomean_ci(ratios))}, cpf >= arm on {at_least} "
              f"({banded} in 1% band); arm faster on {[(k, round(1 / r, 3)) for k, r in zip(common, ratios) if r < 0.99]}")
    for kernel in kernels:
        print(kernel, {arm: round(per_kernel[kernel], 3) for arm, per_kernel in speedup.items()})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
