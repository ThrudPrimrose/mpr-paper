SOURCES	= \
	main.tex

# pdflatex needs -interaction=nonstopmode so a bad run reports and exits instead
# of stopping at a `?' prompt.
LATEX = pdflatex -shell-escape -interaction=nonstopmode

.PHONY: default all submission named draft arxiv quick rebuild refs palette figs colourcheck clean

# Default is the ICS '27 submission: anonymous review format for double-blind review, venue
# metadata, no appendices. Bibtex plus enough passes to settle references.
default: all

all: palette figs
	$(LATEX) main
	bibtex main
	$(LATEX) main
	$(LATEX) main

# The named arXiv version: authors, no ICS or ACM metadata, appendices included.
named: palette figs
	$(LATEX) "\def\arxivbuild{}\input{main}"
	bibtex main
	$(LATEX) "\def\arxivbuild{}\input{main}"
	$(LATEX) "\def\arxivbuild{}\input{main}"

# The ICS '27 submission: anonymous review format, venue metadata, no appendices.
submission: palette figs
	$(LATEX) "\def\icssubmission{}\input{main}"
	bibtex main
	$(LATEX) "\def\icssubmission{}\input{main}"
	$(LATEX) "\def\icssubmission{}\input{main}"

# The working draft: red \todo notes and \rerun values.
draft: palette figs
	$(LATEX) "\def\draftbuild{}\input{main}"

# Editable XML (SVG) diagrams rendered to vector PDF.
figs: figs/cpf-two-consumers.pdf

figs/cpf-two-consumers.pdf: figs/cpf-two-consumers.svg
	rsvg-convert -f pdf -o $@ $<

# The arXiv upload package: build/arxiv/ plus build/mpr-arxiv.tar.gz.
arxiv:
	../scripts/make_arxiv.sh

# One pass, for iterating on text when references have not moved.
quick: palette
	$(LATEX) main

rebuild: clean all

# Every colour name the paper and its figures use is registered in palette.yaml.
palette: palette.tex

palette.tex: palette.yaml figs/mkpalette.py
	python3 figs/mkpalette.py

# Report colour names nothing registers, and definitions that escaped the registry.
colourcheck:
	python3 figs/mkpalette.py --check

refs:
	bibtex main

clean:
	-rm -rf main.aux main.bbl main.blg main.dvi main.log main.pdf main.ps *~ _minted
