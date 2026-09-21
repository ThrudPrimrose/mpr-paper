# CPF paper: review fixes, status, and how to continue

This file is the single handoff for continuing work on the CPF paper (the "MPR" repo).
Read sections 1 to 6 before touching the paper. Section 7 is every open marker in the source.
Appendix A is the full external-style review the fixes were made against; every item there has
a status in section 5.

Written 2026-09-21, against commit `1e6759f` plus the fix commit that adds this file.

---

## 1. Getting started

### Clone

The repository is private on GitHub and is cloned over SSH:

```bash
git clone git@github.com:ThrudPrimrose/mpr-paper.git
cd mpr-paper
```

SSH cloning needs a key registered with a GitHub account that has access to
`ThrudPrimrose/mpr-paper`. Check with `ssh -T git@github.com`; it should greet you by user name.
If it says `Permission denied (publickey)`, add your public key (`~/.ssh/id_ed25519.pub`) under
GitHub, Settings, SSH and GPG keys, and ask the repository owner for access. The default branch
is `main`.

### Build

```bash
cd ics25template
latexmk -pdf -interaction=nonstopmode main.tex     # or: make -C ics25template
```

Needs a TeX Live with `acmart` (the class file is vendored in `ics25template/`). The build is
clean at hand-off: no LaTeX errors, no undefined citations or references, 31 pages, 5 BibTeX
warnings (all documented in `references.bib` comments as unverifiable publisher fields).

Check after every edit:

```bash
grep -o "Citation \`[^']*'\|Reference \`[^']*'" main.log | sort -u   # must print nothing
grep -n '^!' main.log                                                  # must print nothing
```

### Draft markers

`\todo{...}` and `\warn{...}` render red. They are switched by one flag in `main.tex`:

```latex
\newif\ifdraftnotes\draftnotestrue    % change to \draftnotesfalse to hide every marker
```

Leave it `true` while working. Flip it only for a submission build; the markers stay in the source.

### Layout

| path | what |
|---|---|
| `ics25template/main.tex` | preamble, abstract, `\input` order |
| `ics25template/{introduction,ppg,canonicalization,analysis,specialization,implementation,evaluation,discussion,related_work,conclusion}.tex` | body |
| `ics25template/appendix.tex`, `microbenchmarks.tex`, `schedule_detail.tex`, `appendix_deferred.tex` | appendix |
| `ics25template/deferred/*.tex` | the "... in Full" appendix subsections the body points to |
| `ics25template/figs/llr40_compilers-kernels.csv`, `-summary.csv` | the committed per-kernel and summary data behind the one measured figure |
| `ics25template/references.bib` | Zotero export, 787 entries, about 100 cited |
| `DACE_BACKLOG.md` | DaCe gaps the paper depends on (standing rule: DaCe gaps go there) |

---

## 2. What the paper is, in one paragraph

The paper introduces the Canonical Parallel Form (CPF), a device-neutral state of a Parametric
Program Graph (PPG) reached by normalization and semantic lifting, then derives parallelism in
three levels ordered by decidability: subscript tests, exact affine dependence with isl, and SMT
(Z3) over non-linear integer arithmetic with uninterpreted functions inside an Analyzable Control
Domain. Loops leave with an outcome: parallel, reduction-parallel, guarded, proven sequential,
refuted without a split, or unknown. Specialization lowers the one artifact per target. The
implementation is a fixed pass schedule in DaCe (`~/Work/dace`, branch `extended`). The one
measured result is a CPU speed-up over Numba on 40 loop-level kernels. The companion submission
HPCAgent-Bench (repo `agentbench-paper`) measures CPF as an agent intervention.

---

## 3. Binding decisions from the author

These were asked and answered; do not re-litigate them.

1. **Claims with no data stay, marked `\todo`.** The agentic claim in the title, abstract,
   contributions and conclusion, the GPU columns, the 40 scientific kernels and the sequential-C
   arm are kept. Each carries a `\todo` stating exactly what data is missing. Do not delete these
   claims unless the author says so.
2. **Optimality: depth half dropped, work half kept as a design goal.**
   `deferred/work_depth_and_optimality.tex` now states only a work bound, under two named
   hypotheses, and says why it makes no depth claim. `G_A(P)` is defined operationally (what the
   fixed schedule reaches under the solver budget).
3. **Scan lifting: fix the paper, check the implementation.** Done; see section 6.
4. **Evaluation: full fix, including recomputed numbers.** Done from the committed CSVs; see
   section 6 for how to reproduce them. This overrides, for this task, the standing rule of not
   writing evaluation text before all runs are ready.

---

## 4. Rules for editing this paper

- Prose follows the `humanize-prose` skill (`~/.claude/skills/humanize-prose/SKILL.md`). Run its
  checker before committing: `python3 ~/.claude/skills/humanize-prose/scripts/blacklist_check.py ics25template/*.tex ics25template/deferred/*.tex`.
  Remaining hits are all `fully sequential`, `fully parallelized`, `never` or `always` in their
  technical sense and are deliberate.
- American English. No em dashes. Repeat the noun instead of an ambiguous pronoun.
- Terms, exactly: CPF, PPG, ACD, SMT, SDFG, DaCe, isl, **Parallel Do-All Loop** (never "Map" in
  prose), Scan, Reduce, Sequential Loop. Listings use the pipeline-figure notation `doall`, `@reduce`.
- **Never invent a number, count, runtime, threshold or tolerance.** Where a fix needs data, write
  a `\todo{}` that names the data.
- Cite only a publisher record or arXiv; verify before adding. New entries this round were
  checked against Crossref or the publisher. `allen_automatic_1987` does not exist: Allen and
  Kennedy is the existing key `ftnautovec`. The DOI for `rus_hybrid_2003` is
  `10.1023/A:1024597010150` (the commonly quoted `...010500` does not resolve).
- Do not cite the companion HPCAgent-Bench submission by name while both are under anonymous
  review; describe its findings only where the author decides to.
- Keep claims proportional to the evidence. The paper measures no polyhedral or autoparallelizing
  baseline, so every comparison against those tools is descriptive.
- Git: commit only when asked, never `--amend`, never `stash`, no `Co-Authored-By` lines, push
  only when asked.

---

## 5. Status of every review item

Item IDs refer to Appendix A. **Fixed** means the text is repaired and nothing more is needed.
**Fixed + todo** means the text is honest now and a `\todo` names data that would complete it.
**Kept** means left as-is by author decision 1. **Open** means not done.

### A. Title, abstract, introduction, conclusion

| item | status | where / note |
|---|---|---|
| A.1 agentic claim has no data | Kept | `main.tex:376`, `conclusion.tex:5`; `\todo` present |
| A.2 companion measured it null | Fixed + todo (partial) | `implementation.tex` now states the mechanism as a hypothesis and admits the form can make an answer worse; companion not cited (anonymity) |
| A.3 "semantics-preserving" | Fixed | abstract, `introduction.tex:3`, `ppg.tex` equivalence: admissible domain + reassociation + entry trap |
| A.4 informal CPF definition too strong | Fixed | `introduction.tex:7` |
| A.5 sequential C and GPU claimed, not delivered | Kept + todo | contributions item carries a `\todo`; evaluation says the sequential-C arm is not reported |
| A.6 `\todo` markers in the abstract | Kept | author decision; `\draftnotes` switch added |

### B. Program model and formal appendix

| item | status | where / note |
|---|---|---|
| B.1 minimality clause | Fixed + todo | `ppg.tex` CPF definition: minimal w.r.t. the theory and the fixed schedule; exemptions named; count `\todo` |
| B.2 "the schedule terminates" | Fixed + todo | `ppg.tex`, `appendix.tex` termination: per pass, no ranking function claimed; lexicographic measure `\todo` |
| B.3 equivalence vs abort | Fixed | `ppg.tex` admissible domain; `analysis.tex`, `deferred/analysis_runtime_contracts.tex` |
| B.4 determinacy vs reassociation | Fixed | `appendix.tex` not-claimed paragraph |
| B.5 WAW "structurally enforced" | Fixed | `ppg.tex`, `appendix.tex`: version chain per data node, query across nodes |
| B.6 no ordering edge, no merge | Fixed | `appendix.tex` edge set gains `E_O` ordering edges and the SSA merge |
| B.7 outcome taxonomy incomplete | Fixed | `analysis.tex` adds "refuted without a split"; `ppg.tex` exemptions include the guarded sequential arm |
| B.8 Keller embedding | Fixed + todo | `appendix.tex` states the instantiation reading and that it is not proved |
| B.9 indirect subscripts vs Sigma | Fixed | `ppg.tex`, `appendix.tex`: Sigma includes containers the subgraph does not write |
| B.10 normal form cap / convention timing | Fixed + todo | `ppg.tex`; cap-hit count `\todo` |

### C. Derivation levels, queries, lifting

| item | status | where / note |
|---|---|---|
| C.1 quantifier order of the sequentiality query | Fixed (prose) | `microbenchmarks.tex`, `deferred/the_parallelizability_queries.tex`: UNSAT now glossed as exactly what it establishes. The formula itself is unchanged; restating it as exists-exists is still an option |
| C.2 adjacent pairs only | Fixed (prose) | same files; "partitionable" removed wherever the split point is data-dependent |
| C.3 scan rule for stride > 1 | Fixed | `deferred/the_semantic_lifting_rules.tex` now describes the residue-class decomposition; see section 6 |
| C.4 conditional reduction totality | Fixed + todo | same file; stream-compaction write-set test `\todo` |
| C.5 "partitionable" produces no code | Fixed | each microbenchmark case states the emitted code |
| C.6 Case 4 SAT is vacuous | Fixed | `microbenchmarks.tex` |
| C.7 Pluto/PPCG/FADA table | Open (data) | `\warn` at `microbenchmarks.tex:8` stays |
| C.8 seidel-2d is one sweep | Fixed | `analysis.tex` caption; **Open:** the fixed skew list is still never enumerated |
| C.9 three meanings of "finest distribution" | Fixed | `analysis.tex`, `deferred/distribution_soundness_direction_and_both_depths.tex` |
| C.10 s171 and nonnegativity | Fixed + todo | `analysis.tex` |
| C.11 no analysis time, no unknown rate | Fixed + todo | `discussion.tex` compile-time limitation |
| C.12 "before any dependence analysis" | Fixed | `introduction.tex:3` |
| C.13 hybrid walkthrough split | Fixed | `deferred/hybrid_sparse_walkthrough.tex`: bounds clamped, premise stated, affine guard named |
| C.14 NPBench table is level three alone | Fixed | `deferred/analysis_of_npbench_problems.tex` |
| C.15 refusal example | Fixed | `deferred/the_refusal_example_in_full.tex` |
| C.16 reduction query prose | Fixed | `the_parallelizability_queries.tex`, `the_construction_step_by_step.tex` |
| C.17 value-domain analysis unreachable | Fixed | opening sentence in its file; cross-reference from `discussion.tex` |

### D. Specialization, guards, contracts

| item | status | where / note |
|---|---|---|
| D.1 device neutrality, GPU-shaped tie-break | Fixed (text) / Open (GPU data) | `specialization.tex` names the rule as lowest depth at the cost of work and memory |
| D.2 chunked form unmeasured | Fixed + todo | `specialization.tex` E6 sweep `\todo` |
| D.3 snapshot needs K >= 0 | Fixed | `specialization.tex`, `deferred/the_antidependence_example_in_full.tex` |
| D.4 nonnegativity is a premise | Fixed + todo | `deferred/analysis_runtime_contracts.tex` lists it as the fourth source |
| D.5 entry-check cost | Fixed + todo | same file |
| D.6 "repeated derivation = fixed point" | Fixed | `schedule_detail.tex` |
| D.7 fork/join model unspecified | Fixed + todo | `specialization.tex` |
| D.8 GPU one-kernel rule | Fixed | `specialization.tex`, `deferred/offloading_heuristics_in_full.tex`: implementation restriction |
| D.9 load-balancing table missing | Fixed (text) / Open (table) | `deferred/load_imbalance_in_full.tex`; `\warn` stays |
| D.10 other alternatives unreferenced | Fixed | `specialization.tex` references it |

### E. Work, depth, optimality

| item | status | where / note |
|---|---|---|
| E.1 to E.5 depth bound, proof, `G_A(P)`, contradiction, two versions | Fixed | `deferred/work_depth_and_optimality.tex` rewritten per decision 2; commented block deleted from `ppg.tex` |
| E.6 work reductions exist | Fixed | `canonicalization.tex` names them; work bound's hypothesis (ii) stated as unproved |
| E.7 Scan/Reduce depth rule | Fixed | table now `D(g') + ceil(log2 N) D(op)`; Scan has its own row; worked example recomputed with average vs maximum row length |
| E.8 work/depth unreachable from body | Fixed (pointer) | `ppg.tex` points at the appendix; `canonicalization.tex` no longer cites the metrics table for admissibility. The body still does not define W and D |

### F. Evaluation

| item | status | where / note |
|---|---|---|
| F.1 one timing per kernel | Fixed + todo | "median" removed; single timing stated in the methodology; rerun `\todo` |
| F.2 Numba configuration | Open (data) | `\todo` in Arms |
| F.3 floating-point asymmetry, "verified" undefined | Fixed (text) + todo | asymmetry stated; verification definition `\todo` |
| F.4 three questions without data | Kept | author decision |
| F.5 unpaired comparison | Fixed | paired 5.64x (3.67 to 8.64, n=39) is now primary |
| F.6 selection of 40 of 250 | Fixed (split) + todo | TSVC-2 5.26x vs authored 8.70x reported; selection rule `\todo` |
| F.7 DaCe interval contains 1 | Fixed + todo | outlier sensitivity reported; DaCe config `\todo` |
| F.8 win/loss vs summary CSV | Fixed | one 1% band everywhere, ties reported; now matches `llr40_compilers-summary.csv` |
| F.9 Scan in the rate | Fixed | Scan counts as parallel |
| F.10 no ablation | Open (data) | `\todo` in Arms |
| F.11 no-false-negatives claim | Fixed | `deferred/analysis_of_npbench_problems.tex` |
| F.12 "reducible" vs "parallelizable" | Fixed + todo | CLOUDSC file; breakdown by outcome `\todo` |
| F.13 17 vs 6 on CLOUDSC | Fixed | same file |
| F.14 Diamond Fusion undefined | Fixed + todo | named `fuse_diamond`; failure mode `\todo` |

### G. Related work

| item | status | where / note |
|---|---|---|
| G.1 "none defines an end state" | Fixed | `related_work.tex`, `introduction.tex:5` |
| G.2 polyhedral exclusion unmeasured | Fixed (text) / Open (measured baseline) | claim narrowed to descriptive |
| G.3 to G.6 missing prior work, false dichotomy, agentic block | Fixed | 16 new verified bib entries |
| G.7 smaller gaps (Cetus, MLIR, lifting literature, same-group precedent) | Mostly fixed | idiom-recognition literature for semantic lifting still thin |

### H. Consistency with the companion submission

| item | status | where / note |
|---|---|---|
| H.1 80 kernels / 3 agents / 3 arms | Fixed + todo | counts removed; roster, models and per-arm n `\todo` |
| H.2 tool listed for controls | Fixed + todo | defect recorded as `\todo` in the agentic subsection |
| H.3 4 of 40 forms do not verify | Fixed + todo | in the same `\todo` |
| H.4 token-cost weights | Fixed | weight vector `(1,0,1)` stated |
| H.5 opposite missing-data conventions | Fixed + todo | `\todo` before any joint figure |
| H.6 smaller divergences | Mostly fixed | figure encoding unified; compile-time limitation added; model identifiers still `\todo` |

### Minor corrections still open

- `references.bib`: export a cited-only bibliography for submission (about 690 uncited entries).
- `main.tex`: placeholder `\acmDOI`, `\acmISBN`, and eight `\orcid{0000-...}` (camera-ready only).
- `introduction.tex`: Figure 1 is a stale PDF with an `overpic` patch; regenerate `figs/ppg-types.pdf`.
- `appendix.tex`: `\label{sssec:convergence}` sits on a `\subsection`.
- `figs/llr40_compilers-summary.csv`: `excluded` says `none` for DaCe though `fuse_diamond` is
  excluded. The CSV is generated; fix the generator, not the file.
- `evaluation.tex` vectorization rate: the reviewer argued auto-vectorization rate is a weak proxy
  for parallelism; not addressed.
- `conclusion.tex`: no future-work sentence.
- The fixed list of 2-D skews is never enumerated (reproducibility of level two).

---

## 6. Facts established this round

> **Update 2026-09-21.** The evaluation was redrawn from the current canon DB, with the CPU and
> GPU figures (`figs/llr40_cpu`, `figs/llr40_gpu`) replacing `figs/llr40_compilers`, Pluto and
> PPCG added as comparators (unanswered kernels scored 1x), and stub efficacy figures for CPF as
> the starting source. The numbers below (5.635x, 6.27x, 1.085x) describe the removed figure and
> are superseded; `REPRODUCE.md` gives the current values and the commands behind them.

### Scan lifting with stride > 1 (review item C.3)

The paper's old text described one inclusive Scan with one seed, which is wrong for stride >= 2.
The **implementation is right**, by reading the code (not re-verified numerically this round):

- `dace/transformation/passes/loop_to_scan.py`, `_admissible_scan_stride` (about line 2578):
  a constant stride must be >= 1; a symbolic stride not provably <= 0 is admitted, and the lift
  is guarded by `if stride >= 1: scan else: sequential`.
- `dace/libraries/standard/nodes/scan.py`, `strided_affine_scan_body` (about line 687): stride S
  lowers to S independent unit-stride scans, one per residue class, each with its own seed
  (`init[_r]`).

The paper now says exactly that. A numeric reproducer (stride 2 against a NumPy reference, plus
stride 1 and a symbolic stride) was started and lost with a volatile scratch directory; writing it
is cheap if anyone wants the numeric confirmation.

### Recomputed evaluation numbers

All from `ics25template/figs/llr40_compilers-kernels.csv` (one timing per kernel per arm):

| quantity | value |
|---|---|
| paired CPF / DaCe, 39 common kernels | 5.635x, 95% t-interval in log space 3.673 to 8.645 |
| DaCe on 39 / CPF on the same 39 / CPF on all 40 | 1.0850 / 6.1141 / 6.2691 |
| DaCe interval | 0.8200 to 1.4356 (contains 1) |
| DaCe without `tsvc_2_s2275` / without four worst | 1.1846 / 1.3154 |
| TSVC-2 (26): CPF / DaCe | 5.2558 / 0.9032 |
| authored (14): CPF / DaCe (13) | 8.6978 / 1.5657 |
| wins/losses/ties vs Numba, 1% band | DaCe 22/11/6, CPF 36/2/2 |
| CPF >= DaCe on common kernels | 36 of 39 (no band), 38 of 39 (1% band) |
| `fuse_diamond`, CPF | 16.648x |

Reproduce:

```python
import csv, math, statistics as st
rows = list(csv.DictReader(open('ics25template/figs/llr40_compilers-kernels.csv')))
d = {}
for r in rows: d.setdefault(r['framework'], {})[r['kernel']] = float(r['speedup'])
dace, cpf = d['dace_cpu'], d['dace_cpu_canonicalize']
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v))
common = sorted(dace.keys() & cpf.keys())
print(gm([cpf[k] / dace[k] for k in common]))  # 5.635
```

The authored kernels are the 14 not prefixed `tsvc_2_`: `fuse_diamond`, `fuse_move_ifs`,
`fuse_stencil_through_transient`, `wf_triangular`, `wf_diff_skew`, `scan_affine_decay`,
`quasi_affine_reduce_odd`, `ext_war_unit`, `ext_break_capture`, `compact_threshold_pack`,
`scatter_accum_dup`, `segment_reduce_ragged`, `argmax_with_index`, `versioned_distance_update`.

### Companion submission (HPCAgent-Bench, repo `agentbench-paper`)

Relevant facts, from its `sections/evaluation.tex` and `tables/experiments_arms.tex`:

- CPF as a tool (36 of 40 loop-level kernels whose forms verify, 2 models) and CPF as starting
  source (3 models): no speed-up or token saving survives Benjamini-Hochberg correction.
- In those waves the CPF tool was also listed for the control setups; the companion says this is
  fixed for the next waves.
- No CPF arm on the scientific track.
- Its baseline is parallel Numba (`parallel=True`), timed 20 times on fresh inputs with a
  Mann-Whitney gate; its token cost headline uses billed weights `(1, 0.1, 1)`.
- `ext_war_unit`: GPT-OSS-120B given CPF as source replaced the saved element with a full-array
  copy and reached 2.0 to 2.4x, below the 4.4 to 5.5x two other models reach unaided.

---

## 7. Every open marker in the source

49 markers at hand-off (43 `\todo`, 6 `\warn`). Most are data the paper needs; each names it.

