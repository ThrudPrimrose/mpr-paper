# DaCe backlog owed by the CPF paper

The paper describes the ideal pipeline. Each item below is text the paper states that DaCe does not
yet do. Implement after the arXiv submission. Checked against dace extended 86603bc83 (2026-09-16).

## Reorder

1. **Level order: subscript tests, isl, SMT.** Paper Sec 4 order. Today `WavefrontSkew` runs in the
   `loop_fuse` segment (`canonicalize/pipeline.py` ~1567), after `ParallelizeLoops` at ~1413 and
   ~1480, and a further `ParallelizeLoops` harvests the skewed axis. The appendix schedule is written
   in the ideal order without entry numbers, so DaCe must move the skew (and its exact affine test)
   ahead of the SMT derivation.
2. **Level one as its own level.** Paper: subscript tests run before isl and SMT as a separate level.
   Today the affine subset checks run inside `LoopToMap.can_be_applied` before the Z3 fallback.
3. **Canonicalization reads no target.** Paper: every target-dependent site is a specialization
   step. Today the canonicalize pipeline reads the target at eight points (paper appendix "early
   specialization sites"), and `WavefrontSkew(target=target)` tiles the skewed nest per target. Move
   the sites to CPU/GPU specialization; the skew in derivation stays untiled.
4. **No lowering after normalization.** Paper: only normalization turns Parallel Do-All Loops into
   Sequential Loops. Today `ReconstructWavefrontNest` (`loop_fuse` segment, after derivation) drives
   `MapToForLoop` on already-derived maps to rebuild a skewable nest. With the skew at level two this
   rebuild must happen before the nest's maps are derived.

## Implement

5. **Level two: exact affine dependence test with isl.** Paper: level two computes the dependence
   relation of an affine nest exactly (empty: parallel; every adjacent pair: proven sequential), then
   tries skews when every loop carries. Today isl is used only for skew legality and skewed bounds
   (`canonicalize/wavefront_polyhedron.py`, `wavefront_skew.py`); plain affine parallelism is decided
   by the LoopToMap subset classifier + Z3.
6. **Sequentiality query Phi_FS and loop outcomes.** Paper: a separate query certifies that a carried
   dependence joins every adjacent pair of iterations; every loop records one of parallel,
   reduction-parallel, guarded, proven sequential, unknown (budget exhausted or outside the ACD).
   Today `analysis/smt_dependence.py` has no adjacent-pair query and no outcome is recorded on loops.
7. **Fig 4b, TSVC s171.** Paper: the guard `inc != 0` comes from a Z3 injectivity proof and the
   `inc == 0` arm is a `@reduce(+, a[0])`. Today `parallelize_under_constraint.py` derives the guard
   from the symbolic coefficient (no Z3) and keeps the else arm as the SEQUENTIAL loop.
8. **Guarded min/max scan identity.** Paper assumes the correct identity (+inf / -inf); the guarded
   path used 0.0 (`loop_to_scan.py`).
9. **Stride in reduction paths.** Interstate and conditional reduction lifts must honor a non-unit
   stride (`canonicalize/loop_to_conditional_reduce.py` and the interstate reduction path).
10. **symm checked symbolically.** Map-form `symm` lift checked shape only; paper says the lift is
   checked symbolically (`canonicalize/loop_to_symmetrize.py`).
11. **ChunkAntiDependence general offset K.** Paper Sec 5 figure shows read-ahead offset K; shipped
    `cpu_specialization/chunk_anti_dependence.py` handles offset 1 only.

## Future work named in the paper (not owed for arXiv)

12. Lifting side conditions decided by the solver instead of SymPy simplification (Sec 3).
13. Value-domain dependence analysis consulted by a transformation (appendix TODO, crc16).
