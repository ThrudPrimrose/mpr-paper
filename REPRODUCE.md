# Reproducing the CPF paper's results

> **Updated 2026-11-20:** For the current ICS '27 evaluation (RQ1–RQ5: E1, E2, E3, E3-variance, E4, E5), use the
> unified entrypoint `../experiments/reproduce.sh` documented in `../experiments/README.md`.
> Build commands in `ics25template/Makefile`: `make` (default) builds the **ICS '27 anonymous submission** (no
> appendices, `\icssubmission` default), and `make named` builds the **named arXiv version** with appendices
> (`\arxivbuild`). The sections below record the archived September 2026 focus-40 reproduction steps for history.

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
| every geomean over the 248 kernels | `scripts/eval_numbers_full.py` | canon DB |
| the parallelization rate (Sec. "Parallelization Rate") | `scripts/cpf_parallel_rate.py` | CPF prerender view `llr-cpu` |
| every number in Sections "Speed-Up on the CPU/GPU" and "Discussion" | `scripts/eval_numbers.py` | the two `*-kernels.csv` beside the figures |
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

Pending the rerun with CPF as the starting source and CPF as a tool. The earlier runs (C source against CPF source) were removed on 2026-10-14; their figures and numbers are in commit ae846c8.

## 7. The parallelization rate

Counted on the form the pipeline renders for each kernel, taken from the prerender view, so it needs no
run of its own:

```bash
python3 scripts/cpf_parallel_rate.py $SCRATCH/.hpcagentbench-cache/.cpf-prerender/views/llr-cpu \
    --csv /tmp/cpf_rate_cpu.csv
```

It prints both counts the section quotes: loops by construct (a loop is parallel when the rendered C
carries an OpenMP parallel-for pragma) and loops by the outcome the form annotates them with. Expected
over the 262 loop-level kernels of release-v0.2, rendered at dace extended eb55755cdc: parallel 319,
guarded 20, inner 13, simd 137, sequential 163, trivial 3; outcomes parallel 432, sequential 69, unsure 28,
never examined 16; 240 kernels parallelized, 158 fully parallelized, 104 with a sequential loop. A local
render: `python3 -m hpcagent_bench.cpf_prerender --cache C --view V --kernels <all loop_level_reasoning>
--target cpu`, then `scripts/cpf_parallel_rate.py V --cache C`.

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
