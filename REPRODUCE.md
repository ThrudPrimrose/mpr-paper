# Reproducing the CPF paper's results

This page rebuilds every figure and every number in the evaluation (`ics25template/evaluation.tex`)
from the data they were drawn from. The figures are drawn by the HPCAgent-Bench plotting library;
this repository holds the drawn PDFs and PNGs, the per-kernel CSVs behind them, and one script that
prints the numbers the text quotes.

State as of 2026-09-22: hpcagent-bench `main` at `067b1be20`, machine `beverin` (CSCS).

## 0. What comes from where

| paper item | produced by | data |
|---|---|---|
| Fig. `llr40-compilers` (CPU per kernel) | `statistics/plot_llr40_compilers.py` | canon DB, roster |
| Fig. `llr40-gpu` (GPU per kernel) | `statistics/plot_llr40_compilers.py` | canon DB, roster |
| `figs/scicomp_cpu` (compilers on the scientific kernels, not yet in the paper) | `statistics/plot_llr40_compilers.py` over `scripts/best_baseline_db.py` | canon DB, `figs/roster-scicomp37.txt` |
| Fig. `efficacy-scicomp` | `statistics/plot_score_change.py` | GPT-OSS-120B pair; Qwen3.8 and Kimi-K2.7 drawn as `?` (pending) |
| every geomean over the 248 kernels | `scripts/eval_numbers_full.py` | canon DB |
| the parallelization rate (Sec. "Parallelization Rate") | `scripts/cpf_parallel_rate.py` | CPF prerender view `llr-cpu` |
| every number in Sections "Speed-Up on the CPU/GPU" and "Discussion" | `scripts/eval_numbers.py` | the two `*-kernels.csv` beside the figures |
| agentic pairs quoted in "Agentic Optimization" | `statistics/paired_arms.py` | judge DBs + frozen observations |
| the form as compiler output against the form as agent source | `scripts/agentic/cpf_vs_cpfsrc.py` | audit observations + canon DB + rate CSV |
| Pluto vs CPF code comparison in "Discussion" | reading sources, paths in section 5 | benchmark tree, CPF prerender cache |

## 1. Build the paper

```bash
git clone git@github.com:ThrudPrimrose/mpr-paper.git
cd mpr-paper/ics25template
latexmk -pdf -interaction=nonstopmode main.tex
grep -o "Citation \`[^']*'\|Reference \`[^']*'" main.log | sort -u   # must print nothing
```

`main.tex` sets `\submissiontrue`: the submitted PDF, with no appendices (the call allows none),
no TODO markers, and every reference into the appendices printed as "the extended version". Set
`\submissionfalse` for the full draft with appendices and markers.

Needs a TeX Live with `acmart` and `collection-latexextra`. The system `pdflatex` on beverin lacks
`xkeyval`; a user install of TeX Live (`scheme-medium` plus `collection-latexextra`,
`collection-publishers`, `collection-fontsrecommended`, `collection-mathscience`) builds it.

A figure whose PDF is missing is drawn as an empty frame of its final size (`\figslot` in
`main.tex`), so the layout holds before the data exists.

## 2. Environment for the figures

```bash
export SCRATCH=/capstor/scratch/cscs/ybudanaz/x86_64
cd $SCRATCH/hpcagent-bench                      # git checkout ec50a331c
source $SCRATCH/venv-hpcagent-bench-314/bin/activate
export PYTHONPATH="$PWD:$PWD/hpcagent_bench/numpy_translators/src" MPLBACKEND=Agg PYTHONHASHSEED=0
export CANON_DB=$SCRATCH/.hpcagentbench-cache/results/canon.db
export BENCH=$SCRATCH/hpcagent-bench
export PAPER=$SCRATCH/mpr-paper/ics25template
```

`$PAPER/figs/roster-llr-focus40.txt` is the 40 loop-level kernels, one per line. The canon DB table
`canon(run, column, kernel, preset, datatype, median_ms, validated)` holds one median time per
(run, column, kernel); the library keeps validated rows only and takes the latest run per kernel.
Columns used: `numba` (denominator), `dace_cpu`, `dace_cpu_canonicalize`, `pluto`,
`dace_gpu_parallel`, `dace_gpu_canonicalize`, `ppcg_hip`.

