"""Emit the two walkthrough figures as editable SVG, sized for a two-column figure*.

Panel style follows agentbench_v7_is.svg: a solid colored header bar over a tinted
body, and thick arrows colored to match the panel they point at.
"""
import re
from html import escape

W = 505.0                       # acmart sigconf \textwidth, in points
SERIF = "Libertinus Serif, Linux Libertine O, Times New Roman, serif"
MONO = "DejaVu Sans Mono, Consolas, monospace"
CODE_PT, CODE_LH, CHAR_W = 5.0, 7.2, 3.01
HEAD_PT, NOTE_PT, ARROW_PT = 6.2, 5.2, 5.8
HEAD_H, PAD = 11.5, 7.0

PALETTE = {
    'input': ('#5b6470', '#eef0f3'),
    'stage1': ('#6b3fa0', '#f2ecfa'),
    'levels': ('#2e7d4f', '#e8f5ee'),
    'cpf': ('#9c7016', '#fdf3dd'),
    'cpu': ('#2b5fa8', '#e9f0fa'),
    'gpu': ('#b0403a', '#fceded'),
}

KEYWORDS = {'for', 'if', 'int', 'double', 'float', 'const', 'return', 'void', 'parallel'}
TOK = re.compile(r'(//[^\n]*)|([A-Za-z_][A-Za-z_0-9]*)|(\d+)|(\s+)|([^\sA-Za-z_0-9])')
SYNTAX = {'kw': ('#0b5cad', 'bold'), 'num': ('#b35000', 'normal'), 'com': ('#6a737d', 'normal'),
          'pun': ('#666666', 'normal'), 'id': ('#1a1a1a', 'normal'), 'prag': ('#7a3e9d', 'bold')}


def highlight(line):
    """Split one line of C into (text, syntax class) spans."""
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
    """One monospace line, syntax-colored, laid out on a fixed character grid."""
    spans = []
    col = 0
    for text, cls in highlight(line):
        fill, weight = SYNTAX[cls]
        if text.strip():
            style = f' font-weight="{weight}"' if weight != 'normal' else ''
            style += ' font-style="italic"' if cls == 'com' else ''
            spans.append(f'<tspan x="{x + col * CHAR_W:.2f}" fill="{fill}"{style}>{escape(text)}</tspan>')
        col += len(text)
    if not spans:
        return ''
    return (f'<text y="{y:.1f}" font-family="{MONO}" font-size="{CODE_PT}" '
            f'xml:space="preserve">{"".join(spans)}</text>')


def panel_h(lines, notes):
    h = HEAD_H + PAD + len(lines) * CODE_LH
    if notes:
        h += 2.0 + len(notes) * (CODE_LH - 0.9)
    return h + 5.0


def rung_h(items):
    return HEAD_H + PAD + len(items) * 15.0 + 32.0


def panel(x, y, w, h, kind, title, lines, notes=()):
    dark, light = PALETTE[kind]
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3.5" fill="{light}" '
           f'stroke="{dark}" stroke-width="1.0"/>',
           f'<path d="M {x} {y + HEAD_H} V {y + 3.5} A 3.5 3.5 0 0 1 {x + 3.5} {y} '
           f'H {x + w - 3.5} A 3.5 3.5 0 0 1 {x + w} {y + 3.5} V {y + HEAD_H} Z" fill="{dark}"/>',
           f'<text x="{x + 5}" y="{y + 8.3}" font-family="{SERIF}" font-size="{HEAD_PT}" '
           f'font-weight="bold" fill="#ffffff">{escape(title)}</text>']
    ty = y + HEAD_H + PAD + 3.5
    for ln in lines:
        rendered = code_line(x + 6, ty, ln)
        if rendered:
            out.append(rendered)
        ty += CODE_LH
    ty += 2.0
    for nt in notes:
        out.append(f'<text x="{x + 6}" y="{ty:.1f}" font-family="{SERIF}" font-size="{NOTE_PT}" '
                   f'font-style="italic" fill="#3f4650">{escape(nt)}</text>')
        ty += CODE_LH - 0.9
    return out


