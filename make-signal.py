"""Draws signal.svg: the name HAARDIK as fibre-optic light. Text becomes outlines so it looks the same everywhere.

npm install @fontsource/jetbrains-mono && pip install fonttools uharfbuzz brotli && python3 make-signal.py
"""
import io, math, random
import uharfbuzz as hb
from fontTools.ttLib import TTFont

random.seed(11)
W, H = 1200, 690
T, B, M = 84, 372, 236            # letter top, baseline, crossbar
OFF = [-18, -12, -6, 0, 6, 12, 18]  # seven fibres in every stroke
GROUND = '#060a1f'
RUNS = [('npx roles-skills install --role cto', '4 skills loaded. Your agent is a CTO.'),
        ('skill-audit lint ./skills', '36 checks. 0 scripts run.'),
        ('python3 run.py --check', '200 OK. Wrong data. Caught.'),
        ('open haardik.in/tools', '23 free tools. No sign-up.')]

_fonts = {}
def font(sub, w):
    if (sub, w) not in _fonts:
        f = TTFont(f'node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-{sub}-{w}-normal.woff'); f.flavor = None
        b = io.BytesIO(); f.save(b); face = hb.Face(b.getvalue())
        _fonts[sub, w] = hb.Font(face), set(f.getBestCmap()), face.upem
    return _fonts[sub, w]

n = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')
def text(s, x, y, size, w=600):
    d = []
    for ch in s:
        sub = next(k for k in ('latin', 'latin-ext') if ord(ch) in font(k, w)[1])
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

LOW, TOP, c = 446, -6, 40         # fibres leave the frame here; corner cut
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

fibres, clear, packets, glyphs = [], [], [], []
for _, _, paths in letters():
    first = len(fibres)
    closed = paths[0] == 'closed'
    for path in paths[1:] if closed else paths:
        clear.append(offset(path, 0, closed))
        lines = [offset(path, o, closed) for o in OFF]; fibres += lines
        for d in random.sample(lines, 3):
            packets.append((d, length(d)))
    glyphs.append(''.join(fibres[first:]))

curtain = ''.join(f'M{x} {TOP}V{LOW}' for x in range(6, W, 12))
rain = [(f'M{x} {LOW}V{TOP}', LOW - TOP) for x in random.sample(range(6, W, 12), 22)]
def ray(x):
    # Past the horizon every fibre turns towards the viewer.
    return f'M{x} {LOW}L{n(600 + (x - 600) * 3.4)} {H}'
stems = sorted({round(float(q.split()[0])) for d in fibres for q in d.strip('MZ').split('L') if float(q.split()[1]) >= LOW})
floor = ''.join(ray(x) for x in range(6, W, 12) if all(abs(x - q) > 6 for q in stems)); bright_floor = ''.join(ray(x) for x in stems)
css = []; moving = ''
def packet(d, L, i, cls, size):
    speed = random.uniform(150, 260) if cls == 'p' else random.uniform(260, 420)
    dur = (L + size) / speed + random.uniform(.4, 2.2); run = 100 * ((L + size) / speed) / dur
    css.append(f'@keyframes m{i}{{0%{{stroke-dashoffset:{size}px}}{run:.0f}%,to{{stroke-dashoffset:{-round(L)}px}}}}')
    return f'<path class="{cls}" d="{d}" stroke-dasharray="{size} {round(L) + size}" style="animation:m{i} {dur:.1f}s linear -{random.uniform(0, dur):.1f}s infinite"/>'
rays = ''
for i, x in enumerate(random.sample(stems, 26)):
    d = ray(x); L = length(d); dur = random.uniform(1.6, 3.4)
    css.append(f'@keyframes r{i}{{0%{{stroke-dashoffset:60px}}70%,to{{stroke-dashoffset:{-round(L)}px}}}}')
    rays += f'<path class="p" d="{d}" stroke-dasharray="60 {round(L) + 60}" style="animation:r{i} {dur:.1f}s cubic-bezier(.6,0,1,.6) -{random.uniform(0, dur):.1f}s infinite"/>'
moving += '<g class="r">' + ''.join(packet(d, L, i, 'q', 70) for i, (d, L) in enumerate(rain)) + '</g>'
glow = ''.join(packet(d, L, i + 100, "p", 58) for i, (d, L) in enumerate(packets))

SIZE, LEFT, Y1, Y2, SLOT = 42, 150, 564, 628, 5.2
CH = SIZE * .6; DUR = SLOT * len(RUNS); caps = ''
for i, (cmd, result) in enumerate(RUNS):
    c1, end = text(cmd, LEFT, Y1, SIZE, 600); c2, end2 = text(result, LEFT, Y2, SIZE, 600)
    assert max(end, end2) < W - 90, (cmd, result, end, end2)
    at = lambda sec: f'{100 * (i * SLOT + sec) / DUR:.2f}%'
    k = len(cmd); far = n(k * CH)
    css.append(f'@keyframes c{i}{{0%{{opacity:0}}{at(.02)}{{opacity:1}}{at(SLOT - .1)}{{opacity:1}}{at(SLOT)},to{{opacity:0}}}}'.replace('0%{opacity:0}0.', '0%{opacity:0}0.') if i == 0 else
               f'@keyframes c{i}{{0%,{at(0)}{{opacity:0}}{at(.02)},{at(SLOT - .1)}{{opacity:1}}{at(SLOT)},to{{opacity:0}}}}')
    css.append(f'@keyframes t{i}{{0%,{at(.4)}{{transform:none;animation-timing-function:steps({k},end)}}{at(.4 + k * .045)},to{{transform:translateX({far}px)}}}}')
    css.append(f'@keyframes o{i}{{0%,{at(.75 + k * .045)}{{opacity:0}}{at(.85 + k * .045)},to{{opacity:1}}}}')
    anim = lambda name: f'style="animation:{name}{i} {DUR}s linear infinite"'
    caps += (f'<g class="c" {anim("c")}><path fill="#f2f7ff" d="{c1}"/><g {anim("t")}><rect x="{LEFT}" y="{Y1 - 40}" width="1000" height="54" fill="#070c25"/>'
             f'<rect class="k" x="{LEFT + 2}" y="{Y1 - 35}" width="22" height="44" fill="#7df9e6"/></g><path fill="#7df9e6" d="{c2}" {anim("o")}/></g>')