| location | kind | what it asks for |
|---|---|---|
| `analysis.tex:91` | todo | report how many corpus kernels acquire an entry predicate, under which predicates, and what the checks cost at run time |
| `appendix.tex:79` | todo | report whether any corpus kernel reached the cap of eight; if none did, say so |
| `appendix.tex:79` | todo | establish the lexicographic measure, or report the round counts the four unbounded passes reach over the corpus |
| `appendix.tex:84` | todo | give the instantiation argument in full, or present the Keller appeal as an analogy |
| `conclusion.tex:5` | todo | the 40 scientific kernels and the GPU columns of the same sweep are not drawn yet |
| `conclusion.tex:5` | todo | their speed-up and token cost wait on the \texttt{llr-focus40-cpu} database |
| `deferred/analysis_of_npbench_problems.tex:16` | todo | which azimint variant? |
| `deferred/analysis_runtime_contracts.tex:4` | todo | report how many corpus kernels acquire a program-entry trap and under which predicates |
| `deferred/analysis_runtime_contracts.tex:6` | todo | state whether nonnegativity is asserted to \isl and to the \smt solver or only checked at entry, and report how many corpus loops are proven parallel only under it |
| `deferred/analysis_runtime_contracts.tex:8` | todo | report the number of guarded loops in the corpus, where each check is placed, and the measured overhead as a fraction of kernel run time |
| `deferred/dependences_in_the_value_domain.tex:16` | warn | TODO: this analysis is implemented and tested but is not yet consulted by any transformation, so no loop in the evaluation is parallelized on its outcome. Report it as a worked example on \emph{crc16}, giving the index-domain outcome, the extracted $A$ and $c$, the discharged obligation and the measured scan, or state plainly that the scan rewrite is not wired and that \emph{crc16} is reported fully sequential because no transformation consumes the proof. |
| `deferred/early_specialization_sites.tex:8` | warn | TODO: list every target-dependent specialization step with the pass it belongs to, and give the per-target default table. The three steps above are stated defaults, not measured ones. |
| `deferred/early_specialization_sites.tex:8` | todo | A/B needed: tile size on a CPU versus a GPU for the skewed nest of \Cref{ssec:skew-earlier}, scan carry placement inside versus outside the column loop, and scatter-reduction privatization versus leaving the reduction alone, each measured against the stated default. |
| `deferred/evaluation_against_for_realworld_scientific_workloads.tex:32` | todo | breakdown by outcome: split each Post-SSA count into loops proven fully parallel, loops proven reduction-parallel, and loops for which $\Phi_{\mathrm{FS/B}}$ is refuted with no further outcome proven |
| `deferred/evaluation_against_for_realworld_scientific_workloads.tex:62` | todo | state how many of the 6 loops \dace leaves unparallelized in \Cref{tab:dace_comparison} share this triangular write-disjointness structure, versus other structural irregularities |
| `deferred/evaluation_against_for_realworld_scientific_workloads.tex:71` | todo | report the timeout, the per-tactic success and failure counts, and the default-strategy or single-tactic baseline configuration behind the claim that this portfolio recovers queries the default configuration does not |
| `deferred/load_imbalance_in_full.tex:8` | warn | [the A/B table, one row per schedule kind with per-kernel and geometric mean, goes here once re-run against the committed benchmark scripts] |
| `deferred/other_recorded_alternatives.tex:6` | warn | TODO: report the scan pair alongside the anti-dependence pair if the CPU loop of Parallel Do-All Loops measures faster on either platform; if it does not, move the scan to \Cref{sec:evaluation} as an ordinary result. |
| `deferred/the_antidependence_example_in_full.tex:40` | warn | TODO (E6): measure both forms on the two CPU platforms and on the GPU, sweeping $K$ and $N$ across the point where the chunk-count term overtakes the copy term. Report the crossover rather than a single ratio, since the claim is that the ordering reverses and one number per platform does not show that. |
| `deferred/the_order_of_a_freed_level.tex:4` | todo | measure both orders on \texttt{s2233} and on the corpus generally; the rule above states a rationale, not a result. |
| `deferred/the_semantic_lifting_rules.tex:32` | todo | state the write-set test the matcher performs on $c_0 + K\,r_{i-s}$, or add one |
| `discussion.tex:11` | todo | report canonicalization wall time per kernel over the corpus, the number of queries issued, and how many returned unknown |
| `evaluation.tex:10` | todo | update once finalized |
| `evaluation.tex:10` | todo | state the rule that selected these 40 from the 250, and report the remaining 210 or show that they do not change the picture |
| `evaluation.tex:10` | todo | define what \emph{adapted} changes, per suite, and give the problem size of each kernel |
| `evaluation.tex:13` | todo | give the Numba invocation (\texttt{parallel=True} or not, threading layer, thread count, \texttt{fastmath}, version) and report the arm under both floating-point contracts, so the flag's contribution is visible |
| `evaluation.tex:13` | todo | add an autoparallelizing or polyhedral arm on the TSVC-2 subset, and an ablation that separates semantic lifting, the three levels, the CPU specialization heuristics, and associative math |
| `evaluation.tex:16` | todo | compiler, runtime and library versions; operating system; thread pinning and affinity; frequency policy; and whether the other three APUs of the node were idle |
| `evaluation.tex:19` | todo | re-run the sweep with at least ten repetitions per kernel per arm, interleaved across arms, on freshly drawn inputs, and report per-kernel medians with a nonparametric interval and a band justified by the measured run-to-run variability |
| `evaluation.tex:19` | todo | define \emph{verified answer}: the reference implementation, the norm, the tolerance under reassociation, the inputs, and the number of graded inputs |
| `evaluation.tex:32` | todo | state the exact \dace configuration (pass pipeline, thread count, flags), and say whether the regressions were reported upstream |
| `evaluation.tex:36` | todo | describe \texttt{fuse\_diamond} and say how \dace fails on it: compile error, crash, timeout, or an answer outside tolerance |
| `evaluation.tex:45` | todo | the 40 scientific kernels and the GPU columns of the same sweep are not drawn here. |
| `evaluation.tex:51` | todo | vectorization table: waits on a sweep that keeps the GCC and LLVM reports. The committed sweep records run times only. |
| `evaluation.tex:57` | todo | parallelization-rate table: waits on a static count over the graphs each arm builds. No committed run records it. |
| `evaluation.tex:63` | todo | give the roster, the models with their exact checkpoints and decoding settings, and the per-arm $n$, including how many kernels produce a form that verifies; the scientific track carries no \cpf arm |
| `evaluation.tex:63` | todo | the waves stored in the database listed the \cpf tool for the control setups as well, so those runs compare a treated arm against a partially treated one; report from corrected waves, or state the defect where the numbers are given |
| `evaluation.tex:63` | todo | the agent arms and the compiler arms use different missing-data and per-kernel gating conventions, so state both before drawing them on one axis |
| `evaluation.tex:72` | todo | \Cref{fig:llr40-agents} and the agent table wait on the llr-focus40-cpu database of the reproducibility artifact, which is not on this machine. It is the observations argument of the script that already draws \Cref{fig:llr40-compilers}. |
| `implementation.tex:4` | todo | give the budget in solver resource units, the versions of \dace, islpy, Z3, GCC and LLVM, and the per-kernel canonicalization time |
| `implementation.tex:11` | todo | report the measured outcome here, including the cases where the form made the answer worse |
| `introduction.tex:32` | todo | the sequential C arm and the agentic study are not reported yet |
| `main.tex:378` | todo | the 40 scientific kernels are not measured here yet |
| `main.tex:379` | todo | both numbers wait on the \texttt{llr-focus40-cpu} database |
| `microbenchmarks.tex:8` | warn | TODO: one row per tool, giving its outcome on each case from the artifact: the two production auto-parallelizers, Pluto~\cite{bondhugula_practical_2008} and PPCG~\cite{Verdoolaege2013PPCG}, and fuzzy array dataflow analysis~\cite{collard_fuzzy_1995, belaoucha_fadalib_2010}. Separate a conservative outcome forced by the affine restriction from one forced by the dependence itself. |
| `ppg.tex:11` | todo | report how many corpus kernels reach the round cap; if none, say so here |
| `ppg.tex:29` | todo | report how many corpus loops are exempt, split by cause |
| `specialization.tex:47` | todo | measure both forms on the CPU and the GPU, sweeping $K$ and $N$ across the point where the chunk-count term overtakes the copy term, and report which corpus kernels carry an anti-dependence |
| `specialization.tex:49` | todo | give the work estimate, the threshold expression, the measured fork/join cost, and the inputs the thresholds were calibrated on, and state whether any evaluated kernel was among them |


---

## 8. Suggested order for the next session

1. Data the author can produce without new experiments: Numba invocation and versions (F.2),
   DaCe configuration (F.7), the `fuse_diamond` failure mode (F.14), the selection rule for the
   40 kernels (F.6), the fixed skew list (C.8), the solver budget and tool versions
   (`implementation.tex`).
2. Counts that a script over the existing pipeline can produce: loops exempt from minimality,
   entry predicates per kernel, guarded loops and check cost, unknown rate, cap hits, round counts.
3. New measurements: repeated timing protocol (F.1), GPU columns and the E6 anti-dependence sweep
   (D.1, D.2), the Pluto/PPCG/FADA table (C.7), an autoparallelizing arm and the ablation (F.10),
   the corrected agentic waves (A.1, H.1 to H.5).
4. Only after the author decides: whether any kept claim is withdrawn (decision 1 stands until then).

---

# Appendix A. The full review

The review below is the document the fixes were made against. It was written against commit
`1e6759f`, so its line numbers refer to that commit, not to the current text.

## Review: *Canonical Parallel Form: A Normalized Program Representation for Parallelizing Compilers and Agentic Optimizers*

**Venue assumed:** ICS 2026 (`\documentclass[sigconf, screen, review, anonymous]{acmart}`, `main.tex:48`)
**Manuscript reviewed:** `~/Work/mpr-paper` at `1e6759f`, LaTeX sources under `ics25template/`, including the `deferred/` appendix set.
**Recommendation:** **Major revision / reject-and-resubmit.** The core idea is worth publishing. The manuscript as committed is not submittable: one of its two advertised results has no data anywhere in the paper, its companion submission measures that same result as null, and eight `\todo` and `\warn` blocks — two of them inside the abstract — render in red in the built PDF.

---

### 1. Summary of the paper

The paper proposes the **Canonical Parallel Form (CPF)**, a state of a **Parametric Program Graph (PPG)** reached by semantics-preserving normalization plus semantic lifting, in which every ordering constraint that a stated dependence theory can discharge has been removed. Parallelism is derived by a three-level cascade ordered by decidability: subscript tests (ZIV/SIV/GCD), exact affine dependence through isl/Presburger, and SMT over non-linear integer arithmetic with uninterpreted functions inside an Analyzable Control Domain. Each loop leaves the cascade with one of five outcomes — parallel, reduction-parallel, guarded, proven sequential, unknown. CPF is claimed device-neutral; per-target specialization follows it, with a chunked anti-dependence rewrite and a fork/join cost model on the CPU and outermost-loop kernel selection on the GPU. The implementation is built on DaCe, isl and Z3.

Two results are advertised in the abstract (`main.tex:373-376`): that CPF-derived parallelism reaches **6.3×** over Numba on 40 loop-level reasoning kernels where DaCe's own parallelization reaches **1.1×**; and that **agentic code optimizers given CPF reach higher speed-ups at lower token cost**. The title names both audiences.

Only the first has data. The second is an empty figure float and a `\todo`.

---

### 2. Overall assessment

The intellectual contribution is real and, in places, unusually careful. The decidability-ordered cascade is a good organizing principle; the appendix section *"Maximality and Uniqueness Are Not Claimed"* (`appendix.tex:79-86`) is more honest than most papers of this kind manage; the distribution termination measure (`deferred/termination_maximality_and_uniqueness.tex:4`) is the correct Dershowitz–Manna multiset argument and is not obvious; and every number in §7.2 reproduces exactly from the committed `figs/llr40_compilers-kernels.csv`, which is what allowed this review to check the prose at all. That last point deserves emphasis: committing the per-kernel data next to the figure is good practice and most submissions make verification impossible.

Against that, four problems are individually sufficient to block acceptance in the current form.

1. **The agentic half of the paper has no data, and the companion submission measured it null.** This is the most serious issue in the manuscript and it is not a presentation problem.
2. **The formal core does not establish what the body asserts.** "The schedule terminates" is contradicted by the appendix it cites; the minimality clause of the CPF definition cannot be certified for the loops it governs; and the optimality bound contradicts the paper's own disclaimer of maximality.
3. **The measurement protocol will not survive a hostile reviewer.** One timing per kernel while the methodology paragraph says "median run times"; 40 of 250 kernels reported with no selection rule, 14 of them written by the authors and named after the authors' own passes; an unspecified Numba denominator; fast-math on the numerator arms but not the denominator, with no correctness criterion defined anywhere.
4. **The manuscript is unfinished.** Two of four evaluation questions have no data; the scientific-kernel corpus and every GPU result are deferred; `\todo` markers survive into the abstract.
5. **Material the reader never receives.** The definition of work, depth and average parallelism is wrapped in `\begin{comment}` and never compiles, while the compiled body uses "work" as jargon and cites the table that defines it; the appendix subsection carrying the optimality claim has no live cross-reference reaching it; two further appendix subsections describe implemented work that nothing in the body points to and that, by their own TODOs, change no reported number.

One finding is of a different kind from the rest and should be checked first: the scan lifting rule at `deferred/the_semantic_lifting_rules.tex:20` accepts a stride σ > 1 and lowers it to a single inclusive `Scan`, which computes a different function (C.3). That is a miscompilation, not a presentation problem.

**Map of what follows.** §3 works through the manuscript segment by segment — A: title, abstract, introduction, conclusion; B: the program model and the CPF definition; C: the three derivation levels, the queries and the lifting rules; D: specialization, guards and runtime contracts; E: work, depth and the optimality bound; F: the evaluation; G: related work; H: consistency with the companion submission. §4 lists minor corrections, §5 the questions whose answers would move this review the most, and §6 what must be fixed before submission.

The paper that the evidence supports is a good one: *a decidability-ordered derivation cascade that produces a device-neutral parallel form, evaluated on the CPU against Numba and DaCe, with the agentic use described but not yet demonstrated.* That paper needs the title, abstract, contributions list and conclusion rewritten to match, and the measurement protocol rerun. That is achievable.

#### Strengths worth preserving

- **The honesty of the appendix.** `appendix.tex:82-86` names Keller's local completeness as the condition the pipeline cannot establish and refuses the maximality and uniqueness claims outright. Do not delete this when repairing the body claims — repair the body toward it.
- **The necessity argument for minimality.** `deferred/why_irreducibility_needs_minimality.tex:4` (TSVC `s222`) shows concretely that without the minimality clause the second CPF property is satisfied by an artifact that never distributed. It separates the statement axis from the iteration axis, and it is the right kind of argument.
- **Reproducible statistics.** Recomputing from `figs/llr40_compilers-kernels.csv` gives 1.0850 [0.8200, 1.4356] (n=39) and 6.2691 [4.3198, 9.0980] (n=40), matching `evaluation.tex:30` to the printed digits. The per-kernel anecdotes (`s1232` 75.8×, `s2275` 0.04×/2.6×, `s2710` 0.79×) also check out exactly.
- **Candor in the anti-dependence example.** `deferred/the_antidependence_example_in_full.tex:36` states plainly that the canonical snapshot is the wrong choice on a CPU and explains why the two cost terms move in opposite directions on a GPU. That is a more candid treatment than most papers give their own default.
- **The evaluation's presentational discipline.** Geometric mean of ratios rather than arithmetic, a log₂ axis symmetric about parity, summaries not joined by lines, kernels an arm cannot answer drawn as hollow crosses with the resulting *n* stated per arm.

---

### 3. Segment-by-segment analysis

#### Segment A — Title, Abstract, Introduction, Conclusion

**Summary.** The abstract presents CPF as a device-neutral PPG reached by semantics-preserving transformations, then enumerates two demonstrated results under "We demonstrate that:" (`main.tex:373`). The introduction repeats the definition informally, lists four contributions, and positions the work against affine models and classical dependence cascades. The conclusion restates both numbers.

##### A.1 — The abstract's second claim, and half the title, have no evidence anywhere in the manuscript *(blocking)*

**Observation.** `main.tex:376` reads: `\item agentic code optimizers given the same representation reach higher speed-ups at lower token cost \todo{both numbers wait on the \texttt{llr-focus40-cpu} database}.` Tracing the claim: `evaluation.tex:58` describes the design; `evaluation.tex:60-65` is a `figure*` whose `\includegraphics` is commented out at line 62; `figs/` contains no agent figure; `evaluation.tex:67` says the figure "waits on the llr-focus40-cpu database of the reproducibility artifact, which is not on this machine." The only other agentic text is one run-in paragraph inside Implementation (`implementation.tex:8`), which measures nothing. The claim is repeated in the contributions (`introduction.tex:32`), the conclusion (`conclusion.tex:5`) and the title (`main.tex:263`).

**Concern.** A comparative claim ("higher", "lower") with zero supporting numbers is not a result. The reviewer cannot check the arms, the pairing, the agent scaffolds, the failure handling or the token accounting that `evaluation.tex:22` defines. The empty `figure*` will typeset as a numbered caption over blank space in the compiled PDF, and the text at lines 58 and 63 refers to it.

**Recommendation.** Either produce the measurements before submission, or remove "and Agentic Optimizers" from the title, delete abstract item 2, demote contributions item 4's agentic half to a described interface, and cut the sentence from the conclusion.

##### A.2 — The companion submission measures this same intervention as null *(blocking)*

**Observation.** The `llr-focus40-cpu` database the `\todo` waits on is the companion HPCAgent-Bench submission's. That paper reports, on the same roster with the same models (`agentbench-paper/sections/evaluation.tex:33`): *"Given the form as a tool on the 36 kernels whose forms verify … no model gains a speed-up or saves tokens in a way that survives correction: GPT-OSS-120B reaches 1.31× at 1.07× the tokens and Qwen3.8-27B 1.46× at 0.68× (q=0.21). Staging the form as the kernel's source gives the same picture (1.44×, 0.66× and 0.97× the speed-up …, none significant)."* Its summary paragraph (`sections/evaluation.tex:44`) names CPF explicitly: *"Neither the language pages nor the performance playbook nor the repository nor the Canonical Parallel Form moves a speed-up that survives correction."*

**Concern.** The claim is not merely unsupported pending data; the data exist and point the other way. The joint sign pattern the abstract asserts — higher speed-up **and** lower cost — is observed for neither model: GPT-OSS-120B's nominal 1.31× costs 1.07× the tokens, and Qwen3.8-27B's 0.68× token ratio comes with a speed-up whose adjusted *q* is 0.21. Kimi-K2.7-Code is below parity at 0.97× in the source arm. Two submissions from one group reporting opposite conclusions from one database is a research-integrity exposure, not a presentation defect.

**Recommendation.** Restate the claim as the measurement supports it, and cite the companion work for it: CPF as a tool and as source changes neither speed-up nor token cost by a margin that survives multiple-comparison correction on 36 loop-level kernels with three locally served models. If a later wave is expected to show a benefit, the honest form is a negative result with the stated reason it was null — see H.2 below on the contaminated control.

##### A.3 — "Semantics-preserving" is contradicted by the paper's own lifting rules and abort path *(blocking)*

**Observation.** The abstract (`main.tex:373`) and introduction (`introduction.tex:3`) both say CPF is "reached through semantics-preserving transformations". Equivalence is defined at `ppg.tex:24` as *"every valid input produces identical observable outputs."* But `canonicalization.tex:25` defines reduction lifting over operators "treated as associative and commutative, which permits floating-point reordering: +, ×, min, max", and `analysis.tex:91` states that when canonicalization has removed the original version of a guarded loop, "the program instead checks the predicate once at entry and aborts if it fails", adding "We also assume that integer parameters are nonnegative, and the entry check enforces this assumption."

**Concern.** Two distinct observable-behavior changes. IEEE-754 addition and multiplication are not associative, so replacing a sequential accumulation by a `Reduce` changes the bits of the output for a valid input — under the paper's own equivalence relation the lifted graph is not in 𝒢(P). And a program that aborts on a legal input produces no observable outputs at all. The mismatch is load-bearing, because the whole pipeline is justified by staying inside 𝒢(P).

**Recommendation.** Define the equivalence relation the paper actually preserves: observational equivalence up to reassociation of a declared operator table over floating point, plus a stated entry contract whose violation aborts. Say this in the abstract and in the introduction rather than "semantics-preserving", and state in the evaluation how outputs are verified under reassociation.

##### A.4 — The introduction's informal CPF definition is stronger than the formal one and is falsified by the paper's own example *(major)*

**Observation.** `introduction.tex:7` says CPF "leaves sequential only loops whose iterations admit no partition into ordered blocks with a parallel block". The formal definition (`ppg.tex:29`) exempts two outcomes: "except loops proven sequential or with unknown outcome". The paper then says the exempted loops may well be parallel (`discussion.tex:8`, `analysis.tex:89`, `appendix.tex:84`). A named counterexample sits in the appendix: `deferred/dependences_in_the_value_domain.tex:8` — *"the loop accesses only that scalar, so Tab. npbench_results reports crc16 fully sequential. That result is correct for the accesses, but the loop can still be parallelized as a scan."*

**Concern.** The sentence readers will quote is false as stated, and `crc16` is *proven sequential*, not unknown, so the claim fails on the outcome the pipeline is most confident about.

**Recommendation.** Rewrite `introduction.tex:7` to match `ppg.tex:29` — "leaves sequential only loops the pipeline proves fully sequential on their accesses, and loops whose outcome is unknown" — and drop the unqualified minimality phrasing.

##### A.5 — Contributions claim arms and devices the manuscript does not deliver *(major)*

**Observation.** Contributions item 2 (`introduction.tex:32`) claims "An evaluation against sequential C, Numba, and DaCe's own parallelization". `evaluation.tex:13` lists the sequential-C arm, but §7.2 reports only two rows against a Numba denominator, and `figs/llr40_compilers-kernels.csv` contains exactly two frameworks, `dace_cpu` and `dace_cpu_canonicalize`. Grep finds no sequential-C number anywhere in the tree. Contributions item 3 is "A device-neutral CPF, specialized once per target", while `evaluation.tex:16` states "Every measurement runs on the 24 Zen4 cores of one AMD MI300A APU" and `evaluation.tex:41` defers the GPU columns.

**Concern.** Without sequential C, the reader cannot separate parallelism across 24 cores from escaping Python/NumPy semantics, nor tell whether DaCe's 1.09× means DaCe's parallel code is bad or Numba's baseline is already good. Without a second device, "device-neutral" is a design assertion, not a measurement — and the MI300A used for the CPU measurements has a CDNA 3 GPU on the same package.

**Recommendation.** Measure the sequential-C arm and at least a GPU subset (the anti-dependence chunked-versus-snapshot pair on both devices would settle the architectural argument), or delete "sequential C" from `introduction.tex:32` and `evaluation.tex:13`, restate contributions item 3 as a design claim, and remove "expected to pay off on every target we consider" from `conclusion.tex:5`.

##### A.6 — Eight `\todo` and two `\warn` blocks survive into a manuscript whose abstract says "We demonstrate" *(blocking)*

