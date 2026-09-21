"""Each setup's own geomean speed-up over Numba on the kernels it SOLVED, one timing stamp per slice, and its success rate as a separate number."""
import math, sys
import numpy as np, pandas as pd
from scipy import stats
from hpcagent_bench.stats import population

D = sys.argv[1]
df = pd.concat([pd.read_csv(f"{D}/{f}", low_memory=False) for f in
                ("extract_v2clean/llr40_observations.csv", "llr40_frozen_controls_noadhoc.csv",
                 "extract_kimi_control_fresh/llr40_observations.csv")], ignore_index=True)
df["arm"] = df.arm.astype(str).str.replace(r"-clean$", "", regex=True)
roster = sorted(set(open(f"{D}/roster.txt").read().split())); df = df[df.benchmark.isin(roster)]
for m in ("oss120b", "qwen38", "kimi27sglang"):
    for arm in (f"cpf-llr-focus40-{m}-c-cpfsrc-v2", f"cpf-llr-focus40-{m}-c"):
        s = population.latest_runs(df[df.arm == arm]); sub = s[s.record == "submission"]
        stamps = sorted(sub.timing_reduction.dropna().unique())
        if len(stamps) != 1:
            print(f"{arm[16:]:26s} mixes {stamps}: no single-stamp speed-up"); continue
        part = s[(s.record != "submission") | (s.timing_reduction == stamps[0])]
        ka = population.kernel_answers(part, policy="solved")
        a = (ka if "benchmark" not in ka.columns else ka.set_index("benchmark")).speedup
        v = a[a > 0].to_numpy(dtype=float)
        l = np.log(v); h = stats.t.ppf(.975, len(l) - 1) * l.std(ddof=1) / math.sqrt(len(l))
        print(f"{arm[16:]:26s} {stamps[0]} success {len(v)}/{len(roster)}  speed-up over solved {math.exp(l.mean()):.2f} "
              f"[{math.exp(l.mean() - h):.2f}, {math.exp(l.mean() + h):.2f}]")