def rungs(x, y, w, h, title, items):
    """The escalation, one rung per level, each carrying the verdict it returned."""
    dark, light = PALETTE['levels']
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3.5" fill="{light}" '
           f'stroke="{dark}" stroke-width="1.0"/>',
           f'<path d="M {x} {y + HEAD_H} V {y + 3.5} A 3.5 3.5 0 0 1 {x + 3.5} {y} '
           f'H {x + w - 3.5} A 3.5 3.5 0 0 1 {x + w} {y + 3.5} V {y + HEAD_H} Z" fill="{dark}"/>',
           f'<text x="{x + 5}" y="{y + 8.3}" font-family="{SERIF}" font-size="{HEAD_PT}" '
           f'font-weight="bold" fill="#ffffff">{escape(title)}</text>']
    ry = y + HEAD_H + 5.0
    for i, (label, verdict) in enumerate(items):
        out.append(f'<rect x="{x + 5}" y="{ry:.1f}" width="{w - 10}" height="13" rx="2" '
                   f'fill="#ffffff" stroke="{dark}" stroke-width="0.5"/>')
        out.append(f'<text x="{x + 8}" y="{ry + 5.6:.1f}" font-family="{SERIF}" font-size="{NOTE_PT}" '
                   f'font-weight="bold" fill="{dark}">{escape(label)}</text>')
        out.append(f'<text x="{x + 8}" y="{ry + 11.0:.1f}" font-family="{SERIF}" font-size="{NOTE_PT}" '
                   f'font-style="italic" fill="#3f4650">{escape(verdict)}</text>')
        if i + 1 < len(items):
            out.append(f'<path d="M {x + w - 3.5} {ry + 6.5:.1f} q 5 6.5 0 13" fill="none" '
                       f'stroke="{dark}" stroke-width="0.7" stroke-dasharray="1.8,1.4" '
                       'marker-end="url(#tip-levels)"/>')
        ry += 15.0
    out.append(f'<text x="{x + 6}" y="{ry + 6.0:.1f}" font-family="{SERIF}" font-size="{NOTE_PT}" '
               f'font-style="italic" fill="#3f4650">A rung is consulted only</text>')
    out.append(f'<text x="{x + 6}" y="{ry + 12.3:.1f}" font-family="{SERIF}" font-size="{NOTE_PT}" '
               f'font-style="italic" fill="#3f4650">where the one above it</text>')
    out.append(f'<text x="{x + 6}" y="{ry + 18.6:.1f}" font-family="{SERIF}" font-size="{NOTE_PT}" '
               f'font-style="italic" fill="#3f4650">declines. Unknown is read</text>')
    out.append(f'<text x="{x + 6}" y="{ry + 24.9:.1f}" font-family="{SERIF}" font-size="{NOTE_PT}" '
               f'font-style="italic" fill="#3f4650">as a dependence at every one.</text>')
    return out


def arrow(kind, pts, label=None, lx=None, ly=None):
    dark = PALETTE[kind][0]
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    out = [f'<path d="{d}" fill="none" stroke="{dark}" stroke-width="2.0" stroke-linejoin="round" '
           f'marker-end="url(#tip-{kind})"/>']
    if label:
        out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-family="{SERIF}" '
                   f'font-size="{ARROW_PT}" font-weight="bold" fill="{dark}">{escape(label)}</text>')
    return out


def figure(row1, levels, cpf, devices):
    """Row 1: input and the stage-one moves. Row 2: the escalation and the artifact.
    Row 3: the two device commitments."""
    top, gap = 10.0, 20.0
    out = []

    n = len(row1)
    bw = (W - (n - 1) * gap) / n
    r1h = max(panel_h(s[2], s[3]) for s in row1)
    xs = [i * (bw + gap) for i in range(n)]
    for x, spec in zip(xs, row1):
        out += panel(x, top, bw, r1h, *spec[:4])
    for i in range(n - 1):
        y = top + r1h / 2
        out += arrow(row1[i + 1][0], [(xs[i] + bw + 3, y), (xs[i + 1] - 3, y)])

    lw, r2y = 148.0, top + r1h + 34.0
    r2h = max(rung_h(levels[1]), panel_h(cpf[2], cpf[3]))
    out += rungs(0, r2y, lw, r2h, *levels)
    cx = lw + gap
    out += panel(cx, r2y, W - cx, r2h, *cpf)
    out += arrow('levels', [(xs[-1] + bw / 2, top + r1h + 3), (xs[-1] + bw / 2, r2y - 18),
                            (lw / 2, r2y - 18), (lw / 2, r2y - 3)], 'stage 2', xs[-1] + bw / 2 - 26,
                 r2y - 21)
    out += arrow('cpf', [(lw + 3, r2y + r2h / 2), (cx - 3, r2y + r2h / 2)])

    r3y = r2y + r2h + 30.0
    dw = (W - gap) / 2
    dh = [panel_h(s[2], s[3]) for s in devices]
    for i, (spec, h) in enumerate(zip(devices, dh)):
        out += panel(i * (dw + gap), r3y, dw, h, *spec)
    fork = r3y - 16.0
    src = cx + (W - cx) / 2
    for i, kind in enumerate(('cpu', 'gpu')):
        out += arrow(kind, [(src, r2y + r2h + 15), (src, fork), (i * (dw + gap) + dw / 2, fork),
                            (i * (dw + gap) + dw / 2, r3y - 3)])
    out.append(f'<text x="{src:.1f}" y="{r2y + r2h + 11:.1f}" text-anchor="middle" font-family="{SERIF}" '
               f'font-size="{ARROW_PT}" font-weight="bold" fill="#3f4650">'
               'one artifact, one commitment per target</text>')
    return out, r3y + max(dh) + 8.0


