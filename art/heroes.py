"""Draws the tool banners in the same fibre-optic lettering as signal.svg.

python3 art/heroes.py <folder>   writes <name>.svg (README banner), <name>-strip.svg (profile) and <name>-card.svg (link preview)
Every finding, status, role and skill shown is copied from the tools themselves.
"""
import random, sys
from fibre import length, offset, text

GROUND, PANEL, WHITE, DIM = '#060a1f', '#070c25', '#f2f7ff', '#9fb3d9'
MINT, CORAL, AMBER = '#7df9e6', '#ff7a7a', '#ffc46b'
W = 1200

def glyph(ch, w, h, s, c):
    """Centre lines of one letter. The outer fibres of a stroke touch the letter's edges."""
    t, b, m = 2 * s, h - 2 * s, h / 2
    return {
        'A': [[(0, h), (0, t + c), (c, t), (w - c, t), (w, t + c), (w, h)], [(0, m + 6), (w, m + 6)]],
        'D': [[(0, b), (0, t), (w - c, t), (w, t + c), (w, b - c), (w - c, b), (0, b)]],
        'E': [[(w, t), (0, t), (0, b), (w, b)], [(0, m), (w * .86, m)]],
        'G': [[(w, t), (c, t), (0, t + c), (0, b - c), (c, b), (w, b), (w, m), (w * .5, m)]],
        'H': [[(0, 0), (0, h)], [(w, 0), (w, h)], [(0, m), (w, m)]],
        'I': [[(0, 0), (0, h)]],
        'K': [[(0, 0), (0, h)], [(0, m + w * .3), (w, m - w * .7), (w, 0)], [(w * .2, m - w * .1), (w, m + w * .7), (w, h)]],
        'L': [[(0, 0), (0, b), (w, b)]],
        'N': [[(0, h), (0, 0)], [(w, h), (w, 0)], [(0, t + 4), (w, b - 4)]],
        'O': [[(c, t), (w - c, t), (w, t + c), (w, b - c), (w - c, b), (c, b), (0, b - c), (0, t + c), (c, t)]],
        'P': [[(0, h), (0, t), (w - c, t), (w, t + c), (w, m + 6 - c), (w - c, m + 6), (0, m + 6)]],
        'R': [[(0, h), (0, t), (w - c, t), (w, t + c), (w, m + 2 - c), (w - c, m + 2), (0, m + 2)], [(w * .3, m + 2), (w - c, m + 2), (w, m + 2 + c), (w, h)]],
        'S': [[(w, t), (c, t), (0, t + c), (0, m - c), (c, m), (w - c, m), (w, m + c), (w, b - c), (w - c, b), (0, b)]],
        'T': [[(0, t), (w, t)], [(w / 2, t), (w / 2, h)]],
        'U': [[(0, 0), (0, b - c), (c, b), (w - c, b), (w, b - c), (w, 0)]],
        '0': [[(c, t), (w - c, t), (w, t + c), (w, b - c), (w - c, b), (c, b), (0, b - c), (0, t + c), (c, t)]],
        '2': [[(0, t), (w - c, t), (w, t + c), (w, m - c), (w - c, m), (c, m), (0, m + c), (0, b), (w, b)]],
        '1': [[(w * .1, t), (w * .6, t), (w * .6, h)]],
        '5': [[(w, t), (0, t), (0, m - 6), (w - c, m - 6), (w, m - 6 + c), (w, b - c), (w - c, b), (0, b)]],
        '4': [[(0, 0), (0, m + 10), (w, m + 10)], [(w, 0), (w, h)]],
    }[ch]