**Observation.** `\todo` and `\warn` are defined as red text at `main.tex:202` and `main.tex:246`. Live instances: `main.tex:375`, `main.tex:376` (both inside the abstract), `evaluation.tex:10`, `:16`, `:41`, `:47`, `:53`, `:67`, `conclusion.tex:5`; plus `\warn` at `microbenchmarks.tex:8` and `deferred/dependences_in_the_value_domain.tex:14`, and further TODO blocks at `deferred/the_antidependence_example_in_full.tex:40` and `deferred/load_imbalance_in_full.tex:8`.

**Concern.** The `\todo` text itself tells a reviewer which claims are speculative, including that the measurements the abstract needs are not on the authors' machine. This alone reads as an unfinished draft submitted by mistake.

**Recommendation.** Do not submit until every marker is discharged or the corresponding claim is removed.

---

#### Segment B — Program model, the CPF definition, and the formal appendix

**Summary.** `ppg.tex` introduces the PPG: a hierarchical DAG of data-reference, computation and structure nodes over a symbol set Σ and observable set Ω, with access subsets as first-order terms over Σ and the enclosing iteration variables. It adds a normal form (deepest legal perfect nesting), a convention treating a fully sequential loop as one statement, an equivalence relation, a classification of flow dependences as essential and anti/output dependences as storage artifacts, and then defines CPF by three properties. `appendix.tex` gives the formal node and edge sets, the write-edge convention, three model assumptions, a per-pass termination argument, and the "not claimed" section.

##### B.1 — The minimality clause cannot be established for the loops it governs *(blocking)*

**Observation.** `ppg.tex:29`: *"every iterative construct is a Parallel Do-All Loop, a Scan, or a Reduce, except loops proven sequential or with unknown outcome, and each such loop is minimal: no partition of its statement instances into ordered blocks yields a parallel block of two or more instances."* The antecedent "each such loop" has two candidate referents. Read as "every iterative construct", the clause is unsatisfiable — a Do-All admits the one-block partition that is parallel with N ≥ 2 instances, so no Do-All is ever minimal. Read as "loops proven sequential or with unknown outcome" — the reading `deferred/why_irreducibility_needs_minimality.tex:4` confirms — the clause demands a negative existential over all partitions of a loop whose analysis produced no answer, and `ppg.tex:31` concedes that an unknown loop "has neither a dependence witness nor a proof of independence".

**Concern.** Both enforcement mechanisms are conservative by the paper's own account. Along statements, `deferred/distribution_soundness_direction_and_both_depths.tex:18` says "a query that returns unknown keeps the edge" and "The implementation builds edges at array granularity, so two statements that access disjoint ranges of one array stay in the same group" — a coarser-than-exact edge set yields coarser-than-finest SCCs, so the shipped artifact fails the minimality clause on any kernel with two statements touching disjoint ranges of one array. Along iterations, `deferred/the_parallelizability_queries.tex:36` says "a data-dependent break point gives no static split". The central claim of the paper — that the pipeline produces a CPF — is therefore unproven for the exact class of loops the clause governs.

**Recommendation.** Rewrite the clause so its antecedent is explicit and so it states what the pipeline can certify: *"each loop left sequential is minimal with respect to the dependence theory 𝒜: no partition witnessed by an index-set split or by a strongly connected component of the computed statement dependence graph yields a parallel block of two or more instances."* State in `ppg.tex`, not only in the appendix, that unknown loops are exempt, and report how many loops in the corpus are exempt.

##### B.2 — "The schedule terminates" is asserted in the body and withheld in the appendix *(blocking)*

**Observation.** `ppg.tex:31`: *"The schedule terminates (§sssec:convergence, §ssec:termination-uniqueness)."* Both cited targets decline to prove it. `appendix.tex:77`: *"Four run to a fixed point with no bound: simplification, the final dead-code pipeline, and the two loop-fusion passes"* and *"In each unbounded pass, every rewrite reduces the number of loops, states or conflicting write sites, but we give no ranking function for these passes."* `deferred/termination_maximality_and_uniqueness.tex:4` proves termination for distribution only.

**Concern.** `appendix.tex:77` also establishes that the schedule is "a flat list applied once, so termination is a property of the individual passes" — so termination of the schedule reduces exactly to termination of each pass, and four are unproven. The paragraph is also self-defeating: if every rewrite of an unbounded pass strictly reduces one of three natural-number quantities, the only thing between that and a ranking function is that the disjunction is not itself a measure. Either a lexicographic measure exists and should be given, or the passes may diverge. Two loop-fusion passes run to a fixed point in the same schedule as a distribution pass that splits, and nothing rules out a fuse/split cycle across pass boundaries. The sentence "No global measure decreases across the list, since distribution raises the loop count" is a non sequitur: the failure of one candidate measure says nothing about the existence of others.

**Recommendation.** Give the lexicographic ranking function over loop count, state count and conflicting write sites and keep the flat assertion; or change `ppg.tex:31` to "Each pass of the schedule terminates, three of them by a fixed round count that we do not prove sufficient" and move the honest statement into the body. Delete or repair the "No global measure decreases" sentence.

##### B.3 — Equivalence is defined as identity of observable outputs, but the guarded construction aborts *(blocking)*

**Observation.** `ppg.tex:24` defines equivalence as identical observable outputs on every valid input. `analysis.tex:91` and `deferred/analysis_runtime_contracts.tex:4` describe the fallback: when no original version remains, a single check at program entry traps on a violation, and the nonnegativity assumption on signed integer parameters is enforced the same way.

**Concern.** An aborting program produces no observable outputs, so on an input with K ≥ N, or with a negative integer parameter, the transformed program's observable behavior differs from the original's. The definition survives only if "valid input" means "input satisfying all compiler-derived entry predicates" — but the paper never defines "valid input" (the phrase appears exactly once, in this sentence), and those predicates are artifacts of the compiler's own rewrite choices. Under that reading, the equivalence relation is indexed by the transformation applied, 𝒢(P) has no fixed carrier, and the optimality bound quantified over 𝒢_𝒜(P) loses its domain. This also contradicts `analysis.tex:91`'s claim about `s171` that "the program is correct for every value of *inc*": with a program-entry check rejecting negative integer parameters, it aborts for half of them — and `inc` is negative in the original TSVC benchmark.

**Recommendation.** Define "valid input" explicitly as the set satisfying the program's own preconditions, then state that the pipeline may narrow that set by a conjunction of recorded entry predicates and that equivalence is claimed only on the narrowed set. Report, for the 40 evaluated kernels, how many carry an entry predicate and which. Preferably keep the original version alive as a fallback so a failed predicate selects sequential code rather than aborting. Move the nonnegativity assumption out of a parenthetical in `analysis.tex` into the model assumptions of `appendix.tex:33-40`.

##### B.4 — A PPG is claimed determinate by construction, but the lifted `Reduce` reassociates floating point *(blocking)*

**Observation.** `appendix.tex:82`: *"A PPG is conflict-free and commutative, hence determinate [Keller, Cor. 2.2], and the parametric SSA form with unique iteration variables makes a PPG repetition-free."* Against this, `canonicalization.tex:25` permits floating-point reordering in the lifted operator table, and `evaluation.tex:13` compounds it at the backend: "GCC and LLVM compile every C and C++ arm with associative math enabled".

**Concern.** Keller's determinacy requires that conflicting operations which may be concurrently enabled commute — the two execution orders must leave the same state. Floating-point addition and multiplication are commutative but not associative, so a `Reduce` over three or more IEEE-754 values is schedule-dependent: the same PPG produces different observable outputs on the same input depending on the tree the backend chooses. That falsifies "hence determinate" for exactly the node kind the evaluation's speed-ups depend on, and falsifies the equivalence criterion of `ppg.tex:24`.

**Recommendation.** Split the equivalence relation into exact equivalence (integer and pointer-valued observables, bitwise) and reassociation-equivalence (floating-point observables, identical up to the declared operator table), and state which one each CPF property is relative to. Qualify "hence determinate" accordingly. In the evaluation, state the verification predicate and tolerance explicitly.

##### B.5 — Write-after-write is not structurally enforced *(blocking)*

**Observation.** `ppg.tex:18`: *"Write-after-write is then an edge in the graph that no analysis has to recover, which matches the conflict relation of Keller's schemata."* `appendix.tex:29` gives the mechanism as a version chain through the prior-state node. But `appendix.tex:12` says "Several nodes may refer to the same container", and `deferred/the_construction_step_by_step.tex:70` defines a WAW conflict as an SMT query, 𝒲ₐ(j) ∩ 𝒲_b(k) ≠ ∅.

**Concern.** Two objections, both fatal to the word "structurally". First, if the version chain ordered every pair of writes to a container, a Do-All writing `A[i]` would be serialized by construction — so the model must read the subset annotations to decide which writes collide, which is precisely the Φ_WAW query the appendix states, and that query inherits the unknown outcomes of level three. Second, when two distinct reference nodes denote the same container, a write into each has no path between them, and `ppg.tex:16` says "two nodes with no directed path between them may execute in either order". The model permits an unordered pair of writes to one container in exactly the configuration `appendix.tex:12` allows.

**Recommendation.** State that the write convention orders writes to the same reference node, and that ordering across reference nodes of one container is established by the WAW query with unknown treated as a dependence. Drop "that no analysis has to recover". Then either forbid several reference nodes per container in the model assumptions, or give the invariant that keeps their version chains ordered.

##### B.6 — The edge set cannot express an essential anti-dependence, and there is no merge construct *(major)*

**Observation.** `appendix.tex:27` gives E ⊆ (V_D×V_C) ∪ (V_D×V_S) ∪ (V_C×V_D) ∪ (V_S×V_D). There is no computation-to-computation edge kind, no ordering-edge kind, and no merge or φ node among the five structure kinds — although `appendix.tex:82` invokes "the parametric SSA form", `ppg.tex:24` keeps anti-dependences that are essential when the reused location depends on data, and the first CPF property says a CPF enforces write-after-read constraints that no level removed.

**Concern.** Trace a write-after-read: reader X₁ reads node d₀; writer X₂ reads d₀ and writes d₁. X₁ and X₂ both hang off d₀ with no path between them, so they may execute in either order — but d₀ and d₁ are the same storage, so running X₂ first destroys the value X₁ must read. The model cannot represent the constraint property one says a CPF enforces, unless every write is a copy, which would make the work model wrong. Separately, `appendix.tex:8` declares G a DAG while a Sequential Loop carries loop-carried flow, and nothing says what the prior-state node is at the loop-back edge. `microbenchmarks.tex:19` quietly needs a merge ("The untaken branch is modeled as s_k = s_{k−1}, a φ at the end of each iteration"), so the construct exists in the implementation but not in the model.

**Recommendation.** Add the missing kinds to the formal definition: an explicit ordering edge for anti-dependences renaming cannot remove, and a merge node for the SSA form the appendix already assumes. Say how the version chain closes across a loop back edge while keeping G acyclic.

##### B.7 — The five loop outcomes are asserted exhaustive but at least three decided cases fall outside them *(major)*

**Observation.** `analysis.tex:89` claims "Every loop leaves the three levels with one of five outcomes", defining unknown narrowly as budget exhaustion or lying outside the ACD. Three counterexamples come from the paper's own appendices: (i) `deferred/the_parallelizability_queries.tex:36`, a loop whose Φ_FS/B is UNSAT but whose break point is data-dependent, so "a data-dependent break point gives no static split" — decided, not parallel, not proven sequential, not budget-exhausted; (ii) `:31`, loops whose only carried dependence is an irremovable WAR or WAW, filed under unknown although no query failed; (iii) `deferred/the_semantic_lifting_rules.tex:20`, a guarded scan emitting "the Scan and the sequential loop behind the runtime check σ ≥ 1".

**Concern.** Case (i) is the damaging one. UNSAT of the sequentiality query means, in the paper's own words, "every input leaves some iteration independent of its predecessor, so the loop is partitionable". A loop that is provably partitionable and that the pipeline leaves sequential because no static split point exists is a Sequential Loop that provably violates the minimality clause — and the failure is not the unknown-outcome escape hatch, because the solver decided the question.

**Recommendation.** Add the missing outcomes (partitionable-but-unsplittable; guarded) to `analysis.tex:89`, extend the exception list in `ppg.tex:29` to cover the sequential arm of a guarded loop, state that minimality is waived for loops with no static split point, and report how often that happens in the evaluation.

##### B.8 — The Keller results are imported without an argument that a PPG is a Keller schema *(major)*

**Observation.** `appendix.tex:82` applies Corollary 2.2, Corollary 3.3 and Theorem 3.6 of Keller to PPGs and justifies repetition-freedom by "the parametric SSA form with unique iteration variables". `ppg.tex:31` states the same Corollary 3.3 as a one-way implication; `appendix.tex:82` states it as an equivalence.

**Concern.** Keller's schemata carry a fixed operation set, and repetition-freedom is a property of computations — no operation is initiated more than once — not of variable naming. A PPG's Sequential Loop initiates its body's computation node N times, where N is symbolic. Making each instance a distinct operation requires an operation set indexed by Σ, hence unbounded, which is not obviously an instance of Keller's class. The entire "not claimed" argument rests on the embedding, and the body and appendix disagree on what the corollary says.

**Recommendation.** Give the embedding — unroll a PPG at a fixed instantiation of Σ into a finite Keller schema and argue the properties are preserved under instantiation — or demote the appeal to an analogy and drop "by construction". Make the two statements of Corollary 3.3 agree and quote the corollary's own hypotheses.

##### B.9 — Indirect subscripts are claimed expressible, but Σ ranges only over symbols *(major)*

**Observation.** `ppg.tex:9` says a statement "may use non-affine and indirect subscripts". `appendix.tex:30` fixes the annotation language as "first-order logic over Σ and the iteration variables", covering "affine (`A[2*i+1]`) and non-linear (`A[i*i]`) accesses alike" — the indirect case is absent from the list. Σ is defined at `appendix.tex:23` as "immutable inputs defining container sizes, access patterns, and iteration spaces".

**Concern.** To denote the element set of `A[idx[i]]` the annotation must mention the values of the container `idx`, which is a member of V_D with its own edges, not a member of Σ. Either Σ silently contains whole read-only arrays — say so, and reconcile it with the static-container assumption — or the model cannot express the access subsets for the class of accesses the headline contribution is built on.

**Recommendation.** State in `appendix.tex:23` and `:30` that Σ includes containers the analyzed subgraph does not write, matching the ACD definition at `analysis.tex:87`, and add an indirect example to the sentence that currently lists only affine and non-linear ones.

##### B.10 — The normal form is a maximality claim with a capped procedure behind it *(major)*

**Observation.** `ppg.tex:11`: "every statement sits in the deepest perfect loop nest its dependences permit". `appendix.tex:77` says of the pass that establishes it: "perfect-loop-nesting runs at most eight, a safety cap with no proven depth behind it". Separately, `ppg.tex:11`'s convention that "every transformation treats a fully sequential loop as one statement" is gated on a classification the derivation pass produces at step 11 of 14, while `schedule_detail.tex:6` states the opposite invariant: "no rewrite is gated on the parallelism visible when it runs".

**Concern.** A kernel whose nest needs a ninth round leaves canonicalization in a state that is not the normal form the model defines, with no diagnostic mentioned and nothing in the three CPF properties referencing the normal form — so a capped artifact is still reported as a CPF. And the convention and the schedule invariant cannot both hold: if the convention were applied at step 5, a loop that merely looks sequential before semantic lifting would be collapsed into one statement and the `s222` argument would not go through; if it is applied only after step 11, "every transformation" is wrong.

**Recommendation.** Justify the bound (state the corpus nest depth and monotonicity) or emit a diagnostic at the cap and report how many evaluation kernels hit it. Say which passes apply the sequential-loop convention and at what point in the schedule, and replace "every transformation" with the actual set.

---

#### Segment C — Parallelism derivation: the three levels, the queries, and the lifting rules

**Summary.** `analysis.tex` defines the three-level cascade, the Analyzable Control Domain, the five loop outcomes, and loop distribution via strongly connected components of a statement dependence graph. `deferred/the_parallelizability_queries.tex` gives the formal queries Φ_PAR, Φ_RED and the sequentiality query Φ_FS/B. `canonicalization.tex` and `deferred/the_semantic_lifting_rules.tex` give the lifting catalog. `microbenchmarks.tex` works four cases by hand and `deferred/hybrid_sparse_walkthrough.tex` a fifth.

The level-two material is the strongest technical writing in the paper. The `seidel-2d` wavefront derivation is correct in every detail checkable by hand: the distance vector set {(0,1),(1,−1),(1,0),(1,1)} is exactly the lexicographically positive subset of {−1,0,1}² produced by the nine-point stencil; τ = (2,1) has strictly positive dot product with all four while (1,1) does not, so the choice is forced and not arbitrary; T = [[2,1],[1,0]] has determinant −1 and is unimodular; and under the half-open convention the projected bounds are exact. The level-three material does not hold up as well.

##### C.1 — The sequentiality query's quantifier order does not support the conclusion drawn from UNSAT *(major)*

**Observation.** `deferred/the_parallelizability_queries.tex:34` defines Φ_FS/B ≡ ∃𝒟 such that ∀ℬ : Φ_FS^{𝒟,ℬ}, where ℬ is the parametric iteration domain and 𝒟 the influencing data. Line 36 glosses it: *"UNSAT means every input leaves some iteration independent of its predecessor, so the loop is partitionable."* `microbenchmarks.tex:4` repeats the gloss verbatim.

**Concern.** The negation of ∃𝒟∀ℬ Φ is ∀𝒟∃ℬ ¬Φ: for every input datum there *exists some iteration domain* in which some adjacent pair is independent. That says nothing about the domain the program actually runs on. The gloss on line 36 is the negation of ∃𝒟∃ℬ Φ, a strictly stronger refutation — so the stated query returns UNSAT strictly more often than the licence permits. The paper's own Case 2 demonstrates the gap: `microbenchmarks.tex:41` concedes "any range of three or more iterations refutes the chain", which means that for a domain of exactly two iterations the formula is satisfiable and the loop *is* fully sequential under `b[0] < 0, b[1] >= 0`. UNSAT was obtained by quantifying over domains the program may never execute. This is the central formal object of the entire level-three story, and Cases 1–3 all rest on it.

