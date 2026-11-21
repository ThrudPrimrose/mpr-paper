# Two kernels, end to end

> **Note (2026-11-20):** This walkthrough was written against an earlier 3-stage MPR draft (`figs/phases.tex`,
> `ssec:par-framework`, `ssec:distribution-smt`). The current ICS '27 CPF paper (`ics25template/canonicalization.tex`,
> `ics25template/specialization.tex`) organizes canonicalization into **four stages** (`normalize_statements`,
> `lift_semantics`, `derive_parallelism`, `recompose`) followed by target specialization (`finalize_for_target`) and
> standalone rendering (`dace/codegen/cpf.py`). The two code examples below remain conceptually accurate for
> anti-dependence lowering (`BreakAntiDependence` + CPU `chunk_anti_dependence`) and loop distribution + stride
> permutation (`DistributeProducerConsumerLoop` + `LoopStridePermutation`).

Both examples below illustrate real passes in `dace/transformation/passes/canonicalize/pipeline.py`:

The three entry points:

```python
canonicalize(sdfg, target='cpu')        # stages 1 and 2, device-neutral
finalize_for_target(sdfg, target='cpu') # stage 3
render(sdfg, language='c++')            # standalone translation unit
```

---

## Example A: a hand-unrolled anti-dependence

TSVC `s121` shape, written out by hand the way a tuned source has it.

### Input

```c
// unrolled by 4. The rolled body carries a write-after-read on a[].
for (int i = 0; i < N - 4; i += 4) {
    a[i]   = a[i+1] + b[i];
    a[i+1] = a[i+2] + b[i+1];
    a[i+2] = a[i+3] + b[i+2];
    a[i+3] = a[i+4] + b[i+3];
}
```

Nothing here is analyzable. The trip count is `N/4`, the four statements are
four unrelated writes as far as a dependence test is concerned, and no loop in
the source corresponds to a loop in the algorithm.

### Stage 1, `reroll` -- RerollUnrolledLoops

```c
for (int i = 0; i < N - 1; i++)
    a[i] = a[i+1] + b[i];
```

The dependence is now visible and it is the only one: iteration `i` reads
`a[i+1]`, iteration `i+1` overwrites it. Write-after-read, distance 1, no value
flows.

This is the ordering constraint of `ssec:par-framework`: rerolling is not an
optimization, it is what puts the access functions in terms of the iteration
variable so a query about the loop has an answer.

### Stage 2 (i), recognition -- declines

No idiom. It is not a reduction, a scan, a compaction or a contraction. The nest
descends.

### Stage 2 (ii), exact integer sets -- not consulted

The integer-set layer is asked emptiness and projection questions on behalf of
wavefront skewing. There is no skew candidate here -- a one-dimensional nest has
no anti-diagonal -- so the layer is never entered.

### Stage 2 (iii), dependence -- settled before the solver

The escalation inside the check runs cheapest-first. The affine write matcher
sees `a[i]` written and `a[i+1]` read, the per-dimension disjointness test gives
the constant offset `+1`, and the classifying query returns *write-after-read,
no read-after-write*. That is a rename, not a recurrence, and the solver is never
reached.

### Stage 2, `break_antidep` -- BreakAntiDependence

```c
// snapshot of the window the loop reads
for (int i = 0; i < N - 1; i++) snap[i] = a[i+1];

for (int i = 0; i < N - 1; i++)
    a[i] = snap[i] + b[i];      // reads a distinct, read-only array
```

Reads now come from `snap` and writes go to disjoint elements of `a`, so the
carried constraint is gone. This costs a full copy of the read window and buys
unconditional parallelism; the pass takes it because the canonical form prefers
the parallel form, and cost is the tuner's call.

### Stage 2, `parallelize` -- LoopToMap

```c
parallel for (i = 0 .. N-2)
    a[i] = snap[i] + b[i];
```

Canonical parallel form. No thread count, no memory space, no schedule named.
The construct carries what stage 3 needs to reconsider it:

```
anti-dependence on a broken by snapshotting the read window.
Alternative: buffer only the seam between chunks.
CPU: the seam buffer is worth trying -- the full copy is the expensive half here.
GPU: the snapshot is usually the cheaper of the two; a seam costs synchronization.
Both are correct. Measure before choosing.
```

### Stage 3, CPU

The chunk count is the core count, so the per-chunk ordering is ordering within
one thread's own work. The seam buffer is `P` elements against `N`, and the full
copy is bandwidth the loop would not otherwise have spent -- the alternative is
the one to measure.

```c
// the seam is captured before any chunk writes -- one element per chunk,
// not the window
double seam[P];
for (int c = 0; c < P; c++) seam[c] = a[(c+1) * (N-1) / P];

#pragma omp parallel for
for (int c = 0; c < P; c++) {
    const int lo = c * (N-1) / P, hi = (c+1) * (N-1) / P;
    for (int i = lo; i < hi - 1; i++) a[i] = a[i+1] + b[i];
    if (hi > lo) a[hi-1] = seam[c] + b[hi-1];
}
```

