"""Compact single-row walkthrough figures for a two-column layout.

Panels sit in one line, separated by chevron bands that carry the phase name
vertically -- the connector style of agentbench_v7_is.svg.
"""
import re
from html import escape

W = 505.0
SERIF = "Libertinus Serif, Linux Libertine O, Times New Roman, serif"
MONO = "DejaVu Sans Mono, Consolas, monospace"
CODE_PT, CODE_LH, CHAR_W = 4.4, 6.0, 2.65
HEAD_PT, NOTE_PT, BAND_PT = 5.4, 4.6, 5.4
HEAD_H, BAND_W, TIP, GAP = 9.5, 17.0, 5.5, 3.0
TOP = 5.0

PALETTE = {
    'input': ('#5b6470', '#eef0f3'),
    'stage1': ('#6b3fa0', '#f3edfa'),
    'cpf': ('#9c7016', '#fdf4e0'),
    'cpu': ('#2b5fa8', '#e9f0fa'),
    'gpu': ('#b0403a', '#fceded'),
    'band': ('#2e7d4f', '#e8f5ee'),
}

KEYWORDS = {'for', 'if', 'int', 'double', 'const', 'return', 'void', 'parallel'}
TOK = re.compile(r'(//[^\n]*)|([A-Za-z_][A-Za-z_0-9]*)|(\d+)|(\s+)|([^\sA-Za-z_0-9])')
SYNTAX = {'kw': ('#0b5cad', 1), 'num': ('#b35000', 0), 'com': ('#6a737d', 0),
          'pun': ('#666666', 0), 'id': ('#1a1a1a', 0), 'prag': ('#7a3e9d', 1)}


def highlight(line):
    if line.lstrip().startswith('#pragma'):
        return [(line, 'prag')]
    out, pos = [], 0
    for m in TOK.finditer(line):
        com, word, num, space, punct = m.groups()
        if com is not None:
            out.append((line[pos:], 'com'))
            return out
        if word is not None:
            out.append((word, 'kw' if word in KEYWORDS else 'id'))
        elif num is not None:
            out.append((num, 'num'))
        elif space is not None:
            out.append((space, 'id'))
        else:
            out.append((punct, 'pun'))
        pos = m.end()
    return out


def code_line(x, y, line):
    spans, col = [], 0
    for text, cls in highlight(line):
        fill, bold = SYNTAX[cls]
        if text.strip():
            style = ' font-weight="bold"' if bold else ''
            style += ' font-style="italic"' if cls == 'com' else ''
            spans.append(f'<tspan x="{x + col * CHAR_W:.2f}" fill="{fill}"{style}>{escape(text)}</tspan>')
        col += len(text)
    if not spans:
        return ''
    return (f'<text y="{y:.1f}" font-family="{MONO}" font-size="{CODE_PT}" '
            f'xml:space="preserve">{"".join(spans)}</text>')


def head(x, y, w, dark, title, size=HEAD_PT, h=HEAD_H):
    return [f'<path d="M {x} {y + h} V {y + 3} A 3 3 0 0 1 {x + 3} {y} H {x + w - 3} '
            f'A 3 3 0 0 1 {x + w} {y + 3} V {y + h} Z" fill="{dark}"/>',
            f'<text x="{x + 4}" y="{y + h - 2.6:.1f}" font-family="{SERIF}" font-size="{size}" '
            f'font-weight="bold" fill="#ffffff">{escape(title)}</text>']


def panel_h(lines, notes):
    h = HEAD_H + 3.5 + len(lines) * CODE_LH
    if notes:
        h += 1.5 + len(notes) * (CODE_LH - 0.6)
    return h + 3.5


def panel(x, y, w, h, kind, title, lines, notes=()):
    dark, light = PALETTE[kind]
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{light}" '
           f'stroke="{dark}" stroke-width="0.9"/>'] + head(x, y, w, dark, title)
    ty = y + HEAD_H + 3.5 + 3.0
    for ln in lines:
        rendered = code_line(x + 4.5, ty, ln)
        if rendered:
            out.append(rendered)
        ty += CODE_LH
    ty += 1.5
    for nt in notes:
        out.append(f'<text x="{x + 4.5}" y="{ty:.1f}" font-family="{SERIF}" font-size="{NOTE_PT}" '
                   f'font-style="italic" fill="#3f4650">{escape(nt)}</text>')
        ty += CODE_LH - 0.6
    return out


def stack(x, y, w, h, pair):
    """Two half-height panels in one column: the device commitment, both targets."""
    out, sub = [], (h - GAP) / 2
    for i, (kind, title, lines) in enumerate(pair):
        dark, light = PALETTE[kind]
        sy = y + i * (sub + GAP)
        out.append(f'<rect x="{x}" y="{sy}" width="{w}" height="{sub}" rx="3" fill="{light}" '
                   f'stroke="{dark}" stroke-width="0.9"/>')
        out += head(x, sy, w, dark, title, size=5.0, h=8.5)
        ty = sy + 8.5 + 5.5
        for ln in lines:
            rendered = code_line(x + 4.5, ty, ln)
            if rendered:
                out.append(rendered)
            ty += CODE_LH
    return out


