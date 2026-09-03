"""Walkthrough figures in the paper's own graph language.

Follows figs/svg/mpr_process-p1.svg: gray scope panels with a bold header, purple
data ovals, tan computation boxes, purple subset-labelled edges, green dependence
arcs, a dotted map scope, and filled callouts with a tapered pointer.
"""
from html import escape

W = 505.0
SERIF = "Libertinus Serif, Linux Libertine O, Times New Roman, serif"
MONO = "DejaVu Sans Mono, Consolas, monospace"

PANEL_F, PANEL_S = '#f4f4f4', '#b9b9b9'
DATA_F, DATA_S = '#cdb6e8', '#6a3fa0'
TASK_F, TASK_S = '#fbdfc0', '#d99a4e'
EDGE = '#6a1fb0'
DEP = '#43a047'
SCOPE = '#e05a5a'
CALL_P, CALL_G = '#5c1a9e', '#43a047'
GRAY = '#9a9a9a'

out = []


def panel(x, y, w, h, kind, space, sub=''):
    """A scope panel: bold construct name, then its iteration space."""
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5" fill="{PANEL_F}" '
               f'stroke="{PANEL_S}" stroke-width="0.7"/>')
    t = (f'<text x="{x + 4}" y="{y + 9}" font-family="{SERIF}" font-size="6.4" fill="#111111">'
         f'<tspan font-weight="bold">{escape(kind)}</tspan>: {escape(space)}')
    if sub:
        t += f'<tspan dx="4" font-size="5.2" fill="#555555">({escape(sub)})</tspan>'
    out.append(t + '</text>')


def data(cx, cy, label, rx=8.5, ry=6.0):
    out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{DATA_F}" '
               f'stroke="{DATA_S}" stroke-width="0.8"/>')
    out.append(f'<text x="{cx}" y="{cy + 2.1}" text-anchor="middle" font-family="{SERIF}" '
               f'font-size="5.8" fill="#221133">{escape(label)}</text>')
    return cx, cy


def task(cx, cy, label, w=21.0, h=10.0, stacked=0):
    """A computation node; `stacked` draws offset copies behind it for a replicated body."""
    for k in range(stacked, 0, -1):
        out.append(f'<rect x="{cx - w / 2 + 2.2 * k}" y="{cy - h / 2 - 2.2 * k}" width="{w}" '
                   f'height="{h}" rx="1.5" fill="{TASK_F}" stroke="{TASK_S}" stroke-width="0.7"/>')
    out.append(f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="1.5" '
               f'fill="{TASK_F}" stroke="{TASK_S}" stroke-width="0.8"/>')
    out.append(f'<text x="{cx}" y="{cy + 2.1}" text-anchor="middle" font-family="{MONO}" '
               f'font-size="5.4" fill="#221133">{escape(label)}</text>')
    return cx, cy


def edge(a, b, label='', side='r', dy=(6.0, 6.0)):
    x1, y1 = a[0], a[1] + dy[0]
    x2, y2 = b[0], b[1] - dy[1]
    out.append(f'<path d="M {x1:.1f} {y1:.1f} L {x2:.1f} {y2:.1f}" stroke="{EDGE}" '
               'stroke-width="0.85" fill="none" marker-end="url(#ah)"/>')
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ox = 3.2 if side == 'r' else -3.2
        anchor = 'start' if side == 'r' else 'end'
        out.append(f'<text x="{mx + ox:.1f}" y="{my + 1.6:.1f}" text-anchor="{anchor}" '
                   f'font-family="{MONO}" font-size="4.3" fill="{EDGE}">{escape(label)}</text>')


def arc(x1, y1, x2, y2, bow, label='', color=DEP):
    out.append(f'<path d="M {x1:.1f} {y1:.1f} C {x1 + bow:.1f} {y1:.1f} {x2 + bow:.1f} {y2:.1f} '
               f'{x2:.1f} {y2:.1f}" stroke="{color}" stroke-width="1.0" fill="none" '
               'marker-end="url(#ag)"/>')
    if label:
        out.append(f'<text x="{max(x1, x2) + bow * 0.72:.1f} " y="{(y1 + y2) / 2 + 1.6:.1f}" '
                   f'font-family="{SERIF}" font-size="4.6" font-weight="bold" '
                   f'fill="{color}">{escape(label)}</text>')