def svg(built):
    body, height = built
    markers = '\n'.join(
        f'<marker id="tip-{k}" viewBox="0 0 9 9" refX="7.5" refY="4.5" markerWidth="4.4" '
        f'markerHeight="4.4" orient="auto-start-reverse">'
        f'<path d="M 0.5 0.8 L 8 4.5 L 0.5 8.2 z" fill="{v[0]}"/></marker>'
        for k, v in PALETTE.items())
    return ('<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
            f'width="{W}pt" height="{height:.1f}pt" viewBox="0 0 {W} {height:.1f}">\n'
            f'<defs>\n{markers}\n</defs>\n'
            f'<rect width="{W}" height="{height:.1f}" fill="#ffffff"/>\n'
            + '\n'.join(body) + '\n</svg>\n')


# ---------------------------------------------------------------- figure A
A_ROW1 = [
    ('input', 'Input: a hand-unrolled anti-dependence', [
        'for (int i = 0; i < N - 4; i += 4) {',
        '    a[i]     = a[i + 1] + b[i];',
        '    a[i + 1] = a[i + 2] + b[i + 1];',
        '    a[i + 2] = a[i + 3] + b[i + 2];',
        '    a[i + 3] = a[i + 4] + b[i + 3];',
        '}',
    ], ('No loop here corresponds to a loop in the algorithm,',
        'and no access function is written in the iterator.')),
    ('stage1', 'Stage 1: canonical form', [
        'for (int i = 0; i < N - 1; i++)',
        '    a[i] = a[i + 1] + b[i];',
    ], ('RerollUnrolledLoops. The one ordering constraint is now',
        'written in i: iteration i reads a[i + 1], iteration i + 1',
        'overwrites it. Write-after-read, distance 1, no value flows.')),
]
A_LEVELS = ('Stage 2: three levels', [
    ('(i) recognition', 'no idiom -- declines'),
    ('(ii) integer sets', 'no skew candidate -- not entered'),
    ('(iii) dependence', 'write-after-read, no read-after-write'),
])
A_CPF = ('cpf', 'Canonical parallel form', [
    'for (int i = 0; i < N - 1; i++)      // snapshot the read window',
    '    snap[i] = a[i + 1];',
    '',
    'parallel for (int i = 0; i < N - 1; i++)',
    '    a[i] = snap[i] + b[i];',
], ('BreakAntiDependence, then LoopToMap. The cheap rungs of level three settled this and the',
    'solver was never reached. Hint recorded on the map: "Alternative: buffer only the seam',
    'between chunks. CPU: the seam buffer is worth trying. GPU: a seam costs synchronization."'))
A_DEV = [
    ('cpu', 'Stage 3: CPU -- take the alternative', [
        '#pragma omp parallel for',
        'for (int c = 0; c < P; c++) {',
        '    int lo = c * C, hi = lo + C;',
        '    for (int i = lo; i < hi - 1; i++)',
        '        a[i] = a[i + 1] + b[i];',
        '    a[hi - 1] = seam[c] + b[hi - 1];',
        '}',
    ], ('seam[c] = a[hi] is captured before any chunk writes.',
        'The chunk count is the core count, so the per-chunk',
        'ordering is ordering within one thread\'s own work.')),
    ('gpu', 'Stage 3: GPU -- keep the snapshot', [
        '// kernel 1',
        'snap[i] = a[i + 1];',
        '',
        '// kernel 2',
        'a[i] = snap[i] + b[i];',
    ], ('The chunk count is the thread count, so the per-chunk',
        'ordering becomes a synchronization. The snapshot is a',
        'coalesced copy on a machine built for it.')),
]