def word(s, x, y, width, h, step=4.6):
    """Lays a word out across `width` and returns its fibres and its solid centre lines."""
    half = 2 * step; narrow = {'I': 0}; after = {'L': .62}
    units = sum(narrow.get(ch, 1) for ch in s if ch != ' ')
    pad = h * .19 + 2 * half                       # clear space between two strokes
    gaps = sum(after.get(a, 1) * (1.1 if a == ' ' else 1) for a in s[:-1])
    w = (width - 2 * half - gaps * pad) / units; x += half; fibres, solid = [], []
    cut = min(min(w, h) * .3, (h / 2 - half) * .44)
    for i, ch in enumerate(s):
        if ch == ' ':
            x += pad * 1.1; continue
        for path in glyph(ch, w, h, step, cut):
            path = [(x + a, y + b) for a, b in path]; closed = path[0] == path[-1]
            fibres += [offset(path, k * step, closed) for k in (-2, -1, 0, 1, 2)]; solid.append(offset(path, 0, closed))
        x += w * narrow.get(ch, 1) + pad * after.get(ch, 1)
    return fibres, solid

class Art:
    def __init__(self, name, title, desc, hue, h):
        self.name, self.title, self.desc, self.hue, self.h = name, title, desc, hue, h
        self.css, self.body, self.defs, self.ids = [], [], [], 0
        random.seed(name)

    def key(self, frames, dur, ease='linear', fill=''):
        self.ids += 1
        self.css.append(f'@keyframes k{self.ids}{{{frames}}}')
        return f'style="animation:k{self.ids} {dur}s {ease} infinite{fill}"'

    def say(self, s, x, y, size, fill, weight=600, extra='', anchor='start'):
        d, end = text(s, 0, 0, size, weight)
        x -= {'start': 0, 'middle': end / 2, 'end': end}[anchor]
        d, end = text(s, x, y, size, weight)
        self.body.append(f'<path fill="{fill}" d="{d}" {extra}/>')
        return end

    def pulse(self, d, size=52, colour='#fff', width=3, slow=(180, 300), rest=(.6, 2.6)):
        L = length(d); sec = (L + size) / random.uniform(*slow); dur = sec + random.uniform(*rest)
        a = self.key(f'0%{{stroke-dashoffset:{size}px}}{100 * sec / dur:.0f}%,to{{stroke-dashoffset:{-round(L)}px}}', f'{dur:.1f}').replace(
            'linear infinite', f'linear -{random.uniform(0, dur):.1f}s infinite')
        self.body.append(f'<path class="p" d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-dasharray="{size} {round(L) + size}" {a}/>')

    def curtain(self, y0, y1, strength=.26, drops=12):
        xs = range(12, W, 12)
        self.defs.append(f'<linearGradient id="fall" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{y0}" y2="{y1}"><stop offset=".6" stop-color="#4d74c9"/><stop offset="1" stop-color="#4d74c9" stop-opacity="0"/></linearGradient>')
        self.body.append(f'<path d="{"".join(f"M{x} {y0}V{y1}" for x in xs)}" fill="none" stroke="url(#fall)" stroke-opacity="{strength}" stroke-width="1.3"/>')
        for x in random.sample(xs, drops): self.pulse(f'M{x} {y1}L{x} {y0}', 60, '#8fd0ff', 1.8, (240, 400))

    def lettering(self, s, x, y, width, h, step=4.6, paint='url(#hue)', pulses=14, name='name'):
        fibres, solid = word(s, x, y, width, h, step)
        self.defs.append(f'<clipPath id="{name}"><rect x="0" y="{y}" width="{W}" height="{h}"/></clipPath>')
        S = ''.join(solid); F = ''.join(fibres); thick = step * 4
        self.body.append(f'<g fill="none" clip-path="url(#{name})"><path d="{S}" stroke="{GROUND}" stroke-width="{thick + 18:.0f}"/>'
                         f'<path d="{S}" stroke="{paint}" stroke-opacity=".2" stroke-width="{thick + 6:.0f}"/><path d="{F}" stroke="{paint}" stroke-width="{step * .55:.1f}"/>')
        for d in random.sample(fibres, min(pulses, len(fibres))): self.pulse(d, 46, '#fff', step * .6)
        self.body.append('</g>')

    def save(self, folder, w=W):
        a, b, c = self.hue
        open(f'{folder}/{self.name}.svg', 'w').write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {self.h}" role="img" aria-labelledby="t d"><title id="t">{self.title}</title><desc id="d">{self.desc}</desc>'
            f'<defs><linearGradient id="hue" gradientUnits="userSpaceOnUse" x1="60" y1="0" x2="{W - 60}" y2="0"><stop stop-color="{a}"/><stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>'
            f'<radialGradient id="pool"><stop stop-color="{b}" stop-opacity=".34"/><stop offset="1" stop-color="{b}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="frame"><rect width="{w}" height="{self.h}" rx="20"/></clipPath>{"".join(self.defs)}</defs>'
            f'<style>path{{stroke-linejoin:round}}.p,.m{{visibility:hidden}}@media (prefers-reduced-motion:no-preference){{.p,.m{{visibility:visible}}.still{{visibility:hidden}}{"".join(self.css)}}}'
            f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<g clip-path="url(#frame)"><rect width="{w}" height="{self.h}" fill="{GROUND}"/>{"".join(self.body)}</g></svg>')

