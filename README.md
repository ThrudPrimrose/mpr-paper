<!-- Copyright 2026 ETH Zurich and the CPF authors. -->

# Canonical Parallel Form paper

LaTeX sources for **The Canonical Parallel Form: High-Level Parallel Canonicalization for Compilers and Coding Agents**,
an ICS '27 submission. The paper uses ACM `acmart` in `sigconf` format. The default build, which Overleaf also produces,
is the named arXiv version with the proof appendix after the references. The review build is anonymous, has an 11-page
body limit plus references, and excludes the proof appendix.

## Build

```sh
make -C ics25template          # named arXiv version, including appendices (default)
make -C ics25template submission  # anonymous ICS submission
make -C ics25template draft    # working draft with visible notes
make -C ics25template arxiv    # arXiv source package
```

The Makefile runs BibTeX and enough LaTeX passes to settle references. Its `figs` target renders editable SVG diagrams
to PDF with `rsvg-convert`.

## Layout

| Path | Contents |
| --- | --- |
| `ics25template/main.tex` | Document setup, abstract, metadata, and section inputs |
| `ics25template/*.tex` | Body sections and the arXiv-only proof appendix |
| `ics25template/references.bib` | References, including uncited entries reserved for future revisions |
| `ics25template/figs/` | Figure sources and generated figures |
| `scripts/make_arxiv.sh` | ArXiv packaging script |

The parent CPF workspace contains the experiment specifications, scripts, numerical results, and figure-generation
tools. Paper measurements come from files under that workspace's `results/` directory; unmeasured values remain explicit
`\pending{...}` placeholders in the LaTeX source. See `../EXPERIMENT.md` for the experiment-to-paper mapping and
`../paper-tools/` for figure scripts.

CPF is a target-neutral program state that carries recorded array facts and per-loop analysis outcomes through compiler
specialization and standalone source lowering. Solver checks run during canonicalization. The emitted evidence consists
of guards, conflict witnesses, and structured analysis summaries, not independently checked proof certificates.