**Recommendation.** Either restate the query as ∃𝒟∃ℬ : Φ_FS^{𝒟,ℬ} and re-derive Cases 1–3 under that formula (Case 2 then becomes SAT and the appendix's headline result changes), or keep ℬ free and state the result as a per-domain parametric answer, saying explicitly what the compiler may do for a domain whose size is unknown until run time. State which direction is conservative and prove the licence rather than asserting it in a gloss.

##### C.2 — Φ_FS examines only adjacent pairs, so UNSAT does not imply partitionability *(major)*

**Observation.** `deferred/the_parallelizability_queries.tex:29` defines Φ_FS ≡ ∀k ∈ ℬ : (k+1) ∈ ℬ ⟹ Φ_RAW(k, k+1) — only pairs at distance 1. `microbenchmarks.tex:60` and `:42` conclude "the loop is partitionable" from its refutation.

**Concern.** A loop in which every iteration *k* depends on iteration *k−2* refutes Φ_FS (all adjacent pairs are independent) yet admits at most two-way parallelism and no index-set split. Case 3 is a live instance: the body is `a[i] = a[ip[i]*ip[i-1]] + 1`, whose read subscript is an arbitrary product and can land on any element written by any earlier iteration. The refutation concerns only the pair (k, k+1) and says nothing about a dependence from iteration k−5. The paper needs a theorem of the shape "refuting the adjacent-pair chain implies a partition into P parallel blocks", and no such theorem is stated or proved anywhere.

**Recommendation.** State and prove what refuting Φ_FS licenses. If the answer is "a two-way split at a break point that must also be shown to be a static function of symbols", say that, and drop "partitionable" for every case where the break point is data-dependent. For Case 3, report the non-adjacent dependence queries as well, or replace the case.

##### C.3 — The scan lifting rule is unsound for any stride σ > 1 *(blocking)*

**Observation.** `deferred/the_semantic_lifting_rules.tex:18-20` matches `A[i + k_w, J] ← A[i + k_w − σ, J] ⊕ δ(i)` over unit stride, "where J is loop-invariant, **σ is a positive constant or a symbol not provably nonpositive**, and δ does not read A. … The loop becomes an inclusive Scan seeded with the value of `A[s + k_w − σ]` before the loop, and a symbolic σ is lifted as a guarded loop" behind the runtime check σ ≥ 1.

**Concern.** For σ ≥ 2 the recurrence is not one chain but σ interleaved chains, and a single inclusive `Scan` with a single seed computes a different function. Take ⊕ = +, k_w = 0, σ = 2, s = 2, i ∈ {2,3,4,5}. The source computes A[2]=A[0]+d[2], A[3]=A[1]+d[3], A[4]=A[0]+d[2]+d[4], A[5]=A[1]+d[3]+d[5]. The rule's output, an inclusive `Scan` over [2,5] seeded with A[0], computes A[2]=A[0]+d[2], A[3]=A[0]+d[2]+d[3], A[4]=A[0]+d[2]+d[3]+d[4], A[5]=A[0]+d[2]+d[3]+d[4]+d[5]. Everything from A[3] on is wrong, and the seed A[1] is never read. The symbolic case is worse: the emitted guard σ ≥ 1 admits σ = 2 at run time and takes the `Scan` branch. This is a miscompilation in a rule the body advertises at `canonicalization.tex:28`; note that "over unit stride" constrains the *loop's* stride, not σ.

**Recommendation.** Restrict the constant case to σ = 1 and the symbolic runtime check to σ = 1, or emit σ independent `Scan`s over the σ residue classes, each seeded with its own `A[s + k_w − σ + r]`, and prove that decomposition. Also state whether k_w may be nonzero together with a non-unit σ, since the seed expression assumes a single chain.

##### C.4 — The conditional-reduction rewrite has no totality side condition on the guarded expression *(major)*

**Observation.** `deferred/the_semantic_lifting_rules.tex:28-30` matches a guarded accumulation `if p(i): x ← x ⊕ g(i)` and rewrites it as `x ← x ⊕ (p(i) ? g(i) : 1_⊕)`. The side conditions listed at `canonicalization.tex:30` constrain the accumulator and the scanned array; none constrains *g* under ¬p.

**Concern.** The guard very often exists to make *g* defined. `if (idx[i] >= 0) x += a[idx[i]]` and `if (d[i] != 0) x += n[i]/d[i]` are ordinary shapes in the TSVC and scientific corpora this paper targets. Rewritten as a select and then reduced, a vectorized or parallel lowering evaluates *g(i)* on every lane, producing an out-of-bounds read or a trap the source could not raise. The rewrite is sound only if *g* is total and trap-free on the whole domain, or if the lowering preserves the select's laziness, and the paper states neither. The same gap applies to the stream-compaction rule at line 32, whose acceptance test substitutes c = K(i − s) into a copy of the loop and requires that copy to be proven parallel: the substitution drops c₀ and assumes *p* holds at every iteration, so the address set it tests is not the address set the compacted loop writes.

**Recommendation.** Add an explicit side condition that *g* is total and trap-free over the loop domain, or that the emitted select is lowered lazily, and say how it is discharged. For stream compaction, test the actual parametric write set c₀ + K·r_{i−s} with r monotone, or state what the substitution is proved to imply.

##### C.5 — "Partitionable" is a sixth outcome that the taxonomy excludes and that produces no parallel code *(major)*

**Observation.** `analysis.tex:89` states "Every loop leaves the three levels with one of five outcomes" — parallel, reduction-parallel, guarded, proven sequential, unknown — with unknown defined as budget exhaustion or lying outside the ACD. Neither disjunct applies to microbenchmark Cases 2 or 3. `deferred/the_parallelizability_queries.tex:36` then states "a data-dependent break point gives no static split", and in Case 2 the break point is the guard `b[i] < 0`, in Case 3 `ip[i]*ip[i-1] > i`.

**Concern.** Cases 2 and 3 terminate with no static split, no transformation, and no outcome in the paper's own taxonomy. The emitted code is a Sequential Loop — exactly what `microbenchmarks.tex:42` attributes to the "standard dependence test" it is contrasting against. The contrast asserted there is therefore not a difference in generated code; it is a difference in an internal query label that no pass consumes. This is the load-bearing claim of the microbenchmark appendix, and on the paper's own account the difference has no observable consequence in two of the three cases meant to show it.

**Recommendation.** State explicitly, per case, whether the outcome changes emitted code. If it does not, add a sixth outcome to `analysis.tex:89` and say what the compiler does with it, or replace Cases 2 and 3 with cases where the query drives a transformation. Do not present a query label as a result against a tool whose result is measured in emitted code.

##### C.6 — Case 4's solver result is vacuous: the guard is derived structurally, not from the query *(major)*

**Observation.** `microbenchmarks.tex:73-74` poses ∃ j,k, j < k : ip[j] = ip[k] with `ip` an uninterpreted read-only array, and reports: *"The query is SAT: some `ip` has a collision, and no injective `ip` has one. Injectivity of `ip` over [0,N) is the entry predicate for a scatter. It is checked at loop entry and is not added to the solver's premises."*

**Concern.** With `ip` a free uninterpreted function, the query is satisfiable by construction; no formula of that shape over an unconstrained array could be UNSAT. The SAT answer carries no information, and the appendix concedes as much in the next clause: the injectivity predicate comes from the contract mechanism ("from the write being a scatter") and is not a solver premise. So Case 4's emitted code is determined entirely by a syntactic scatter test. Taken with C.5, none of the four microbenchmarks has its emitted code determined by a solver answer: Case 1 stays sequential as it would without the query, Cases 2 and 3 stay sequential, and Case 4 is decided structurally. An appendix whose stated job is to evaluate the queries by hand shows the queries deciding nothing.

**Recommendation.** Either drop Case 4's query and present it honestly as a structural scatter rule with a runtime check, or replace the four cases with ones where the solver's answer selects the emitted form. State in the appendix's opening paragraph, for each case, what code is emitted.

##### C.7 — The promised tool comparison is an unfilled red TODO in the submitted PDF *(blocking)*

**Observation.** `microbenchmarks.tex:8` contains a literal `\warn{TODO: one row per tool …: the two production auto-parallelizers, Pluto and PPCG, and fuzzy array dataflow analysis. Separate a conservative outcome forced by the affine restriction from one forced by the dependence itself.}`, and `main.tex:246` defines `\warn` as red text. Line 6 makes the missing table the justification for the case selection: "Cases 1, 2 and 4 are TSVC kernels, so the results can be checked against other tools on the same published kernels."

**Concern.** The appendix's stated purpose is to show the sequentiality query does better than standard dependence testing on published kernels, and the evidence is the table that is not there. Worse, the paper already cites fuzzy array dataflow analysis, which was designed precisely for the data-dependent guards in Cases 1 and 2; a reviewer who knows FADA will assume it handles `s258` and `s161`. Combined with C.5 and C.6, the appendix as submitted contains no evidence for its own title.

**Recommendation.** Run Pluto, PPCG and FADA on `s258`, `s161` and `s4113` and fill the table, distinguishing — as the TODO itself asks — a conservative outcome forced by the affine restriction from one forced by the dependence. If FADA resolves Cases 1 and 2, say so and move the novelty claim to Case 3, which is synthetic and will then carry the argument alone.

##### C.8 — The level-two example is not PolyBench `seidel-2d`, and the fixed skew list cannot reach the kernel it names *(major)*

**Observation.** `analysis.tex:46` captions the figure "Level two: wavefront skewing of PolyBench `seidel-2d`", but the listing at `analysis.tex:24-28` is a single sweep, as the sub-caption at line 30 admits ("Before: one sweep of the input"). PolyBench's `seidel-2d` is a three-deep nest with an outer TSTEPS loop. `discussion.tex:9` states "Level two tries skews only from a fixed list of 2-D skews", and `deferred/analysis_of_npbench_problems.tex:31` classifies "seidel 2d" under the **Irreducible** column.

**Concern.** The derivation is right about a kernel the benchmark does not contain. With the time loop present the distance vectors are three-dimensional and legality needs a 3-D skew the implementation does not have — the same restriction rules out `heat3d`, `fdtd-2d` and `weather-vadv`, all in the same NPBench table. And the manuscript's only quantitative statement about `seidel-2d` is that it is Irreducible, which a reader will take as flatly contradicting the figure two pages earlier. The headline example of an entire level is both mislabeled and, at the table's word, not parallelized by the artifact.

**Recommendation.** Rename the figure to make clear it is one sweep of the `seidel-2d` stencil rather than the PolyBench kernel, and say what happens to the real three-deep nest; or extend the skew list to the nest depth the corpus needs and show the 3-D case. Either way reconcile the figure with the Irreducible classification in the text. While there: **enumerate the fixed skew list**. It is never given anywhere in the manuscript — `analysis.tex:18` forward-references the Limitations section, which only restates that a fixed list exists — so level two is not reproducible as described.

##### C.9 — Two incompatible statements of "the finest legal distribution" *(major)*

**Observation.** `analysis.tex:93`: "The strongly connected components of the resulting statement dependence graph are the finest legal distribution." `deferred/distribution_soundness_direction_and_both_depths.tex:12` states a different identity for the same object: "The finest legal partition is then the components of E^RAW." Line 18 of that file adds "a query that returns unknown keeps the edge … components may merge and the loop stays less distributed than possible", and "The implementation builds edges at array granularity, so two statements that access disjoint ranges of one array stay in the same group."

**Concern.** Three different partitions are each called finest: SCCs of the full conflict graph, SCCs of E^RAW alone, and what the implementation computes. The body's version is the classical result and is the legal one for a graph that keeps storage-induced edges; the appendix's version is legal only after the node-splitting copies and renamings have been performed, which the sentence does not make a precondition — an implementer following it would drop a WAR edge without inserting the copy and produce wrong code. And since the implemented partition is coarser than either, the minimality clause of `ppg.tex:29` is not established for any loop whose graph contains an unknown edge or two disjoint ranges of one array.

**Recommendation.** State one definition in the body, make the E^RAW version explicitly conditional on the copies having been inserted, and separate "finest legal in principle" from "finest the implementation computes". Report the gap on the corpus: how many loops end coarser than the E^RAW partition, split by cause.

##### C.10 — `s171` is claimed correct for every value of `inc` while the arms are not numerically equivalent and the nonnegativity trap changes behavior *(major)*

**Observation.** `analysis.tex:91`: "For `s171` both versions are emitted behind the check *inc* ≠ 0 … Each version is correct under its own condition, so the program is correct for every value of *inc*. … We also assume that integer parameters are nonnegative, and the entry check enforces this assumption." The *inc* ≠ 0 arm is a plain do-all over `a[i*inc] += b[i]`; the *inc* = 0 arm is `@reduce(+, a[0])`.

**Concern.** Three problems in one paragraph. (a) The *inc* = 0 arm reassociates a sum the source performed in source order, so it is not bit-identical; "correct" is asserted without a criterion. (b) The injectivity proof does not need nonnegativity at all: over the integers j·inc = k·inc with j ≠ k forces inc = 0 regardless of sign, so for inc < 0 the loop is injective and parallel. The nonnegativity trap converts a program the analysis could have parallelized into one that aborts. (c) That abort is a change in observable behavior for an input the source handles, contradicting `ppg.tex:24` unless "valid input" is defined to exclude negative parameters, which is circular. Separately, nothing establishes that (N−1)·inc is within `a`: for inc ≥ 2 the parallel arm scatters past the end, and since the paper does emit range predicates elsewhere ("the offset K in `a[(i+K) % N]` is below N", same line), the omission is inconsistent rather than principled.

**Recommendation.** Drop the nonnegativity premise where it is not needed and state precisely where it is; define "valid input" independently of the transformation; state that the trap is a behavior change and quantify how many corpus kernels acquire one. Say whether an in-bounds predicate is emitted for scaled scatters such as `a[i*inc]` and, if not, why the range predicate for the modular subscript is.

##### C.11 — No analysis time, no unknown rate, and the only solver timings sit at the resolution floor *(major)*

**Observation.** `deferred/complexity_and_tractability.tex:8` identifies three sources of blow-up — up to 2^x paths, O(M²) path-pair constraints, an undecidable theory — and answers all three with a resource budget. The evaluation reports no compile time, no analysis time and no unknown rate. The only solver numbers are the Time(s) column of `deferred/analysis_of_npbench_problems.tex:15-34`, spanning 0.10 to 0.20 seconds across formulas with 1 to 184 quantifiers, on which line 43 leans: "Even for problems whose formulae carry over 100 quantifiers … the analysis concludes in under a second."

**Concern.** A 0.10–0.20 s spread with a hard floor at 0.10 across a 184-fold range in quantifier count is indistinguishable from process start-up; those numbers carry no information about scaling. Meanwhile the quantity that decides whether the level-three apparatus is usable — the fraction of queries that exhaust the budget and return unknown — is never reported for any corpus, although "unknown" is one of the five outcomes, determines whether the artifact is a CPF at all, and determines whether distribution reaches the finest partition. The "no undecided instances" claim covers 29 largely affine NPBench kernels, not the 250-kernel corpus the evaluation names.

**Recommendation.** Report, over the full corpus: analysis wall time per kernel as a distribution (not a floor-limited mean), the number of SMT queries issued, the number returning unknown and at what budget, and measured path counts against the 2^x bound. Use a timing method with resolution below the smallest query. Cite the doubly exponential Presburger lower bound to Fischer and Rabin rather than to Matiyasevich, who establishes only the undecidability claim.

##### C.12 — The pipeline is circular: normalization consumes the dependence queries it is said to precede *(major)*

**Observation.** `introduction.tex:3` states the canonical form is "reached by semantics-preserving transformations applied **before any dependence analysis**". `canonicalization.tex:20` states that distribution's legality test "uses the dependence queries of §ssec:distribution-smt" — the level-three SMT queries.

**Concern.** The paper's organizing claim is a clean separation: normalize first, then derive parallelism. If normalization's own legality tests call the level-three queries, the separation is presentational rather than structural, and the reader cannot tell which queries run before which rewrites, nor what happens when a normalization-phase query returns unknown. This also interacts with C.9 and with the non-confluence argument: a query that returns unknown during distribution changes the partition, which changes what later derivation can prove.

**Recommendation.** Replace "before any dependence analysis" with an accurate description of the dependency between phases, and give the pass schedule's query usage explicitly: which passes issue queries, at which level, and what each does with an unknown answer.

##### C.13 — The one case where a split reaches emitted code does not use the query, and its bounds are unclamped *(moderate)*

**Observation.** `microbenchmarks.tex:81` and `deferred/hybrid_sparse_walkthrough.tex:38`: "for K ≥ 2 iterations 0 and 1 are independent and the loop is partitionable. Index-set splitting partitions it at K." The emitted loops are `for i in [0:K]` and `for i in [K:N]`.

**Concern.** Three problems. The split point is the affine guard i < K, and recognizing that an affine guard gives a static index-set split needs no SMT at all — the walkthrough's own justification instantiates a concrete pair of iterations rather than the ∃𝒟∀ℬ formula. So in the single case where a split reaches emitted code, the sequentiality query contributes nothing classical index-set splitting would not. Second, K ≥ 2 is carried as a premise from `deferred/hybrid_sparse_walkthrough.tex:4`, which `deferred/analysis_runtime_contracts.tex:6` forbids: "No pass can add an arbitrary formula as a premise." Third, the emitted bounds are not clamped: for K > N the first partition writes past index N−1, which the source loop never does.

**Recommendation.** State whether the split is driven by the query or by the affine guard, and if the latter, move the claim. Remove K ≥ 2 as a premise or derive it structurally and emit the corresponding entry check. Clamp the listing's bounds to [0 : min(K,N)] and [min(K,N) : N].

##### C.14 — The NPBench table does not run the pipeline the body describes *(moderate)*

**Observation.** `analysis.tex:5` describes the cascade ("A loop reaches a level only if no earlier level produced an outcome for it"). `deferred/analysis_of_npbench_problems.tex:3` says "we converted only the main outer loops … into the SMT formula of §sec:loop-analysis and solved it with Z3" — level three only — and the table includes `cholesky`, `lu`, `ludcmp`, `trisolve`, `trmm` and `seidel-2d`, all affine nests that level two would decide exactly with isl.

**Concern.** The only quantitative characterization of the analysis in the manuscript is a level-three-only run on kernels the described pipeline would never send to level three, so it measures neither the pipeline's outcomes nor its cost. It also propagates a terminology the body does not use: the column headers are **Irreducible** and **Reducible**, and the caption sentence that would define them is commented out at line 38, so the rendered PDF defines neither. That is how `seidel-2d` comes to be printed as Irreducible two pages from a figure showing it parallelized. Line 43 additionally cites `syr2k` as a kernel where the framework "reports the absence of a blocking dependence chain", but `deferred/the_semantic_lifting_rules.tex:34-38` says `syr2k` is matched and replaced by a library node before the levels run.

**Recommendation.** Re-run the table through the actual pipeline, reporting the level that produced each outcome in the body's five-name vocabulary, and uncomment and correct the caption sentence that defines the columns. Drop kernels that semantic lifting resolves, or mark them as lifted.

##### C.15 — The refusal example rests on a short predicate catalogue rather than on a limit of the method *(moderate)*

**Observation.** `deferred/the_refusal_example_in_full.tex:4` presents `A[idx[i]]` as a loop-carried read-after-write that "no entry predicate of §ssec:contract covers", so the loop stays sequential and an agent who knows idx[i] ≥ i can act on it. `analysis.tex:91` lists the existing predicates: injectivity of an index array over the loop range, and a bound on the modular offset. `deferred/analysis_runtime_contracts.tex:6` lists exactly three structural derivation triggers: the coefficient on the loop variable, the write being a scatter, and the rewrite itself.

**Concern.** idx[i] ≥ i is a monotonicity predicate over the same read-only index array, checkable at loop entry in O(N) with no scratch memory — strictly cheaper than the injectivity check the paper already emits. It is not derivable from the three triggers as they stand, so the paper is accurate that the mechanism does not currently cover it; but adding a fourth trigger for an indirect gather is a small extension of an existing mechanism, not a new capability. Since this figure is the paper's concrete argument for why CPF needs an agentic consumer (cited from `implementation.tex:8`), a reviewer will read the motivating gap as the length of the catalogue rather than a limit of the approach. Separately, the repair at line 18, `snap = copy(A)`, adds O(N) work and memory, which `canonicalization.tex:18` forbids while `deferred/equivalence_and_essential_dependencies_in_full.tex:6` and `deferred/work_depth_and_optimality.tex:33` both carve copies out — the body and the appendices disagree on whether the copy is allowed.

**Recommendation.** Either add a gather-monotonicity trigger to the catalogue and pick a genuinely uncheckable fact for the refusal example — one requiring a relation between two inputs, or a cost the entry check cannot pay — or state plainly that the predicate set is a fixed short list and that the agentic path exists to extend it. Reconcile `canonicalization.tex:18` with the copy carve-out in the two appendices.

##### C.16 — The reduction query's prose and its formula disagree about write-after-read *(minor, but it would mislead an implementer)*

**Observation.** `deferred/the_parallelizability_queries.tex:20` says the exclusion covers "the accumulator's read-after-write and write-after-write conflicts", while the formula immediately below at line 22 is Φ^⊕ ≡ Φ_RAW/⊕ ∨ Φ_WAR/⊕ ∨ Φ_WAW/⊕, covering all three. `deferred/the_construction_step_by_step.tex:34` repeats the two-kind version.

**Concern.** An accumulator x ← x ⊕ g(i) produces a write-after-read conflict between iterations as surely as the other two, so the formula is correct and both prose statements are wrong. Since Φ_RED is the formal criterion for one of the five loop outcomes, a reader implementing from the prose would keep the accumulator's WAR edge and never recognize any reduction.

**Recommendation.** Make both prose sites name all three kinds, and state once which of the formula and the prose is normative.
##### C.17 — An implemented value-domain analysis is unreachable from the paper's narrative and, by its own TODO, changes no reported number *(major)*

**Observation.** `deferred/dependences_in_the_value_domain.tex` is a full subsection: it defines an index-domain versus value-domain distinction, gives a symbolic-execution procedure over GF(2) that extracts an affine transition matrix and offset for LFSR- and CRC-style recurrences, states an O(w³ log l) complexity bound via repeated squaring, and argues the technique turns a provably sequential loop such as `crc16` into a scan. It is cited exactly once in the manuscript, from another appendix file (`deferred/solver_engineering.tex:4`), and from no body section at all. Its line 14 carries `\warn{TODO: this analysis is implemented and tested but is not yet consulted by any transformation, so no loop in the evaluation is parallelized on its outcome.}`

**Concern.** A nontrivial implemented result is presented inside the pipeline's story while, by the authors' own note, changing nothing the paper reports — and it is reachable only through a second appendix subsection. It is also the source of the paper's sharpest internal contradiction: `crc16` is classified Irreducible in the NPBench table and known-parallelizable here (see F.11). No contribution bullet, no evaluation subsection and no limitation mentions the analysis exists.

**Recommendation.** Either wire the scan rewrite into the pipeline and report `crc16`'s measured result — which is what the TODO itself proposes — or state plainly in `discussion.tex` that the capability exists and is not yet consumed by any transformation, with one cross-reference from there.
---

#### Segment D — Specialization, guarded loops, and runtime contracts

**Summary.** `specialization.tex` states the rule that canonicalization always takes the more parallel of two correct forms, illustrated by resolving an anti-dependence with a full-array snapshot, then lists the lowering heuristics: a chunked/seam rewrite on the CPU, a fork/join cost model that can re-sequentialize a Do-All, outermost-loop kernel selection plus host/device placement on the GPU, and a set of choices handed off to agentic optimizers. `deferred/analysis_runtime_contracts.tex` supplies the entry-predicate machinery.

##### D.1 — Device neutrality is central, one device is measured, and the neutral choice is itself device-biased *(blocking)*

**Observation.** `specialization.tex:4`: *"Where two correct forms with different degrees of parallelism exist, canonicalization takes the more parallel one, which makes its output independent of the device but is not necessarily the fastest form on a given device."* Every number in the paper comes from one CPU (`evaluation.tex:16`), and the GPU columns are a `\todo` (`evaluation.tex:41`). Meanwhile `deferred/the_antidependence_example_in_full.tex:36` concedes that on a multicore CPU the snapshot "adds a full streaming pass over an array the loop already reads at memory bandwidth, and that pass is the dominant term."

**Concern.** A claim of neutrality across targets is only testable by compiling one artifact to at least two targets and showing both are competitive. With one target measured, "device-neutral" is untested — and the tie-breaking rule is not neutral, it is GPU-shaped: the canonical form deliberately encodes the choice that is dominant-cost-wrong on the only device evaluated, so CPU specialization must spend a rewrite undoing it. The tie-break also adds work, contradicting `canonicalization.tex:18` ("We exclude transformations that … increase work") and forcing the optimality statement to subtract W_copy(g*) away.

**Recommendation.** Report a GPU column for the same sweep, or retitle the claim: CPF is target-independent by construction and this paper evaluates the CPU lowering only. State the tie-break honestly as a bias toward lowest depth at the cost of extra work and memory, and bound W_copy per call and per iteration of any enclosing sequential loop so the optimality statement retains content.

##### D.2 — The CPU default for anti-dependences is shipped but never measured, and the paper's own TODO admits it *(blocking)*

**Observation.** `specialization.tex:47`: "The chunked form is expected to perform better on a CPU … and worse on a GPU"; `specialization.tex:49` states it as shipped behavior: "On a CPU, specialization emits the chunked form". The supporting appendix ends at `deferred/the_antidependence_example_in_full.tex:40` with `\warn{TODO (E6): measure both forms on the two CPU platforms and on the GPU, sweeping K and N across the point where the chunk-count term overtakes the copy term.}`

**Concern.** This is the flagship example of why the canonical/specialized split matters, and the entire argument rests on "expected". The rewrite is not free: a second array, a barrier, a per-iteration branch on the chunk boundary, and a sequential inner traversal, in exchange for avoiding an N-element copy. Because it is in the shipped CPU path, the reported 6.27× is measured on an artifact produced by an unvalidated heuristic, and the reader cannot tell whether any of the 40 kernels even contains an anti-dependence, whether the chunked form fired, or whether it helped. The paper also asserts at `specialization.tex:47` that only rules "expected to choose the better form on every target machine we consider" are shipped, while conceding in the appendix that this rule reverses between CPU and GPU.

**Recommendation.** Run E6 and report the crossover, plus which of the 40 kernels contain anti-dependences and what each form costs on them. Failing that, mark the rewrite as off in the measured configuration and downgrade the section to design discussion.

##### D.3 — "The copy is valid for every K and N" is false without the nonnegativity assumption *(major)*

**Observation.** `specialization.tex:47`, restated at `deferred/the_antidependence_example_in_full.tex:34`. The loop is `for i in [0:N-K]: A[i] = f(A[i], A[i+K])`. The blanket assumption lives elsewhere: `analysis.tex:91`, "We also assume that integer parameters are nonnegative, and the entry check enforces this assumption".

**Concern.** For K < 0 the read `A[i+K]` targets an index below *i*, which iteration *i+K* has already written. The dependence is then flow, not anti, and the snapshot changes the computed values. The rewrite is valid only for K ≥ 0, obtained from a global assumption enforced by a program-entry trap — so the truthful statement is "valid for every K ≥ 0, and the program aborts otherwise."

**Recommendation.** State the side condition where the rewrite is introduced, and say what the compiler does when the sign of K is unknown and the entry check is disabled. The same qualification applies to the chunked form.

##### D.4 — Global nonnegativity contradicts the claim that no pass adds an arbitrary premise *(major)*

**Observation.** `deferred/analysis_runtime_contracts.tex:6`: *"Every predicate is derived structurally … No pass can add an arbitrary formula as a premise. The only premises of a query are these derived predicates and the branch conditions that dominate the read in the source."* Two lines earlier the same file says nonnegativity of signed integer parameters "is checked the same way", and `analysis.tex:91` states it as a global assumption.

**Concern.** The paragraph's whole purpose is to bound what the solver may assume, and the assumption that most changes the queries' outcomes is exempted from that bound. Assuming N ≥ 0, K ≥ 0, *inc* ≥ 0 turns many satisfiable conflict queries unsatisfiable — it is what makes the anti-dependence of Fig. specialize-antidep an anti-dependence rather than a flow dependence — so it is load-bearing for the derived parallelism and for the soundness of the snapshot rewrite. It also interacts with isl at level two, where parameter sign changes the dependence polyhedron.

**Recommendation.** List nonnegativity as an explicit fourth premise source, say where it is introduced (asserted to isl and Z3, or only checked at entry?), and quantify its effect: how many loops in the corpus are proven parallel only under it. If it is asserted to the solvers, every "proven parallel" outcome in the paper is conditional and should be labeled so.

##### D.5 — The cost of guarded-loop entry checks is never accounted for, hoisted, or reported *(major)*

**Observation.** Guarded loops are one of the five outcomes and are advertised in the abstract. The cost of one check is given once, in a deferred microbenchmark: `microbenchmarks.tex:75`, "The check runs in O(N) time with scratch memory proportional to the range of `ip`." In the evaluation they count as a success: `evaluation.tex:52`, "a loop parallel under contract count as parallel". Nothing says where the check is placed or whether it is hoisted.

**Concern.** An O(N) entry check with scratch memory proportional to the index-array range is the same order as the loop body it guards, and the scratch allocation is unbounded in the program's parameters. If the guarded loop sits inside a time-stepping loop — the common case in scientific kernels — the check runs once per outer iteration unless hoisted, and nothing in the schedule hoists versioning predicates (step 12's "hoist guards" is conditional hoisting inside nests). A guarded loop can therefore be counted as parallel in the parallelization rate while being a net slowdown at run time.