# ---------------------------------------------------------------- figure B
B_ROW1 = [
    ('input', 'Input: for i { for j; for k }', [
        'for (int i = 1; i < N; i++) {',
        '    for (int j = 1; j < N; j++)',
        '        aa[j][i] = aa[j - 1][i] + cc[j][i];',
        '    for (int k = 1; k < N; k++)',
        '        bb[i][k] = bb[i - 1][k] + cc[i][k];',
        '}',
    ], ('i is free for the first inner nest and',
        'carried by the second, so it is sequential',
        'for both. Nothing is parallel.')),
    ('stage1', 'Stage 1: distribute', [
        'for (int i = 1; i < N; i++)',
        '    for (int j = 1; j < N; j++)',
        '        aa[j][i] = aa[j - 1][i] + cc[j][i];',
        '',
        'for (int i = 1; i < N; i++)',
        '    for (int k = 1; k < N; k++)',
        '        bb[i][k] = bb[i - 1][k] + cc[i][k];',
    ], ('DistributeProducerConsumerLoop. aa and bb',
        'are distinct and cc is read-only, so the',
        'quotient has no cycle and the split is legal.')),
    ('stage1', 'Stage 1: permute', [
        'for (int j = 1; j < N; j++)',
        '    for (int i = 1; i < N; i++)',
        '        aa[j][i] = aa[j - 1][i] + cc[j][i];',
        '',
        'for (int i = 1; i < N; i++)',
        '    for (int k = 1; k < N; k++)',
        '        bb[i][k] = bb[i - 1][k] + cc[i][k];',
    ], ('LoopStridePermutation bubbles the free',
        'unit-stride i inside the carried j. The',
        'second nest already has that shape.')),
]
B_LEVELS = ('Stage 2: three levels', [
    ('(i) recognition', 'no named operator -- declines'),
    ('(ii) integer sets', 'no skew candidate -- not entered'),
    ('(iii) dependence', 'i and k free -- both become maps'),
])
B_CPF = ('cpf', 'Canonical parallel form', [
    'for (int j = 1; j < N; j++)                  // carried, sequential',
    '    parallel for (int i = 1; i < N; i++)     // free, unit-stride',
    '        aa[j][i] = aa[j - 1][i] + cc[j][i];',
    '',
    'for (int i = 1; i < N; i++)                  // carried, sequential',
    '    parallel for (int k = 1; k < N; k++)     // free, unit-stride',
    '        bb[i][k] = bb[i - 1][k] + cc[i][k];',
], ('One parallel level per nest where the input had none, and each parallel level is the',
    'contiguous one. Both sequential loops carry the verdict proven carried and the level',
    'that returned it. Which level goes where is still open, and that is stage three\'s.'))
B_DEV = [
    ('cpu', 'Stage 3: CPU -- carried outermost, free innermost', [
        'for (int j = 1; j < N; j++) {',
        '    #pragma omp parallel for simd',
        '    for (int i = 1; i < N; i++)',
        '        aa[j][i] = aa[j - 1][i] + cc[j][i];',
        '}',
    ], ('Each parallel iteration walks the array along its',
        'contiguous axis, so the inner level vectorizes.')),
    ('gpu', 'Stage 3: GPU -- the free index is the grid', [
        'int i = blockIdx.x * blockDim.x + threadIdx.x + 1;',
        'if (i < N)',
        '    for (int j = 1; j < N; j++)',
        '        aa[j][i] = aa[j - 1][i] + cc[j][i];',
    ], ('Consecutive threads touch consecutive elements and the',
        'carried index runs inside each thread: the nest becomes',
        'a block-strided recurrence.')),
]

base = '/home/primrose/Work/mpr-paper/ics25template/figs/svg/'
open(base + 'walkthrough-antidep.svg', 'w').write(svg(figure(A_ROW1, A_LEVELS, A_CPF, A_DEV)))
open(base + 'walkthrough-distribute.svg', 'w').write(svg(figure(B_ROW1, B_LEVELS, B_CPF, B_DEV)))
print('written')
