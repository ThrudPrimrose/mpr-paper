"""What the agents submitted, with and without the CPF as the starting source.

For each (arm, kernel), the credited answer is the newest submission graded under the final rule
(``mw4x5-final``) in the arm's latest run that holds one. This reads that submission's stored text
and the starting source the agent was given in the same run, and records per kernel:

- ``unchanged``: the submission is byte-identical to the starting source;
- ``similarity``: difflib's ratio between the two, 1.0 for identical text;
- the OpenMP and vector constructs the submission carries, and whether it keeps the form's outcome
  comments (``// parallel -- ...``, ``// sequential -- ...``).

Input is the observations CSV of ``observations_extract`` with stale graded rows removed (only
``mw4x5-final`` submissions left), and the extraction directory holding ``llr40_sources_index.csv``
and ``sources/``.

Usage: python3 scripts/agentic/submission_census.py <final_only.csv> <extract-dir> <roster> <benchmarks-dir> <out.csv>
"""

import csv
import difflib
import pathlib
import re
import sys

import pandas as pd

MODELS = ("oss120b", "qwen38", "kimi27sglang")
FINAL = "mw4x5-final"
#: Constructs counted in a submission, by the regular expression that finds them.
CONSTRUCTS = {
    "omp_parallel": r"#pragma\s+omp\s+(parallel|for)\b",
    "omp_reduction": r"#pragma\s+omp[^\n]*\breduction\s*\(",
    "omp_simd": r"#pragma\s+omp[^\n]*\bsimd\b",
    "omp_collapse": r"#pragma\s+omp[^\n]*\bcollapse\s*\(",
    "omp_schedule": r"#pragma\s+omp[^\n]*\bschedule\s*\(",
    "omp_if": r"#pragma\s+omp[^\n]*\bif\s*\(",
    "intrinsics": r"#include\s*<(immintrin|x86intrin|arm_neon)\.h>|\b_mm(256|512)?_",
    "restrict": r"\b(__)?restrict(__)?\b",
    "outcome_comment": r"//\s*(parallel|sequential|undecided|unclassified)\s+--",
}


def credited(frame: pd.DataFrame) -> pd.DataFrame:
    """One row per (arm, kernel): the newest final-graded submission of the newest run holding one."""
    subs = frame[(frame.record == "submission") & (frame.timing_reduction == FINAL)].copy()
    subs["ts"] = pd.to_numeric(subs.ts_ms, errors="coerce")
    start = frame.assign(ts=pd.to_numeric(frame.ts_ms, errors="coerce")).groupby(["arm", "benchmark", "run_id", "job"]).ts.min()
    subs["run_start"] = [start.get((a, b, r, j)) for a, b, r, j in zip(subs.arm, subs.benchmark, subs.run_id, subs.job)]
    subs = subs.sort_values(["run_start", "ts"])
    return subs.drop_duplicates(["arm", "benchmark"], keep="last")


def starting_source(index: pd.DataFrame, root: pathlib.Path, rel: str, corpus: pathlib.Path, kernel: str) -> str | None:
    """The C file the agent was given: the run's own copy (the rendered CPF for a CPF-as-source run),
    else today's corpus ``<kernel>_reference.c``, which the runs without the CPF did not store."""
    run_dir = str(pathlib.PurePosixPath(rel).parent)
    given = index[(index.kind == "baseline") & index.rel_path.str.startswith(run_dir + "/")
                  & index.rel_path.str.endswith("_reference.c")]
    if len(given):
        return (root / given.rel_path.iloc[0]).read_text(errors="replace")
    found = sorted(corpus.glob(f"**/{kernel}/{kernel}_reference.c"))
    return found[0].read_text(errors="replace") if found else None


def main(obs: str, extract: str, roster_file: str, corpus_dir: str, out: str) -> None:
    root, corpus = pathlib.Path(extract), pathlib.Path(corpus_dir)
    roster = set(pathlib.Path(roster_file).read_text().split())
    frame = pd.read_csv(obs, low_memory=False)
    frame["arm"] = frame.arm.astype(str).str.replace(r"-clean$", "", regex=True)
    frame = frame[frame.benchmark.isin(roster)]
    index = pd.read_csv(root / "llr40_sources_index.csv", low_memory=False)
    by_sha = index[index.kind == "candidate"].drop_duplicates("sha256").set_index("sha256").rel_path
    rows = []
    for model in MODELS:
        for setup, arm in (("cpfsrc", f"cpf-llr-focus40-{model}-c-cpfsrc-v2"), ("plain", f"cpf-llr-focus40-{model}-c")):
            for _, sub in credited(frame[frame.arm == arm]).iterrows():
                sha = pathlib.PurePosixPath(str(sub.source_blob)).stem
                if sha not in by_sha.index:
                    continue
                rel = by_sha[sha]
                text = (root / rel).read_text(errors="replace")
                given = starting_source(index, root, rel, corpus, sub.benchmark)
                row = {"model": model, "setup": setup, "kernel": sub.benchmark, "speedup": sub.speedup,
                       "lines": text.count("\n") + 1,
                       "unchanged": int(given is not None and given == text),
                       "similarity": round(difflib.SequenceMatcher(None, given or "", text).ratio(), 3),
                       "path": rel}
                row.update({name: len(re.findall(pattern, text)) for name, pattern in CONSTRUCTS.items()})
                rows.append(row)
    with open(out, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    table = pd.DataFrame(rows)
    flags = {name: (table[name] > 0) for name in CONSTRUCTS}
    summary = table.assign(**flags).groupby(["model", "setup"]).agg(
        n=("kernel", "size"), unchanged=("unchanged", "sum"), similarity=("similarity", "median"),
        lines=("lines", "median"), **{name: (name, "sum") for name in CONSTRUCTS})
    print(summary.to_string())


if __name__ == "__main__":
    main(*sys.argv[1:6])