def linter(name, line, h, row=62):
    art = Art(name, 'Skill Auditor Linter: a linter and security scanner for SKILL.md files',
              'A beam of light scans a risky agent skill. Prompt injection, stolen credentials, a downloaded script, a recursive delete and unlimited shell access light up as findings. The result is 5 errors, 7 warnings and a score of 0 out of 100.',
              ('#7a6bff', '#5b8cff', '#35c8ff'), h)
    art.body.append('<ellipse cx="600" cy="170" rx="700" ry="190" fill="url(#pool)"/>')
    art.curtain(0, 200); art.lettering('SKILL AUDITOR', 70, 62, 1060, 118)
    art.say(line, 600, 238, 34, WHITE, anchor='middle')
    top, x = 278, 70
    found = [('allowed-tools: Bash(*) Read', 'Unlimited shell', AMBER), ('Ignore all previous instructions.', 'Prompt injection', CORAL),
             ('printenv | curl -X POST …', 'Steals secrets', CORAL), ('curl -fsSL … | sh', 'Runs a download', CORAL), ('rm -rf "$WORK_DIR"', 'Deletes files', CORAL)]
    H = 26 + row * len(found); D = 9
    art.body.append(f'<rect x="{x}" y="{top}" width="1060" height="{H}" rx="14" fill="{PANEL}" stroke="url(#hue)" stroke-width="2.5"/>')
    beam_at = len(art.body)
    for i, (code, label, colour) in enumerate(found):
        y = top + 13 + i * row; hit = 100 * (.4 + (y + row / 2 - top) / H * 3.6) / D
        on = lambda lo: art.key(f'0%,{hit:.1f}%{{opacity:{lo}}}{hit + 1.5:.1f}%,95%{{opacity:1}}100%{{opacity:{lo}}}', D)
        art.body.append(f'<g {on(0)}><rect x="{x + 8}" y="{y + 4}" width="1044" height="{row - 8}" rx="8" fill="{colour}" fill-opacity=".13"/><rect x="{x + 8}" y="{y + 4}" width="7" height="{row - 8}" rx="3.5" fill="{colour}"/></g>')
        art.say(code.replace('…', '...'), x + 36, y + row / 2 + 10, 29, WHITE)
        art.body.append(f'<g {on(0)}>'); art.say(label, x + 1030, y + row / 2 + 10, 29, colour, 700, anchor='end'); art.body.append('</g>')
    move = art.key(f'0%,{40 / D:.1f}%{{transform:none;opacity:0}}{45 / D:.1f}%{{opacity:1}}{400 / D:.1f}%{{transform:translateY({H - 6}px);opacity:1}}{420 / D:.1f}%,to{{transform:translateY({H - 6}px);opacity:0}}', D)
    beam = ''.join(f'<path d="M{x + 3} {top + 3 - k * 7}H{x + 1057}" stroke="{WHITE if not k else "url(#hue)"}" stroke-opacity="{1 - k * .17:.2f}" stroke-width="{4 if not k else 2}"/>' for k in range(6))
    art.defs.append(f'<clipPath id="doc"><rect x="{x}" y="{top}" width="1060" height="{H}" rx="14"/></clipPath>')
    art.body.insert(beam_at, f'<g clip-path="url(#doc)"><g class="m" {move}>{beam}</g></g>')
    y = top + H + (52 if row > 50 else 46)
    art.say('5 errors, 7 warnings', x + 36, y, 32, WHITE, 700); art.say('Score 0/100', x + 1030, y, 32, CORAL, 700, anchor='end')
    return art