## 3. The two per-kernel figures

```bash
python3 statistics/plot_llr40_compilers.py --canon-db "$CANON_DB" \
    --roster-file $PAPER/figs/roster-llr-focus40.txt \
    --canon-columns dace_cpu,dace_cpu_canonicalize,pluto \
    --offset 0.6 --mark-pending --panel-height 1.1 --out $PAPER/figs/llr40_cpu

python3 statistics/plot_llr40_compilers.py --canon-db "$CANON_DB" \
    --roster-file $PAPER/figs/roster-llr-focus40.txt \
    --canon-columns dace_gpu_parallel,dace_gpu_canonicalize,ppcg_hip \
    --series-label dace_gpu_parallel=DaCe \
    --offset 0.6 --mark-pending --panel-height 1.1 --out $PAPER/figs/llr40_gpu
```

`--mark-pending` (off by default) draws a kernel a column has no canon row for yet as `?` and leaves
it out of the Geomean column. Every focus kernel has been run by every column, so today it changes
nothing in these two figures. A kernel a column answered wrongly draws its hollow mark at 1x and is
left out of the Geomean too, so the drawn mean is the one over solved kernels that the text quotes.

Each writes `<out>.pdf`, `<out>.png`, `<out>-kernels.csv` (one row per column and kernel: speed-up,
Numba time `numerator_ms`, column time `denominator_ms`) and `<out>-summary.csv`. Numba is the
denominator on both devices. A kernel a column returns no verified answer for has an empty
`denominator_ms` and is drawn hollow at 1x. Figure and text now take the same population: the
Geomean column is over the kernels the column solved, and the success rate is the separate number.
Pluto solves 22 of 40 kernels, PPCG 7, DaCe on the GPU 38, so their summary columns read n=22, n=7
and n=38.

## 3b. Compilers on the scientific kernels (draft figure)

The baseline of a scientific kernel is the fastest verified time of sequential C, C autopar and Numba.
`best_baseline_db.py` writes that as a `baseline` column into a copy of the canon DB; the shared DB is
only read.

```bash
python3 $PAPER/../scripts/best_baseline_db.py "$CANON_DB" /tmp/canon-best.db
python3 statistics/plot_llr40_compilers.py --canon-db /tmp/canon-best.db \
    --roster-file $PAPER/figs/roster-scicomp37.txt --baseline baseline --baseline-fallback '' \
    --canon-columns dace_cpu,dace_cpu_canonicalize,pluto --series-label dace_cpu_canonicalize=CPF \
    --offset 0.6 --mark-pending --panel-height 1.1 --out $PAPER/figs/scicomp_cpu
```

State 2026-09-22: 33 of the 37 kernels have a baseline; DaCe and CPF have no canon row yet (drawn `?`),
and Pluto is verified on 4 of them (`heat_3d` 1.82x, `jacobi_2d` 0.97x, `seidel_2d` 0.37x, `gemm` 0.03x).

## 4. The numbers in the text

The speed-ups are summarized over all 248 loop-level kernels; the 40 focus kernels are analyzed one
by one.

```bash
cd $SCRATCH/mpr-paper
PYTHONPATH=$BENCH python3 scripts/eval_numbers_full.py "$CANON_DB"   # every geomean over the 248
# where Numba does not verify a kernel (6 of 248), C autopar is that kernel's baseline
python3 scripts/eval_numbers.py ics25template/figs/llr40_cpu-kernels.csv \
    tsvc_2_s1232 tsvc_2_s311 tsvc_2_s275 segment_reduce_ragged tsvc_2_s2710
python3 scripts/eval_numbers.py ics25template/figs/llr40_gpu-kernels.csv \
    ext_break_capture versioned_distance_update
```

Per arm it prints: the success rate, the geometric mean with its 95% log-space t interval over the
solved kernels, wins/losses/ties against Numba outside a 1% band, kernels at 2x or more, and the
TSVC-2 and authored subsets (authored = the 14 kernels not prefixed `tsvc_2_`), all over solved kernels.
Then the paired contrast of CPF over every other arm on the kernels both answered, with the
kernels on which the other arm is faster. Expected headline values:

