"""Draws signal.svg: the name HAARDIK as fibre-optic light. Text becomes outlines so it looks the same everywhere.

npm install @fontsource/rajdhani && pip install fonttools uharfbuzz brotli && python3 make-signal.py
"""
import io, math, random
import uharfbuzz as hb
from fontTools.ttLib import TTFont

random.seed(11)
W, H = 1200, 560
T, B, M = 84, 372, 236            # letter top, baseline, crossbar
OFF = [-18, -12, -6, 0, 6, 12, 18]  # seven fibres in every stroke
GROUND = '#060a1f'
STATS = [('500+', 'companies onboarded to corporate cards'), ('₹25 Cr+', 'in corporate credit limits managed'),
         ('₹43 Cr+', 'a month in bill payments'), ('20+', 'clients live on connected banking'),
         ('57', 'open source skills for AI agents'), ('23', 'free browser tools on haardik.in')]

_fonts = {}
def font(sub, w):
    if (sub, w) not in _fonts:
        f = TTFont(f'node_modules/@fontsource/rajdhani/files/rajdhani-{sub}-{w}-normal.woff'); f.flavor = None
        b = io.BytesIO(); f.save(b); face = hb.Face(b.getvalue())
        _fonts[sub, w] = hb.Font(face), set(f.getBestCmap()), face.upem
    return _fonts[sub, w]

n = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')
def text(s, x, y, size, w=600):
    d = []
    for ch in s:
        sub = next(k for k in ('latin', 'latin-ext', 'devanagari') if ord(ch) in font(k, w)[1])
        f, _, upem = font(sub, w); b = hb.Buffer(); b.add_str(ch); b.guess_segment_properties(); hb.shape(f, b)
        k = size / upem; X = lambda v: n(x + v * k); Y = lambda v: n(y - v * k); fn = hb.DrawFuncs()
        fn.set_move_to_func(lambda a, b, _: d.append(f'M{X(a)} {Y(b)}'))
        fn.set_line_to_func(lambda a, b, _: d.append(f'L{X(a)} {Y(b)}'))
        fn.set_quadratic_to_func(lambda a, b, c, e, _: d.append(f'Q{X(a)} {Y(b)} {X(c)} {Y(e)}'))
        fn.set_cubic_to_func(lambda a, b, c, e, g, h, _: d.append(f'C{X(a)} {Y(b)} {X(c)} {Y(e)} {X(g)} {Y(h)}'))
        fn.set_close_path_func(lambda _: d.append('Z'))
        f.draw_glyph(b.glyph_infos[0].codepoint, fn); x += b.glyph_positions[0].x_advance * k
    return ''.join(d), x

def offset(pts, o, closed=False):
    """The same line moved sideways by o, with mitred corners, so a bundle stays parallel round a bend."""
    P = pts[:-1] if closed else pts; m = len(P); out = []
    def normal(a, b):
        l = math.dist(a, b); return -(b[1] - a[1]) / l, (b[0] - a[0]) / l
    for i, p in enumerate(P):
        a = P[i - 1] if i or closed else None; b = P[(i + 1) % m] if i < m - 1 or closed else None
        n1 = normal(a, p) if a else normal(p, b); n2 = normal(p, b) if b else n1
        k = 1 + n1[0] * n2[0] + n1[1] * n2[1]
        out.append((p[0] + o * (n1[0] + n2[0]) / k, p[1] + o * (n1[1] + n2[1]) / k))
    return 'M' + 'L'.join(f'{n(x)} {n(y)}' for x, y in out) + ('Z' if closed else '')

LOW, TOP, c = 440, -6, 40         # fibres leave the frame here; corner cut
def letters():
    out = []; x = 96
    def add(w, *paths):
        nonlocal x
        out.append((x, w, paths)); x += w + GAP
    G = lambda w: x + w
    widths = [106, 112, 112, 104, 108, 0, 100]
    global GAP
    GAP = (W - 192 - sum(widths)) / 6
    w = 106; add(w, [(x, LOW), (x, TOP)], [(x+w, LOW), (x+w, TOP)], [(x, LOW), (x, M), (x+w, M), (x+w, TOP)])
    for _ in 'AA':
        w = 112; add(w, [(x, LOW), (x, T+18+c), (x+c, T+18), (x+w-c, T+18), (x+w, T+18+c), (x+w, LOW)], [(x, LOW), (x, M+14), (x+w, M+14), (x+w, LOW)])
    w = 104; add(w, [(x, LOW), (x, T+18), (x+w-c, T+18), (x+w, T+18+c), (x+w, M-c+8), (x+w-c, M+8), (x, M+8)], [(x, LOW), (x, M+8), (x+w-52, M+8), (x+w, M+60), (x+w, LOW)])
    w = 108; add(w, 'closed', [(x, B-18), (x, T+18), (x+w-c, T+18), (x+w, T+18+c), (x+w, B-18-c), (x+w-c, B-18), (x, B-18)])
    add(0, [(x, LOW), (x, TOP)])
    w = 100; add(w, [(x, LOW), (x, TOP)], [(x, LOW), (x, M+26), (x+w, M-74), (x+w, TOP)], [(x, TOP), (x, M-26), (x+w, M+74), (x+w, LOW)])
    return out

