"""Draw figs/cpf-pipeline.svg (Fig. 4): the canonicalization pipeline on the running example, with live text.

Run from ics25template/: ``python3 figs/draw_pipeline.py && rsvg-convert -f pdf -o figs/cpf-pipeline.pdf
figs/cpf-pipeline.svg``. Colours come from palette.yaml (figure and listing groups).
"""

import html
import pathlib

IN, DARK, LIGHT, END, ENDB = "#5B2C87", "#1B4F8A", "#3E7CC0", "#B3261E", "#E2725B"
MUTED, GRAY = "#3F3F46", "#ECEDEF"
KW, ANN, ARR, COM, TXT = "#CF222E", "#0550AE", "#953800", "#8250DF", "#1F2328"

WIDTH, COLS, GAP = 506.0, 5, 3.0
COLW = (WIDTH - (COLS - 1) * GAP) / COLS
HEAD_H, BUL_TOP, BUL_H, CODE_TOP = 15.0, 19.0, 30.0, 52.0
FONT = "DejaVu Sans, Helvetica, Arial, sans-serif"
MONO = "DejaVu Sans Mono, Courier New, monospace"
CODE_PT, LINE = 4.3, 6.1
LN_COLOR = "#8C959F"

KEYWORDS = ("for ", "doall ", "if ", "else", " in ")
ANNOTATIONS = ("@reduce", "@scan", "omp", "kernel", "block_scan", "warp_reduce", "cpf_scan", "memcpy")

COLUMNS = [
    (
        "Input Program",
        IN,
        ["Sequential control flow", "Control flow lifted to dataflow", "No parallel annotations"],
        [
            "for t in [0:T]:",
            "  for i in [0:N]:",
            "    s = 0",
            "    for k in [rp[i]:rp[i+1]]:",
            "      s += v[k]*x[c[k]]",
            "    y[i] = s if i<K else s+y[i-1]",
            "  x = y",
        ],
    ),
    (
        "Normalize Statements",
        DARK,
        ["Undo premature optimizations", "Distribute statements", "Hoist invariant code and IVs"],
        [
            "for t in [0:T]:",
            "  for i in [0:N]:",
            "    s[i] = 0",
            "    for k in [rp[i]:rp[i+1]]:",
            "      s[i] += v[k]*x[c[k]]",
            "  for i in [0:N]:",
            "    y[i] = s[i] if i<K",
            "           else s[i]+y[i-1]",
            "  x = y",
        ],
    ),
    (
        "Lift Semantics",
        LIGHT,
        ["Recognize semantics: scans,", "  reductions, BLAS operators,", "  tensor contractions"],
        [
            "for t in [0:T]:",
            "  for i in [0:N]:",
            "    s[i]=@reduce(+, v[k]*x[c[k]]",
            "      for k in [rp[i]:rp[i+1]])",
            "  for i in [0:N]:",
            "    y[i] = s[i] if i<K",
            "           else s[i]+y[i-1]",
            "  x = y",
        ],
    ),
    (
        "Derive Parallelism",
        DARK,
        ["Detect parallelism via:", "  i. subscript tests,", "  ii. ISL, iii. solver queries"],
        [
            "for t in [0:T]:  # proven carried",
            "  doall i in [0:N]:",
            "    s[i] = @reduce(+, ...)",
            "  y[0:min(K,N)] = s[0:min(K,N)]",
            "  y[K:N] = @scan(+, s[K:N],",
            "                 seed=y[K-1])",
            "  x = y",
        ],
    ),
]
SPECIALIZE_BULLETS = ["Tile, fuse, flatten, offload"]
CPU = [
    "for t in [0:T]:",
    "  omp for i: simd reduce s[i]",
    "  omp for simd: copy y[0:K]",
    "  cpf_scan(s[K:N], y[K:N])",
    "  memcpy(x, y)",
]
GPU = [
    "for t in [0:T]:",
    "  kernel<<<N>>>: warp_reduce",
    "  block_scan(s[K:N], y[K:N])",
    "  x = y  # device copy",
]


def esc(text: str) -> str:
    """``text`` escaped for SVG character data."""
    return html.escape(text, quote=False)


def code_line(x: float, y: float, line: str) -> str:
    """One listing line: a comment after ``#`` in the comment colour, keywords and annotations highlighted."""
    code, hash_sign, comment = line.partition("#")
    colour = TXT
    if any(code.lstrip().startswith(k.strip()) for k in KEYWORDS):
        colour = KW
    if any(a in code for a in ANNOTATIONS):
        colour = ANN
    spans = f'<tspan fill="{colour}">{esc(code)}</tspan>'
    if hash_sign:
        spans += f'<tspan fill="{COM}">{esc(hash_sign + comment)}</tspan>'
    return (
        f'<text x="{x:.2f}" y="{y:.2f}" font-family="{MONO}" font-size="{CODE_PT}" xml:space="preserve">{spans}</text>'
    )