| quantity | CPU | GPU |
|---|---|---|
| CPF | 40/40, 5.815 [3.93, 8.60], 37/3/0 | 40/40, 32.452 [19.71, 53.44], 39/1/0 |
| DaCe's own parallelization | 40/40, 1.197 [0.95, 1.51], 21/13/6 | 38/40, 1.492 [0.90, 2.46], 18/19/1 |
| polyhedral comparator | Pluto 22/40, 1.877 [0.95, 3.70] | PPCG 7/40, 0.872 [0.19, 3.97] |
| CPF / DaCe, paired | 4.859 [3.25, 7.26], n=40 | 20.469 [8.81, 47.58], n=38 |
| CPF / polyhedral, paired | 2.713 [1.70, 4.32], n=22 | 24.129 [4.31, 135.05], n=7 |

The GPU-over-CPU factor of the CPF (5.58x) is the geometric mean of the per-kernel ratio of the two
`dace_*_canonicalize` rows.

## 5. The Pluto versus CPF comparison

Pluto's generated C, per kernel:
`$SCRATCH/hpcagent-bench/hpcagent_bench/benchmarks/loop_level_reasoning/<kernel>/cpp_backend/<kernel>_fp64_pluto.c`.

The rendered CPF, per kernel, from the prerender cache (view of dace commit `952551aaa`):

```bash
V=$SCRATCH/.hpcagentbench-cache/.cpf-prerender/views/llr-focus40-cpu-952551aaa
C=$SCRATCH/.hpcagentbench-cache/.cpf-prerender/cache
k=tsvc_2_s115
key=$(python3 -c "import json;print(json.load(open('$V/entries/${k}_fp64_cpf.c.json'))['modes']['form']['key'])")
less $C/${key:0:2}/$key/${k}_fp64_cpf.c
```

The kernels compared in the text are `tsvc_2_s115`, `wf_triangular`, `tsvc_2_s233` and
`wf_diff_skew` (Pluto faster), and `tsvc_2_s311` and `tsvc_2_s275` (Pluto slower). The rendered CPF
is the form the pipeline produces; the timed `dace_cpu_canonicalize` column lowers the same form
through DaCe's code generator, and the text carries a TODO to confirm the two share their loop
structure.

## 6. The agentic comparison

The loop-level efficacy figure is a stub until both setups of every model are timed under one
protocol:

```bash
python3 statistics/plot_score_change.py <any observations csv> \
    --comparison "title=;intervention=cpfsrc;stub=1" --cost-model billed \
    --row-width acm-column --dots-panel-labels none --panel-labels none --dots-row-height 0.62 --legend-pt 6 \
    --out $PAPER/figs/efficacy_cpfsrc_llr.pdf
```

The scientific one draws the GPT-OSS-120B pair and marks the two models whose setup with CPF has not
finished as pending (`A=$SCRATCH/audit-20260918/cpfsrc-v2-cost-0921`):

```bash
python3 statistics/plot_score_change.py $A/extract_scicomp/llr40_observations.csv \
    --comparison "title=;intervention=cpfsrc;control-label=Without CPF;pairs=$A/scicomp_cpfsrc_billed_solved.csv;observations=$A/extract_scicomp/llr40_observations.csv;pending=qwen38,kimi27sglang" \
    --cost-model billed --row-width acm-column --dots-panel-labels none --panel-labels none --dots-row-height 0.62 --legend-pt 6 \
    --mark-pending --table $PAPER/figs/efficacy_cpfsrc_scicomp.csv --out $PAPER/figs/efficacy_cpfsrc_scicomp.pdf
```

Once the regrade lands, replace `stub=1` with the pairs, for example
`pairs=<family>_billed.csv;observations=<observations.csv>`.

The pairs CSV comes from `statistics/paired_arms.py` over observations extracted with
`reproducibility/llr40/extract_llr40.py`:

```bash
python3 reproducibility/llr40/extract_llr40.py --runs <job dirs> \
    --benchmarks hpcagent_bench/benchmarks --arm-prefix cpf-llr-focus40 --out <dir>
python3 statistics/paired_arms.py --observations <dir>/llr40_observations.csv \
    --pair cpf-llr-focus40-<model>-c-cpfsrc-v2,cpf-llr-focus40-<model>-c \
    --family llr40-cpfsrc-v2 --cost-model billed \
    --roster-file $PAPER/figs/roster-llr-focus40.txt
```

