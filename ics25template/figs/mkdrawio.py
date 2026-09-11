#!/usr/bin/env python3
"""Emit the CPF pipeline figure as a draw.io (.drawio) diagram.

Mirrors figs/pipeline_main.tex: five panels, each with a chevron header, a numbered
list of the core transformations, the program at that point, and a note on what
changed. Written with drawpyo, which wraps the mxGraph XML draw.io reads.

    pip install drawpyo && python3 mkdrawio.py
"""
from __future__ import annotations

import html
import re
from difflib import get_close_matches
from pathlib import Path

import drawpyo
import yaml

REGISTRY = Path(__file__).resolve().parent.parent / "palette.yaml"


def palette() -> dict[str, str]:
    """Return {name: '#RRGGBB'} for every colour in the registry the LaTeX side reads."""
    groups: dict[str, dict[str, dict[str, str]]] = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))
    return {name: "#" + str(body["hex"]).upper() for entries in groups.values() for name, body in entries.items()}


PALETTE = palette()


def color(name: str) -> str:
    """Look a colour up by its registered name, naming the nearest match when it is absent."""
    hexcode = PALETTE.get(name)
    if hexcode is None:
        near = get_close_matches(name, sorted(PALETTE), n=1)
        hint = f"; closest registered name is '{near[0]}'" if len(near) != 0 else ""
        raise KeyError(f"'{name}' is not in {REGISTRY.name}{hint}. Add it there, then rerun mkpalette.py")
    return hexcode


# The figure's palette, read from the same registry palette.tex is generated from.
INK = color("cpfin")
DARK = color("cpfdark")
LIGHT = color("cpflight")
END = color("cpfend")
ENDB = color("cpfendb")
GRAY = color("cpfgray")
MUTED = color("cpfmuted")

KEYWORDS = {"for", "in", "forall", "doall", "scan", "dot", "reduce", "block_scan", "block_dot", "kernel"}
KW_COLOR = color("codekw")
NUM_COLOR = color("codeln")
COMMENT_COLOR = color("codecom")

PANEL_W = 240
PANEL_GAP = 14
PASS_H = 92
CODE_Y = 150
NOTE_H = 64
PANEL_H = 372


def code_html(lines: list[str]) -> str:
    """Render a listing as an HTML label: line numbers, keywords, annotations."""
    out = []
    for n, line in enumerate(lines, 1):
        body = html.escape(line).replace(" ", "&nbsp;")
        # keywords first, then the whole-line forms that are not identifiers
        for kw in sorted(KEYWORDS, key=len, reverse=True):
            body = re.sub(rf"(?<![\w])({kw})(?![\w])", rf'<font color="{KW_COLOR}"><b>\1</b></font>', body)
        if line.lstrip().startswith(("@", "#")):
            body = re.sub(r"<[^>]+>", "", body)
            body = f'<font color="{COMMENT_COLOR}">{body}</font>'
        out.append(f'<font color="{NUM_COLOR}">{n}</font>&nbsp;&nbsp;{body}')
    return "<br>".join(out)


PANELS = [
    {
        "title":
        "Input Program",
        "color":
        INK,
        "passes": ["One Loop, Tiled by Two", "Three Statements", "No Annotations"],
        "code": [
            "for t in [1:N:2]:", "  for i in [t:t+2]:", "    acc[i]+=acc[i-1]", "    tot+=a[i]*x[i]",
            "    z[i]=z[i-1]%b[i]"
        ],
    },
    {
        "title":
        "Normalize Statements",
        "color":
        DARK,
        "passes": ["Undo Premature Optimizations", "Hoist Invariant Code", "Distribute Statements"],
        "code": [
            "for i in [1:N]:", "  acc[i]+=acc[i-1]", "for i in [1:N]:", "  tot+=a[i]*x[i]", "for i in [1:N]:",
            "  z[i]=z[i-1]%b[i]"
        ],
    },
    {
        "title":
        "Lift Semantics",
        "color":
        LIGHT,
        "passes": ["Scans", "Reductions", "BLAS Operations", "Tensor Contractions"],
        "code": [
            "@scan(+, acc[1:N])", "for i in [1:N]:", "  acc[i]+=acc[i-1]", "@dot(a[1:N], x[1:N], tot)",
            "for i in [1:N]:", "  tot+=a[i]*x[i]", "for i in [1:N]:", "  z[i]=z[i-1]%b[i]"
        ],
    },
    {
        "title":
        "Derive Parallelism",
        "color":
        DARK,
        "passes": ["Detect Parallelism via:", "  i. Idiom Recognition", "  ii. ISL Analysis", "  iii. Solver Queries"],
        "code": [
            "@scan(+, acc[1:N])", "forall i in [1:N]:", "  acc[i]+=acc[i-1]", "@dot(a[1:N], x[1:N], tot)",
            "forall i in [1:N]:", "  tot+=a[i]*x[i]", "# proven carried", "for i in [1:N]:", "  z[i]=z[i-1]%b[i]"
        ],
    },
    {
        "title":
        "Specialize",
        "color":
        END,
        "passes": ["Tile, Fuse, Flatten, Offload"],
        "targets": [
            ("CPU",
             ["@scan(+, acc[1:N])", "@reduce(+, tot)", "doall i in [1:N]:", "  acc[i]+=acc[i-1]", "  tot+=a[i]*x[i]"]),
            ("GPU", ["kernel<<<nb,nt>>>:", "  block_scan(acc)", "  block_dot(a, x, tot)"]),
        ],
    },
]


