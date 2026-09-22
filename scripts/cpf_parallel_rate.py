"""Count, per kernel, how many loops of the rendered Canonical Parallel Form carry parallelism.

The rate is read off the rendered form itself: the C the pipeline emits for a kernel, taken from the
prerender view (``.cpf-prerender/views/<view>/entries/<kernel>_<precision>_cpf.c.json`` names the cache
key of the rendered file). Every ``for`` in the kernel function falls into one bucket:

``parallel``     the loop carries an OpenMP parallel-for pragma (including ``reduction`` and ``simd``
                 variants), so it is a Parallel Do-All Loop, a Scan or a Reduce;
``inner``        the loop is nested inside a parallel loop and so runs inside a parallel iteration;
``simd``         the loop carries ``omp simd`` and no parallel-for, so it is vectorized and not threaded;
``guarded``      the parallel-for pragma carries an ``if`` clause, so the loop is parallel under a
                 runtime contract;
``sequential``   no pragma and not inside a parallel loop.

A kernel is *parallelized* when it has at least one ``parallel`` or ``guarded`` loop, and *fully
parallelized* when it has no ``sequential`` loop. Loops whose trip count is the literal 1 (the
initializer a reduction writes into one buffer element) are counted apart and enter neither, since
counting them as parallel would credit the form for a loop that does one iteration.

Usage: python3 scripts/cpf_parallel_rate.py <view-dir> [--csv <out.csv>]
"""

import argparse
import collections
import json
import os
import pathlib
import re

#: An OpenMP pragma that threads the loop that follows it.
PARALLEL_FOR = re.compile(r"#pragma\s+omp\s+(parallel\s+for|for)\b")
#: ``omp simd`` with no ``parallel for``: vectorized, not threaded.
SIMD_ONLY = re.compile(r"#pragma\s+omp\s+simd\b")
#: A runtime contract on the pragma, e.g. ``if (N > 512)``.
GUARD = re.compile(r"\bif\s*\(")
#: ``for (<type> <var> = <a>; <var> < 1; ...)``: one iteration, whatever the pragma says.
TRIVIAL = re.compile(r"for\s*\(.*?;\s*\w+\s*<\s*1\s*;")
FOR = re.compile(r"\bfor\s*\(")

BUCKETS = ("parallel", "guarded", "inner", "simd", "sequential", "trivial")


def cache_path(cache: pathlib.Path, key: str, kernel: str, precision: str) -> pathlib.Path:
    """The rendered C file a view entry's ``form`` key points at."""
    return cache / key[:2] / key / f"{kernel}_{precision}_cpf.c"


def classify(source: str) -> dict[str, int]:
    """Bucket every ``for`` in one rendered kernel by the pragma that governs it."""
    counts = collections.Counter()
    pragma: str | None = None
    depth = 0
    parallel_depths: list[int] = []
    for line in source.splitlines():
        stripped = line.strip()
        if stripped.startswith("#pragma omp"):
            pragma = stripped
            continue
        if FOR.search(stripped):
            if TRIVIAL.search(stripped):
                bucket = "trivial"
            elif pragma and PARALLEL_FOR.search(pragma):
                bucket = "guarded" if GUARD.search(pragma) else "parallel"
            elif pragma and SIMD_ONLY.search(pragma):
                bucket = "simd"
            elif parallel_depths:
                bucket = "inner"
            else:
                bucket = "sequential"
            counts[bucket] += 1
            if bucket in ("parallel", "guarded"):
                parallel_depths.append(depth)
            pragma = None
        elif stripped and not stripped.startswith("//"):
            pragma = None
        depth += stripped.count("{") - stripped.count("}")
        while parallel_depths and depth <= parallel_depths[-1]:
            parallel_depths.pop()
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("view", help="prerender view directory (holds entries/)")
    parser.add_argument("--csv", help="write one row per kernel here")
    args = parser.parse_args()

    view = pathlib.Path(args.view)
    cache = pathlib.Path(os.environ["SCRATCH"]) / ".hpcagentbench-cache" / ".cpf-prerender" / "cache"
    rows = []
    for entry in sorted(view.glob("entries/*_cpf.c.json")):
        meta = json.loads(entry.read_text())
        key = meta.get("modes", {}).get("form", {}).get("key")
        if not key:
            continue
        path = cache_path(cache, key, meta["kernel"], meta["precision"])
        if not path.exists():
            continue
        counts = classify(path.read_text())
        rows.append((meta["kernel"], counts))

    totals = collections.Counter()
    for _, counts in rows:
        totals.update(counts)
    parallelized = [k for k, c in rows if c["parallel"] + c["guarded"]]
    fully = [k for k, c in rows if c["parallel"] + c["guarded"] and not c["sequential"]]
    print(f"{len(rows)} kernels rendered")
    print("loops: " + ", ".join(f"{b} {totals[b]}" for b in BUCKETS))
    print(f"parallelized {len(parallelized)}/{len(rows)}; fully parallelized {len(fully)}/{len(rows)}")
    left = sorted(k for k, c in rows if c["sequential"])
    print(f"kernels with a sequential loop left: {len(left)}")
    print("  " + ", ".join(left[:20]) + (" ..." if len(left) > 20 else ""))
    if args.csv:
        with open(args.csv, "w") as handle:
            handle.write("kernel," + ",".join(BUCKETS) + "\n")
            for kernel, counts in rows:
                handle.write(kernel + "," + ",".join(str(counts[b]) for b in BUCKETS) + "\n")
        print(f"wrote {args.csv}")


if __name__ == "__main__":
    main()
