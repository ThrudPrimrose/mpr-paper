"""Paired cost ratios, CPF-as-source over no packet, under the three cost cards (ad hoc until
paired_arms.py can pair the cost leg alone; see CPF-COST-PLOTTING-SPEC.md)."""
import math, sys
import numpy as np, pandas as pd
from scipy import stats
from hpcagent_bench.stats import cost, population

D = sys.argv[1]
df = pd.concat([pd.read_csv(f"{D}/{f}", low_memory=False) for f in
                ("extract_v2clean/llr40_observations.csv", "llr40_frozen_controls_noadhoc.csv",
                 "extract_kimi_control_fresh/llr40_observations.csv")], ignore_index=True)
sci = pd.read_csv(f"{D}/extract_scicomp/llr40_observations.csv", low_memory=False)
for frame in (df, sci):
    frame["arm"] = frame.arm.astype(str).str.replace(r"-clean$", "", regex=True)
roster = set(open(f"{D}/roster.txt").read().split())
df = df[df.benchmark.isin(roster)]


def per_kernel(frame, arm, card):
    s = frame[frame.arm == arm].copy()
    s["tokens"] = [cost.PROXIES[card](f, c, o) for f, c, o in
                   zip(s.tokens_fresh_input.fillna(0), s.tokens_cached_input.fillna(0), s.tokens_output.fillna(0))]
    s.loc[s.record != "task", "tokens"] = np.nan
    return population.kernel_tokens(s)


def pair(frame, t, c, card, rng):
    a, b = per_kernel(frame, t, card), per_kernel(frame, c, card)
    k = [x for x in a.index.intersection(b.index) if a[x] > 0 and b[x] > 0]
    A, B = a[k].to_numpy(), b[k].to_numpy()
    r = np.log(A / B); n = len(r); h = stats.t.ppf(.975, n - 1) * r.std(ddof=1) / math.sqrt(n)
    idx = rng.integers(0, n, (10000, n)); lo, hi = np.percentile(A[idx].sum(1) / B[idx].sum(1), [2.5, 97.5])
    return dict(n=n, g=math.exp(r.mean()), gl=math.exp(r.mean() - h), gh=math.exp(r.mean() + h),
                p=stats.ttest_1samp(r, 0).pvalue, t=A.sum() / B.sum(), tl=lo, th=hi, sa=A.sum(), sb=B.sum(),
                cheaper=int((r < 0).sum()))


pairs = [(df, f"cpf-llr-focus40-{m}-c-cpfsrc-v2", f"cpf-llr-focus40-{m}-c", m) for m in ("oss120b", "qwen38", "kimi27sglang")]
pairs.append((sci, "scicomp-dc-oss120b-cpfsrc", "scicomp-dc-oss120b-plain", "sci-oss120b"))
for card in ("effective", "billed", "total"):
    rows = [(name, pair(frame, t, c, card, np.random.default_rng(0))) for frame, t, c, name in pairs]
    q = stats.false_discovery_control([r["p"] for name, r in rows if not name.startswith("sci")])
    print(f"--- card {card}")
    for i, (name, r) in enumerate(rows):
        qq = f"q={q[i]:.3g}" if i < len(q) else ""
        print(f"{name:13s} n={r['n']:2d} geomean {r['g']:.2f} [{r['gl']:.2f},{r['gh']:.2f}] p={r['p']:.3g} {qq:8s} cheaper {r['cheaper']}/{r['n']} "
              f"| total {r['t']:.2f} [{r['tl']:.2f},{r['th']:.2f}] ({r['sa']/1e6:.1f}M vs {r['sb']/1e6:.1f}M)")