def scope(x, y, w, h, label='[i]'):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="none" '
               f'stroke="{SCOPE}" stroke-width="0.8" stroke-dasharray="2,1.5"/>')
    out.append(f'<text x="{x + 2}" y="{y + h + 3.8:.1f}" font-family="{MONO}" '
               f'font-size="4.2" fill="{SCOPE}">{escape(label)}</text>')


def badge(cx, cy, ok):
    color = '#2e9e4f' if ok else '#cc3b30'
    out.append(f'<circle cx="{cx}" cy="{cy}" r="4.2" fill="{color}"/>')
    out.append(f'<text x="{cx}" y="{cy + 2.2}" text-anchor="middle" font-family="{SERIF}" '
               f'font-size="6.4" font-weight="bold" fill="#ffffff">{"OK" if ok else "!"}</text>'
               if False else
               f'<path d="{"M %.1f %.1f l 1.7 2.0 l 3.1 -3.6" % (cx - 2.4, cy + 0.2) if ok else ""}" '
               f'stroke="#ffffff" stroke-width="1.1" fill="none" stroke-linecap="round"/>')
    if not ok:
        out.append(f'<path d="M {cx - 2.0} {cy - 2.0} L {cx + 2.0} {cy + 2.0} M {cx + 2.0} '
                   f'{cy - 2.0} L {cx - 2.0} {cy + 2.0}" stroke="#ffffff" stroke-width="1.1" '
                   'stroke-linecap="round"/>')


def callout(cx, cy, text, tip, color=CALL_G, w=None):
    """A filled label with a tapered pointer at `tip`, as in mpr_process-p1."""
    w = w or (len(text) * 2.42 + 8)
    h = 11.0
    x, y = cx - w / 2, cy - h / 2
    tx, ty = tip
    ang = 2.6
    out.append(f'<path d="M {cx - ang:.1f} {cy - 3:.1f} L {tx:.1f} {ty:.1f} L {cx + ang:.1f} '
               f'{cy + 3:.1f} Z" fill="{color}"/>')
    out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="2" fill="{color}"/>')
    out.append(f'<text x="{cx:.1f}" y="{cy + 2.2:.1f}" text-anchor="middle" font-family="{SERIF}" '
               f'font-size="5.6" font-weight="bold" fill="#ffffff">{escape(text)}</text>')


def transition(x, y, label=''):
    out.append(f'<path d="M {x} {y} L {x + 15} {y}" stroke="{GRAY}" stroke-width="3.4" '
               'marker-end="url(#agray)"/>')
    if label:
        out.append(f'<text x="{x + 10:.1f}" y="{y - 5:.1f}" text-anchor="middle" '
                   f'font-family="{SERIF}" font-size="5.2" font-style="italic" '
                   f'fill="#555555">{escape(label)}</text>')


def render(height, name):
    defs = (f'<marker id="ah" viewBox="0 0 8 8" refX="6.6" refY="4" markerWidth="3.4" '
            f'markerHeight="3.4" orient="auto"><path d="M 0 1 L 7 4 L 0 7 z" fill="{EDGE}"/></marker>'
            f'<marker id="ag" viewBox="0 0 8 8" refX="6.6" refY="4" markerWidth="3.2" '
            f'markerHeight="3.2" orient="auto"><path d="M 0 1 L 7 4 L 0 7 z" fill="{DEP}"/></marker>'
            f'<marker id="agray" viewBox="0 0 8 8" refX="5.5" refY="4" markerWidth="2.6" '
            f'markerHeight="2.6" orient="auto"><path d="M 0 0 L 7 4 L 0 8 z" fill="{GRAY}"/></marker>')
    body = ('<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
            f'width="{W}pt" height="{height}pt" viewBox="0 0 {W} {height}">\n'
            f'<defs>{defs}</defs>\n<rect width="{W}" height="{height}" fill="#ffffff"/>\n'
            + '\n'.join(out) + '\n</svg>\n')
    open(name, 'w').write(body)
    out.clear()


