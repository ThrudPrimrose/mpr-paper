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
| `ics25template/figs/` | figures. `mpr_process.pdf` (the four transformations), `ppg-types.pdf`, `dace_fail.pdf` |
| `aux/DaCeCodegeAnalysis/` | separate ETH semester project on DaCe vectorization. Self-contained, builds on its own, cited from the main paper |

`make -C ics25template`.

## What changed from the ICS'25 draft

- The microbenchmark cases and the hybrid-sparse walkthrough stay. They are the good part.
- The formalism (PPG, the SMT encoding) compresses to what the performance claims need.
- The old evaluation -- solver times over hand-built PPGs -- moves to an appendix as *analysis
  cost*. It is not a result next to an automated 281-kernel sweep.
- New: a section on canonical form vs device specialization, with anti-dependence as the worked
  example (one device-neutral snapshot, two device answers, measured).
- New: distribution stated as a query on the statement dependence graph, over the *flow* edges
  rather than all conflict edges -- see Theory below.
- New: a high-level phases figure. Five stages, not the 51 stage runs over 46 labels in `pipeline.py`.
- Related work gains three blocks it does not have: scheduling languages (Halide, TVM, Tiramisu,
  MLIR -- 17 entries sit uncited in the bib), the auto-parallelizers we now actually measure, and
  agentic code optimization (KernelBench, AlgoTune, Harbor -- none in the bib at all).

## Theory

The device-neutral claim rests on three conditions, each stated as a query the oracle answers.

**Loop classification** (`analysis.tex`, `ssec:loop-class`). A loop is irreducible when no partition
of its instances into ordered blocks leaves a parallel block. Unknown reads as sequential.

**Distribution** (`ssec:distribution-smt`). The body's statements form a graph whose edges are two
existential queries -- loop-independent, oriented by program order, and loop-carried, oriented by
iteration order. Distribution over a grouping is legal exactly when the quotient is acyclic and the
emitted sequence is a topological order of it, so the components are the finest legal partition.
Three refinements, each carrying a TSVC case:

| refinement | case | what it says |
|---|---|---|
| components over the flow edges, not all edges | `s241`, `s243` | a cycle closed only by storage reuse is broken by node splitting, not refused. Ties MPR Property (1) to Property (2): minimality on the statement axis needs the renaming Property (1) permits |
| topological order need not extend program order | `s261` | the group written second is emitted first, or nothing distributes |
| units may be whole inner nests | `s2233`, `s233` | wins a *level* rather than a loop. A sibling *statement* beside an inner loop (`s2275`, `s126`, `s141`, `s2102`, `s235`) is the same query with the statement peeled into its own scope |

Unknown defaults the other way here than in classification -- an edge is established by refuting the
absence of a conflict -- so components merge and no recurrence is ever split apart.

**Distribution and permutation compose.** A fused nest admits only the permutations legal for every
child; split, each child admits its own. `s2233` splits into two children that interchange in
opposite directions. Distribution frees the level, permutation makes it usable, and where the freed
level goes is a device question (`specialization.tex`, `ssec:freed-level`): CPU wants the free index
innermost and contiguous, GPU wants it on the grid with the carried index sequential inside the
thread.

## Implementation is an approximation

The theory is normative; the pipeline under-approximates it, and `implementation.tex`
(`ssec:approximation`) says where. All gaps are one-sided in the oracle's own direction -- parallelism
unexposed or a target unserved, never a value changed.

| gap | state |
|---|---|
| distribution over sibling inner nests | implemented, **off by default**: grouping consults no dependence direction, and one application reproduced the CloudSC read-modify-write miscompile. Measured: `s2275` canonicalizes to two outermost maps, `s2233` keeps one sequential loop over both arrays |
| statement-level node splitting | absent: a cycle in the constraints leaves the loop as it was. `s241`/`s243` are irreducible to us, reducible to the theory |
| the statement split's graph | built from constant access offsets, not from solver edges; a non-constant offset yields no constraint. Reordering is implemented, components are not |
| the no-gain split | refused, where the theory takes it and lets fusion remove it |
| specialization hints | recorded by two passes, read by none. The mechanism for recording a device trade exists; the one for acting on it does not |
| GPU flat-index collapse for triangular nests | analyzed, unimplemented |
| converting copy across the host/device boundary | refused rather than lowered |

## Numbers

Every number comes from [mpr-artifacts](https://github.com/ThrudPrimrose/mpr-artifacts), which
pins the exact dace commit and the container images the measurements ran in. Nothing is retyped
into the tex by hand: the tables and figures regenerate from committed result files.
