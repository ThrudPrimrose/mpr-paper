"""Why does an arm spend more tokens with CPF as source: turns, tool calls, context per turn."""
import glob, math, re, sys
import numpy as np, pandas as pd
from hpcagent_bench.stats import cost, population

D = sys.argv[1]
df = pd.concat([pd.read_csv(f"{D}/{f}", low_memory=False) for f in
                ("extract_v2clean/llr40_observations.csv", "llr40_frozen_controls_noadhoc.csv",
                 "extract_kimi_control_fresh/llr40_observations.csv")], ignore_index=True)
df["arm"] = df.arm.astype(str).str.replace(r"-clean$", "", regex=True)
df = df[df.benchmark.isin(set(open(f"{D}/roster.txt").read().split()))]
it = []
for f in glob.glob(f"{D}/iter/*.csv"):
    job = re.search(r"(\d{6})\.csv$", f).group(1)
    x = pd.read_csv(f); m = x.agent_dir.str.extract(r"node-(\d+)/problem-(\d+)-worker-(\d+)").astype(int)
    x["job"], x["node_index"], x["problem_index"], x["worker_index"] = job, m[0], m[1], m[2]
    it.append(x)
it = pd.concat(it, ignore_index=True)
cols = ["turns", "tool_uses", "score_calls", "submit_calls", "canonical_parallel_form_calls", "profile_calls", "syntax_check_calls"]


def arm_table(arm):
    s = population.latest_runs(df[df.arm == arm]); t = s[s.record == "task"].copy()
    t["job"] = t.job.astype(str).str.extract(r"(\d{6})")[0]
    for c in ("node_index", "problem_index", "worker_index"): t[c] = t[c].astype(int)
    t = t.merge(it[["job", "node_index", "problem_index", "worker_index", *cols]], how="left",
                on=["job", "node_index", "problem_index", "worker_index"])
    t["billed"] = [cost.billed_tokens(f, c, o) for f, c, o in zip(t.tokens_fresh_input, t.tokens_cached_input, t.tokens_output)]
    g = t.groupby("benchmark").agg({**{c: "sum" for c in cols}, "billed": "sum", "tokens_cached_input": "sum",
                                    "tokens_output": "sum", "tokens_fresh_input": "sum"})
    g["ctx_per_turn"] = g.tokens_cached_input / g.turns.replace(0, np.nan)
    g["out_per_turn"] = g.tokens_output / g.turns.replace(0, np.nan)
    return g, t[cols[0]].isna().sum()


for m in ("kimi27sglang", "oss120b", "qwen38"):
    T, mt = arm_table(f"cpf-llr-focus40-{m}-c-cpfsrc-v2"); C, mc = arm_table(f"cpf-llr-focus40-{m}-c")
    k = T.index.intersection(C.index)
    print(f"===== {m}  kernels {len(k)}  (tasks without counts: T {mt}, C {mc})")
    for c in ["turns", "tool_uses", "score_calls", "submit_calls", "canonical_parallel_form_calls", "ctx_per_turn", "out_per_turn", "tokens_fresh_input", "billed"]:
        a, b = T.loc[k, c], C.loc[k, c]
        ok = (a > 0) & (b > 0)
        gm = math.exp(np.log(a[ok] / b[ok]).mean()) if ok.any() else float("nan")
        print(f"  {c:30s} median T {a.median():>10.1f} C {b.median():>10.1f}  sum T {a.sum():>12.0f} C {b.sum():>12.0f}  geomean T/C {gm:.2f} (n={ok.sum()})")
    if m == "kimi27sglang":
        r = (T.loc[k, "billed"] / C.loc[k, "billed"]).sort_values(ascending=False)
        print("  top kernels by billed T/C:"); print((pd.DataFrame({"ratio": r, "turnsT": T.loc[r.index, "turns"], "turnsC": C.loc[r.index, "turns"],
              "ctxT": (T.loc[r.index, "ctx_per_turn"] / 1e3).round(0), "ctxC": (C.loc[r.index, "ctx_per_turn"] / 1e3).round(0)}).head(8).round(2)).to_string())