def subbox(x, y, w, h, kind, space, dotted=False):
    stroke, dash = ((SCOPE, ' stroke-dasharray="2,1.5"') if dotted else (PANEL_S, ''))
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5" fill="#ffffff" '
               f'stroke="{stroke}" stroke-width="0.7"{dash}/>')
    out.append(f'<text x="{x + 3}" y="{y + 7.5}" font-family="{SERIF}" font-size="5.4" '
               f'fill="#111111"><tspan font-weight="bold">{escape(kind)}</tspan>: '
               f'{escape(space)}</text>')


PY, PH = 24.0, 96.0
XS = [8.0, 136.0, 264.0, 392.0]
PW = 104.0

# ------------------------------------------------------------------ figure A
c0, c1, c2, c3 = (x + PW / 2 for x in XS[:3]), None, None, None
x0, x1, x2, x3 = XS
cx0, cx1, cx2 = x0 + PW / 2, x1 + PW / 2, x2 + PW / 2

panel(x0, PY, PW, PH, 'Loop', 'i ∈ [0,N)', 'step 4')
a_in = data(cx0 - 22, PY + 30, 'a')
b_in = data(cx0 + 20, PY + 30, 'b')
t0 = task(cx0 - 2, PY + 58, '+', stacked=2)
a_out = data(cx0 - 2, PY + 82, 'a')
edge(a_in, t0, '[i+1]', 'l', (6, 5))
edge(b_in, t0, '[i]', 'r', (6, 5))
edge(t0, a_out, '[i]', 'r', (5, 6))
badge(cx0 + 30, PY + 58, False)

panel(x1, PY, PW, PH, 'Loop', 'i ∈ [0,N)')
a_in = data(cx1 - 22, PY + 30, 'a')
b_in = data(cx1 + 20, PY + 30, 'b')
t1 = task(cx1 - 2, PY + 58, '+')
a_o1 = data(cx1 - 2, PY + 82, 'a')
edge(a_in, t1, '[i+1]', 'l', (6, 5))
edge(b_in, t1, '[i]', 'r', (6, 5))
edge(t1, a_o1, '[i]', 'l', (5, 6))
arc(a_o1[0] + 9, a_o1[1] - 2, a_in[0] + 8, a_in[1] + 1, 30, 'WAR')
badge(cx1 + 40, PY + 84, False)

panel(x2, PY, PW, PH, 'Map', 'i ∈ [0,N)')
a_src = data(cx2 - 26, PY + 26, 'a')
snap = data(cx2 - 26, PY + 48, 'snap', rx=12)
b_in = data(cx2 + 22, PY + 48, 'b')
scope(x2 + 10, PY + 58, PW - 20, 32)
t2 = task(cx2 - 4, PY + 68, '+')
a_o2 = data(cx2 - 4, PY + 85, 'a')
edge(a_src, snap, '[1:N]', 'l', (6, 6))
edge(snap, t2, '[i]', 'l', (6, 5))
edge(b_in, t2, '[i]', 'r', (6, 5))
edge(t2, a_o2, '[i]', 'r', (5, 6))
badge(cx2 + 42, PY + 88, True)

panel(x3, PY, PW + 5, PH, 'Stage 3', 'per device')
subbox(x3 + 5, PY + 14, PW - 5, 34, 'CPU', 'seam buffer')
data(x3 + 22, PY + 30, 'seam', rx=11)
for k in range(3):
    task(x3 + 52 + k * 17, PY + 32, '', w=14, h=9)
out.append(f'<text x="{x3 + 52 + 34:.1f}" y="{PY + 44:.1f}" text-anchor="middle" '
           f'font-family="{SERIF}" font-size="4.6" fill="#555555">chunks</text>')
subbox(x3 + 5, PY + 54, PW - 5, 36, 'GPU', 'snapshot kept')
data(x3 + 22, PY + 70, 'snap', rx=11)
for k in range(5):
    task(x3 + 46 + k * 11, PY + 70, '', w=9, h=9)
