SOURCES	= \
	main.tex

# pdflatex needs -interaction=nonstopmode so a bad run reports and exits instead
# of stopping at a `?' prompt.
LATEX = pdflatex -shell-escape -interaction=nonstopmode

.PHONY: default all quick rebuild refs palette colourcheck clean

# Default is the complete build: bibtex plus enough passes to settle references.
default: all

all: palette
	$(LATEX) main
	bibtex main
	$(LATEX) main
	$(LATEX) main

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