l1, _ = text('Haardik Miglani', LEFT, Y1, SIZE, 700); l2, _ = text('Tools for developers and AI agents', LEFT, Y2, SIZE, 600)
still = f'<g class="s"><path fill="#f2f7ff" d="{l1}"/><path fill="#7df9e6" d="{l2}"/></g>'
chevron = f'<path d="M106 {Y1 - 30}l15 15.500-15 15.500" fill="none" stroke="#7a6bff" stroke-width="6" stroke-linecap="round"/>'

all_fibres = ''.join(fibres)
lit = ''.join(f'<use href="#g{i}" class="g" style="animation-delay:{.15 + i * .13:.2f}s"/>' for i in range(7))
open('signal.svg', 'w').write(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Haardik Miglani builds tools for developers and AI agents</title>
<desc id="d">The name HAARDIK switches on in fibre-optic light. Light races through the letters and streams towards the viewer, while a terminal types commands from his developer tools.</desc>
<defs>
<linearGradient id="hue" gradientUnits="userSpaceOnUse" x1="60" y1="0" x2="1140" y2="0"><stop offset="0" stop-color="#7a6bff"/><stop offset=".35" stop-color="#2f9dff"/><stop offset=".7" stop-color="#35e8dc"/><stop offset="1" stop-color="#d8ff8a"/></linearGradient>
<linearGradient id="far" gradientUnits="userSpaceOnUse" x1="-1200" y1="0" x2="2400" y2="0"><stop offset=".1" stop-color="#7a6bff"/><stop offset=".4" stop-color="#2f9dff"/><stop offset=".62" stop-color="#35e8dc"/><stop offset=".9" stop-color="#d8ff8a"/></linearGradient>
<linearGradient id="band" gradientUnits="userSpaceOnUse" x1="-500" y1="0" x2="-140" y2="120"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/><animate attributeName="x1" values="-500;1500;1500" keyTimes="0;.45;1" dur="5.2s" begin="1.6s" repeatCount="indefinite"/><animate attributeName="x2" values="-140;1860;1860" keyTimes="0;.45;1" dur="5.2s" begin="1.6s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".15"/><stop offset=".2" stop-color="#fff"/></linearGradient>
<radialGradient id="pool" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#2f7dff" stop-opacity=".5"/><stop offset="1" stop-color="#2f7dff" stop-opacity="0"/></radialGradient>
<mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#top)"/></mask>
<clipPath id="name"><rect y="{T}" width="{W}" height="{B - T}"/></clipPath>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
<clipPath id="panel"><rect x="70" y="502" width="1060" height="150" rx="14"/></clipPath>
{"".join(f'<path id="g{i}" d="{d}"/>' for i, d in enumerate(glyphs))}
<g id="f">{"".join(f'<use href="#g{i}"/>' for i in range(7))}</g>
</defs>
<style>
path{{stroke-linejoin:round}}.p,.q,.c,.w{{visibility:hidden}}.p{{stroke:#fff;stroke-width:3.2}}.q{{stroke:#8fd0ff;stroke-width:2}}
@keyframes on{{0%,14%{{opacity:0}}16%,22%{{opacity:.9}}24%,38%{{opacity:.1}}41%,46%{{opacity:1}}48%,56%{{opacity:.35}}60%,to{{opacity:1}}}}
@keyframes blink{{0%,55%{{opacity:1}}56%,to{{opacity:0}}}}
@media (prefers-reduced-motion:no-preference){{.p,.q,.c,.w{{visibility:visible}}.s{{visibility:hidden}}.g{{animation:on .9s linear backwards}}.k{{animation:blink .9s linear infinite}}{"".join(css)}}}
@media (prefers-reduced-motion:reduce){{.p,.q,.c,.c *{{animation:none!important}}}}
</style>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="{GROUND}"/>
<ellipse cx="600" cy="{LOW}" rx="720" ry="150" fill="url(#pool)"/>
<g fill="none" mask="url(#fade)">
<path d="{curtain}" stroke="#4d74c9" stroke-opacity=".3" stroke-width="1.4"/>
{moving}
<path d="{"".join(clear)}" stroke="{GROUND}" stroke-width="58" clip-path="url(#name)"/>
<use href="#f" stroke="url(#hue)" stroke-opacity=".4" stroke-width="1.8"/>
<g clip-path="url(#name)"><path d="{"".join(clear)}" stroke="url(#hue)" stroke-opacity=".2" stroke-width="46"/><g stroke="url(#hue)" stroke-width="3.2">{lit}</g><use class="w" href="#f" stroke="url(#band)" stroke-width="4"/></g>
{glow}
</g>
<g fill="none"><path d="{floor}" stroke="url(#far)" stroke-opacity=".28" stroke-width="1.6"/><path d="{bright_floor}" stroke="url(#far)" stroke-opacity=".75" stroke-width="2.4"/>{rays}</g>
<rect x="70" y="502" width="1060" height="150" rx="14" fill="#070c25"/>
<g clip-path="url(#panel)">{chevron}{still}{caps}</g>
<rect x="70" y="502" width="1060" height="150" rx="14" fill="none" stroke="url(#hue)" stroke-width="2.5"/>
</g>
</svg>""")