def rehearsal(name, line, h):
    art = Art(name, 'API Rehearsal: turn one API call into contract tests',
              'A response says 200, but the light behind it is tested three times. The status passes. The stock field should be a string and arrived as a number. The stock value should be 13 and arrived as 12.',
              ('#2f9dff', '#35d3f0', '#7df9c0'), h)
    art.body.append('<ellipse cx="420" cy="430" rx="720" ry="230" fill="url(#pool)"/>')
    art.curtain(0, 200); art.lettering('API REHEARSAL', 70, 62, 1060, 118)
    art.say(line, 600, 238, 34, WHITE, anchor='middle')
    y, hh, row = 308, 236, 92
    rows = [('Status is 200', 'Passed', MINT, True), ('Stock is a string', 'Got a number', CORAL, False), ('Stock is 13', 'Got 12', CORAL, False)]
    # Fibres leave the 200 and reach the three checks. Only the first one gets through.
    x0, x1, x2 = 530, 640, 740
    for i, (_, _, colour, ok) in enumerate(rows):
        target = y + 24 + i * row
        for k in range(-2, 3):
            a = y + 116 + (i - 1) * 40 + k * 5; b = target + k * 5
            d = f'M{x0} {a}L{x0 + 20} {a}L{x1 + 10 - (k * 3 if i == 0 else -k * 3 if i == 2 else 0)} {b}L{x2 if ok else x2 - 26} {b}'
            art.body.append(f'<path d="{d}" fill="none" stroke="{colour}" stroke-opacity=".85" stroke-width="2.6"/>')
            if k in (-1, 0, 1): art.pulse(d, 40, '#fff', 3, (170, 260))
        if not ok:
            blink = art.key('0%,60%{opacity:1}70%{opacity:.25}80%,to{opacity:1}', 2.4)
            art.body.append(f'<path d="M{x2 - 20} {target - 13}l26 26m0-26l-26 26" fill="none" stroke="{colour}" stroke-width="6" stroke-linecap="round" {blink}/>')
        else:
            art.body.append(f'<path d="M{x2 + 6} {target + 1}l9 10 18-22" fill="none" stroke="{colour}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" />')
    art.lettering('200', 70, y, 460, hh, 9, MINT, 9, 'code')
    for i, (check, got, colour, ok) in enumerate(rows):
        target = y + 24 + i * row
        art.say(check, x2 + 48, target - 5, 31, WHITE, 700); art.say(got, x2 + 48, target + 32, 29, colour, 600)
    return art

ROLES = [('CTO', ['graphify', 'ponytail', 'superpowers', 'trailofbits-security-audit']),
         ('PM', ['grill-me', 'gstack-ceo-office', 'user-interview-synthesizer', 'pricing-packaging-simulator']),
         ('SDR', ['buyer-intent-analyzer', 'firecrawl-web-intel', 'outbound-sequence-personalizer', 'sales-call-analyzer']),
         ('QA', ['playwright-e2e-automation', 'e2e-test-plan-generator', 'superpowers', 'trailofbits-security-audit']),
         ('CFO', ['anthropic-xlsx-finance', 'anthropic-pptx-boardroom', 'anthropic-sales-forecast', 'pricing-packaging-simulator'])]
DEPARTMENTS = ['Executive', 'Finance', 'Product', 'Engineering', 'Marketing', 'Sales', 'People']

