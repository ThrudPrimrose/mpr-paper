"""Count, per kernel, the parallelism the rendered Canonical Parallel Form carries, and why it stops.

Two counts, over the C the pipeline renders for each kernel (taken from a prerender view:
``views/<view>/entries/<kernel>_<precision>_cpf.c.json`` names the cache key of the rendered file).

**Constructs.** Every ``for`` in the kernel function is parallel when it carries an OpenMP parallel-for
pragma (``reduction`` and ``simd`` variants included), which is how a Parallel Do-All Loop, a Scan and a
Reduce are all emitted, and sequential otherwise. ``guarded`` is a parallel-for whose pragma carries an
``if`` clause, so the loop is parallel under a contract checked at run time; ``simd`` is vectorized and
not threaded; ``inner`` sits inside a parallel loop; ``trivial`` has the literal trip count 1 (the
initializer a reduction writes into one buffer element) and is counted apart. A kernel is
*parallelized* when it has a ``parallel`` or ``guarded`` loop, and *fully parallelized* when it has no
``sequential`` one.

**Outcomes.** The form also annotates each loop the pipeline analyzed with the outcome it reached --
``parallel`` (a guarded arm names its guard), ``sequential`` (naming the proof: a constant distance, a carried
symbol or a solver witness), ``unsure`` (not proven either way) or ``never examined`` (an ``unsure`` loop no level
looked at) -- so the second count says why a loop was left sequential. It covers
the annotated loops only: a loop the renderer describes by the operator it lifted carries no outcome.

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
#: The outcomes a rendered loop comment can carry; ``never examined`` is an ``unsure`` loop no level looked at.
OUTCOMES = ("parallel", "sequential", "unsure", "never examined")


def classify(source: str) -> tuple[collections.Counter, collections.Counter, list[str]]:
    """Bucket every loop of one rendered kernel, count its outcome labels, and keep the reasons."""
    buckets: collections.Counter = collections.Counter()
    outcomes: collections.Counter = collections.Counter()
    reasons: list[str] = []
    pragma: str | None = None
    depth = 0
    parallel_depths: list[int] = []
    for line in source.splitlines():
        stripped = line.strip()
        # A loop's label is ``// <class> -- ...``; the header's legend is indented further and names no loop.
        if stripped.startswith("// ") and not stripped.startswith("//  ") and " -- " in stripped:
            outcome, reason = (part.strip() for part in stripped[2:].split(" -- ", 1))
            if outcome == "unsure" and reason.startswith("never examined"):
                outcome = "never examined"
            if outcome in OUTCOMES:
                outcomes[outcome] += 1
                if outcome != "parallel":
                    reasons.append(f"{outcome}: {reason}")
            continue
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
            buckets[bucket] += 1
            if bucket in ("parallel", "guarded"):
                parallel_depths.append(depth)
            pragma = None
        elif stripped and not stripped.startswith("//"):
            pragma = None
        depth += stripped.count("{") - stripped.count("}")
        while parallel_depths and depth <= parallel_depths[-1]:
            parallel_depths.pop()
    return buckets, outcomes, reasons


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("view", help="prerender view directory (holds entries/)")
    parser.add_argument("--csv", help="write one row per kernel here")
    parser.add_argument("--cache", help="prerender cache root (default: $SCRATCH/.hpcagentbench-cache/.cpf-prerender/cache)")
    args = parser.parse_args()

    default = pathlib.Path(os.environ.get("SCRATCH", "")) / ".hpcagentbench-cache" / ".cpf-prerender" / "cache"
    cache = pathlib.Path(args.cache) if args.cache else default
    rows = []
    for entry in sorted(pathlib.Path(args.view).glob("entries/*_cpf.c.json")):
        meta = json.loads(entry.read_text())
        # Older views nest the key under the render mode; current ones keep it at the top.
        key = meta.get("key") or meta.get("modes", {}).get("form", {}).get("key")
        if not key:
            continue
        path = cache / key[:2] / key / f"{meta['kernel']}_{meta['precision']}_cpf.c"
        if not path.exists():
            continue
        rows.append((meta["kernel"], *classify(path.read_text())))

    loops: collections.Counter = collections.Counter()
    outcomes: collections.Counter = collections.Counter()
    for _, buckets, outcome, _ in rows:
        loops.update(buckets)
        outcomes.update(outcome)
    parallelized = [k for k, b, _, _ in rows if b["parallel"] + b["guarded"]]
    sequential = [k for k, b, _, _ in rows if b["sequential"]]
    print(f"{len(rows)} kernels rendered")
    print("loops by construct: " + ", ".join(f"{b} {loops[b]}" for b in BUCKETS))
    print("loops by outcome:   " + ", ".join(f"{o} {outcomes[o]}" for o in OUTCOMES))
    print(f"parallelized {len(parallelized)}/{len(rows)}; "
          f"fully parallelized {len(rows) - len(sequential)}/{len(rows)}; "
          f"a sequential loop remains in {len(sequential)}")
    print(f"no parallel construct at all: {len(rows) - len(parallelized)}")
    if args.csv:
        with open(args.csv, "w") as handle:
            handle.write("kernel," + ",".join(BUCKETS) + "," + ",".join("outcome_" + o for o in OUTCOMES) + ",reasons\n")
            for kernel, buckets, outcome, reasons in rows:
                handle.write(kernel + "," + ",".join(str(buckets[b]) for b in BUCKETS) + ","
                             + ",".join(str(outcome[o]) for o in OUTCOMES) + ","
                             + "; ".join(reasons).replace(",", " ") + "\n")
        print(f"wrote {args.csv}")


if __name__ == "__main__":
    main()