**Recommendation.** Report, for the evaluated corpus, the number of guarded loops, the placement of each check, and the measured overhead as a fraction of kernel run time; state explicitly that the reported speed-ups include it. State whether the assume-and-omit mode of `deferred/analysis_runtime_contracts.tex:8` was off in every measured configuration.

##### D.6 — "Repeated derivation equals a single derivation over a fixed point" is unsupported and contradicts the non-confluence argument *(major)*

**Observation.** `schedule_detail.tex:50`: *"A sound test repeated on a rewritten graph can find more parallelism and can lose none … The repeated derivation therefore reaches the artifact a single derivation over a fixed point would reach."* Twelve lines earlier, `schedule_detail.tex:6` argues the opposite about fixed points: "Applying any applicable transformation until none applies would therefore make the reachable parallel form depend on which rewrite fires first."

**Concern.** Monotonicity establishes only that three derivation runs are at least as good as one; it says nothing about equality with the limit of running derivation and the enabling rewrites to convergence. And "the artifact a single derivation over a fixed point would reach" presupposes a well-defined fixed point that line 6 denies exists independently of rule order. Concretely, step 13 lifts reductions that fusion exposed and step 14 re-derives, but step 13's lifting can enable further fusion, exposing loops no later derivation run visits.

**Recommendation.** Replace the sentence with what is argued: each additional derivation run is monotone, so the three scheduled runs are sound and at least as parallel as one. If the stronger statement is intended, identify the enabling relation between the rewrites at steps 11, 13 and 14 and show no cycle in it. Note also that `schedule_detail.tex:50`'s "no pass after normalization turns a Parallel Do-All Loop back into a Sequential Loop" is contradicted by `specialization.tex:49`, where the fork/join cost model does exactly that — write "no later pass of canonicalization".

##### D.7 — The CPU fork/join heuristic is not specified precisely enough to reproduce, and its calibration target is unstated *(major)*

**Observation.** `specialization.tex:49`: *"a fork/join cost model, with thresholds calibrated to the host's core count, makes a Parallel Do-All Loop sequential whenever its work cannot amortize the cost of an OpenMP parallel region."* No threshold value, work estimate, formula or calibration procedure appears here, in `implementation.tex`, or in the deferred appendices. `deferred/offloading_heuristics_in_full.tex:4` says the GPU rules consult no cost model, so this is the only cost model in the pipeline and it is undocumented.

**Concern.** This heuristic sits directly between CPF and every reported number: it decides which proven-parallel loops actually run in parallel. "Calibrated to the host's core count" does not say what was calibrated, against what data, or when. If the calibration used the same 40 kernels on the same 24-core host that produce the 6.27×, the result is tuned on the test set. It is also the heuristic most likely to explain the three kernels that stay below Numba.

**Recommendation.** Give the cost model: the symbolic work estimate, the threshold expression as a function of core count, the measured fork/join cost, and how and on what inputs it was calibrated. State explicitly whether the calibration data is disjoint from the evaluated kernels.

##### D.8 — GPU kernel granularity presents an implementation restriction as a hardware constraint *(major)*

**Observation.** `deferred/offloading_heuristics_in_full.tex:6`: *"The body of an offloaded Parallel Do-All Loop becomes one GPU kernel and must not contain another, so at most one Parallel Do-All Loop in a nest is offloaded as a kernel."* The same paragraph concedes the rule "fits poorly when the outer loop has few iterations and a large body".

**Concern.** Three problems. "Must not contain another" is false as a statement about GPUs and about the host framework — nested parallel loops map onto grid and block dimensions, and DaCe supports multi-dimensional and thread-block-level maps. The rule inverts the paper's governing principle: `specialization.tex:4` says canonicalization always takes the more parallel form, and the GPU lowering then sequentializes every inner Do-All inside a thread, the least parallel legal mapping. And none of it is measured. The companion claim that "every library node runs on the device, as a sequential call when it sits inside a kernel" is also dubious: device-side library calls are not generally available.

**Recommendation.** Restate the rule as an implementation restriction, say what a multi-level mapping would look like, add a small GPU result on nests with narrow outer loops, and qualify the library-node claim.

##### D.9 — The load-balancing result is asserted with its table missing, and the detection test is neither necessary nor sufficient *(major)*

**Observation.** `deferred/load_imbalance_in_full.tex:8` asserts that over the ramped kernels "a dynamic schedule with the smallest chunk runs faster than a static split, a fixed chunk and a guided schedule", followed by `\warn{[the A/B table … goes here once re-run …]}`. The detection rule at line 6 is syntactic: a Do-All is "ramped" when an inner loop's trip count or access range depends on the enclosing parallel index and is not capped by a constant. The pass is then excluded from the shipped compiler (line 10).

**Concern.** A measured claim with the measurement absent is not acceptable, and the specific claim is surprising — `dynamic,1` beating guided on every ramped kernel is the opposite of the usual result, since `dynamic,1` pays a scheduler round trip per iteration. The "ramped" test is a dependence test on the bound, not an imbalance test: it over-fires on any CSR-style nest whose inner bound reads `row_ptr[i]` even when rows are uniform — the paper's own flagship hybrid-sparse kernel — and misses the classic case of a uniform trip count with data-guarded per-iteration work. The result was also obtained "with the pass run standalone", a configuration that differs from the shipped pipeline. There is an unexplained policy inversion here too: a rule measured to win is not shipped, while an unmeasured one (the chunked anti-dependence form) is.

**Recommendation.** Include the A/B table or delete the sentence. State the detection rule's false-positive and false-negative cases, report how many corpus kernels it flags, and either ship the pass or explain the asymmetry.

##### D.10 — A described specialization choice sits in the compiled PDF with no route to it and its own unfilled TODO *(major)*

**Observation.** `specialization.tex:51` enumerates the choices left to agentic optimizers with three cross-references (`ssec:triangular-full`, `ssec:freed-level`, `ssec:early-specialization-full`). `deferred/other_recorded_alternatives.tex` — the CPU scan-versus-sequential-loop-of-parallel-loops choice — is not among them, and a label audit finds it is the only top-level subsection label with zero incoming citations anywhere in the manuscript. Its line 6 ends in `\warn{TODO: report the scan pair alongside the anti-dependence pair if the CPU loop of Parallel Do-All Loops measures faster on either platform…}`.

**Concern.** A described, unmeasured specialization heuristic sits in the compiled PDF as a dead end: no section tells the reader it exists, and its own text concedes the choice is unmeasured. Since `specialization.tex:51` explicitly enumerates the deferred specialization choices and omits this one, either that enumeration is incomplete or the subsection should not exist as written.

**Recommendation.** Add it to the enumeration at `specialization.tex:51`, or fold it into `ssec:early-specialization-full`; resolve or remove its TODO either way.
---

#### Segment E — Work, depth, and the optimality bound

**Summary.** `deferred/work_depth_and_optimality.tex` defines a recursive work/depth model over PPG node types, defines average parallelism π_avg = W/D, asserts a two-sided bound, and closes with a worked hybrid-sparse example. This is the paper's only formal optimality result. It does not survive contact with the paper's own limitations.

##### E.1 — The depth half of the bound is refuted by the paper's own fixed-skew limitation *(blocking)*

**Observation.** The bound at `deferred/work_depth_and_optimality.tex:35` is `W(g*) − W_copy(g*) ≤ W(g)` and `D(g*) ≤ D(g)` for all g ∈ 𝒢_𝒜(P), where 𝒢_𝒜(P) is "the equivalent PPGs that the allowed transformations … reach from P and whose dependences the dependence theory 𝒜 … can decide". The allowed transformations include, per `deferred/relation_to_the_transformation_categories.tex:16`, "partitioning the loop's set of dynamic instances into finitely many blocks, each parallel throughout or sequential throughout, ordered so that every dependence between blocks points forward" — a wavefront partition. But `discussion.tex:9` states "Level two tries skews only from a fixed list of 2-D skews, so a loop proven sequential in its written coordinates may still be parallel under another change of basis."

**Concern.** Take any affine nest whose parallelizing wavefront is not on the fixed list — a 3-D in-place stencil over (t,i,j), say. The skewed graph g is equivalent to P, reachable by an allowed transformation, and has dependences isl decides exactly, so it is inside 𝒢_𝒜(P) under every reading. The CPF g* leaves the nest sequential with depth Θ(NM); the skewed g has depth Θ(N+M). The inequality is false. This is not hypothetical: `deferred/limitations_and_future_work_in_full.tex:14` constructs the counterexample class itself — "When every dependence distance is uniform, a unimodular transformation makes the nest fully permutable, so a nest of depth two or more is not fully sequential in every basis." The paper proves that for uniform-distance nests of depth ≥ 2 a lower-depth equivalent graph always exists, then claims g* is depth-minimal over a set containing it. The "𝒜 can decide" escape hatch is unavailable precisely because these are the affine cases isl handles exactly.

**Recommendation.** Restrict the claim to the work half and drop the depth inequality; or redefine 𝒢_𝒜(P) so the depth claim is true relative to the *fixed schedule* rather than to the transformation set, and cite the fixed-skew limitation at the point of the claim rather than thirty pages away.

##### E.2 — The supporting argument is not a proof; it assumes a relation the paper disclaims *(blocking)*

**Observation.** The entire depth argument is one clause: *"an equivalent g in 𝒢_𝒜(P) must respect those same constraints, and any further ordering constraint it carries can only lengthen its longest chain."* This needs two unstated premises: (P1) every g enforces a superset of g*'s constraints; (P2) g and g* have the same computation DAG.

**Concern.** P1 is false by the paper's own account: `work_depth_and_optimality.tex:38` concedes "a constraint no level removed stays in g* even if it is not essential", and `deferred/distribution_soundness_direction_and_both_depths.tex:18` concedes "components may merge and the loop stays less distributed than possible". An equivalent g need only respect the essential constraints, and since the transformations are not confluent (`schedule_detail.tex:6`) a different firing order reaches a g that discharged a constraint the fixed schedule did not — for instance a loop that semantic lifting would recognize as a scan but whose fused form the scheduled fusion destroyed first ("a loop merged into its neighbor is no longer recognizable as a scan"). That g has depth O(log N) where g* has O(N). P2 is false because the allowed set changes node sets: scalar expansion adds nodes, and lifting replaces a depth-N accumulation by a depth-log-N `Reduce`. Once the node set can change, "any further ordering constraint can only lengthen its longest chain" has no content. There is no theorem environment, no proof environment, and no induction over the hierarchy on which W and D are defined.

**Recommendation.** State the required relation explicitly as a hypothesis ("g refines g*": same computation nodes, constraint set a superset), prove every g in the quantified set satisfies it, and give the argument as an induction over the PPG hierarchy. If that hypothesis cannot be discharged — and given non-confluence it cannot — convert the statement from a theorem into an explicitly informal design goal and remove the universally quantified display.

##### E.3 — 𝒢_𝒜(P) is not a well-defined set *(blocking)*

**Observation.** "whose dependences the dependence theory 𝒜 … can decide, where 𝒜 is linear and non-linear integer arithmetic with uninterpreted functions". `analysis.tex:85` immediately says "Each query runs under a resource budget and returns unknown when the budget is exhausted", and `deferred/limitations_and_future_work_in_full.tex:26` says the queries "extend into non-linear integer arithmetic, which is undecidable". The commented block at `ppg.tex:60-61` gives a *different* definition with no reachability condition at all.

**Concern.** "Whose dependences 𝒜 can decide" presupposes a decision procedure for 𝒜; there is none. What happens is that a query returns sat, unsat or unknown under a budget, so membership in 𝒢_𝒜(P) is a function of the budget, the tactic and the solver version — not of the theory. Two runs of the same artifact define two different sets. Worse, read literally the condition applies to g's dependences as a whole, so any graph containing one undecided dependence is outside 𝒢_𝒜(P) — including g* itself whenever any loop has outcome unknown, which `analysis.tex:89` says is a normal outcome. The theorem then asserts a minimality property of an element not in the set it is minimal over.

**Recommendation.** Replace "can decide" with a budget-free characterization of the fragment ("graphs all of whose dependence queries fall in the Presburger fragment level two decides"), or define 𝒢_𝒜(P) operationally as what the implementation reaches and stop calling the result optimality. State one definition, delete the other, and check that g* is a member.

##### E.4 — The bound contradicts "Maximality and Uniqueness Are Not Claimed" *(major)*

**Observation.** `appendix.tex:86`: "Where a loop's outcome is unknown, the artifact is a conservative under-approximation: … possibly less parallel than the ideal." `appendix.tex:84`: "Local completeness is the condition that can fail, and no pass in the pipeline establishes it." `appendix.tex:82` cites Keller Cor. 3.3: for a determinate, repetition-free schema, local completeness is equivalent to global maximal parallelism. `discussion.tex:8`: "CPF does not claim maximal parallelism."

**Concern.** D(g*) ≤ D(g) over a set of equivalent graphs *is* a maximal-parallelism statement in the work-depth metric. The paper elsewhere says the opposite and grounds that denial in a cited equivalence whose antecedent it says fails. The reconciliation offered at line 38 — that g* retains non-essential constraints — is the *reason* the bound fails, not a restriction that repairs it. The only definition of 𝒢_𝒜(P) making the bound true is "graphs that enforce at least g*'s constraints", under which it is a tautology that says nothing about parallelism.

**Recommendation.** Pick one. Either drop the inequality and keep §ssec:not-claimed, or state the bound relative to an explicitly tautological domain and say so in the same sentence. Add forward and back references so a reader cannot encounter one without the other.

##### E.5 — The two statements of the theorem in the repository disagree on the inequality, the direction, and the domain *(major)*

**Observation.** `ppg.tex:33-66` is inside `\begin{comment}` (with `\usepackage{comment}` at `main.tex:139`) and is excluded from the build. Its version at `ppg.tex:57` is W(g*) ≤ W(g) with no W_copy correction; its domain is decidability alone, without reachability; and its closing claim (`ppg.tex:63`) is that the result is "a lower bound on what the program admits", against `work_depth_and_optimality.tex:38`: "D(g*) is therefore an upper bound on the least depth of a program equivalent to P."

**Concern.** Three divergences in one theorem, one of them a sign error in the mathematical sense: D(g*) cannot be both a lower and an upper bound on the least depth. The appendix version is the correct one but vacuous — the minimum of a set is at most any member, so it follows from g* ∈ 𝒢(P) alone, and "therefore" implies it is a consequence of the theorem, which it is not. The commented version's "lower bound on what the program admits" is simply false.

**Recommendation.** Delete the commented block or rewrite it to match the appendix exactly. In the appendix, delete the "upper bound on the least depth" sentence and replace it with the honest statement that nothing is claimed outside 𝒢_𝒜(P).

##### E.6 — The work half's justification is a non sequitur, and the schedule contains work-reducing rewrites the paper says do not exist *(major)*

**Observation.** The justification is: "The work half rests on the third property: dead code is removed, so every computation in g* reaches an observable output." `canonicalization.tex:18` states the intended closure: "Renaming is allowed, and dead-code elimination is the only permitted reduction in work". But `schedule_detail.tex:17` lists step 2 as "lift invariants", step 4 as "Recognize symm, syrk, syr2k", and `schedule_detail.tex:31` lists step 12's "final simplification"; `appendix.tex:77` says the cleanup "folds constants and prunes what folding leaves unreferenced".

**Concern.** The inference is invalid: freedom from dead code gives no lower bound on the work of any other graph. The property needed is work-minimality, and dead-code freedom is strictly weaker. Separately, loop-invariant code motion turns N evaluations into one, constant folding removes operations, and lifting to `syrk`/`symm` exploits symmetry to halve the flop count — all three reduce work and none is dead-code elimination. Because the schedule is a non-confluent flat list, the work each removes depends on firing order, so a g reached by another order can have strictly less work than g*.

**Recommendation.** Fix `canonicalization.tex:18` to name invariant lifting, constant folding and idiom lifting as work reductions, and replace the justification with the argument the claim needs: that every transformation on the path to g* is work-non-increasing and g* is a fixed point of every work-reducing rewrite in the set. The second conjunct is false for a non-confluent schedule and should be stated as an assumption, or the work half dropped too.

##### E.7 — The Scan/Reduce depth rule is not compositional *(major)*