Rules that apply: only `-cpfsrc-v2` arms count for CPF as source; an arm and its `-clean` twin fold
into one identity (use the base name in `--pair`); the latest run per kernel counts; a failed
kernel is left out of the speed-up and counted in the success rate, and its tokens count; token cost is the billed weight vector (1, 0.1, 1).

Why the speed-up panels are stubs: the `cpfsrc-v2` arms were timed under the `mwd-v3` reduction
and the no-packet controls only under `mwd-v2`. `hpcagent_bench.stats.population` refuses to pool
two reductions, and `paired_arms.py` computes the speed-up leg first, so it aborts for the LLR pairs
before reaching the cost leg.

### Agentic numbers (reported in the text)

All four scripts are in `scripts/agentic/` and take one argument, the input directory
`$SCRATCH/audit-20260918/cpfsrc-v2-cost-0921` (the extractions listed below plus `roster.txt` and
`iter/`). Run them from the hpcagent-bench checkout with the environment of section 2.

**Watch the column names.** The observations column `tokens_billed` is the OLD raw meter, which
prices a cached re-read at 1: it is the `total` card, not the paper's billed card. The billed card
(1, 0.1, 1) is computed from `tokens_fresh_input`, `tokens_cached_input` and `tokens_output` with
`hpcagent_bench.stats.cost.billed_tokens` (the same value as the `tokens_provider` column).

| script | prints |
|---|---|
| `cost_cards.py` | geomean and total cost ratio, CPF as source over no packet, under the effective, billed and total cards; BH over the LLR models |
| `arm_speedups.py` | each setup's own geomean speed-up over Numba, one timing stamp per slice, unanswered kernels at 1x |
| `kimi_why.py` | turns, tool calls, score/submit calls, context per turn, output per turn, per setup; needs `iter/` |
| `transcript_mix.py` | per-tool call counts and result sizes from Claude stream-json transcripts (imported by the analysis) |

`iter/` holds `statistics/iteration_counts.py` output: fresh for jobs 643317, 643372, 643373,
644323, 644920, 644926, and copied from `frozen-observations-0919/derived-0919/iteration_counts`
for the control jobs whose transcripts are gone.

Billed card, CPF as source over no packet, 40 LLR kernels:

| model | geomean billed (typical kernel) | total billed (campaign) |
|---|---|---|
| GPT-OSS-120B | 0.91 [0.63, 1.32], q=0.62 | 0.60 [0.37, 1.05], 3.4M vs 5.7M |
| Qwen3.8-27B | 0.59 [0.34, 1.01], q=0.08 | 0.70 [0.50, 0.96], 22.6M vs 32.4M |
| Kimi-K2.7-Code (n=38) | 1.51 [1.21, 1.88], q=0.001 | 1.45 [1.20, 1.78], 31.6M vs 21.7M |

