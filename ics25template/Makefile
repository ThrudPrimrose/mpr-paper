# Copyright 2026 ETH Zurich and the CPF authors.
SOURCES	= \
	main.tex

# pdflatex needs -interaction=nonstopmode so a bad run reports and exits instead
# of stopping at a `?' prompt.
LATEX = pdflatex -shell-escape -interaction=nonstopmode

.PHONY: default all submission named draft arxiv quick rebuild refs clean constants

# Default is the ICS '27 submission: anonymous review format for double-blind review, venue
# metadata, no appendices. Bibtex plus enough passes to settle references.
default: all

all:
	$(LATEX) main
	bibtex main
	$(LATEX) main
	$(LATEX) main

# The named arXiv version: authors, no ICS or ACM metadata, appendices included.
named:
	$(LATEX) "\def\arxivbuild{}\input{main}"
	bibtex main
	$(LATEX) "\def\arxivbuild{}\input{main}"
	$(LATEX) "\def\arxivbuild{}\input{main}"

# The ICS '27 submission: anonymous review format, venue metadata, no appendices.
submission:
	$(LATEX) "\def\icssubmission{}\input{main}"
	bibtex main
	$(LATEX) "\def\icssubmission{}\input{main}"
	$(LATEX) "\def\icssubmission{}\input{main}"

# The working draft: red \todo notes and \rerun values.
draft:
	$(LATEX) "\def\draftbuild{}\input{main}"

# The arXiv upload package: build/arxiv/ plus build/mpr-arxiv.tar.gz.
arxiv:
	../scripts/make_arxiv.sh

# One pass, for iterating on text when references have not moved.
quick:
	$(LATEX) main

rebuild: clean all

# constants.tex from the bench manifests and results/ (paper-tools/gen_constants.py). Other inputs, e.g.
# make constants CONSTANTS_ARGS="--ablation ../../results/e4-ablation-v3 --bench-rev fig6-v3"
constants:
	$(abspath ../../.venv/bin/python) ../../paper-tools/gen_constants.py $(CONSTANTS_ARGS)

refs:
	bibtex main

clean:
	-rm -rf main.aux main.bbl main.blg main.dvi main.log main.pdf main.ps *~ _minted