**Observation.** `deferred/work_depth_and_optimality.tex:26` gives the Scan/Reduce row as `N × W(g')` and `⌈log₂ N⌉ × D(g')`. The Do-All row uses D(g') with no multiplier, correctly.

**Concern.** A `Reduce` is a do-all over element computations followed by a combining tree, so its depth is D(g') + ⌈log₂ N⌉ × D(⊕), not ⌈log₂ N⌉ × D(g'). Falsifiable instance: a `Reduce` over N rows whose body is itself a `Reduce` over M. The table gives ⌈log₂ N⌉ × ⌈log₂ M⌉; the correct answer is ⌈log₂ N⌉ + ⌈log₂ M⌉. At N = M = 1024 the table says 100 and the truth is 20 — a factor of five in depth and therefore in π_avg, in the direction that *understates* the parallelism the paper wants to claim. The worked example avoids exposing this only because its reduce body has depth 1. The work column also charges nothing for the N−1 combining operations, and ⊕ appears in neither column.

**Recommendation.** Write the Reduce row as `N × W(g') + (N−1) W(⊕)` and `D(g') + ⌈log₂ N⌉ D(⊕)`, give Scan its own row with the work of the algorithm actually used, and state which scan algorithm the model assumes.

##### E.8 — The work/depth definition does not compile, and the optimality subsection is unreachable from the body *(blocking)*

**Observation.** `ppg.tex:33-66` wraps the entire subsection defining W(g), D(g), π_avg **and the optimality bound** inside `\begin{comment}`. `main.aux` confirms the consequence: it contains no `\newlabel` for `ssec:work-depth` at all, while `\newlabel{sec:depth-analysis}` does exist and resolves to "Appendix D.4, Work, Depth, and Optimality in Full". A label/reference audit over all `.tex` files finds exactly one `\Cref{sec:depth-analysis}`, at `ppg.tex:64` — inside the same comment block, so it never renders either. Every other deferred "… in Full" subsection is reached by at least one live cross-reference from a compiled body file; this one is the sole exception. Meanwhile `canonicalization.tex:18`, which is very much in the compiled body, reads "We exclude transformations that change the computed function or increase **work** (`\Cref{tab:work-depth}`)".

**Concern.** Two problems at once. A reader of the compiled PDF meets "work" as jargon in §2 with a table citation, and nothing in the visible body ever defines work, depth, or the ratio that gives the optimality argument its content — the only definition is in an appendix subsection that has no incoming pointer from the compiled text. And the paper's strongest formal claim, an eleven-paragraph appendix subsection, is structurally invisible to anyone who reads the body and follows its cross-references; only a reader who scans the appendix table of contents independently would find it. `canonicalization.tex:18` also sends the reader to `tab:work-depth` to justify which transformations are excluded, but that table contains only the recursive W and D rules and says nothing about admissible transformations.

**Recommendation.** Decide whether work/depth and the optimality claim are part of the paper. If yes, restore a compiling definition of W, D and π_avg to the body (a corrected version of the commented subsection), add a live forward reference to `sec:depth-analysis` from there and from §ssec:not-claimed, and fix the `canonicalization.tex:18` cross-reference to point at the admissibility text rather than the metrics table. If no, delete the commented block, remove the `tab:work-depth` citation, and either cut Appendix D.4 or re-motivate it so it is not a definitionless island.

---

#### Segment F — Evaluation

**Summary.** §7 states four questions — speed-up, vectorization rate, parallelization rate, agentic benefit — and answers exactly one. A single figure compares DaCe's CPU parallelization (1.09×, n=39) and CPF lowered through the same backend (6.27×, n=40) against a Numba denominator on 40 loop-level kernels, on 24 Zen4 cores of an MI300A. §7.3 and §7.4 define metrics and then carry only `\todo` placeholders; §7.5's figure float has its `\includegraphics` commented out. Two deferred files report Z3 solver times on NPBench and reducible-loop counts on CLOUDSC.

This segment carries the paper's entire empirical case, and it is the segment most likely to decide the outcome of review.

##### F.1 — Headline speed-ups rest on one un-repeated timing per kernel *(blocking)*

**Observation.** Three statements in the manuscript are mutually inconsistent. `evaluation.tex:19`: "A per-kernel speed-up is the ratio of **median** run times … The table beside each figure carries the raw median milliseconds." `evaluation.tex:37` (the caption of that same figure): "Each point is one deterministic timing." `discussion.tex:13`: "the committed compiler comparison times each kernel once on one CPU, so its per-kernel points carry no interval." The committed data agrees with the last two: `figs/llr40_compilers-kernels.csv` has exactly one `numerator_ms` and one `denominator_ms` per kernel per arm, no dispersion columns, no repetition count. No companion table exists.

**Concern.** A median over one sample is that sample, so "median" is either vacuous or describes a protocol that was not run, and the sentence cites Hoefler and Belli as its authority for a protocol that paper's guidance would reject. The 95% interval the paper prints is a t interval over *kernel-to-kernel dispersion of point estimates*; it quantifies benchmark-set heterogeneity and quantifies nothing about run-to-run variation, DVFS, thread placement, page placement or first-touch effects. The consequence is concrete: `tsvc_2_vtvtv` is 1.00164× for DaCe and 1.00053× for CPF (0.11% apart) and `tsvc_2_s4112` is 0.99139× versus 0.99182× (0.04% apart), yet the claim at `evaluation.tex:30` that "Canonicalization is at least as fast as DaCe's own parallelization on 36 of the 39 kernels both answered" is decided by exactly these sub-0.1% differences. One extra repetition could flip `vtvtv` and change 36 to 37 or 35.

**Recommendation.** Re-run the sweep with a stated repetition count (10–30 per kernel per arm, interleaved across arms rather than blocked), report per-kernel median plus a nonparametric per-kernel interval, and state the warm-up and cache-state protocol. Then either delete the per-kernel win/loss counts or recompute them with a stated equivalence band. Until the sweep exists, remove "median" from `evaluation.tex:19` and move the admission now buried in `discussion.tex:13` into the methodology paragraph where the reader meets the number.

##### F.2 — The Numba denominator, on which every reported number depends, is never specified *(blocking)*

**Observation.** Every number in the paper, including both abstract figures, is a ratio against Numba. The manuscript never states whether Numba ran with `parallel=True`, nor `nopython`, `fastmath`, `cache`, thread count, affinity, warm-up count, or whether JIT time was excluded. The strings `parallel=True`, `nopython`, `fastmath`, `OMP_NUM`, `num_threads`, `warmup` and `warm-up` do not appear anywhere in the tex tree. `evaluation.tex:16` defers versions to a `\todo`.

**Concern.** This one unstated fact determines what the headline means. If Numba ran single-threaded, 6.27× on 24 cores is a parallel efficiency of 0.26 — the honest reading being that CPF recovers roughly a quarter of the available thread parallelism plus some vectorization — and DaCe's 1.09× would mean DaCe's *parallel* backend is indistinguishable from *serial* Numba, an extraordinary claim about a published system made in passing. If Numba ran with `parallel=True`, the four superlinear results in the artifact (`s1232` 75.8×, `s2233` 51.6×, `s233` 49.8×, `s3111` 29.0×) exceed the core count by up to 3.2× against an already-parallel baseline and demand an explanation. The committed data points at the first reading: for `tsvc_2_vtvtv` the Numba, DaCe and CPF times agree to within 0.2% (17.5878, 17.559, 17.5785 ms), and 18 of 40 CPF times sit in a narrow 17.6–23.4 ms band that looks like a bandwidth or fixed-traversal floor. If that floor is real, much of the 6.27× is (serial Numba time)/(machine bandwidth roof), which is a statement about the baseline rather than about CPF. The companion submission pins its baseline explicitly — "the parallel Numba build (`parallel=True`)" (`agentbench-paper/sections/appendix_experiments.tex:12`) — so a reviewer reading both will ask why this paper does not.

**Recommendation.** State the exact Numba invocation, version, thread count and warm-up protocol in the Arms paragraph, and report the Numba arm both single-threaded and with `parallel=True` so the thread-count component separates from the compiler component. Add a serial-C or serial-Numba column so parallel efficiency is computable per kernel, and explain every kernel whose speed-up exceeds the core count. If the ~18 ms floor is a bandwidth roof, say so and mark the kernels on it.

##### F.3 — Associative math is enabled for the compared arms but not the denominator, and no correctness criterion exists *(blocking)*

**Observation.** `evaluation.tex:13`: "GCC and LLVM compile every C and C++ arm with associative math enabled." Both measured arms go through the DaCe C++ backend and get it; `fastmath` appears nowhere for Numba. Independently, `canonicalization.tex:25` reassociates at the IR level. Against this, `evaluation.tex:19` introduces "A kernel for which an arm returns no verified answer is drawn as a hollow cross", applied to Diamond Fusion at `:32`. Grepping the whole tree for `toleran`, `ulp`, `relative error`, `reference output` and `golden` returns nothing; "verified answer" is used three times and defined nowhere.

**Concern.** The correctness gate is undefined and the baseline is handicapped on exactly the kernels where the paper claims its largest wins. Reassociation is worth real speed-up on reduction kernels, and the CPF arm is precisely the arm that turns hand-written accumulations into `Reduce` nodes, so an unknown fraction of the 6.27× is a compiler-flag difference rather than derived parallelism. On soundness: lifting plus `-ffast-math` provably changes floating-point results, so "verified" cannot mean bitwise equality — and without a stated reference and tolerance, the hollow-cross rule is unfalsifiable. The reader cannot tell whether DaCe "returned no verified answer" on Diamond Fusion because it crashed, produced numbers outside an unstated tolerance, or produced numbers differing only by reassociation. That distinction is itself a result. Note also that `min`/`max` are in the associativity table at `canonicalization.tex:25`, and reassociating them is not value-preserving in the presence of NaN or signed zero.

**Recommendation.** State the verification procedure: the reference, the norm, the tolerance, the problem size. Report per-kernel maximum observed deviation for both arms. Compile the Numba arm with `fastmath=True` as well, or the C/C++ arms without associative math, and report both configurations so the flag's contribution to 6.27× is visible. Replace "no verified answer" with the concrete failure mode for Diamond Fusion.

##### F.4 — Two of four evaluation questions have no data, and the third is an empty float *(blocking)*

**Observation.** §7.3 ends at `evaluation.tex:47` with `\todo{vectorization table: waits on a sweep that keeps the GCC and LLVM reports. The committed sweep records run times only.}` and contains no table, figure or number. §7.4 ends at `:53` with the parallel counterpart. §7.5's `figure*` has its graphics line commented out at `:62`. `evaluation.tex:41` also defers the 40 scientific kernels and every GPU column.

**Concern.** A definition is not a result. As submitted, one of the paper's two advertised demonstrations has zero measurements, one quarter of the evaluation is metric definitions with nothing behind them, and the device-neutrality thesis is untested. A program committee cannot accept claims whose evidence the manuscript itself says is on another machine.

**Recommendation.** Produce the data or delete the claims: remove abstract item 2 and the agentic clause from contributions and conclusion; delete §7.3 and §7.4 or move their metric definitions to the appendix as future work; delete the empty float at `evaluation.tex:60-65`; strip every `\todo` from the body.

##### F.5 — The headline comparison is unpaired across two different kernel sets *(major)*

**Observation.** `evaluation.tex:30` reports 1.09× over 39 kernels and 6.27× over 40; `evaluation.tex:19` sanctions the mismatch. Recomputing from the committed CSV on the 39 kernels both arms answered: DaCe 1.0850, CPF 6.1141, and the **paired** per-kernel geometric mean of CPF/DaCe is **5.635**. The excluded kernel, `fuse_diamond`, is CPF's fifth-largest win at 16.65×.

**Concern.** Comparing two geometric means over different populations is not a comparison, and Hoefler and Belli devote a rule to it. The distortion is small here (6.27 versus 6.11) but runs in the authors' favor, since the kernel dropped from DaCe's arm is one where CPF does unusually well. More importantly, the data is naturally paired — same kernels, same machine, same backend — and the paper throws that pairing away. A paired analysis is both more powerful and more defensible, and it sidesteps the fact that the two unpaired intervals (0.82–1.44 and 4.32–9.10) are wide enough to invite the question whether the separation is an artifact of dispersion across a heterogeneous set. Finally, dropping an arm's failure from that arm's average is charitable to the failing arm, so 1.09× is an upper bound on DaCe and the paper should say so.

**Recommendation.** Report the primary comparison paired over the 39 common kernels — the geometric mean of the per-kernel CPF/DaCe ratio with its interval (5.64× from the committed data) — alongside each arm's geomean on the identical 39. Report the 40-kernel CPF number separately and labeled. State that `fuse_diamond` is excluded from DaCe's mean and what that mean would be under a penalty convention.

##### F.6 — No selection rule for 40 of 250 kernels, and 14 of the 40 are the authors' own *(major)*

**Observation.** `evaluation.tex:10`: "The deterministic pipeline runs on 250 loop-level reasoning kernels … The compiler comparison reported here covers the 40 loop-level kernels of the committed sweep" — a statement about which run was committed, not a criterion. From the CSV, 26 of the 40 are `tsvc_2_*` and 14 have authored names describing the paper's own machinery: `fuse_diamond`, `fuse_move_ifs`, `fuse_stencil_through_transient`, `wf_triangular`, `wf_diff_skew`, `scan_affine_decay`, `quasi_affine_reduce_odd`, `ext_war_unit`, `ext_break_capture`, `compact_threshold_pack`, `scatter_accum_dup`, `segment_reduce_ragged`, `argmax_with_index`, `versioned_distance_update`. Splitting the committed data: on the 26 TSVC-2 kernels CPF's geomean is **5.256×** and DaCe's is **0.903×**; on the 14 authored kernels CPF's is **8.698×** and DaCe's (13 of them) **1.566×**.

**Concern.** Two compounding selection problems. First, 210 of 250 kernels are unreported with no rule, and a sweep that "happened to be committed" is indistinguishable from a sweep that was chosen. Second, 35% of the reported benchmark consists of kernels the authors wrote, named after the passes the paper contributes, yielding a geomean 65% higher than the public subset — the authored kernels measure whether the implementation works on its own design cases. The headline 6.27× is materially inflated by them. Separately, "mainly adapted from TSVC-2" never defines "adapted", which makes the TSVC-2 results incomparable to any other paper's TSVC-2 results and removes the reason to use a published suite.

**Recommendation.** State the selection rule and pre-register it; report the full 250 or show that the 210 omitted kernels do not change the picture. Break out the public-suite and authored-kernel subsets with their own geomeans and intervals, so the reader sees 5.26× and 8.70× rather than a blended 6.27×. Define "adapted" precisely per suite and state the problem sizes.

##### F.7 — The DaCe baseline number is not statistically distinguishable from the baseline it is compared to *(major)*

**Observation.** The DaCe interval at `evaluation.tex:30` is 0.82–1.44 and contains 1.0 (confirmed by recomputation: 1.0850, [0.8200, 1.4356]). The paper never notes this. The mean is fragile: dropping `tsvc_2_s2275` at 0.0386× raises DaCe's geomean to 1.1846; dropping the four worst (`s2275`, `s311` 0.251×, `s323` 0.366×, `scan_affine_decay` 0.462×) raises it to 1.3154. On the 26 public TSVC-2 kernels DaCe's geomean is 0.903× — a slowdown.

**Concern.** Stating "DaCe's own parallelization reaches 1.1×" in the abstract and conclusion asserts a positive effect the paper's own interval does not establish; the defensible statement is that DaCe is indistinguishable from Numba on this set. The 1.09× is also not a stable property of DaCe but an average dominated by a few catastrophic regressions, one of them a 26× slowdown from a released compiler, mentioned only as an illustration of CPF's advantage. Presenting that while simultaneously excluding from DaCe's mean the one kernel DaCe could not answer invites the reading that the baseline was not configured with the same care as the proposed arm.

**Recommendation.** Say in the text that DaCe's interval spans 1.0. Report DaCe's geomean with and without the outliers, or add a robust summary. Investigate and explain `s2275`, `s311`, `s323` and `scan_affine_decay`, state the exact DaCe configuration (pass pipeline, thread count, flags), and say whether the regressions were reported upstream.

##### F.8 — The win/loss counts contradict the summary file the figure is built from *(major)*

**Observation.** `evaluation.tex:30` says DaCe "beats Numba on 25 of the 39 kernels … and loses on 14", and CPF "beats Numba on 37 of the 40". `figs/llr40_compilers-summary.csv` records DaCe `wins` 22 / `losses` 11 and CPF `wins` 36 / `losses` 2. Both reproduce: counting at a zero threshold on `signed_change` gives 25/14 and 37/3; counting with a ±0.01 deadband gives exactly 22/11 and 36/2.

**Concern.** First, a plain numeric disagreement between the manuscript and the figure it prints. Second, and more damaging, the artifact's 1% band is an implicit admission by the authors that differences under 1% are not meaningful on this setup — the correct judgment for a single un-repeated timing — and the prose then discards that judgment to count as wins and losses kernels separated by 0.04% and 0.11%.

**Recommendation.** Pick one criterion, state it in the methodology with its numeric threshold, justify the threshold from measured run-to-run variability (which requires repetitions), and use it consistently in text, figure and summary file. Report ties as a third category.

##### F.9 — The parallelization rate excludes `Scan` from both buckets *(major)*

**Observation.** `evaluation.tex:52`: "A Parallel Do-All Loop, a Reduce, the inner loop of a Parallel Do-All Loop, and a loop parallel under contract count as parallel. A Scan counts as neither. … Which buckets count is a matter of definition, so we print four rate definitions side by side, with library nodes counted as parallel by default." Everywhere else the paper calls a Scan parallel: `ppg.tex:16` ("a parallel prefix computation"), `ppg.tex:29` (Scan is one of the three CPF constructs), `appendix.tex:18` ("Scan (parallel)"), and the work/depth table gives it logarithmic depth.

**Concern.** The metric contradicts the paper's own definition of its central object: a perfectly canonicalized program consisting entirely of Scans would score 0% parallel and 0% sequential. The bias runs against the paper's own arm, since lifting is what produces Scans, but the real problem is that the metric becomes uninterpretable — and "four rate definitions side by side" with no designated primary is a researcher-degrees-of-freedom problem: with four rates, two predicates, four pipelines and two compilers, some definition will favor some arm and nothing commits in advance to which one the conclusion rests on. Counting library nodes as parallel by default adds a further unexamined assumption, since a library call's internal parallelism is not something this pipeline derived.

**Recommendation.** Score `Scan` as parallel, consistent with the rest of the paper, or explain in the same paragraph why the definition of CPF and the definition of the rate differ. Designate one primary rate before looking at results and relegate the alternatives to a sensitivity table. Report the rate with and without the library-node convention.

##### F.10 — No ablation separates derived parallelism from lifting, specialization, and compiler flags *(major)*

**Observation.** The CPF arm is a single configuration, `dace_cpu_canonicalize`, bundling at least five separable mechanisms: semantic lifting of reductions, scans, argmax, stream compaction and BLAS operators; distribution, privatization and fusion; the three analysis levels; the CPU specialization heuristics including the chunked rewrite and the fork/join cost model; and associative math at the backend. One aggregate number is reported and attributed to "the parallelism in CPF".

**Concern.** The thesis is that a canonical form with provably unnecessary ordering removed is the right substrate. The measurement cannot distinguish that thesis from three mundane alternatives riding along: that the gain is mostly reduction and scan pattern matching — and the authored kernels `scan_affine_decay`, `segment_reduce_ragged`, `argmax_with_index` and `compact_threshold_pack` are exactly what lifting targets; that the gain is mostly CPU specialization heuristics DaCe's arm does not get; or that the gain is partly the fast-math flag the denominator does not get. Without an ablation, no part of 6.27× can be attributed to the contribution the title names.

**Recommendation.** Add an ablation ladder over the same 40 kernels: DaCe baseline; plus semantic lifting; plus the three analysis levels; plus CPU specialization; plus associative math. Report the geomean at each rung.

##### F.11 — The NPBench "no false negatives" claim is a non sequitur and is contradicted by the paper's own `crc16` discussion *(major)*

**Observation.** `deferred/analysis_of_npbench_problems.tex:43`: "We observed no instances of the solver returning *undecided*, so on these standard affine and strided kernels we saw no false negatives caused by solver limitations." `deferred/dependences_in_the_value_domain.tex:8` states that `crc16` — listed Irreducible in the very table this sentence summarizes — "can still be parallelized as a scan".

**Concern.** The absence of an `unknown` verdict says nothing about false negatives: a false negative here is a loop that is in fact parallelizable but classified Irreducible, and such a loop produces a confident SAT, not an `unknown`. The paper offers no independent ground truth against which false negatives could have been counted. And it contains its own counterexample. `azmint` and `durbin`, the other two rows with V=0 and Q=1, are in the same position; `durbin` in particular is a classic recurrence whose classification deserves stating.

**Recommendation.** Restate as exactly what was observed: every query terminated within the budget and none returned unknown. Report the known false negative on `crc16` beside the table with a footnote pointing at the value-domain analysis. If false negatives are to be claimed, establish ground truth and report a confusion matrix.

##### F.12 — "Reducible" is defined as not-fully-sequential but reported as parallelizable *(major)*

**Observation.** `deferred/the_parallelizability_queries.tex:36` defines UNSAT as "every input leaves some iteration independent of its predecessor, so the loop is partitionable". `deferred/evaluation_against_for_realworld_scientific_workloads.tex:32` captions the column "the number of loops identified as **parallelizable**", line 12 reports "SSA disambiguation increased the number of provably reducible loops from 118 to 125", and line 38 compares the classification directly against DaCe's do-all decisions.

**Concern.** Partitionable and parallelizable are different properties and the gap can be arbitrarily large: a loop with exactly one independent adjacent pair out of N−1 is partitionable and yields a parallel block of two iterations. Calling it "parallelizable" in a table a reader will read as a count of loops runnable in parallel is an overclaim, and it is the basis for the headline structural numbers (118→125 of 182 on CLOUDSC). The DaCe comparison compounds it, since DaCe's heuristics decide whether a loop becomes a fully do-all Map — the two sides answer different questions, so the 159 "agree" cells and 6 "missed optimization" cells are not directly interpretable. Nothing reports the degree of partitionability, so the reader cannot tell whether 125 implies any exploitable parallelism.

**Recommendation.** Use one vocabulary, defined where the table appears: report separately the loops proven fully parallel (Φ_PAR), reduction-parallel (Φ_RED), and merely partitionable (¬Φ_FS/B), and make the CLOUDSC counts a breakdown over those. Restrict the DaCe comparison to the category DaCe decides, or state that the comparison is between different predicates and what that implies.

##### F.13 — The CLOUDSC section reports 17 false negatives of the proposed analysis against 6 of DaCe's, then concludes against DaCe *(major)*

**Observation.** `deferred/evaluation_against_for_realworld_scientific_workloads.tex:51` records 17 loops classified Irreducible because "Our custom Array SSA implementation incompletely resolved DaCe's implicit symbol updates, forcing a sequential classification". Line 69 closes the section with: "DaCe left those 6 reducible loops unparallelized in a large scientific code."

**Concern.** On the only large code in the paper, the proposed analysis is wrong on 17 loops and DaCe is — by the proposed analysis's own reckoning — wrong on 6, so on net the tool is nearly three times less accurate than the heuristics it is compared against. The section nevertheless ends on a sentence that reads as a win. Three further gaps make the 6 unsupportable as stated: they are validated only by `fig:dace-fail`, which argues parallelism in prose rather than by the paper's own SMT machinery; no evidence shows any of the 6 carries meaningful work, so "left unparallelized" implies a performance loss never measured; and the 17 errors show the tool's classifications on this code are not reliable enough to convict DaCe on the other 6 without independent checking. The 17 also contaminate the structural table: the 125 post-SSA reducible loops are a lower bound and the caption does not say so.

**Recommendation.** State the net comparison honestly: 17 false negatives from the proposed analysis versus 6 missed opportunities from DaCe. Validate the 6 independently and report what fraction of CLOUDSC runtime they cover, or drop the claim. Fix the Array SSA gap or report 125 as a lower bound with a bound on how much the 17 could raise it. Move line 69 out of the "Scalability and Solver Robustness" subsection, where it is a non sequitur.

##### F.14 — "Diamond Fusion", the one kernel DaCe fails on, is never defined anywhere in the manuscript *(major)*

**Observation.** `evaluation.tex:32`: "Diamond Fusion is the one kernel DaCe's own CPU parallelization returns no verified answer for; it carries the hollow cross and leaves that arm at n=39." Every other named kernel in the evaluation is either a TSVC s-number the reader can look up or a phrase describing what the kernel computes. "Diamond Fusion" is a proper name appearing exactly once in the whole document, including `deferred/`. It is not a TSVC kernel and not one of the NPBench kernels in the appendix table; its computation, its origin, and why it defeats DaCe's parallelization but not CPF's are never stated. It appears in the committed CSV as `fuse_diamond`, one of the 14 author-written kernels (see F.6).

**Concern.** This is the paper's one reported case of a baseline compiler failing outright to produce a verified answer — exactly what a reviewer will scrutinize — and it rests on a kernel the paper gives no way to identify or reproduce. It is also the kernel whose exclusion makes the two headline geometric means unpaired (F.5), and it is CPF's fifth-largest win at 16.65×.

**Recommendation.** Name the source of the kernel, give one sentence describing its structure, and say precisely how DaCe fails on it: crash, timeout, compile error, or wrong answer. Use the artifact identifier `fuse_diamond` in the text so the figure, the CSV and the prose agree.
---

#### Segment G — Related work and positioning

**Summary.** Related Work is a single 28-line section in eight untitled paragraph blocks following the paper's own pipeline. Its load-bearing rhetorical move is a negative universal — prior representations "define no canonical state in which parallelism has been resolved" (`introduction.tex:5`) / "none defines an end state in which every ordering constraint a stated analysis can discharge has been removed" (`related_work.tex:7`) — repeated at lines 10, 16 and 19. The bibliography is a 1.07 MB Zotero export with 771 entries, 87 cited; BibTeX emits 16 warnings.

##### G.1 — "None defines an end state" is refuted by uncited prior work, and by the abstract of a work the paper already cites *(blocking)*

**Observation.** Three lines of prior work state and prove this property and none is cited. Allen and Kennedy, *"Automatic translation of FORTRAN programs to vector form"*, ACM TOPLAS 9(4):491–542, 1987, DOI 10.1145/29873.29875, prove their codegen algorithm extracts the maximal parallelism available in the dependence graph it is given. Feautrier, *"Some efficient solutions to the general affine scheduling problem, Part II"*, IJPP 21(6):389–420, 1992, DOI 10.1007/BF01379404, computes a schedule of minimal latency. Lim and Lam, *"Maximizing parallelism and minimizing synchronization with affine transforms"*, POPL 1997, pp. 201–214, DOI 10.1145/263699.263719, is titled after the property the paper says nobody has. Worse: the bib entry for `knobe_array_1998` (Array SSA), which the section *does* cite, carries in its own abstract field *"We show how Array SSA form can enable parallelization of any loop that is free of loop-carried true data dependences … including loops with … unanalyzable subscript expressions, and arbitrary control flow within an iteration"* — a stated end condition for renaming, which `related_work.tex:10` denies exists ("Renaming alone does not say when to stop").

**Concern.** A negative universal is the weakest form of a novelty claim and the easiest to refute, and here it is refutable from the paper's own `.bib` file. Any reviewer from the polyhedral or classical-autoparallelization community will produce Lim–Lam and Feautrier within thirty seconds. This is the single most likely cause of rejection on positioning.

**Recommendation.** Cite Allen–Kennedy 1987, Feautrier 1992 and Lim–Lam 1997, state that each defines an end state *within its analysis domain*, and re-scope the CPF claim to: the first end state defined over a cascade whose last level is not restricted to the affine fragment. Rewrite `related_work.tex:10` so it does not deny the stopping condition Array SSA states in the paper being cited.

##### G.2 — The polyhedral exclusion argument is load-bearing, unmeasured, and its promised comparison is a visible TODO *(blocking)*

**Observation.** `related_work.tex:19`: "The model requires affine bounds and subscripts, which excludes the indirect accesses and data-dependent guards that scientific kernels contain; level three covers them." This sentence is the paper's entire defense for not comparing against Pluto, PPCG, Polly or Graphite, all named two sentences earlier. The appendix that would carry the comparison states it as unfinished: `microbenchmarks.tex:8` reads `\warn{TODO: one row per tool, giving its outcome on each case from the artifact: the two production auto-parallelizers, Pluto and PPCG, and fuzzy array dataflow analysis. Separate a conservative outcome forced by the affine restriction from one forced by the dependence itself.}`

**Concern.** The claim is empirical and unmeasured. Three of the four microbenchmark cases (`s258`, `s161`, `s4113`) are TSVC kernels that Pluto and PPCG will ingest — `s258` and `s161` have affine subscripts and only the *guards* are data-dependent, exactly the case Benabderrahmane et al. and Polly's optimistic assumptions handle. On Case 2 the paper concedes at `microbenchmarks.tex:42` that "A standard dependence test reports the carried dependence through `c` and keeps the whole loop sequential", which is a claim about an unnamed hypothetical tool, not a run. Without the row, the reviewer cannot distinguish "the polyhedral model cannot express this" from "we did not run it." Twenty-six of the 40 reported kernels are TSVC-2, the canonical benchmark for exactly those tools.

**Recommendation.** Run Pluto, PPCG and at least one production autoparallelizer (Polly `-polly-parallel` or GCC `-ftree-parallelize-loops`) on the four microbenchmark cases *and* as a fifth arm on the 40-kernel sweep, reporting per-kernel outcomes (parallelized / refused-as-non-affine / refused-on-dependence). If a tool declines a kernel, say whether the refusal is forced by the affine restriction or by the dependence. If the comparison cannot be run in time, delete the "which excludes … level three covers them" clause and make the polyhedral positioning purely descriptive.

##### G.3 — The polyhedral limitation is refuted by uncited non-affine and optimistic polyhedral work, and Polly is cited at a 2012 snapshot *(major)*

**Observation.** The two citations characterizing "production" polyhedral compilation are from 2006 and 2012. Uncited work directly contradicting the exclusion claim: Benabderrahmane, Pouchet, Cohen and Bastoul, *"The polyhedral model is more widely applicable than you think"*, CC 2010, DOI 10.1007/978-3-642-11970-5_16 (while loops, data-dependent exits); Doerfert, Grosser and Hack, *"Optimistic loop optimization"*, CGO 2017, DOI 10.1109/CGO.2017.7863748 — Polly emitting optimistic assumptions behind runtime checks, i.e. the same guarded-versioning mechanism the paper presents as its own; and Venkat, Shantharam, Hall and Strout, *"Non-affine extensions to polyhedral code generation"*, CGO 2014, DOI 10.1145/2544137.2544141.

**Concern.** Citing Polly's 2012 paper to assert what Polly cannot do in 2026 is a stale-snapshot argument reviewers punish, and Optimistic Loop Optimization is the direct precedent for guarded parallelization inside a polyhedral compiler. Separately, `related_work.tex:19` claims level two "computes no polyhedral schedule" while testing "skews from a fixed list" — a skew *is* an affine schedule, and isl ships `isl_schedule_compute`, which would find it without a fixed list. That invites an obvious ablation the paper neither runs nor discusses.

**Recommendation.** Cite the three works above and narrow the exclusion claim to what is true: the model requires the *dependence relation* to be expressible in Presburger arithmetic, and extensions handling non-affine code do so by over-approximation or runtime assumption. Add one sentence justifying the fixed skew list over isl's scheduler, or run the ablation.

##### G.4 — Level three's novelty is undercut by uncited SMT-with-uninterpreted-functions dependence analysis *(major)*

**Observation.** `related_work.tex:25` frames pre-transformation SMT as the novel move and contrasts it only with post-hoc translation validation (Alive2). The directly competing work is Mohammadi, Yuki, Cheshmi, Davis, Hall, Dehnavi, Nandy, Olschanowsky, Venkat and Strout, *"Sparse computation data dependence simplification for efficient compiler-generated inspectors"*, PLDI 2019, pp. 594–609, DOI 10.1145/3314221.3314646 — loop-carried dependence for sparse codes with indirect accesses posed as an SMT query over index arrays encoded as uninterpreted functions, with monotonicity and injectivity supplied as universally quantified assertions, proved unsatisfiable with Z3 *before* transformation. That is the same encoding `microbenchmarks.tex:6` describes and the same query shape as Case 4's injectivity test at `microbenchmarks.tex:73`. The paper cites `mohammadi_expanding_2022` (the LCPC'22 privatization paper by an overlapping author set) but not the PLDI'19 dependence paper. Also uncited: Strout, Hall and Olschanowsky, Proc. IEEE 106(11):1921–1934, 2018, DOI 10.1109/JPROC.2018.2857721; Venkat, Hall and Strout, PLDI 2015, DOI 10.1145/2737924.2738003; Pugh and Wonnacott, ACM TOPLAS 20(3):635–678, 1998, DOI 10.1145/291889.291900.