out.append(f'<text x="{x3 + 46 + 22:.1f}" y="{PY + 84:.1f}" text-anchor="middle" '
           f'font-family="{SERIF}" font-size="4.6" fill="#555555">threads</text>')

transition(x0 + PW + 3, PY + PH / 2, 'reroll')
transition(x1 + PW + 3, PY + PH / 2, 'break')
transition(x2 + PW + 3, PY + PH / 2, 'specialize')

callout(cx0 + 4, PY + PH + 22, 'one body, four copies', (cx0 + 16, PY + PH + 4), CALL_G)
callout(cx1 + 6, PY + PH + 22, 'loop-carried WAR', (cx1 + 34, PY + 68), CALL_G)
callout(cx2 + 36, 12, 'snapshot: the read is a copy', (cx2 - 14, PY + 48), CALL_P)
render(PY + PH + 32, 'walkthrough-antidep.svg')

# ------------------------------------------------------------------ figure B
panel(x0, PY, PW, PH, 'Loop', 'i ∈ [1,N)')
subbox(x0 + 6, PY + 26, 44, 36, 'Loop', 'j')
task(x0 + 28, PY + 48, 'aa', w=26)
subbox(x0 + 54, PY + 26, 44, 36, 'Loop', 'k')
task(x0 + 76, PY + 48, 'bb', w=26)
arc(x0 + 90, PY + 62, x0 + 90, PY + 30, 16)
badge(x0 + 30, PY + 74, False)

panel(x1, PY, PW, PH, 'Loop', 'i \u00d7 2', 'distributed')
subbox(x1 + 6, PY + 14, PW - 12, 34, 'Loop', 'i → Loop: j')
task(x1 + PW / 2, PY + 34, 'aa', w=26)
subbox(x1 + 6, PY + 54, PW - 12, 34, 'Loop', 'i → Loop: k')
task(x1 + PW / 2, PY + 74, 'bb', w=26)
badge(x1 + PW - 12, PY + 46, True)

panel(x2, PY, PW, PH, 'Loop', 'j / i', 'permuted')
subbox(x2 + 6, PY + 14, PW - 12, 34, 'Loop', 'j')
scope(x2 + 14, PY + 26, PW - 28, 18, '[i]')
task(x2 + PW / 2, PY + 35, 'aa', w=26)
subbox(x2 + 6, PY + 54, PW - 12, 34, 'Loop', 'i')
scope(x2 + 14, PY + 66, PW - 28, 18, '[k]')
task(x2 + PW / 2, PY + 75, 'bb', w=26)
badge(x2 + PW - 12, PY + 46, True)

panel(x3, PY, PW + 5, PH, 'Stage 3', 'per device')
subbox(x3 + 5, PY + 14, PW - 5, 34, 'CPU', 'free axis innermost')
scope(x3 + 14, PY + 28, PW - 24, 14, '[i]')
out.append(f'<text x="{x3 + 14 + (PW - 24) / 2:.1f}" y="{PY + 38:.1f}" text-anchor="middle" '
           f'font-family="{MONO}" font-size="5.0" fill="#221133">simd</text>')
subbox(x3 + 5, PY + 54, PW - 5, 36, 'GPU', 'free axis is the grid')
for k in range(7):
    task(x3 + 20 + k * 11, PY + 72, '', w=9, h=9)
out.append(f'<text x="{x3 + 20 + 33:.1f}" y="{PY + 86:.1f}" text-anchor="middle" '
           f'font-family="{SERIF}" font-size="4.6" fill="#555555">grid over i</text>')

transition(x0 + PW + 3, PY + PH / 2, 'distribute')
transition(x1 + PW + 3, PY + PH / 2, 'permute')
transition(x2 + PW + 3, PY + PH / 2, 'specialize')

callout(cx0 + 8, PY + PH + 22, 'the second nest carries i', (x0 + 96, PY + 52), CALL_G)
callout(cx1 + 4, PY + PH + 22, 'aa and bb are disjoint', (cx1, PY + PH + 4), CALL_P)
callout(cx2 + 30, 12, 'unit-stride axis becomes the Map', (cx2 + 30, PY + 26), CALL_P)
render(PY + PH + 32, 'walkthrough-distribute.svg')
print('written')
