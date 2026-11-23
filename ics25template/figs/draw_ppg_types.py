"""Draw figs/ppg-types.svg (Fig. 3): the running example's guarded update loop in five representations, live text.

Run from ics25template/: ``python3 figs/draw_ppg_types.py && rsvg-convert -f pdf -o figs/ppg-types.pdf
figs/ppg-types.svg``. Colours come from palette.yaml.
"""

import html
import pathlib

PURPLE, RED, GREEN, MUTED, GRAY = "#5B2C87", "#B3261E", "#2E8540", "#3F3F46", "#ECEDEF"
STMT, NODE, KW, TXT = "#FBE1C8", "#DCCBF0", "#CF222E", "#1F2328"
FONT = "DejaVu Sans, Helvetica, Arial, sans-serif"
MONO = "DejaVu Sans Mono, Courier New, monospace"
W, H = 242.0, 150.0

parts: list[str] = []


def esc(text: str) -> str:
    """``text`` escaped for SVG character data."""
    return html.escape(text, quote=False)


def text(
    x: float,
    y: float,
    s: str,
    size: float = 4.6,
    colour: str = TXT,
    anchor: str = "middle",
    bold: bool = False,
    mono: bool = True,
) -> None:
    """One line of text."""
    weight = ' font-weight="bold"' if bold else ""
    family = MONO if mono else FONT
    parts.append(
        f'<text x="{x:.2f}" y="{y:.2f}" font-family="{family}" font-size="{size}" fill="{colour}" '
        f'text-anchor="{anchor}"{weight} xml:space="preserve">{esc(s)}</text>'
    )


def box(x: float, y: float, w: float, h: float, fill: str, stroke: str = "none", rx: float = 1.5) -> None:
    """A rectangle with top-left corner (x, y)."""
    parts.append(
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
        'stroke-width="0.5"/>'
    )


def stmt(cx: float, cy: float, lines: list[str], w: float) -> None:
    """A statement box centred at (cx, cy), at least ``w`` wide and wide enough for its text."""
    w = max(w, 2.85 * max(len(line) for line in lines) + 4)
    h = 2 + 5.2 * len(lines)
    box(cx - w / 2, cy - h / 2, w, h, STMT)
    for n, line in enumerate(lines):
        text(cx, cy - h / 2 + 5 + n * 5.2, line, bold=n == 0 and len(lines) > 1)


def diamond(cx: float, cy: float, label: str, w: float = 22.0, h: float = 9.0) -> None:
    """A branch node centred at (cx, cy)."""
    pts = f"{cx - w / 2:.2f},{cy:.2f} {cx:.2f},{cy - h / 2:.2f} {cx + w / 2:.2f},{cy:.2f} {cx:.2f},{cy + h / 2:.2f}"
    parts.append(f'<polygon points="{pts}" fill="{NODE}" stroke="{PURPLE}" stroke-width="0.5"/>')
    text(cx, cy + 1.6, label)


def circle(cx: float, cy: float, label: str) -> None:
    """A data node (container) centred at (cx, cy)."""
    parts.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="3.6" fill="{NODE}" stroke="{PURPLE}" stroke-width="0.5"/>')
    text(cx, cy + 1.6, label, bold=True)