**Concern.** A reviewer who knows the sparse polyhedral framework will read contribution 1 as a restatement of PLDI'19 with a different front end, and will demand a citation with a stated delta or an experimental comparison. Citing the authors' privatization paper while omitting their dependence paper looks like selective citation, which is worse than ignorance.

**Recommendation.** Add a paragraph on the sparse polyhedral framework and Mohammadi et al. 2019, and state the delta precisely — for instance that level three quantifies over *every* adjacent pair (the Φ_FS/B sequentiality query) rather than testing for the existence of some dependence, and runs over structured control flow with data-dependent guards rather than over inspector-generated index-array constraints. If that delta cannot be stated crisply, the novelty claim needs rewording.

##### G.5 — The dichotomy "approximate dependences or speculates" is false *(major)*

**Observation.** `related_work.tex:22`: "Beyond affine code, prior work either computes approximate dependences or speculates." The block supports this with FADA and POSH/Jimborean, then concludes that CPF "emits both versions behind a runtime check at loop entry when the proof holds only under a predicate, as loop versioning does" — with no citation for loop versioning. Three uncited works occupy exactly the third category: Oancea and Rauchwerger, *"Logical inference techniques for loop parallelization"*, PLDI 2012, DOI 10.1145/2254064.2254124, which extracts a sufficient runtime predicate when static proof fails and evaluates it at loop entry; Rus, Hoeflinger and Rauchwerger, *"Hybrid analysis"*, IJPP 31(4):251–283, 2003, DOI 10.1023/A:1024597010500; and Rauchwerger and Padua, *"The LRPD test"*, PLDI 1995, DOI 10.1145/207110.207148, whose inspector for write-set collisions is the same O(N) check Case 4 describes at `microbenchmarks.tex:75`.

**Concern.** The guarded-loop mechanism is one of the paper's five loop outcomes and appears in the abstract. Presenting it against a two-way taxonomy that omits hybrid analysis and LRPD makes the closest prior art invisible. Oancea–Rauchwerger derives the predicate by logical inference and emits versioned code — the same pipeline shape — so a reviewer will ask what level three adds beyond a different solver backend. Case 4's injectivity check is textbook LRPD.

**Recommendation.** Rewrite as a three-way split (approximate / predicated-exact / speculative), cite the three works in the predicated-exact category, cite something concrete for "as loop versioning does", and acknowledge at `microbenchmarks.tex:75` that the injectivity inspector is the LRPD write-set check.

##### G.6 — No related work on agentic or LLM-based code optimization, although that is contribution four *(major)*

**Observation.** Nothing in `related_work.tex` mentions agents, LLMs, token cost, or code-optimization benchmarks. The only agentic citation in the entire manuscript is `nichols_can_2024`, at `implementation.tex:8`. The repository README records this as a known gap. There is also no block describing Numba or DaCe's own parallelization — the two arms the headline figure measures against.

**Concern.** A paper whose title names agentic optimizers and whose abstract makes an agentic claim cannot have zero related work on agentic optimization; reviewers will read it as evidence the agentic study was bolted on. The missing baseline block is worse in a different way: since `related_work.tex` never says what DaCe's own parallelization does, a reader cannot judge whether the 6.27× versus 1.09× gap measures CPF's parallelism or a weak baseline.

**Recommendation.** Add a block on LLM-driven code optimization, citing at minimum Ouyang et al., *"KernelBench: Can LLMs Write Efficient GPU Kernels?"*, arXiv:2502.10517, and Nichols et al., *"Can Large Language Models Write Parallel Code?"*, HPDC 2024 / arXiv:2401.12554 (already in the bib, cited once). Add a short block describing DaCe's auto-optimizer and Numba's parallel backend. Verify any further agentic citations against arXiv or the publisher before adding them.

##### G.7 — Smaller positioning gaps *(moderate)*

- **Semantic lifting** is positioned against a single 2000 monograph; the idiom-recognition and library-call-replacement literature that does exactly this is absent (`related_work.tex:13`).
- **MLIR and device-neutral parallel IRs** are absent from a section whose paper claims a device-neutral form specialized per target (`related_work.tex:7`).
- **Cetus** is uncited while its interactive descendant is, in the paragraph about classical auto-parallelizers (`related_work.tex:16`).
- **The only named pass-ordering precedent is a same-group paper**, and the stated delta is one clause (`related_work.tex:10`).
- **Citation-attachment errors** at `deferred/complexity_and_tractability.tex:8`: one citation carries three complexity claims, two of which it does not support, and Presburger decidability is attributed to a 1991 dependence-testing paper.

---

#### Segment H — Consistency with the companion submission

The CPF paper depends on the companion HPCAgent-Bench submission for its database, roster, models and protocol, and never cites it (`introduction.tex:32`). A reviewer who reads both — likely, given the same group, the same roster and overlapping deadlines — will find the following.

##### H.1 — The agentic study's description does not match the companion's record *(blocking)*

**Observation.** `evaluation.tex:58`: "Three agents … optimize the **80 kernels** of the agentic study in **three arms**", where the 80 are defined at `evaluation.tex:10` as "those 40 kernels and all 40 scientific kernels". The companion's arms table (`agentbench-paper/tables/experiments_arms.tex:17-18`) lists exactly two CPF rows, both `llr-focus40`, CPU, C: one "CPF page and CPF tool" for two models (Q, G), one "CPF as the starting source" for three (Q, G, K). There is no CPF row for `scicomp-focus40`. The companion's figure caption scopes the tool arm to "36 loop-level kernels".

**Concern.** Every count in the sentence is wrong against the companion record: 80 should be at most 40 and 36 for the tool arm; three agents should be two for the tool arm; and the scientific arm does not exist. Because the scientific-kernel compiler comparison is also absent (`evaluation.tex:41`), the paper as submitted has no measurement of any kind on scientific kernels while describing two.

**Recommendation.** Replace the sentence with the actual design and give the per-arm *n* in the text, not only in a figure caption. Remove the scientific kernels from the agentic study's description, or run that arm before claiming it.

##### H.2 — The cited waves ran with the intervention's tool also available to the control *(blocking)*

**Observation.** The companion states the defect in the very waves stored in that database (`agentbench-paper/sections/evaluation.tex:33`, final sentence): *"In these waves the form's tool was also listed for the control setups; this is fixed for the next waves."*

**Concern.** If the control setups had the CPF tool listed, the control is not a no-CPF arm and the ratio does not estimate the effect of making CPF available. The measured null is therefore not even a clean null, and any positive number later extracted from the same database would be an effect measured against a partially treated control, biased toward zero by an unknown amount. The CPF paper mentions this nowhere.

**Recommendation.** Do not report agentic numbers from these waves. Wait for the corrected waves, or report with the contamination stated in the methodology paragraph and the claim downgraded accordingly.

##### H.3 — CPF fails to produce a verified form on 4 of the 40 kernels, yet the compiler arm reports n=40 *(major)*

**Observation.** The companion restricts the CPF tool arm to "the 36 kernels whose forms verify", on the same 40-kernel roster. The CPF paper's own missing-data rule excludes an arm's unanswered kernels, and it applies that rule only to DaCe.

**Concern.** Two readings, both damaging. Either the four kernels whose form does not verify are inside the n=40 geometric mean, in which case unverified output is credited with speed-ups under a rule that excludes unverified answers; or the compiler pipeline and the pipeline that served the agents produce different artifacts for the same kernels, in which case "one CPF rendered back to source for agents" is not what was measured.

**Recommendation.** Define verification explicitly, report how many of the 40 kernels CPF verifies in the compiler arm, and reconcile with the companion's 36. If four do not verify, draw them as hollow crosses and recompute the geometric mean.

##### H.4 — Token cost is defined under different weights in the two papers *(major)*

**Observation.** `evaluation.tex:22` defines token cost as "every context token counts once … plus every generated token" — exactly the companion's **effective** weighting, w=(1,0,1). But the companion's reported numbers are all **billed**: "1·fresh + 0.1·re-sent + 1·output". The CPF paper names no weights and does not mention that other weightings exist.

**Concern.** The ratios the CPF paper will print, if taken from the same database, are billed-weight ratios in one paper and effective-weight ratios by the other's definition. Effective and billed differ by the re-sent prefix, which the companion's own survey argues dominates the sum. Two papers from one group will report two different numbers for the same runs under the same name.

**Recommendation.** State the weight vector explicitly, cite the companion's cost model, and report the same weighting the companion's headline uses — or report both with the weights named.

##### H.5 — Opposite missing-data conventions and an ungated versus gated per-kernel statistic, side by side in one figure *(major)*

**Observation.** The CPF paper excludes a kernel an arm cannot answer; the companion does the opposite ("a kernel a setup never delivered enters at 1×"), and the point is load-bearing there. The per-kernel quantity also differs in kind: the companion's per-kernel score is credited only if a one-sided Mann–Whitney test over 20 repetitions gives p < 0.1 and |ln g| > ln gsd, and is set to exactly 1 otherwise; the CPF paper's per-kernel point is a raw ratio.

**Concern.** `evaluation.tex:63` intends to place agent columns beside compiler columns in one figure. That compares a statistic shrunk toward 1 by two gates and floored at 1 for failures against an ungated raw ratio with failures deleted. The CPF arm's dispersion, which is where its headline comes from, is exactly what the companion's gate suppresses, and the failure conventions bias in opposite directions — so part of any apparent compiler-over-agent gap would be definitional.

**Recommendation.** Recompute the compiler arms under the companion's scoring rules before putting them in the same axes, or separate the figures and say in the text that the two aggregates are not on the same scale.

##### H.6 — Further cross-paper divergences *(moderate)*

- **Baseline.** The companion pins `parallel=True`; this paper says only "Numba" (see F.2).
- **No autoparallelizing-compiler baseline**, although the companion scores its scientific track against "the faster of the Clang and GCC autoparallelized builds" — so the absence here is a choice, not a capability limit.
- **Timing protocol.** The companion runs 20 repetitions on freshly drawn inputs with a rank test; this paper times each kernel once. The companion also shows why fresh inputs matter: a cached submission scored 5309× against an honest 20×, which a single timing on a fixed input cannot catch.
- **Corpus size.** 250 loop-level kernels here, 248 there.
- **Model identifiers** are truncated ("Qwen3.8", "Kimi-K2.7") so the two papers' models cannot be matched, and the serving configuration that determines token cost is absent.
- **Figure encodings** are swapped between the two papers, and the CPF paper contradicts itself (`evaluation.tex:25` says "shape names the model", `evaluation.tex:37` says "shape names the optimizer", and the compiler figure contains no models at all).
- **Compile-time non-termination** on real kernels is disclosed only in the companion; `discussion.tex` lists three limitations, none about compile time.
- **The `ext_war_unit` counterexample.** `implementation.tex:8` argues that agents lack established legality. The companion reports that two of three models already reach the memory-bandwidth roof on that kernel unaided at 4.4–5.5×, while GPT-OSS-120B *given CPF as its source* "replaces the saved element with a copy of the whole array and reaches 2.0–2.4×" — CPF made the answer worse. The companion's overall reading is "What agents in this setting are short of is feedback, not advice." Present the agentic section as a hypothesis with the measured outcome attached, and keep this regression as an honest counterexample rather than letting the companion be the only place it appears.

---

### 4. Minor corrections and typos

Grouped by file. None of these alone affects a conclusion; together they are what a careful reader notices.

#### Abstract and front matter

- `main.tex:375` — the abstract writes "6.3x" with a plain letter `x` while the conclusion writes `6.3$\times$` and the evaluation uses `$\times$` throughout. Use `$\times$` in the abstract for both 6.3 and 1.1.
- `main.tex:375, :376` — two `\todo` macros survive inside the abstract itself. Strip before submission.
- `main.tex:373` — the abstract advertises lifting of "BLAS routines", but the body's lifting paragraph names reductions, scans, argmax and einsum (`canonicalization.tex:22-28`) and defers `syrk`, `syr2k` and `symm` to an appendix. Make abstract, introduction and `canonicalization.tex` list the same operator set, or drop the word.
- `main.tex:48` — class options are `sigconf, screen, review, anonymous` while `\setcopyright{none}` and placeholder `\acmISBN`/`\acmDOI` remain, and review builds print folios. Confirm against the venue's submission requirements.

#### Introduction and conclusion

- `introduction.tex:11-17` — Figure 1 is a stale PDF whose fourth panel still says MPR; the source overlays a white box with "CPF-PPG" at coordinates "measured from the rendered PDF". The patch renders correctly in the current build, so this is a maintenance note rather than a defect: regenerate `figs/ppg-types.pdf` with the current name, since the overlay will misalign at any other figure width.
- `introduction.tex:32` — the contributions item points at `\Cref{sec:agentic}`, which resolves to a `\label` inside a bold run-in paragraph of the Implementation section, so the cross-reference renders as a section number that is not the agentic material. Give the agentic material its own subsection or point at the evaluation subsection.
- `conclusion.tex:3` — both paragraphs carry unresolved `\todo`, there is no future-work statement, and the numbers are repeated from the abstract without interpretation.

#### Program model and formal appendix

