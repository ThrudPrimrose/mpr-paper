#!/usr/bin/env bash
# Build the arXiv upload package.
#
# Builds the named arXiv configuration (\def\arxivbuild{}), collects exactly the files that
# build read, adds main.bbl because arXiv runs no BibTeX, and test-compiles the
# package on its own with pdflatex alone -- no BibTeX, no shell escape.
#
# Result: build/arxiv/ and build/mpr-arxiv.tar.gz
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
src="$here/ics25template"
out="$here/build/arxiv"
tarball="$here/build/mpr-arxiv.tar.gz"

echo "== building $src (arXiv configuration) =="
cd "$src"
latexmk -pdf -interaction=nonstopmode -pdflatex='pdflatex %O "\def\arxivbuild{}\input{%S}"' main.tex >/dev/null

if [ ! -s main.bbl ]; then
  echo "main.bbl is missing or empty; arXiv would produce a reference-free PDF." >&2
  exit 1
fi

echo "== collecting the files the build read =="
rm -rf "$out"
mkdir -p "$out"

# main.fls lists every file pdflatex opened. Keep the ones inside the source
# tree, drop the generated ones: arXiv regenerates those itself.
python3 - "$src" "$out" <<'PY'
import os, shutil, sys

src, out = sys.argv[1], sys.argv[2]
skip_ext = {".aux", ".log", ".out", ".fls", ".fdb_latexmk", ".pdf_tex",
            ".blg", ".toc", ".lof", ".lot", ".synctex", ".gz", ".xcp"}
keep_generated = {"main.bbl"}

wanted = set()
for line in open(os.path.join(src, "main.fls")):
    if not line.startswith("INPUT "):
        continue
    path = line[6:].strip()
    full = os.path.realpath(os.path.join(src, path))
    if not full.startswith(os.path.realpath(src) + os.sep):
        continue                      # a TeX Live file; arXiv has its own
    rel = os.path.relpath(full, src)
    if rel == "main.pdf":
        continue                      # the output, not an input
    if os.path.splitext(rel)[1] in skip_ext and rel not in keep_generated:
        continue
    if os.path.isfile(full):
        wanted.add(rel)

wanted.add("main.bbl")

for rel in sorted(wanted):
    dst = os.path.join(out, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(os.path.join(src, rel), dst)
    print(f"  {rel}")
PY

# The package's main.tex selects the named arXiv build itself: arXiv runs plain pdflatex.
sed -i '1i \\def\\arxivbuild{}' "$out/main.tex"

echo "== test-compiling the package with pdflatex alone =="
test_dir="$(mktemp -d)"
trap 'rm -rf "$test_dir"' EXIT
cp -r "$out/." "$test_dir/"
cd "$test_dir"
for _ in 1 2 3; do
  pdflatex -interaction=nonstopmode -no-shell-escape main.tex >/dev/null || true
done

if [ ! -s main.pdf ]; then
  echo "the package does not compile on its own" >&2
  exit 1
fi
if grep -q "Reference .* undefined" main.log; then
  echo "the package compiles with undefined references" >&2
  grep -m5 "Reference .* undefined" main.log >&2
  exit 1
fi
if grep -q "Citation .* undefined" main.log; then
  echo "the package compiles with undefined citations: main.bbl is stale" >&2
  exit 1
fi

pages="$(pdfinfo main.pdf | awk '/^Pages/ {print $2}')"
cd "$src"

echo "== packing =="
tar czf "$tarball" -C "$out" .

echo
echo "package : $out"
echo "tarball : $tarball ($(du -h "$tarball" | cut -f1))"
echo "pages   : $pages"
echo "files   : $(find "$out" -type f | wc -l)"