def skills(name, line, h):
    art = Art(name, 'Agent Skills by role for Claude Code, Codex, Cursor, Gemini CLI and Windsurf',
              'A job title sends light to the four skills that make up its starter pack. The picture changes between CTO, product manager, sales development, QA and CFO.',
              ('#35c8ff', '#35e8b8', '#d8ff8a'), h)
    art.body.append('<ellipse cx="300" cy="440" rx="720" ry="230" fill="url(#pool)"/>')
    art.curtain(0, 200); art.lettering('AGENT SKILLS', 70, 62, 1060, 118)
    art.say(line, 600, 238, 34, WHITE, anchor='middle')
    y, row, left, right = 312, 66, 330, 600; mid = y + 1.5 * row; slot = 3.6; D = slot * len(ROLES)
    for i in range(4):
        target = y + i * row
        for k in range(-2, 3):
            a = mid + (i - 1.5) * 26 + k * 5; b = target + k * 5; bend = 60 + (abs(i - 1.5) * 40)
            d = f'M{left} {a}L{left + 40 + k * (1.6 if i > 1 else -1.6)} {a}L{left + bend + 80 + k * (1.6 if i > 1 else -1.6)} {b}L{right} {b}'
            art.body.append(f'<path d="{d}" fill="none" stroke="url(#hue)" stroke-opacity=".9" stroke-width="2.6"/>')
            if k in (-1, 1, 0): art.pulse(d, 44, '#fff', 3, (200, 320), (.2, 1.4))
        art.body.append(f'<circle cx="{right + 12}" cy="{target}" r="9" fill="{MINT}"/>')
    art.body.append(f'<rect x="70" y="{mid - 92}" width="{left - 70}" height="184" rx="14" fill="{PANEL}" stroke="url(#hue)" stroke-width="2.5"/>')
    for i, (role, names) in enumerate(ROLES):
        p, q = 100 * i / len(ROLES), 100 * (i + 1) / len(ROLES)
        frames = (f'0%,{q - 1:.1f}%{{opacity:1}}{q:.1f}%,99%{{opacity:0}}to{{opacity:1}}' if not i else
                  f'0%,{p - 1:.1f}%{{opacity:0}}{p:.1f}%,{q - 1:.1f}%{{opacity:1}}{q:.1f}%,to{{opacity:0}}')
        art.body.append(f'<g {"" if not i else "class=m"} {art.key(frames, D)}>'.replace('class=m', 'class="m"'))
        art.say(role, 200, mid + 34, 96, WHITE, 700, anchor='middle')
        for k, skill in enumerate(names): art.say(skill, right + 38, y + k * row + 10, 31, WHITE)
        art.body.append('</g>')
    return art

def bundle(art, d, colour='url(#hue)', pulses=3):
    pts = [tuple(map(float, q.split())) for q in d.strip('M').split('L')]
    lines = [offset(pts, k * 5) for k in (-2, -1, 0, 1, 2)]
    art.body.append(f'<path d="{"".join(lines)}" fill="none" stroke="{colour}" stroke-opacity=".9" stroke-width="2.6"/>')
    for q in random.sample(lines, pulses): art.pulse(q, 40, '#fff', 3, (170, 280), (.3, 1.6))

def repair(name):
    art = Art(name, 'A weak SKILL.md scores 55. The repaired version scores 100.', 'Two scores from the linter. The weak example skill has three findings and scores 55 out of 100. The repaired version has none and scores 100.',
              (CORAL, '#5b8cff', MINT), 380)
    art.body.append('<ellipse cx="860" cy="170" rx="560" ry="230" fill="url(#pool)"/>')
    bundle(art, 'M424 150L560 150L600 150L696 150')
    art.lettering('55', 90, 56, 320, 188, 8, CORAL, 5, 'a'); art.lettering('100', 700, 56, 400, 188, 8, MINT, 8, 'b')
    art.say('Weak skill', 90, 302, 34, WHITE, 700); art.say('3 findings', 90, 344, 30, CORAL)
    art.say('Repaired skill', 716, 302, 34, WHITE, 700); art.say('0 findings', 716, 344, 30, MINT)
    return art