def band(x, y, h, label):
    """A chevron carrying the phase name vertically, pointing at the next panel."""
    dark = PALETTE['band'][0]
    cx, cy = x + (BAND_W - TIP) / 2, y + h / 2
    return [f'<path d="M {x} {y} H {x + BAND_W - TIP} L {x + BAND_W} {cy:.1f} '
            f'L {x + BAND_W - TIP} {y + h} H {x} Z" fill="{dark}"/>',
            f'<text x="{cx:.1f}" y="{cy:.1f}" transform="rotate(-90 {cx:.1f} {cy:.1f})" '
            f'text-anchor="middle" dominant-baseline="central" font-family="{SERIF}" '
            f'font-size="{BAND_PT}" font-weight="bold" fill="#ffffff">{escape(label)}</text>']


def figure(panels, bands, devices):
    weights = [1.10, 1.05, 1.05, 1.00]
    avail = W - len(bands) * BAND_W - 2 * len(bands) * GAP
    widths = [avail * w / sum(weights) for w in weights]
    h = max(max(panel_h(p[2], p[3]) for p in panels),
            2 * (8.5 + 5.5 + 2 * CODE_LH + 2.0) + GAP)
    out, x = [], 0.0
    for i, spec in enumerate(panels):
        out += panel(x, TOP, widths[i], h, *spec)
        x += widths[i] + GAP
        out += band(x, TOP, h, bands[i])
        x += BAND_W + GAP
    out += stack(x, TOP, widths[-1], h, devices)
    return out, TOP + h + 5.0


def svg(built):
    body, height = built
    return ('<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
            f'width="{W}pt" height="{height:.1f}pt" viewBox="0 0 {W} {height:.1f}">\n'
            f'<rect width="{W}" height="{height:.1f}" fill="#ffffff"/>\n'
            + '\n'.join(body) + '\n</svg>\n')


A_PANELS = [
    ('input', 'input: hand-unrolled', [
        'for (int i = 0; i < N-4; i += 4) {',
        '    a[i]     = a[i+1] + b[i];',
        '    a[i+1]   = a[i+2] + b[i+1];',
        '    /* ... */',
        '}',
    ], ('the unroll hides one constraint',)),
    ('stage1', 'rerolled', [
        'for (int i = 0; i < N-1; i++)',
        '    a[i] = a[i+1] + b[i];',
    ], ('write-after-read on a, distance 1',
        'no value flows: a rename, not a',
        'recurrence')),
    ('cpf', 'canonical parallel form', [
        'snap[i] = a[i+1];  // read window',
        '',
        'parallel for (i)',
        '    a[i] = snap[i] + b[i];',
    ], ('cheap rungs settled it; the seam',
        'buffer recorded as the alternative')),
]
A_BANDS = ['reroll', 'derive', 'specialize']
A_DEV = [
    ('cpu', 'CPU: buffer the seam', [
        '#pragma omp parallel for',
        'for (int c = 0; c < P; c++) { }',
    ]),
    ('gpu', 'GPU: keep the snapshot', [
        'kernel 1: snap[i] = a[i+1];',
        'kernel 2: a[i] = snap[i]+b[i];',
    ]),
]

B_PANELS = [
    ('input', 'input: for i { for j; for k }', [
        'for (int i = 1; i < N; i++) {',
        '  for (int j = 1; j < N; j++)',
        '    aa[j][i] = aa[j-1][i]+cc[j][i];',
        '  for (int k = 1; k < N; k++)',
        '    bb[i][k] = bb[i-1][k]+cc[i][k];',
        '}',
    ], ('i is free for the first inner nest and carried',
        'by the second, so it is sequential for both')),
    ('stage1', 'distributed', [
        'for (i) for (j)',
        '    aa[j][i] = aa[j-1][i]+cc[j][i];',
        '',
        'for (i) for (k)',
        '    bb[i][k] = bb[i-1][k]+cc[i][k];',
    ], ('aa, bb distinct and cc read-only:',
        'the quotient has no cycle')),
    ('cpf', 'canonical parallel form', [
        'for (j) parallel for (i)',
        '    aa[j][i] = aa[j-1][i]+cc[j][i];',
        '',
        'for (i) parallel for (k)',
        '    bb[i][k] = bb[i-1][k]+cc[i][k];',
    ], ('one parallel level per nest, and',
        'each one is the contiguous axis')),
]
B_BANDS = ['distribute', 'permute', 'specialize']
B_DEV = [
    ('cpu', 'CPU: free index innermost', [
        '#pragma omp parallel for simd',
        'for (i) aa[j][i] = aa[j-1][i] + ...;',
    ]),
    ('gpu', 'GPU: free index is the grid', [
        'i = blockIdx.x*blockDim.x + tx;',
        'for (j) aa[j][i] = aa[j-1][i] + ...;',
    ]),
]

base = './'
open(base + 'v2-antidep.svg', 'w').write(svg(figure(A_PANELS, A_BANDS, A_DEV)))
open(base + 'v2-distribute.svg', 'w').write(svg(figure(B_PANELS, B_BANDS, B_DEV)))
print('written')
