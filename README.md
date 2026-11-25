# CPF paper (`mpr-paper`)

> **Updated 2026-11-25:** **The Canonical Parallel Form (CPF)** for **ICS '27** (ACM `sigconf`, `acmart` v2.16,
> 11-page body limit + references, double-blind, no appendices in review build). Build the anonymous ICS '27 submission
> with `make -C ics25template` (default) or the named arXiv build with appendices using `make -C ics25template named`.
> CPF is positioned as an **evidence-carrying canonical parallel state** over logical arrays (realized over DaCe SDFG +
> `dace-fortran` HLFIR front end; Z3/ISL checks run during canonicalization and attach checkable witnesses/guards plus
> structured evidence summaries—no downstream proof-object checking claim). Figures regenerate via `../paper-tools/figs/`
> (`draw_pipeline.py` for Fig. 3, `plot_e5_spread.py` for Fig. 11). Every claim maps to `../experiments/` (`../EXPERIMENT.md`).
> Sections below retain earlier MPR design notes for historical reference.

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

This repository holds only the LaTeX sources and the drawn figures. The scripts that draw the figures, the
data behind them, the colour registry (`palette.yaml`) and `REPRODUCE.md` live in `paper-tools/` of the
cpf-workspace repository, which holds this one as its `paper` submodule.

## What changed from the ICS'25 draft

- The microbenchmark cases and the hybrid-sparse walkthrough stay. They are the good part.
- The formalism (PPG, the SMT encoding) compresses to what the performance claims need.
- The old evaluation -- solver times over hand-built PPGs -- moves to an appendix as *analysis
  cost*. It is not a result next to an automated 281-kernel sweep.
- New: a section on canonical form vs device specialization, with anti-dependence as the worked
  example (one device-neutral snapshot, two device answers, measured).
- New: distribution stated as a query on the statement dependence graph, over the *flow* edges
  rather than all conflict edges -- see Theory below.
- New: a high-level phases figure. Five stages, drawn as a spine rather than as the flat pass list.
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

**One operation, both depths, always on.** Statement-level and nest-level distribution are the same
partition of the same graph under the same legality condition; only what a vertex stands for
changes. There is no separate fission pass and no switch: the finest legal partition is taken at
every depth, unconditionally, and perfect nesting is what that leaves behind wherever the input's
imperfection was separable. Gating on a locally measured gain would make the artifact depend on how
far the schedule had run; recomposition puts back what bought nothing.

Unknown defaults the other way here than in classification -- an edge is established by refuting the
absence of a conflict -- so components merge and no recurrence is ever split apart.

**Distribution and permutation compose.** A fused nest admits only the permutations legal for every
child; split, each child admits its own. `s2233` splits into two children that interchange in
opposite directions. Distribution frees the level, permutation makes it usable, and where the freed
level goes is a device question (`specialization.tex`, `ssec:freed-level`): CPU wants the free index
innermost and contiguous, GPU wants it on the grid with the carried index sequential inside the
thread.

## Solver integration

The oracle is one first-order system discharged by an SMT solver, and it is what lets the schedule
verify its own output instead of claiming the transformation set is complete.

**Theories** (`analysis.tex`, `ssec:logical-system`). Linear integer arithmetic for affine
constraints; non-linear integer arithmetic for polynomial subscripts, undecidable in general;
the theory of arrays for data-dependent control and indirect access, modelled as uninterpreted
functions. Combining them is what carries the analysis past the affine fragment, and trades a
constructive schedule for a wider verifiable class.

**Where it applies** (`ssec:analytic-domain`). The Analyzable Control Domain: a loop and its body
whose bounds, branch conditions and access functions are written only over symbolic parameters,
enclosing iteration variables, and containers the subgraph does not itself mutate. Local
read-only-ness is the precondition -- `if B[i] > 0` is analyzable exactly as long as `B` is not
written in the subgraph. An invariant the language gives no way to state (an index array is
injective, say) enters as one more assertion.