def arrow(
    points: list[tuple[float, float]],
    colour: str = PURPLE,
    label: str = "",
    lx: float = 0,
    ly: float = 0,
    dashed: bool = False,
) -> None:
    """A polyline with an arrow head at its end; ``label`` at (lx, ly)."""
    d = " ".join(f"{'M' if n == 0 else 'L'} {x:.2f} {y:.2f}" for n, (x, y) in enumerate(points))
    marker = {PURPLE: "ap", RED: "ar", GREEN: "ag"}[colour]
    dash = ' stroke-dasharray="1.5,1"' if dashed else ""
    parts.append(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="0.6"{dash} marker-end="url(#{marker})"/>')
    if label:
        text(lx, ly, label, size=3.8, colour=colour, mono=False, bold=True)


def tag(x: float, y: float, s: str, colour: str) -> None:
    """A filled label tag with its top-left corner at (x, y)."""
    w = 2.55 * len(s) + 5
    box(x, y, w, 6.5, colour)
    text(x + w / 2, y + 4.7, s, size=4.0, colour="white", mono=False, bold=True)


def title(x: float, y: float, s: str, anchor: str = "start") -> None:
    """A panel title."""
    text(x, y, s, size=6.4, colour=TXT, anchor=anchor, bold=True, mono=False)


def s1_flow(cx: float, y0: float) -> None:
    """S1's data flow, y[i] = s[i], centred on cx below y0."""
    circle(cx, y0 + 5, "s")
    stmt(cx, y0 + 15, ["="], 8)
    circle(cx, y0 + 25, "y")
    arrow([(cx, y0 + 8.6), (cx, y0 + 12.4)], label="[i]", lx=cx - 5, ly=y0 + 11)
    arrow([(cx, y0 + 17.6), (cx, y0 + 21.4)], label="[i]", lx=cx - 5, ly=y0 + 21)


def s2_flow(cx: float, y0: float) -> None:
    """S2's data flow, y[i] = s[i] + y[i-1], centred on cx below y0, with its loop-carried RAW edge."""
    circle(cx - 7, y0 + 5, "s")
    circle(cx + 7, y0 + 5, "y")
    stmt(cx, y0 + 15, ["+"], 8)
    circle(cx, y0 + 25, "y")
    arrow([(cx - 7, y0 + 8.6), (cx - 2, y0 + 12.4)], label="[i]", lx=cx - 11, ly=y0 + 12)
    arrow([(cx + 7, y0 + 8.6), (cx + 2, y0 + 12.4)], label="[i-1]", lx=cx + 12, ly=y0 + 12)
    arrow([(cx, y0 + 17.6), (cx, y0 + 21.4)], label="[i]", lx=cx + 5, ly=y0 + 21)
    arrow([(cx + 3.6, y0 + 25), (cx + 16, y0 + 25), (cx + 16, y0 + 5), (cx + 10.6, y0 + 5)], colour=GREEN)
    text(cx + 18, y0 + 17, "RAW", size=3.8, colour=GREEN, mono=False, bold=True, anchor="start")


def main() -> None:
    parts.append(
        "<defs>"
        + "".join(
            f'<marker id="{m}" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="4" markerHeight="4" orient="auto">'
            f'<path d="M0,0 L6,3 L0,6 Z" fill="{c}"/></marker>'
            for m, c in (("ap", PURPLE), ("ar", RED), ("ag", GREEN))
        )
        + "</defs>"
    )
    parts.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="white"/>')
    # Top row dividers.
    parts.append(
        f'<path d="M 56 2 L 56 80 M 140 2 L 140 80 M 2 82 L {W - 2} 82 M 121 84 L 121 {H - 2}" stroke="#B0B0B0" '
        'stroke-width="0.5" stroke-dasharray="1.5,1.5"/>'
    )

    # Pseudocode.
    title(2, 8, "Pseudocode")
    box(3, 18, 51, 34, STMT)
    for n, line in enumerate(
        ["for i in [0:N]:", "  if i < K:", "    y[i] = s[i]", "  else:", "    y[i] =", "     s[i]+y[i-1]"]
    ):
        y_line = 24 + n * 5.2
        text(7.2, y_line, str(n + 1), size=3.7, colour="#8C959F", anchor="end")
        text(
            9.2,
            y_line,
            line,
            size=4.2,
            anchor="start",
            colour=KW if line.strip().startswith(("for", "if", "else")) else TXT,
        )

    # CFG.
    title(138, 8, "CFG", anchor="end")
    stmt(70, 7, ["Entry"], 16)
    stmt(98, 7, ["i = 0"], 14)
    arrow([(79.5, 7), (88.5, 7)])
    diamond(98, 19, "i < N")
    arrow([(98, 9.6), (98, 14.5)])
    stmt(70, 19, ["Exit"], 12)
    arrow([(87, 19), (78.2, 19)], label="FALSE", lx=82.5, ly=17)
    diamond(98, 33, "i < K")
    arrow([(98, 23.5), (98, 28.5)], label="TRUE", lx=105, ly=27)
    stmt(76, 50, ["S1", "y[i]=s[i]"], 26)
    stmt(120, 50, ["S2", "y[i]=s[i]", "+y[i-1]"], 26)
    arrow([(87, 33), (76, 33), (76, 43.5)], label="TRUE", lx=80, ly=31)
    arrow([(109, 33), (120, 33), (120, 40.9)], label="FALSE", lx=116, ly=31)
    stmt(98, 68, ["phi: i = i+1"], 30)
    arrow([(76, 56.2), (76, 68), (78.6, 68)])
    arrow([(120, 58.8), (120, 68), (117.4, 68)])
    arrow([(98, 71), (98, 76), (136, 76), (136, 19), (109, 19)])

    # PDG.
    title(W - 2, 8, "PDG", anchor="end")
    tag(146, 11, "Control Dependencies", RED)
    stmt(190, 26, ["Loop: i in [0, N)"], 44)
    diamond(190, 40, "i < K")
    arrow([(190, 29), (190, 35.5)], colour=RED)
    stmt(168, 58, ["S1", "y[i]=s[i]"], 26)
    stmt(210, 58, ["S2", "y[i]=s[i]", "+y[i-1]"], 26)
    arrow([(179, 40), (168, 40), (168, 51.5)], colour=RED, label="TRUE", lx=172, ly=38)
    arrow([(201, 40), (210, 40), (210, 48.9)], colour=RED, label="FALSE", lx=208, ly=38)
    arrow([(225, 61), (232, 61), (232, 45), (218, 45), (218, 48.9)], colour=GREEN)
    tag(152, 70, "Loop-Carried RAW Dependency", GREEN)

    # PPG: one loop scope holding both branches.
    box(4, 88, 114, 50, GRAY, "#B0B0B0")
    text(6, 93, "Loop: i in [0, N)", anchor="start", bold=True)
    box(6, 96, 53, 40, "white", "#B0B0B0", 0.5)
    box(61, 96, 55, 40, "white", "#B0B0B0", 0.5)
    text(8, 101, "i < K", anchor="start")
    text(63, 101, "ELSE", anchor="start")
    s1_flow(32, 103)
    s2_flow(82, 103)
    title(2, H - 2, "Program graph")

    # CPF: split at min(K, N).
    box(124, 88, 56, 50, GRAY, "#B0B0B0")
    box(182, 88, 57, 50, GRAY, "#B0B0B0")
    text(126, 93, "doall i in [0, min(K,N))", anchor="start", bold=True, size=3.6)
    text(184, 93, "Loop: i in [K, N)", anchor="start", bold=True, size=3.6)
    s1_flow(152, 98)
    s2_flow(204, 98)
    title(W - 2, H - 2, "CPF", anchor="end")
    tag(126, 140, "Parallel Do-All Loop", PURPLE)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}">'
        + "".join(parts)
        + "</svg>\n"
    )
    pathlib.Path(__file__).with_name("ppg-types.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
