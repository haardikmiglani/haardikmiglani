"""Shared by the drawings on this profile: outlined text and bundles of parallel light."""
import io, math
import uharfbuzz as hb
from fontTools.ttLib import TTFont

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

def length(d):
    p = [tuple(map(float, q.split())) for q in d.strip('MZ').split('L')]
    if d.endswith('Z'): p.append(p[0])
    return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
