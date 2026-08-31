# mpr-paper

Sources for **Maximally Parallel Representation (MPR)**: canonicalization produces one maximally
parallel form per program, and every remaining decision is device specialization.

The ICS'25 draft argued this theoretically -- an SMT oracle certifying that no further parallelism
is extractable -- and reported solver times, not runtimes. This rewrite is performance-first: the
same claim, backed by measured speedups, a measured parallelization rate against four compiler
vendors, and an agent study asking whether the canonical form is a better substrate for an
optimizing LLM than source.

## Layout

| path | what |
|---|---|
| `ics25template/` | the paper. `main.tex` + `references.bib` + `acmart.cls` |
| `figs/` | figures. `mpr_process.pdf` (the four transformations), `ppg-types.pdf`, `dace_fail.pdf` |
| `aux/DaCeCodegeAnalysis/` | separate ETH semester project on DaCe vectorization. Self-contained, builds on its own, cited from the main paper |

`make -C ics25template`.

## What changed from the ICS'25 draft

- The microbenchmark cases and the hybrid-sparse walkthrough stay. They are the good part.
- The formalism (PPG, the SMT encoding) compresses to what the performance claims need.
- The old evaluation -- solver times over hand-built PPGs -- moves to an appendix as *analysis
  cost*. It is not a result next to an automated 281-kernel sweep.
- New: a section on canonical form vs device specialization, with anti-dependence as the worked
  example (one device-neutral snapshot, two device answers, measured).
- New: a high-level phases figure. Six phases, not the 48 stage labels in `pipeline.py`.
- Related work gains three blocks it does not have: scheduling languages (Halide, TVM, Tiramisu,
  MLIR -- 17 entries sit uncited in the bib), the auto-parallelizers we now actually measure, and
  agentic code optimization (KernelBench, AlgoTune, Harbor -- none in the bib at all).

## Numbers

Every number comes from [mpr-artifacts](https://github.com/ThrudPrimrose/mpr-artifacts), which
pins the exact dace commit and the container images the measurements ran in. Nothing is retyped
into the tex by hand: the tables and figures regenerate from committed result files.