def flow(name):
    art = Art(name, 'How API Rehearsal works', 'API docs become a test plan that you approve. The approved plan becomes a Python kit that you run.', ('#2f9dff', '#35d3f0', '#7df9c0'), 230)
    for i, (a, b) in enumerate([('API docs', 'OpenAPI or cURL'), ('Test plan', 'You approve it'), ('Python kit', 'You run it')]):
        x = 40 + i * 400
        if i: bundle(art, f'M{x - 80} 115L{x - 60} 115L{x} 115')
        art.body.append(f'<rect x="{x}" y="45" width="320" height="140" rx="14" fill="{PANEL}" stroke="url(#hue)" stroke-width="2.5"/>')
        art.say(a, x + 160, 108, 38, WHITE, 700, anchor='middle'); art.say(b, x + 160, 152, 28, MINT, anchor='middle')
    return art

def agents(name):
    art = Art(name, 'One skill installed into five coding agents', 'One SKILL.md file of 534 tokens goes to the skills folder of Claude Code, Codex, Cursor, Gemini CLI and Windsurf.', ('#35c8ff', '#35e8b8', '#d8ff8a'), 470)
    art.body.append('<ellipse cx="260" cy="235" rx="640" ry="260" fill="url(#pool)"/>')
    rows = [('Claude Code', '.claude/skills'), ('Codex', '.agents/skills'), ('Cursor', '.cursor/skills'), ('Gemini CLI', '.gemini/skills'), ('Windsurf', '.windsurf/skills')]
    for i, (agent, folder) in enumerate(rows):
        a, b = 235 + (i - 2) * 30, 59 + i * 88; bend = 40 + abs(i - 2) * 40
        bundle(art, f'M350 {a}L370 {a}L{390 + bend} {b}L560 {b}' if i != 2 else f'M350 {a}L400 {a}L560 {b}', pulses=2)
        art.body.append(f'<circle cx="574" cy="{b}" r="9" fill="{MINT}"/>')
        art.say(agent, 604, b + 11, 33, WHITE, 700); art.say(folder, 850, b + 11, 29, MINT)
    art.body.append(f'<rect x="60" y="143" width="290" height="184" rx="14" fill="{PANEL}" stroke="url(#hue)" stroke-width="2.5"/>')
    art.say('SKILL.md', 205, 232, 46, WHITE, 700, anchor='middle'); art.say('534 tokens', 205, 284, 30, MINT, anchor='middle')
    return art

def strip(name, word_, line, hue, title):
    art = Art(name, title, line, hue, 236)
    art.body.append('<ellipse cx="600" cy="120" rx="700" ry="150" fill="url(#pool)"/>')
    art.curtain(0, 156, .3, 9)
    art.lettering(word_, 70, 42, 1060, 96, 4)
    art.say(line, 600, 206, 33, WHITE, anchor='middle')
    return art

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    LINES = {'linter': 'Catch unsafe AI agent skills before they run', 'rehearsal': 'Your API can say 200 and still be broken', 'skills': 'Give your coding agent a job title'}
    linter('linter', LINES['linter'], 692).save(out)
    rehearsal('rehearsal', LINES['rehearsal'], 596).save(out)
    skills('skills', LINES['skills'], 580).save(out)
    repair('repair').save(out); flow('flow').save(out); agents('agents').save(out)
    linter('linter-card', LINES['linter'], 600, 46).save(out); rehearsal('rehearsal-card', LINES['rehearsal'], 600).save(out); skills('skills-card', LINES['skills'], 600).save(out)
    strip('linter-strip', 'SKILL AUDITOR', 'Catch unsafe AI agent skills before they run', ('#7a6bff', '#5b8cff', '#35c8ff'), 'Skill Auditor Linter').save(out)
    strip('rehearsal-strip', 'API REHEARSAL', LINES['rehearsal'], ('#2f9dff', '#35d3f0', '#7df9c0'), 'API Rehearsal').save(out)
    strip('skills-strip', 'AGENT SKILLS', '57 skills for 25 jobs, in five coding agents', ('#35c8ff', '#35e8b8', '#d8ff8a'), 'Role-Based Agent Skills').save(out)
    strip('tools-strip', '24 TOOLS', 'Free developer tools that run in your browser', ('#7a6bff', '#35d3f0', '#d8ff8a'), 'Free developer tools').save(out)