**The layered procedure** (`ssec:decision-procedure`). Cheapest first, and the ordering is the one
design decision:

| layer | handles | why it is first |
|---|---|---|
| syntactic | per-dimension disjointness, an affine certificate | no solver call at all |
| exact integer (isl) | quasi-affine: affine plus `floor`/`ceil`/`mod`, parametric and triangular domains | exact and fast inside its fragment -- sending an affine question to a general solver trades a decision for a heuristic. Decides the skew legality test and supplies the skewed bounds |
| SMT | polynomial subscripts, indirection through a read-only index array, data-dependent guards | the only layer with anything to say here |

**Query forms.** Is a write injective over the iteration space; are two write ranges disjoint; are
two multi-dimensional access boxes disjoint; can a read at one iteration observe a write from
another. Each is a validity check, discharged by refuting its negation under a fixed per-query
budget, because this runs inside a compilation and not on a verification bench. The last has a
classifying variant that runs both directions and reports RAW / WAR / neither -- a pair admitting
no read-after-write is *renameable* rather than sequential, which is the query the distribution
refinement above is built on.

**Verdicts and their polarity.** Three outcomes: proved, refuted with a witness, unknown -- where
unknown covers a timeout, a term outside the theories, and a region outside the ACD alike. The
default direction is not uniform, and it must not be:

| question | unknown means | error is |
|---|---|---|
| is this loop parallel? | assume the dependence, leave it sequential | parallelism lost |
| is there an edge between these statements? | add the edge, merge the components | under-distributed |

Both read unknown as "the dependence is present", so the error stays one-sided in both: no
recurrence is ever split apart and no sequential loop is ever declared parallel. That is also what
makes the oracle safe to call speculatively, which is what an agent consumer does
(`agents.tex`).

**Parallelism under contract** (`ssec:stage-parallel`). Some proofs hold only under a predicate
evaluable at loop entry -- a nonzero symbolic stride, an injective index array, a monotone guard.
Both forms are emitted behind a runtime check: the contract is the same proof with one hypothesis
discharged at run time, and a violating input takes the sequential branch. The construction never
aborts and never miscompiles. `s171` is the worked case.

**Without a solver.** Every layer may abstain. With no solver at all the oracle answers unknown to
everything, and the pipeline still emits a correct program -- as parallel as pattern recognition
and the syntactic layers can make it. That configuration is an evaluation arm, and it separates the
parallelism the oracle is responsible for from the parallelism found without it.

## Loop hints in the rendered artifact

Two records ride on every loop, and neither is recoverable from the code once it is emitted.

*What the loop could have been*: where a pass chose between two correct forms of different
parallelism, it records the alternative and which device the trade tends to favour. Inert -- no pass
reads it, no code generator dispatches on it.

*What the loop is*: the verdict that produced it -- sequential by proof, sequential by unknown,
parallel, reduction with its operator, wavefront with its skew -- and, after the specialization band
commits, the role the device gave it: grid dimension, block tile, warp-level tile, thread-sequential
inner level. A loop that lost its parallelism to a timeout must not look like one that never had
any, and a map lowered to a warp tile must not look like any other map.

Rendered as standalone source both appear as comment lines above the construct, which makes the
artifact a report on itself. The agent consumer needs the second most: the loops worth its attention
are the ones marked unknown.

## Scope

The paper states the target state -- what canonicalization should reach and what the oracle should
be asked -- not what any particular branch currently does. Implementation status is tracked in the
dace repository, not here.

## Numbers

Every number comes from [mpr-artifacts](https://github.com/ThrudPrimrose/mpr-artifacts), which
pins the exact dace commit and the container images the measurements ran in. The figures and the
CSVs beside them regenerate from committed result files. Three tables are typed by hand from run
output: the vectorization table, the parallelization-rate table and the agent table.
