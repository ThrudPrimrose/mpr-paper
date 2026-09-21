"""Print every number the evaluation's compiler subsections quote, from a per-kernel figure CSV.

Usage: python3 scripts/eval_numbers.py ics25template/figs/llr40_cpu-kernels.csv [kernel ...]

The CSV is the one plot_llr40_compilers.py writes beside its figure. A row whose arm time
(denominator_ms) is empty is a kernel the arm never answered, scored 1x.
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
        names = sorted(per_kernel)
        wins = sum(per_kernel[k] > 1.01 for k in names)
        losses = sum(per_kernel[k] < 0.99 for k in names)
        tsvc = [per_kernel[k] for k in names if k.startswith("tsvc_2_")]
        authored = [per_kernel[k] for k in names if not k.startswith("tsvc_2_")]
        print(f"{arm}: answered {len(answered[arm])}/{len(names)}, all {fmt(geomean_ci(list(per_kernel.values())))}, "
              f"answered-only {fmt(geomean_ci([per_kernel[k] for k in answered[arm]]))}, "
              f"W/L/T {wins}/{losses}/{len(names) - wins - losses}, >=2x {sum(v >= 2 for v in per_kernel.values())}, "
              f"TSVC-2 {geomean_ci(tsvc)[0]:.3f}, authored {geomean_ci(authored)[0]:.3f}")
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