Per-setup speed-up over Numba on solved kernels (own protocol) and success rate: with CPF
6.36 (40/40) / 6.68 (39/40) / 7.39 (39/40); without 4.62 (35/40) / 6.16 (35/40) / none, 40/40
(Kimi's controls span mwd-v2 and mwd-v3).

The Kimi mechanism (7 kernels with a control run from the same period, job 644323): Edit 27 vs 1, Read 56 vs 25
calls with 96k vs 28k characters returned, syntax_check 26 vs 13, thinking 1.23M vs 0.85M
characters, context per turn 1.32x; on those seven 1.10x turns and 1.13x score calls, and over all 40
1.16x and 1.20x. Those seven controls cost 1.06x (0.52--2.15) the earlier ones, so they do not
separate the passage of time from the effect of the form. The
rendered CPF source is a median 0.23x the size of the C source the control starts from.

The scientific pair runs through `paired_arms.py` directly, since both arms share one reduction:

```bash
python3 statistics/paired_arms.py --observations <scicomp extraction> \
    --pair scicomp-dc-oss120b-cpfsrc,scicomp-dc-oss120b-plain --baseline c-autopar \
    --family scicomp-cpfsrc --cost-model billed --include-incomplete \
    --roster-file $SCRATCH/kernels-scicomp37.txt --policy solved --out scicomp_cpfsrc_billed.csv
```

With `--policy solved` (add it to the command) each setup solves 15 kernels and the speed-up
over the 10 both solve is 1.41 [0.71, 2.82]; the cost leg is geomean billed 0.95 [0.64, 1.43] and
total billed 1.06 [0.79, 1.44], matching `cost_cards.py`'s billed row for the same pair.

## 7. The parallelization rate

Counted on the form the pipeline renders for each kernel, taken from the prerender view, so it needs no
run of its own:

```bash
python3 scripts/cpf_parallel_rate.py $SCRATCH/.hpcagentbench-cache/.cpf-prerender/views/llr-cpu \
    --csv /tmp/cpf_rate_cpu.csv
```

It prints both counts the section quotes: loops by construct (a loop is parallel when the rendered C
carries an OpenMP parallel-for pragma) and loops by the outcome the form annotates them with. Expected
over the 248: parallel 281, guarded 14, simd 70, sequential 107; outcomes parallel 252, sequential 27,
undecided 17, unclassified 17; 221 kernels parallelized, 174 fully parallelized, 74 with a sequential
loop left, 27 with no parallel construct at all. The speed-ups quoted beside them (1.07x on those 27,
37.35x on the other 221, both GPU) come from `eval_numbers_full.py`'s own columns grouped by that CSV.

## 8. The form lowered by the compiler against the form as an agent's starting source

The two are timed under different protocols, so no ratio between them is formed. What survives the
difference is the per-kernel rank correlation, and the split by whether the rendered form still
carries a Sequential Loop:

```bash
python3 scripts/cpf_parallel_rate.py $SCRATCH/.hpcagentbench-cache/.cpf-prerender/views/llr-cpu \
    --csv /tmp/cpf_rate_cpu.csv
PYTHONPATH=$BENCH python3 scripts/agentic/cpf_vs_cpfsrc.py \
    $SCRATCH/audit-20260918/cpfsrc-v2-cost-0921 /tmp/cpf_rate_cpu.csv "$CANON_DB"
```

Expected: the form keeps a Sequential Loop in 15 of the 40 focus kernels; Spearman rho 0.94 (n=40,
p=1.5e-19) for GPT-OSS-120B, 0.97 (n=39, p=1.0e-23) for Qwen3.8-27B and 0.91 (n=39, p=7.5e-16) for
Kimi-K2.7-Code; agent speed-up 6.22 / 6.09 / 7.63 where the form stops against 6.44 / 7.04 / 7.24
where it does not, and 5.24 against 6.19 for the compiler's own specialization.

## 9. Agentic numbers under the final rule (2026-09-23)

Extract LLR runs with `python -m hpcagent_bench.observations_extract` (all `--regrades` globs of
docs/measurement_statistics.md plus `experiments/mwd-final-regrades-v6/*`), drop submission/call rows
not stamped `mw4x5-final`, then `statistics/paired_arms.py --pair <arm>-c-cpfsrc-v2,<arm>-c --policy solved
--include-incomplete --cost-model billed --baseline numba`. Code census of the credited submissions:

```bash
python3 scripts/agentic/submission_census.py final_only.csv <extract-dir> \
    ics25template/figs/roster-llr-focus40.txt $BENCH/hpcagent_bench/benchmarks census.csv
```

## Building the paper

arXiv categories: primary `cs.PF` (Performance), cross-list `cs.DC` (Distributed,
Parallel, and Cluster Computing). The upload source is the `arxiv` branch, which
carries no appendix and only the files the build reads.


`make -C ics25template` builds the arXiv version: named authors, no ICS or ACM metadata,
appendices included, no draft markers. This is the default configuration of `main.tex`, so
plain `latexmk -pdf main.tex` produces it too.

`make -C ics25template submission` builds the ICS '27 version instead: anonymous review
format, venue metadata, no appendices. It is selected by `\def\icssubmission{}` ahead of
`\input{main}` and changes nothing in the source.

`make -C ics25template arxiv` (equivalently `scripts/make_arxiv.sh`) writes the upload
package to `build/arxiv/` and `build/mpr-arxiv.tar.gz`. It collects the files the build
actually read from `main.fls`, ships `main.bbl` because arXiv runs no BibTeX, and then
test-compiles the package on its own with `pdflatex` alone, no shell escape.