### Stage 3, GPU

The chunk count is the thread count and the per-chunk ordering becomes a
synchronization, while the snapshot is a coalesced copy on a machine built for
it. The device keeps the canonical form.

```c
// kernel 1: snap[i] = a[i+1]   -- coalesced, one wave
// kernel 2: a[i] = snap[i] + b[i]
```

Same constraint, two answers, and no property of the program picks the winner.

---

## Example B: distributing the outer loop, then permuting

TSVC `s2233`. The user-visible shape is `for i { for j; for k }`, where the two
inner nests disagree about what `i` is.

### Input

```c
for (int i = 1; i < N; i++) {
    for (int j = 1; j < N; j++)
        aa[j][i] = aa[j-1][i] + cc[j][i];   // carried by j, free in i
    for (int k = 1; k < N; k++)
        bb[i][k] = bb[i-1][k] + cc[i][k];   // carried by i, free in k
}
```

Everything is sequential. `i` is free for the first inner nest and carried by
the second, so it is sequential for both. `j` carries a recurrence. `k` is free
but sits under a sequential `i`. Three loops, no parallelism, and the fusion is
the only reason.

### Stage 1, `distribute` -- DistributeProducerConsumerLoop

The split is executed here; its legality condition is the statement-graph query
of `ssec:distribution-smt`. The units are the immediate children of the imperfect nest -- whole inner loops,
not statements -- and a nest's accesses are its statements' accesses with the
inner dimensions projected away:

```
nest_j  writes aa, reads aa, cc
nest_k  writes bb, reads bb, cc
```

`aa` and `bb` are distinct containers and `cc` is read-only, so no edge exists in
either direction. The quotient is two components with no cycle, and the split is
legal.

```c
for (int i = 1; i < N; i++)
    for (int j = 1; j < N; j++)
        aa[j][i] = aa[j-1][i] + cc[j][i];

for (int i = 1; i < N; i++)
    for (int k = 1; k < N; k++)
        bb[i][k] = bb[i-1][k] + cc[i][k];
```

The split is applied because it is legal, not because it gains something -- a
gate here would be evaluated against the parallelism visible at the time, and
that is the order-dependence the fixed schedule removes.

### Stage 1, `loop_stride_permutation` -- LoopStridePermutation

The first nest now has a free `i` outside a carried `j`, and `aa[j][i]` makes
`i` the unit-stride axis. The parallel axis is the strided one where it stands.

`i` carries nothing at its own level, so it may be swapped with the loop directly
inside it -- and the DOALL judgement is taken before the bubble, at `i`'s
original position, because "parallel once innermost" is strictly weaker and does
not imply the swap was legal.

```c
for (int j = 1; j < N; j++)              // carried, outermost, sequential
    for (int i = 1; i < N; i++)          // free, innermost, unit-stride
        aa[j][i] = aa[j-1][i] + cc[j][i];

for (int i = 1; i < N; i++)              // carried, already outermost
    for (int k = 1; k < N; k++)          // free, already innermost, unit-stride
        bb[i][k] = bb[i-1][k] + cc[i][k];
```

The second nest is already in that shape and the pass leaves it alone.

### Stage 2 (i)/(iii), classification

Recognition declines both -- neither inner body is a named operator. The
dependence level then settles each inner loop on its own: `i` in the first nest
and `k` in the second are free, and both become maps.

```c
for j = 1 .. N-1:  parallel for i = 1 .. N-1:  aa[j][i] = aa[j-1][i] + cc[j][i]
for i = 1 .. N-1:  parallel for k = 1 .. N-1:  bb[i][k] = bb[i-1][k] + cc[i][k]
```

Canonical parallel form: one parallel level per nest where the input had none,
and each parallel level is the contiguous one. Both remaining sequential loops
carry the verdict *proven carried* with the level that returned it.

### Stage 3, CPU

Carried index outermost and sequential, free index innermost and parallel, so
each parallel iteration walks the array along its contiguous axis.

```c
for (int j = 1; j < N; j++) {
    #pragma omp parallel for simd
    for (int i = 1; i < N; i++) aa[j][i] = aa[j-1][i] + cc[j][i];
}
```

Two passes over `aa` and `bb` instead of one over both, and every pass
vectorizes. The extra traffic is what fusion is for, and it does not apply here:
fusing the two nests back would reintroduce the constraint the split removed.

### Stage 3, GPU

The device wants the opposite assignment of the same two labels. The free index
is the grid, so consecutive threads touch consecutive elements, and the carried
index runs sequentially *inside* each thread -- the nest becomes a block-strided
recurrence.

```c
// grid over i; each thread walks j sequentially
int i = blockIdx.x * blockDim.x + threadIdx.x + 1;
if (i < N) for (int j = 1; j < N; j++) aa[j][i] = aa[j-1][i] + cc[j][i];
```

Both are legal, both compute the same values, and only the memory system
separates them. That is why the level assignment is stage three's decision and
not the canonical form's.