def chevron(x: float, title: str, colour: str, first: bool) -> str:
    """The phase header: an arrow-shaped band with its title."""
    tip = 6.0
    notch = "" if first else f" L {x + tip:.2f} {HEAD_H / 2:.2f}"
    path = (
        f"M {x:.2f} 0 L {x + COLW:.2f} 0 L {x + COLW + tip:.2f} {HEAD_H / 2:.2f} L {x + COLW:.2f} {HEAD_H:.2f} "
        f"L {x:.2f} {HEAD_H:.2f}{notch} Z"
    )
    return (
        f'<path d="{path}" fill="{colour}"/>'
        f'<text x="{x + COLW / 2 + 2:.2f}" y="{HEAD_H / 2 + 2.6:.2f}" font-family="{FONT}" font-size="6.9" '
        f'font-weight="bold" fill="white" text-anchor="middle">{esc(title)}</text>'
    )


def bullets(x: float, items: list[str], height: float = BUL_H) -> str:
    """The gray box listing what a phase does."""
    out = [f'<rect x="{x:.2f}" y="{BUL_TOP}" width="{COLW:.2f}" height="{height}" rx="2" fill="{GRAY}"/>']
    for n, item in enumerate(items):
        y = BUL_TOP + 8.5 + n * 8.0
        if not item.startswith("  "):  # an indented item continues the one above
            out.append(f'<circle cx="{x + 5:.2f}" cy="{y - 1.6:.2f}" r="1.1" fill="{MUTED}"/>')
        out.append(
            f'<text x="{x + 8.5:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="5.2" fill="{MUTED}">'
            f"{esc(item.strip())}</text>"
        )
    return "".join(out)


def listing(x: float, top: float, lines: list[str], height: float, border: str = "#D0D7DE") -> str:
    """A code box holding ``lines`` with subtle right-aligned line numbers."""
    out = [
        f'<rect x="{x:.2f}" y="{top:.2f}" width="{COLW:.2f}" height="{height:.2f}" rx="2" fill="#FBF3EC" '
        f'stroke="{border}" stroke-width="0.4"/>'
    ]
    for n, line in enumerate(lines):
        y = top + 7 + n * LINE
        out.append(
            f'<text x="{x + 5.8:.2f}" y="{y:.2f}" font-family="{MONO}" font-size="3.7" '
            f'fill="{LN_COLOR}" text-anchor="end">{n + 1}</text>'
        )
        out.append(code_line(x + 8.0, y, line))
    return "".join(out)


def tagged(x: float, top: float, tag: str, colour: str, lines: list[str]) -> str:
    """A target box: a coloured tag bar, then the listing."""
    height = 7 + len(lines) * LINE
    return (
        f'<rect x="{x:.2f}" y="{top:.2f}" width="{COLW:.2f}" height="7.5" rx="1.5" fill="{colour}"/>'
        f'<text x="{x + 3:.2f}" y="{top + 5.6:.2f}" font-family="{FONT}" font-size="5.6" font-weight="bold" '
        f'fill="white">{tag}</text>' + listing(x, top + 7.5, lines, height, colour)
    )


def main() -> None:
    rows = max(len(c[3]) for c in COLUMNS)
    code_h = 7 + rows * LINE
    height = CODE_TOP + code_h + 1
    parts = []
    for n, (title, colour, items, code) in enumerate(COLUMNS):
        x = n * (COLW + GAP)
        parts += [chevron(x, title, colour, n == 0), bullets(x, items), listing(x, CODE_TOP, code, code_h)]
    x = (COLS - 1) * (COLW + GAP)
    parts += [chevron(x, "Specialize", END, False), bullets(x, SPECIALIZE_BULLETS, 11.0)]
    cpu_top = BUL_TOP + 12
    parts.append(tagged(x, cpu_top, "CPU", END, CPU))
    gpu_top = cpu_top + 7.5 + 7 + len(CPU) * LINE + 2
    parts.append(tagged(x, gpu_top, "GPU", ENDB, GPU))
    height = max(height, gpu_top + 7.5 + 7 + len(GPU) * LINE + 1)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH + 6:.2f}pt" height="{height:.2f}pt" '
        f'viewBox="0 0 {WIDTH + 6:.2f} {height:.2f}">' + "".join(parts) + "</svg>\n"
    )
    pathlib.Path(__file__).with_name("cpf-pipeline.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