def length(d):
    p = [tuple(map(float, q.split())) for q in d.strip('MZ').split('L')]
    if d.endswith('Z'): p.append(p[0])
    return sum(math.dist(a, b) for a, b in zip(p, p[1:]))

fibres, clear, packets = [], [], []
for _, _, paths in letters():
    closed = paths[0] == 'closed'
    for path in paths[1:] if closed else paths:
        clear.append(offset(path, 0, closed))
        lines = [offset(path, o, closed) for o in OFF]; fibres += lines
        for d in random.sample(lines, 4):
            packets.append((d, length(d)))

curtain = ''.join(f'M{x} {TOP}V{LOW}' for x in range(6, W, 12))
rain = [(f'M{x} {LOW}V{TOP}', LOW - TOP) for x in random.sample(range(6, W, 12), 22)]
css = []; moving = ''
def packet(d, L, i, cls, size):
    speed = random.uniform(150, 260) if cls == 'p' else random.uniform(260, 420)
    dur = (L + size) / speed + random.uniform(.4, 2.2); run = 100 * ((L + size) / speed) / dur
    css.append(f'@keyframes m{i}{{0%{{stroke-dashoffset:{size}px}}{run:.0f}%,to{{stroke-dashoffset:{-round(L)}px}}}}')
    return f'<path class="{cls}" d="{d}" stroke-dasharray="{size} {round(L) + size}" style="animation:m{i} {dur:.1f}s linear -{random.uniform(0, dur):.1f}s infinite"/>'
moving += '<g class="r">' + ''.join(packet(d, L, i, 'q', 70) for i, (d, L) in enumerate(rain)) + '</g>'
glow = ''.join(packet(d, L, i + 100, "p", 58) for i, (d, L) in enumerate(packets))

DUR = 21; step = 100 / len(STATS); caps = ''; ticks = ''
for i, (value, label) in enumerate(STATS):
    v, x = text(value, 78, 506, 84, 700); l, end = text(label, x + 22, 506, 45, 600)
    assert end < W - 60, (label, end)
    a, z = i * step, (i + 1) * step
    css.append(f'@keyframes c{i}{{0%,{a:.2f}%{{opacity:0;transform:translateY(16px)}}{a + 1.6:.2f}%,{z - 1.2:.2f}%{{opacity:1;transform:none}}{z:.2f}%,to{{opacity:0;transform:translateY(-10px)}}}}')
    caps += f'<g class="c" style="animation:c{i} {DUR}s linear infinite"><path fill="url(#hue)" d="{v}"/><path fill="#e9f3ff" d="{l}"/></g>'
v, x = text('Haardik Miglani', 78, 504, 62, 700); l, _ = text('builds fintech and developer tools', x + 24, 504, 45, 600)
still = f'<g class="s"><path fill="url(#hue)" d="{v}"/><path fill="#e9f3ff" d="{l}"/></g>'

all_fibres = ''.join(fibres)
open('signal.svg', 'w').write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Haardik Miglani</title>
<desc id="d">The name HAARDIK glows inside a curtain of fibre-optic light while packets of light race through the letters. A line below cycles through his work.</desc>
<defs>
<linearGradient id="hue" gradientUnits="userSpaceOnUse" x1="60" y1="0" x2="1140" y2="0"><stop offset="0" stop-color="#7a6bff"/><stop offset=".35" stop-color="#2f9dff"/><stop offset=".7" stop-color="#35e8dc"/><stop offset="1" stop-color="#d8ff8a"/></linearGradient>
<linearGradient id="fall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".15"/><stop offset=".2" stop-color="#fff"/><stop offset=".82" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="440" fill="url(#fall)"/></mask>
<clipPath id="name"><rect y="{T}" width="{W}" height="{B - T}"/></clipPath>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
<path id="f" d="{all_fibres}"/>
</defs>
<style>
path{{stroke-linejoin:round}}.p,.q,.c{{visibility:hidden}}.p{{stroke:#fff;stroke-width:3.2}}.q{{stroke:#8fd0ff;stroke-width:2}}
@media (prefers-reduced-motion:no-preference){{.p,.q,.c{{visibility:visible}}.s{{visibility:hidden}}{"".join(css)}}}
@media (prefers-reduced-motion:reduce){{.p,.q,.c{{animation:none!important}}}}
</style>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="{GROUND}"/>
<g fill="none" mask="url(#fade)">
<path d="{curtain}" stroke="#4d74c9" stroke-opacity=".3" stroke-width="1.4"/>
{moving}
<path d="{"".join(clear)}" stroke="{GROUND}" stroke-width="58"/>
<use href="#f" stroke="url(#hue)" stroke-opacity=".3" stroke-width="1.6"/>
<g clip-path="url(#name)"><path d="{"".join(clear)}" stroke="url(#hue)" stroke-opacity=".2" stroke-width="46"/><use href="#f" stroke="url(#hue)" stroke-width="3.2"/></g>
{glow}
</g>
{still}{caps}
</g>
</svg>''')