- `ppg.tex:9` — `\mathcal{D}` denotes the iteration domain here but denotes the data influencing control flow at `deferred/the_parallelizability_queries.tex:4`, where `\mathcal{B}` is the iteration domain. Use `\mathcal{B}` here.
- `ppg.tex:24` — "Bernstein's conditions are a sufficient test for it on two statements": Bernstein's conditions are a sufficient test for safe reordering of two statements, not a test for semantic equivalence. Rewrite as "a sufficient test for two statements to be reorderable without changing the observable outputs."
- `ppg.tex:31` vs `appendix.tex:82` — Keller's Corollary 3.3 is stated as a one-way implication in one place and as a biconditional in the other. State it once, in the form the source gives.
- `appendix.tex:25` — `\Omega \subseteq V_D` makes observables reference nodes, but `appendix.tex:12` allows several reference nodes per container, so "their final values" is ambiguous. Define `\Omega` over containers, or say the observable is the last version of the container's chain.
- `appendix.tex:44` — subfigure labels are inconsistent with the master label (`fig:normal-ppg-example-*` and `fig:ppg-explicit` under `\label{fig:formal-ppg-example}`). Use one prefix.
- `appendix.tex:74` — `\label{sssec:convergence}` is attached to a `\subsection`, so the name and the level disagree and `\Cref` renders it as a subsection despite the `sssec` prefix used at `ppg.tex:31`.
- `appendix.tex:77` — "Nine passes iterate internally, under three stopping rules" is contradicted three sentences later by "Several single-transformation passes in the same list also sweep to a fixed point". Fold them into the count, or write "Nine composite passes".
- `appendix.tex:77` — "No global measure decreases across the list, since distribution raises the loop count, so the argument is per pass" is a non sequitur. Replace with "The list is finite and applied once, so termination reduces to termination of each pass."
- `appendix.tex:84` — "A loop whose outcome is unknown leaves local completeness undetermined at that loop" does not state the consequence for the graph. Add it: one unknown loop suffices to leave the artifact's local completeness undetermined, hence no maximality claim for the whole graph.
- `appendix_deferred.tex:4` — "Each subsection below expands a point the body states briefly" is false for `deferred/work_depth_and_optimality.tex`, whose body counterpart is inside a `\begin{comment}` block.

#### Specialization and schedule

- `specialization.tex:47` — "the seam of chunk c, which chunk c+1 may already have overwritten" is incomplete when K > C: the seam cells then span chunks c+1 through c+⌈K/C⌉. Say "which the following chunks may already have overwritten", or state K ≤ C explicitly.
- `specialization.tex:26` vs `deferred/the_chunked_antidependence_specialization.tex:21-24` — the chunked body is written with a per-iteration conditional in one figure and differently in the other. Use one spelling, or say the figures are the same rewrite and name the emitted form.
- `deferred/the_chunked_antidependence_specialization.tex:26` — the caption misidentifies which part of the chunk needs sequential execution.
- `deferred/the_antidependence_example_in_full.tex:36` — "The chunk count is the thread count, so T·K is no longer small relative to N" conflates two regimes. Separate the seam cost at small C from the ordering cost at large C, and note that the chunked form degenerates into the snapshot as C → 1.
- `schedule_detail.tex:42` — "The subsections below cover the passes that run outside the segments of their phase" does not match the subsections. Reword to say they cover the schedule decisions the four-phase drawing does not make obvious.
- `specialization.tex:4, :47` — `sfig:spec-input`, the panel holding the source anti-dependence kernel, is the only subfigure label in the document with zero incoming references: the prose cites the whole figure and then panels (b) and (c) directly, never the input the whole discussion is about. Add an explicit `\Cref{sfig:spec-input}` the first time the kernel is discussed.
- `deferred/offloading_heuristics_in_full.tex:8` — the Scalars rule is stated only for reads; it does not say where a scalar *written* by device code lives, which the pass-by-value convention cannot express.
- `deferred/implementation_rendering_detail.tex:4` — the rendered translation unit asserts non-aliasing with `restrict` while the paper checks lesser assumptions at run time.
- `deferred/early_specialization_sites.tex:8` — three target-dependent defaults are said to have a measured A/B that the paper never reports.
- `deferred/the_order_of_a_freed_level.tex:4` — the post-distribution loop-order claim rests on a single unmeasured anecdote.
- `implementation.tex:4` — no reproducibility data: no solver resource-budget value (the budget is referenced at `analysis.tex:85`, `deferred/solver_engineering.tex:8` and `deferred/complexity_and_tractability.tex:8` but never given), no tool versions, no per-kernel canonicalization time, no artifact availability statement.

#### Work, depth, optimality

- `deferred/work_depth_and_optimality.tex:53` — the display writes `(2 + \log M)` where the prose one line above writes `2 + \lceil \log_2 M \rceil`; both the ceiling and the base are dropped, and the bare `\log M` propagates into π_avg. Use one form, or state once that ceilings and the base-2 subscript are dropped asymptotically.
- `deferred/work_depth_and_optimality.tex:4` — "which is the speed-up an ideal machine could obtain by Brent's theorem" invokes Brent with no citation to Brent; the two attached citations are Blumofe/Leiserson and McCool. Cite Brent 1974 and say "average available parallelism, and an upper bound on the speed-up of any schedule".
- `deferred/work_depth_and_optimality.tex:8` — the caption says "A reduction-parallel Parallel Do-All Loop counts as a Reduce" while the table lists them as separate rows with different depth rules. Also add which row a *guarded* loop and an *unknown* loop take — presumably the Sequential Loop row, which is what the bound turns on.
- `deferred/work_depth_and_optimality.tex:40` — the heading references `ssec:walkthrough` (body) while the first sentence references `ssec:walkthrough-full` (deferred). Use the deferred one in both places, since that is where the intermediate programs the arithmetic depends on appear.
- `deferred/work_depth_and_optimality.tex:41` — the worked example substitutes an average row length where a maximum is required, and its trip counts are not parametric.
- `deferred/equivalence_and_essential_dependencies_in_full.tex:6` — the admissibility condition here is not the condition stated at `canonicalization.tex:18`. State it once and have `canonicalization.tex` cite it.
- `deferred/termination_maximality_and_uniqueness.tex:1` — the subsection is titled "Why the Distributing Passes Terminate" but labeled `ssec:termination-uniqueness` and cited for both termination and uniqueness. Retitle or split the label.
- `deferred/limitations_and_future_work_in_full.tex:6` — `seidel-2d` is offered as the illustration of the change-of-basis limitation, but `analysis.tex:18` is where the pipeline *successfully* skews `seidel-2d`. Name a nest whose skew is not on the fixed list — a 3-D in-place stencil — as the case actually lost.

#### Evaluation

- `evaluation.tex:19` — "the ratio of median run times against one fixed denominator" is backwards relative to the committed data: in `figs/llr40_compilers-kernels.csv` the fixed Numba time is the `numerator_ms` column. Write "t_Numba / t_arm".
- `evaluation.tex:19` — "The table beside each figure carries the raw median milliseconds" promises a table that does not exist. Add it or delete the sentence.
- `evaluation.tex:4` — "The evaluation asks four questions" while three have no data.
- `evaluation.tex:16` — no OS, compiler, Numba, DaCe, islpy or Z3 versions; no thread pinning or affinity; no NUMA configuration; no frequency or boost policy; no statement that the other three APUs on the node were idle.
- `evaluation.tex:25` vs `:37` — the figures paragraph says "shape names the model", the caption says "shape names the optimizer", and the compiler figure contains no models at all.
- `evaluation.tex:32` — kernels are named in prose in a way that does not match the artifact identifiers: "the segmented reduction over a ragged structure" is `segment_reduce_ragged` and "Diamond Fusion" is `fuse_diamond`. Use the corpus identifiers so the two papers' per-kernel figures can be cross-referenced.
- `evaluation.tex:46` — the auto-vectorization rate is not a valid proxy for how parallel the emitted loops are, especially with the cost model disabled.
- `evaluation.tex:58` — "Qwen3.8" and "Kimi-K2.7" do not correspond to released model identifiers and give no version, quantization, context window or sampling settings.
- `evaluation.tex:62` — the `figure*` graphics line is commented out, so the float typesets as a caption over blank space with a `\label` that `\Cref` at `:67` resolves to.
- `figs/llr40_compilers-summary.csv:2` — the DaCe summary row records `excluded` as "none" although `evaluation.tex:32` says Diamond Fusion is excluded and `fuse_diamond` is absent from the 39 DaCe rows. Record the exclusion so the artifact is self-describing.
- `discussion.tex:13` — "times each kernel once on one CPU" is the only measurement limitation admitted, and it appears after the three CPF limitations as an afterthought. Move it into the evaluation where the numbers are presented, and expand it to cover the single machine, the unstated problem sizes, and the four absent result sets.
- `deferred/analysis_of_npbench_problems.tex:16, :32` — kernel names do not match NPBench's: "azmint" (NPBench has `azimint_hist` and `azimint_naive`, and the table does not say which), "trisolve" (NPBench: `trisolv`), "heat3d"/"gram schmidt" versus the other table's spellings.
- `deferred/analysis_of_npbench_problems.tex:38` — the two sentences defining what the Irreducible and Reducible column groups mean are commented out, so the rendered caption never defines them.
- `deferred/analysis_of_npbench_problems.tex:43` — the SMT table reports solver times on an undisclosed kernel subset, with no machine, solver version or budget value.
- `deferred/evaluation_against_for_realworld_scientific_workloads.tex:11` — the two deferred tables classify `spmv` and `gram_schmidt` inconsistently and the manuscript does not reconcile them.
- `deferred/evaluation_against_for_realworld_scientific_workloads.tex:62` — the caption of `fig:dace-fail` argues the nest's parallelism in prose rather than by the paper's own SMT query. State the query outcome and say how many of the 6 share this structure.
- `deferred/evaluation_against_for_realworld_scientific_workloads.tex:69` — the solver-portfolio claim is supported by no data: no timeout, no counts, no baseline configuration.

#### Related work and bibliography

- `references.bib` — a 1.07 MB, 11,730-line Zotero export with 771 entries of which 87 are cited; 684 entries are dead weight, including HLS, FPGA and biology records. Export a cited-only `.bib` for submission.
- `main.blg:12` — BibTeX reports 16 warnings on the current build (missing publishers, addresses and page numbers across seven cited entries). The ACM style renders those with visible gaps. Clear all 16.
- `references.bib:1621` — `conway_unpredictable_1972` is declared `@article` but its `journal` field holds a conference-proceedings title. Change to `@inproceedings` with `booktitle` and publisher, or cite the halting-problem result directly.
- `references.bib:7253` — `ben-nun_stateful_2020` carries `year = {2019}` and `series = {SC '19}`; the SDFG paper is SC'19. Rename the key.
- `references.bib:425` — `khaldi_spire_2013` is cited only by a HAL deposit URL, with no publisher and no pages.
- `references.bib:106` — `pop_graphite_2006` gives a live GCC wiki page as the locator for a GCC Developers' Summit paper. Cite the proceedings and move the wiki link to a `note`.
- `references.bib:1275` — `banerjee_dependence_1988` sets both `author` and `editor`; BibTeX warns. Drop the `editor`.
- `references.bib:4082` — `su_parallel-semantics_2026` has no publisher and no address, and the one-clause characterization attached to it at `related_work.tex:7` should be verified against the published paper.
- `related_work.tex:25` vs `microbenchmarks.tex:6` vs `deferred/solver_engineering.tex` — the encoding of index and guard arrays is described three different ways (read-only SMT arrays / uninterpreted functions / both). Use one phrasing in the body.
- `related_work.tex:22` — "as loop versioning does" attaches a named classical technique to no citation, in the one sentence describing the paper's guarded-loop mechanism.
- `microbenchmarks.tex:8` — a `\warn{TODO: ...}` block renders in the compiled appendix.

#### Analysis, queries and lifting rules

- `analysis.tex:16` vs `deferred/the_parallelizability_queries.tex:29` — level two's sequentiality notion uses the full dependence relation ("A loop whose relation contains every pair of adjacent iterations is proven sequential") while Φ_FS is restricted to RAW. State the restriction at level two too, or say explicitly that level two's criterion is stronger and why that is sound.
- `analysis.tex:18` — "A candidate skew T is legal when the first component of Td is strictly positive for every distance vector d" states a sufficient condition as the legality criterion; legality is lexicographic positivity, and a strictly positive first component is what makes the inner loop parallel. Separate the two, and state the unimodularity requirement on the candidate.
- `analysis.tex:18` — "(`\Cref{sec:discussion}`)" for the fixed skew list resolves to the Limitations section, which does not contain the list. Point at `deferred/when_wavefront_skewing_declines.tex` and put the list there.
- `analysis.tex:85` — "which is satisfiable if and only if *inc* = 0" is false when the loop range has fewer than two iterations, since the query requires j ≠ k both in [0,N). Write "satisfiable exactly when *inc* = 0 and the range holds at least two iterations".
- `ppg.tex:24` — "A loop is fully sequential **only when** loop-carried read-after-write dependences join every adjacent pair" states a necessary condition, while `analysis.tex:89` and `deferred/why_irreducibility_needs_minimality.tex` use it as a definition. Use "if and only if", or say which direction the pipeline relies on where.
- `microbenchmarks.tex:4` — "over all valid iteration spaces" is the load-bearing quantifier of the appendix, and "valid" is never defined. Define the range of the ∀ℬ quantifier, and note that Case 2's refutation needs |ℬ| ≥ 3.
- `microbenchmarks.tex:12` — Case 1's listing is a reduced form of TSVC `s258`, which also carries a third statement over `aa`. Since line 6 leans on the kernels being "the same published kernels", show the full kernel or state which statements were removed and why the removal does not change the dependence structure.
- `microbenchmarks.tex:59-60` — "Z3, with non-linear integer arithmetic and uninterpreted functions, returns UNSAT" is followed by "no non-linear reasoning is required". Say that the query is posed in NIA but discharged by congruence alone, and report the theory Z3 actually used.
- `deferred/the_semantic_lifting_rules.tex:32` — "with + as the combining operator for both + and −" is ambiguous: for ⊕ = − the summands must be negated, or the final combine must subtract. Write the target form explicitly.
- `deferred/solver_engineering.tex:6` — "the SIV test for subscripts affine in one index (which also shows a write injective)" is false for the class as stated: `a[0*i+5]` is affine in one index and is not injective. Write "a write whose index has a nonzero constant coefficient on the loop variable".
- `deferred/solver_engineering.tex:8` — the four level-three checks listed do not line up one-to-one with the formulas stated elsewhere. Give one table mapping each stated formula to the implemented check that discharges it.
- `deferred/complexity_and_tractability.tex:8` — one citation carries three distinct claims (NP-completeness of quantifier-free LIA, the doubly exponential lower bound for Presburger with quantifier alternation, and undecidability of NIA); the source supports only the third. Cite the NP-completeness result and Fischer–Rabin separately.

#### Cross-file and LaTeX hygiene

- `ppg.tex:33-66` — a 34-line `\begin{comment}` block holds a superseded "Work, Depth, and Average Parallelism" subsection, including `\label{ssec:work-depth}`, that diverges from the live appendix version. Delete it (see E.5).
- **Duplicate `\label` pairs on one sectioning command** occur in seven places: `discussion.tex:2-3` (`sec:discussion`, `sec:limits`), `ppg.tex:21-22`, `canonicalization.tex:2-3`, `analysis.tex:2-3`, `implementation.tex:8`, and two more. Keep one label per target; a `\Cref` to the second of a pair silently resolves to the same number, which hides the broken intent.
- **29 labels are defined and never referenced**, including every evaluation subsection (`ssec:methodology`, `ssec:speedup`, `ssec:autovec`, `ssec:rate`, `ssec:e4`), every microbenchmark case (`ssec:case1`–`4`), and `ssec:npbench`. `fig:seidel` and `fig:antidep` are floats no text points to — those two are worth fixing first, since a reader has no textual route to either figure.
- `canonicalization.tex:19` — "`\Cref{fig:admission}` shows two normalization steps" sends the reader from §3 to a figure in the deferred appendix, so the body's only concrete normalization example is not in the body. Move the figure or replace the sentence with an inline example.
- `specialization.tex:20` vs `deferred/the_chunked_antidependence_specialization.tex` — the body listing (one loop with a conditional read) and the appendix listing for the same rewrite are different programs. Show one form in both places, or add a sentence saying the appendix gives the unconditional variant of the same schedule.
- `discussion.tex:5` — "CPF has three limitations" is followed at line 13 by "The measurements have a fourth limit of their own". Say "three limitations of the form and one of the measurements", or fold the measurement limit into the list.
- `main.tex:65, :74, :285ff` — placeholder metadata: `\acmDOI{XXXXXXX.XXXXXXX}`, `\acmISBN{000-0-0000-0000-0/00/00}`, and `\orcid{0000-0000-0000-0000}` for eight of the nine authors. Harmless under the anonymous option, but the ORCIDs are real metadata fields; add them to a camera-ready checklist.
- `lststyle.tex:2, :11, :12, :18` and `palette.tex:2` — British spellings ("Colours", "coloured", "colour") in source comments, against consistently American rendered text.
- `appendix.tex:77` — the termination argument rests partly on "perfect-loop-nesting runs at most eight, a safety cap with no proven depth behind it". This is honest, and a reviewer will immediately ask whether the cap was ever hit on the corpus. Report that count; if it is zero, say so, because that answers the question at no cost.

---

### 5. Questions for the authors

Answers to these would change this review's recommendation more than anything else in it.

1. **Was Numba invoked with `parallel=True`?** Every number in the paper is a ratio against it, and the two answers give the paper two different meanings (F.2).
2. **What does "verified answer" mean?** Reference, norm, tolerance, problem size, and how a reassociated reduction is accepted (F.3, B.4, C.10).
3. **How were the 40 kernels selected from 250?** And what is the geometric mean on the 26 public TSVC-2 kernels versus the 14 authored ones, reported separately (F.6)?
4. **What is "Diamond Fusion", and how exactly does DaCe fail on it** (F.14)?
5. **Do the reported CPF times include the guarded-loop entry checks?** How many of the 40 kernels are guarded, and where is each check placed (D.5)?
6. **Were the fork/join thresholds calibrated on any of the 40 evaluated kernels** (D.7)?
7. **How many of the 40 kernels acquired a program-entry trap, and under which predicates** (B.3, D.3, D.4, C.10)?
8. **Is nonnegativity asserted to isl and Z3, or only checked at entry?** If asserted, how many loops are proven parallel only under it (D.4)?
9. **What is the fixed list of 2-D skews?** It is never enumerated, so level two cannot be reproduced (C.8).
10. **What fraction of dependence queries return unknown**, on what corpus, at what budget (C.11)?
11. **Does the scan lifting rule accept σ > 1 in the shipped implementation**, and if so, was any evaluated kernel lowered through it (C.3)?
12. **Which of `ppg.tex:57` and `deferred/work_depth_and_optimality.tex:35` is the intended theorem**, and is D(g\*) claimed as an upper or a lower bound (E.5)?
13. **Given the companion submission's null result, what claim about agentic optimizers does this paper intend to make** (A.1, A.2, H.1, H.2)?

---

### 6. What must be fixed before this can be submitted

In priority order. Items 1–5 are blocking; 6–9 are required for the paper to survive review once it is read.

1. **Discharge or delete every `\todo` and `\warn`**, starting with the two inside the abstract, and delete the empty `figure*` at `evaluation.tex:60-65`. The full set: `main.tex:375, :376`; `evaluation.tex:10, :16, :41, :47, :53, :67`; `conclusion.tex:5`; `microbenchmarks.tex:8`; `deferred/dependences_in_the_value_domain.tex:14`; `deferred/the_antidependence_example_in_full.tex:40`; `deferred/load_imbalance_in_full.tex:8`; `deferred/other_recorded_alternatives.tex:6`.
2. **Resolve the agentic claim.** Either the corrected waves land and the numbers go in with the contaminated-control history disclosed, or the title, abstract item 2, contributions item 4 and the conclusion sentence all come out. Cite the companion submission either way.
3. **Fix the scan lifting rule** (C.3). This is the one finding in the review that is a miscompilation rather than a presentation or evidence problem, and it should be checked against the implementation before anything else on this list.
4. **Re-run the compiler sweep with repetitions**, fresh inputs, stated warm-up and pinning, per-kernel dispersion, and a stated equivalence band used consistently in the text, the figure and the summary CSV.
5. **Specify the Numba denominator and the correctness criterion**, and hold every arm to one declared floating-point contract or report both.
6. **Repair the formal core toward the appendix's honesty**: the minimality clause's antecedent and scope (B.1), the termination claim (B.2), the equivalence relation under reassociation and traps (B.3, B.4), the sequentiality query's quantifier order and what its refutation licenses (C.1, C.2), and the optimality bound — which should either be dropped or restated relative to the fixed schedule with the fixed-skew limitation cited at the point of claim (E.1–E.5). Restore a compiling definition of work and depth to the body, or remove the claim (E.8).
7. **Fix the positioning**: cite Allen–Kennedy, Feautrier and Lim–Lam and re-scope the "no end state" claim; cite Mohammadi et al. 2019 and state level three's delta; replace the two-way taxonomy at `related_work.tex:22` with a three-way one citing Rus et al., Oancea–Rauchwerger and LRPD; add an agentic-optimization block (G.1–G.6).
8. **Add at least one autoparallelizing or polyhedral baseline** on the TSVC subset, discharging the `microbenchmarks.tex:8` TODO, and add the ablation ladder (F.10, G.2, C.7).
9. **State the selection rule for the 40 kernels and break out the authored subset** (F.6).

None of this requires a new idea. Most of it is measurement the group has already built the harness for — the companion submission runs the autoparallelized baselines, the repetition protocol and the rank test on the same roster.

---

### 7. How this review was produced

Every quoted line was read in `~/Work/mpr-paper` at `1e6759f`, including the `deferred/` appendix set, and every cross-paper claim was checked against `~/Work/agentbench-paper` at `cd9472c`. The reported statistics were recomputed independently from `figs/llr40_compilers-kernels.csv` and `figs/llr40_compilers-summary.csv`; where this review gives a number the manuscript does not (the paired 5.635×, the TSVC-only 5.256× and authored-kernel 8.698× splits, the win/loss counts under a ±1% band, the effect of dropping DaCe's outliers), it came from that recomputation and can be reproduced from the committed data. Cross-reference and label claims were checked against `main.aux` and a full audit of every `\label` against every `\Cref`/`\ref` in the tree.