def add(page: drawpyo.Page, value: str, style: str, x: float, y: float, w: float, h: float) -> None:
    obj = drawpyo.diagram.Object(page=page, value=value)
    # apply_style_string keeps only the keys drawpyo models, dropping shape= and the
    # font colours; baseStyle is emitted verbatim, so the style goes there instead.
    obj.baseStyle = style.rstrip(";")
    obj.style_attributes = []
    obj.position = (int(x), int(y))
    obj.width, obj.height = int(w), int(h)


def build(out_dir: Path) -> Path:
    file = drawpyo.File(file_name="cpf-pipeline.drawio", file_path=str(out_dir))
    page = drawpyo.Page(file=file)

    counter = [0]
    for i, p in enumerate(PANELS):
        x = i * (PANEL_W + PANEL_GAP)
        col = p["color"]
        # panel background
        add(page, "", f"rounded=1;arcSize=4;fillColor={col};fillOpacity=7;strokeColor=none;", x, 0, PANEL_W, PANEL_H)
        # chevron header -- draw.io's step shape is the same arrow band as the figure
        add(
            page, f"<b>{p['title']}</b>", f"shape=step;perimeter=stepPerimeter;fixedSize=1;size=14;fillColor={col};"
            f"strokeColor=none;fontColor=#FFFFFF;fontSize=15;fontStyle=1;html=1;whiteSpace=wrap;", x, 0,
            PANEL_W + PANEL_GAP - 2, 40)
        # the core transformations, numbered
        add(page, "", f"rounded=1;arcSize=6;fillColor={GRAY};strokeColor=#DDDDDD;", x + 8, 50, PANEL_W - 16, PASS_H)
        for n, name in enumerate(p["passes"]):
            yy = 58 + n * 17
            sub = name.startswith("  ")
            if i and not sub:
                counter[0] += 1
                add(page, f'<font color="#FFFFFF"><b>{counter[0]}</b></font>',
                    "ellipse;fillColor=#000000;strokeColor=none;fontSize=9;html=1;", x + 16, yy, 13, 13)
            add(
                page, f'<font face="Courier New">{html.escape(name.strip())}</font>',
                f"text;html=1;align=left;verticalAlign=middle;strokeColor=none;fillColor=none;"
                f"fontSize=11;fontColor={MUTED};", x + (48 if sub else 33), yy, PANEL_W - (65 if sub else 50), 13)
        # the program at this point
        if "targets" in p:
            yy = CODE_Y
            for label, lines in p["targets"]:
                shade = col if label == "CPU" else ENDB
                add(
                    page, f"<b>{label}</b>",
                    f"rounded=1;arcSize=20;fillColor={shade};strokeColor=none;fontColor=#FFFFFF;"
                    f"fontSize=11;html=1;align=left;spacingLeft=6;", x + 10, yy, PANEL_W - 20, 16)
                add(page, f'<div style="font-family:Courier New;font-size:11px;text-align:left">'
                    f'{code_html(lines)}</div>',
                    "text;html=1;align=left;verticalAlign=top;strokeColor=none;fillColor=none;", x + 12, yy + 20,
                    PANEL_W - 24,
                    len(lines) * 15)
                yy += 26 + len(lines) * 15
        else:
            add(page, f'<div style="font-family:Courier New;font-size:11px;text-align:left">'
                f'{code_html(p["code"])}</div>',
                "text;html=1;align=left;verticalAlign=top;strokeColor=none;fillColor=none;", x + 12, CODE_Y,
                PANEL_W - 24,
                len(p["code"]) * 15)
    file.write()
    return out_dir / "cpf-pipeline.drawio"


if __name__ == "__main__":
    print(build(Path(__file__).resolve().parent))
