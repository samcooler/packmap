"""Paints the Virginia opossum: writes possum.svg next to this file. Then run tools/render_animal.py possum."""
import math, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from furlib import fur
random.seed(41)
R = random
RIM = '#cfe0ff'
UNDER = ["#f3f0ea", "#e4e1dc", "#d2cfd0", "#bdbac0", "#ffffff"]          # white underfur
MIDG = ["#a9a6ae", "#8f8c96", "#c4c1c6", "#77747f", "#dcd9d8"]            # grizzled mix
GUARD = ["#15131a", "#22202a", "#33313c", "#4a4853"]                      # dark-tipped guard hairs
BELLY = ["#efe9df", "#fbf7ef", "#d9d2c9", "#c2bcb8", "#aaa5aa"]
FACE = ["#ffffff", "#f6f3ee", "#ebe7e2", "#dcd8d8", "#fdfbf6"]
FACESH = ["#c9c6d2", "#b5b2c2", "#dcd9de", "#a3a0b2"]
LEGD = ["#15131a", "#201e27", "#2d2b36", "#3c3a47", "#4b4958"]
FARD = ["#100e15", "#191720", "#24222c", "#2f2d39"]
PINK, PINKHI, PINKSH = "#dc9fa2", "#f4cbc6", "#98687a"

jit = lambda v, s=1.2: v + R.gauss(0, s)

# ---------- shapes (walk pose, facing right; ground at y=57) ----------
WBODY = "M18.4 40.6 C18.2 35.4 22.6 31.6 29 31.2 C34 31 38.6 31.8 42 33.4 L46.4 36 L46.2 43.6 C44.6 46.8 40.6 48.2 35 48.2 C30 48.4 25.4 48.6 22.2 47.2 C19.6 46 18.5 43.6 18.4 40.6Z"
HEADP = "M43 39.4 C42.6 35.8 44.6 33 47.6 32.6 C49.8 32.4 51.6 33.8 53.2 35.6 C55.6 37.8 58.2 39.6 59.9 40.7 C60.9 41.3 61.1 42.4 60.5 43 C59.9 43.5 58.8 43.6 57.6 43.6 C54.6 44.3 51.6 45.2 48.8 45.5 C45.6 45.8 43.4 43.6 43 39.4Z"
EAR_N = "M46.3 34.8 C44.2 32.2 43.9 28.6 45.7 27.2 C47.8 25.9 50.4 27.8 50.7 30.6 C50.8 32.4 49.8 33.9 48.5 34.9Z"
EAR_F = "M43.2 34.6 C41.6 32.4 41.5 29.4 43 28.2 C44.7 27.2 46.8 28.7 47 31 C47.1 32.6 46.3 33.8 45.2 34.6Z"
# front leg: shoulder S, elbow E, wrist W
FS, FE, FW = (39, 41.5), (37.2, 47.8), (39.5, 54.5)
F_UP = "M35.6 44 C35 46 35.2 48 36 49.6 L39.6 49.4 C41.2 47.4 42 45.4 42 43.6 C40 42.4 37.4 42.6 35.6 44Z"
F_FORE = "M35.7 47.4 C36 50 37 52.8 37.9 55.2 C38.8 55.8 40.4 55.7 41 55 C41 52.4 40.4 49.6 39.5 47Z"
F_PAW = "M38 53.4 C37.5 55 37.7 56.6 38.6 57 L42.4 57 C42.8 56.2 42 55 41.2 54.5 L41 53.2Z"
# hind leg: hip H, knee K, ankle A
HH, HK, HA = (23, 42), (27.2, 47.6), (22.5, 54.5)
H_THIGH = "M18.6 40.4 C18 44.6 20.6 48.6 25.2 50.8 L29.4 49.6 C30.6 46 30 41.4 28 37.8 C24.6 36.2 20.4 37 18.6 40.4Z"
H_SHANK = "M24.2 46.2 C22.8 49 21.4 52 20.8 54.6 C21.4 55.8 23.2 56.2 24.2 55.6 C25.6 53.4 27.6 50.8 29 48.4Z"
H_PAW = "M20.9 53.4 C20.3 55 20.5 56.6 21.4 57 L27 57 C27.3 56 26 55 24.4 54.5 L24.2 53.2Z"

def body_pal(x, y):
    y = jit(y, 1.3)
    if y < 34.5: return MIDG + UNDER[1:4]
    if y < 43: return UNDER + MIDG[:3]
    return BELLY
def body_flow(x, y): return 176 - (y - 31) * 2.4 + (x < 22) * (22 - x) * -4
def guard_pal(x, y):
    return GUARD if jit(y, 2) < 42 else GUARD[2:] + MIDG[:2]
def head_pal(x, y):
    y = jit(y, .5)
    if x < 45.2 and y < 41: return MIDG + UNDER[:2]
    if y > 43.6 and x < 55: return FACESH + FACE[:2]
    if x < 53 and y < 34.7 + max(0, x - 47) * .42: return MIDG[:4] + GUARD[1:3]
    return FACE
def head_flow(x, y): return math.degrees(math.atan2(y - 42, x - 61.5))
def head_len(x, y):
    d = math.hypot(x - 60.5, y - 42); return (.3, .7) if d < 6 else (.6, 1.2) if d < 11 else (1, 2)

# ---------- helpers of my own: a tapering scaly tube (the bare tail) ----------
def bez(p0, p1, p2, p3, n=10):
    out = []
    for k in range(n + 1):
        u = k / n; a = (1 - u) ** 3; b = 3 * (1 - u) ** 2 * u; c = 3 * (1 - u) * u * u; e = u ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + e * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + e * p3[1]))
    return out
def mix(c1, c2, u):
    u = max(0, min(1, u)); a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(a[i] + (b[i] - a[i]) * u) for i in range(3))
def tube(pts, r0, r1, col, scales=True, cap0=True):
    """pts: centreline; radius r0 -> r1; col(u) -> base colour at 0..1 along it."""
    n = len(pts); L = []; out = []
    for i in range(n):
        ax, ay = pts[max(0, i - 1)]; bx, by = pts[min(n - 1, i + 1)]
        d = math.hypot(bx - ax, by - ay) or 1; nx, ny = -(by - ay) / d, (bx - ax) / d
        if ny > 0: nx, ny = -nx, -ny                     # normal that points up the screen
        r = r0 + (r1 - r0) * i / (n - 1); L.append((pts[i], (nx, ny), r))
    for i in range(n - 1):
        (p, a, r), (q, b, s) = L[i], L[i + 1]; c = col((i + .5) / (n - 1))
        out.append(f'<path d="M{p[0]+a[0]*r:.2f} {p[1]+a[1]*r:.2f}L{q[0]+b[0]*s:.2f} {q[1]+b[1]*s:.2f}L{q[0]-b[0]*s:.2f} {q[1]-b[1]*s:.2f}L{p[0]-a[0]*r:.2f} {p[1]-a[1]*r:.2f}Z" fill="{c}" stroke="{c}" stroke-width=".25" stroke-linejoin="round"/>')
    (p, a, r) = L[0]; out.insert(0, '' if not cap0 else f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r:.2f}" fill="{col(0)}"/>')
    (p, a, r) = L[-1]; out.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r:.2f}" fill="{col(1)}"/>')
    line = lambda k: "M" + "L".join(f"{p[0]+a[0]*r*k:.2f} {p[1]+a[1]*r*k:.2f}" for p, a, r in L)
    out.append(f'<path d="{line(-.62)}" fill="none" stroke="#3a2a44" stroke-opacity=".3" stroke-width="{r0*.5:.2f}" stroke-linecap="butt" stroke-linejoin="round"/>')
    out.append(f'<path d="{line(.62)}" fill="none" stroke="#3a2a44" stroke-opacity=".3" stroke-width="{r0*.5:.2f}" stroke-linecap="butt" stroke-linejoin="round"/>')
    out.append(f'<path d="{line(0)}" fill="none" stroke="#fff1ea" stroke-opacity=".32" stroke-width="{r0*.5:.2f}" stroke-linecap="butt" stroke-linejoin="round"/>')
    if scales:                                            # rings of scales: short cross arcs, offset row by row
        d = ""; steps = int(sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(n - 1)) / .42)
        for k in range(1, steps):
            f = k / steps * (n - 1); i = min(int(f), n - 2); u = f - i
            (p, a, r), (q, b, s) = L[i], L[i + 1]
            x = p[0] + (q[0] - p[0]) * u; y = p[1] + (q[1] - p[1]) * u; rr = (r + (s - r) * u) * .92
            ax_, ay_ = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; tx, ty = -ay_, ax_
            d += f"M{x+ax_*rr:.2f} {y+ay_*rr:.2f}Q{x+tx*.28:.2f} {y+ty*.28:.2f} {x-ax_*rr:.2f} {y-ay_*rr:.2f}"
        out.append(f'<path d="{d}" fill="none" stroke="#5d4456" stroke-opacity=".5" stroke-width=".13"/>')
    out.append(f'<path d="{line(.98)}" fill="none" stroke="{RIM}" stroke-opacity=".3" stroke-width=".2" stroke-linecap="butt" stroke-linejoin="round"/><path d="{line(-.98)}" fill="none" stroke="{RIM}" stroke-opacity=".3" stroke-width=".2" stroke-linecap="butt" stroke-linejoin="round"/>')
    return "".join(out)
TAILC = lambda u: mix("#cfb0ad", "#e4cbc5", u)
norm_ = lambda d: (d + 180) % 360 - 180
# The tail: one long S, cut into NT rigid pieces that each turn about the joint with the piece before.
T_BASE = (20.8, 40.2)
_c = (bez(T_BASE, (18.6, 39.6), (16.6, 37.4), (14, 37.2), 24) + bez((14, 37.2), (11.2, 37), (9.6, 39.6), (9.4, 42.6), 24)[1:]
      + bez((9.4, 42.6), (9.3, 45.2), (10.2, 47.4), (12, 47.3), 20)[1:] + bez((12, 47.3), (13.4, 47.2), (14, 46), (13.4, 45.2), 10)[1:])
_cum = [0]
for _a, _b in zip(_c, _c[1:]): _cum.append(_cum[-1] + math.dist(_a, _b))
T_LEN = _cum[-1]; NT = 16
def _at(sl):
    for i in range(len(_c) - 1):
        if _cum[i + 1] >= sl - 1e-9:
            u = (sl - _cum[i]) / (_cum[i + 1] - _cum[i]); return (_c[i][0] + (_c[i + 1][0] - _c[i][0]) * u, _c[i][1] + (_c[i + 1][1] - _c[i][1]) * u)
    return _c[-1]
T_SEG = [[_at(T_LEN * (i + k / 6) / NT) for k in range(7)] for i in range(NT)]
T_REST = [math.degrees(math.atan2(g[-1][1] - g[0][1], g[-1][0] - g[0][0])) % 360 for g in T_SEG]     # heading of each piece as drawn
for _i in range(1, NT): T_REST[_i] = T_REST[_i - 1] + norm_(T_REST[_i] - T_REST[_i - 1])
T_RAD = lambda f: 1.8 - 1.44 * f ** .85
def tail_piece(i):
    col = lambda u: mix("#221f29", mix("#d9a7aa", "#efcbc8", (i + u) / NT), ((i + u) / NT - .1) / .12)
    out = tube(T_SEG[i], T_RAD(i / NT), T_RAD((i + 1) / NT), col, scales=i > 0, cap0=i == 0)
    if i == 0: out += fur("M22 38.2 L17.8 39.2 L17 40.6 L17.8 42.6 L22 42.4Z", 150, lambda x, y: 172, lambda x, y: (1.2, 2.4), lambda x, y: GUARD + MIDG[:1], widths=(.2, .3), opacity=.75)
    if i == 99: out += fur("M19.4 39.2 L16.8 39.8 L16.6 42.4 L19.2 42.4Z", 40, lambda x, y: 165, lambda x, y: (.8, 1.6), lambda x, y: GUARD[1:] + ["#6d5a66"], widths=(.16, .24), opacity=.6)
    return out
def tail_chain(lo, hi):
    """Nested groups t0..t9; only pieces lo..hi-1 are painted (the root goes behind the body, the rest in front)."""
    out = ""
    for i in reversed(range(NT)): out = f'<g class="possum-t{i}">{tail_piece(i) if lo <= i < hi else ""}{out}</g>'
    return out

# ---------- head ----------
EAR = "M46.4 34.8 C44.7 32.4 44.6 29 46 27.4 C46.8 26.5 48 26.3 49 27 C50.8 28.4 51.2 31.4 50.2 33.4 C49.8 34.2 49.2 34.7 48.6 34.9Z"
def ear(far):
    """A thin, bare, leaf-shaped ear: dark skin, pinkish where the light comes through, veins, pale rim."""
    o = .55 if far else 1
    return f'''<path d="{EAR}" fill="url(#possum-ear{'f' if far else 'n'})" stroke="#6f6a88" stroke-opacity=".6" stroke-width=".14"/>
    <path d="M47.5 34.3 C47.2 31.6 47.4 29.4 47.9 27.5 M47.4 32.8 C46.6 31.6 46 30.4 45.7 29.2 M47.5 31.8 C48.5 30.8 49.4 29.9 50.1 29.3 M47.5 33.5 C48.6 33 49.5 32.4 50.2 31.8 M47.5 30.4 C47 29.6 46.7 28.8 46.6 28" fill="none" stroke="#d3a3ae" stroke-opacity="{.42*o:.2f}" stroke-width=".13" stroke-linecap="round"/>
    <path d="M45.25 30.4 C45.1 29.2 45.4 28.1 46 27.4 C46.8 26.5 48 26.3 49 27 C50 27.8 50.7 29.2 50.85 30.6" fill="none" stroke="#ecdadf" stroke-opacity="{.8*o:.2f}" stroke-width=".2" stroke-linecap="round"/>'''
def head():
    wh = lambda pts, o=.75: "".join(f'<path d="M{a} {b}Q{c} {d} {e} {f}" fill="none" stroke="#eeeaf6" stroke-opacity="{o}" stroke-width=".13" stroke-linecap="round"/>' for a, b, c, d, e, f in pts)
    return f'''<g class="possum-earf"><g transform="translate(43.1 35.9) rotate(-36) scale(.76) translate(-47.5 -34.8)">{ear(True)}</g></g>
  <path d="{HEADP}" fill="url(#possum-face)"/>
  <path d="M43 39.4 C43.2 43.6 45.6 45.8 48.8 45.7 C51.6 45.5 54.6 44.7 57.6 43.9 C54 43.6 50 43.4 47 41.6Z" fill="#a9a6bc" opacity=".55" filter="url(#possum-soft2)"/>
  <path d="M44.4 34.6 C46.4 32.6 49.4 32.6 51.2 34.4 L53.6 36.9 C51.4 36 48.6 35.8 45.6 37.4Z" fill="#6c6975" opacity=".75" filter="url(#possum-soft2)"/>
  <ellipse cx="52.2" cy="38.3" rx="2" ry="1.7" fill="#77717f" opacity=".5" filter="url(#possum-soft2)"/>
  {fur(HEADP, 1100, head_flow, head_len, head_pal, widths=(.2, .3), opacity=.75, curl=.2)}
  {fur("M44.6 34.4 C46.6 32.6 49.4 32.8 51 34.4 L53.2 36.6 L50.4 35.8 L46 36.6Z", 110, lambda x, y: 196, lambda x, y: (.9, 1.8), lambda x, y: GUARD[1:] + MIDG[:2], widths=(.18, .26), opacity=.7)}
  {fur("M43 37 L43.4 43 L46 45.6 L49 45.8 L47 41 Z", 150, lambda x, y: 150, lambda x, y: (1, 1.9), lambda x, y: FACE[1:] + FACESH[:2] + MIDG[:1], widths=(.2, .3), opacity=.8)}
  <path d="M43.6 41.4 C44.4 44.6 46.6 45.6 48.8 45.5 C51.6 45.2 54.6 44.3 57.6 43.6 C54 44.1 50.4 43.9 47.4 42.5 C46 41.8 44.6 41.2 43.6 41.4Z" fill="#55527a" opacity=".42" filter="url(#possum-soft2)"/>
  <ellipse cx="49.4" cy="42.4" rx="2.8" ry="1.1" fill="#7e7b9c" opacity=".28" filter="url(#possum-soft2)"/>
  <path d="M52 37.3 C50.9 35.7 49.5 34.3 48 33.5" fill="none" stroke="#4a4752" stroke-opacity=".4" stroke-width="1.1" stroke-linecap="round" filter="url(#possum-soft2)"/>
  {fur("M51.5 37.3 L52.9 36.7 L49.8 33.4 L47.6 33 L48 34.6Z", 80, lambda x, y: 224, lambda x, y: (.8, 1.5), lambda x, y: GUARD[1:] + MIDG[1:4], widths=(.16, .24), opacity=.6)}
  <path d="M47.4 32.7 C49.8 32.5 51.6 33.9 53.2 35.7 C55.6 37.9 58 39.6 59.6 40.6" fill="none" stroke="{RIM}" stroke-opacity=".6" stroke-width=".3" stroke-linecap="round"/>
  <g class="possum-earn"><g transform="translate(47.5 34.8) rotate(-18) scale(.84) translate(-47.5 -34.8)">{ear(False)}
    {fur("M45.4 33.4 L49.2 33.6 L48.6 35.4 L45.8 35.4Z", 40, lambda x, y: 262, lambda x, y: (.7, 1.4), lambda x, y: FACE[:3] + MIDG[:2], widths=(.18, .26), opacity=.8)}</g></g>
  <path d="M58.7 43.7 C57.2 44.1 55.4 44.4 54 44.5" fill="none" stroke="#dda6b0" stroke-opacity=".5" stroke-width=".28" stroke-linecap="round"/>
  <path d="M59.5 43.1 C57.6 43.6 54.8 44 52.4 44.1" fill="none" stroke="#2a1c2a" stroke-opacity=".9" stroke-width=".34" stroke-linecap="round"/>
  <g class="possum-nose"><g transform="translate(59.3 42.1) scale(.88) translate(-59.3 -42.1)">
    <path d="M59.3 40.6 C60.3 40.3 61.3 41 61.3 42 C61.3 42.9 60.6 43.4 59.8 43.3 C59 43.2 58.6 42.6 58.6 41.8 C58.6 41.2 58.8 40.8 59.3 40.6Z" fill="#ee7f95"/>
    <path d="M58.8 42.5 C59.3 43.2 60.4 43.4 61.1 42.7" fill="none" stroke="#b34a66" stroke-opacity=".8" stroke-width=".3" stroke-linecap="round"/>
    <circle cx="59.9" cy="41.2" r=".24" fill="#fff" opacity=".95"/>
    <path d="M59.4 40.8 C60.1 40.6 60.8 40.9 61 41.5" fill="none" stroke="#ffd9dc" stroke-opacity=".9" stroke-width=".28" stroke-linecap="round"/>
    <path d="M60.3 42.1 q.5 .1 .6 .6" fill="none" stroke="#6b2c40" stroke-width=".32" stroke-linecap="round"/>
  </g></g>
  <path d="M50.5 38.3 C51.3 36.8 53.3 36.7 54.5 38.1 C53.5 39.6 51.5 39.7 50.5 38.3Z" fill="#3a3340" opacity=".5"/>
  <ellipse cx="57.3" cy="42.3" rx="2" ry=".9" fill="#e7b3ba" opacity=".3" filter="url(#possum-soft2)"/>
  <path d="M51 38.35 C51.8 38.85 52.8 38.8 53.5 38.2" fill="none" stroke="#2a2030" stroke-width=".3" stroke-linecap="round"/>
  <g class="possum-blink">
    <ellipse cx="52.2" cy="38.3" rx="1.48" ry="1.3" fill="none" stroke="#2f2636" stroke-opacity=".5" stroke-width=".3"/>
    <ellipse cx="52.2" cy="38.3" rx="1.28" ry="1.12" fill="#2a2030"/>
    <ellipse cx="52.2" cy="38.3" rx="1.05" ry=".98" fill="#07060a"/>
    <path d="M51.3 38.8 A1.05 .98 0 0 0 53.1 38.8" fill="none" stroke="#4b4660" stroke-opacity=".8" stroke-width=".2"/>
    <circle cx="51.85" cy="37.9" r=".3" fill="#fff"/>
    <circle cx="52.65" cy="38.65" r=".13" fill="#cfe0ff" opacity=".8"/>
  </g>
  <g class="possum-whisk">{wh([(57.6,42.6,55,45.6,52.2,48.2),(57.2,42.8,54.2,45,50.6,46.6),(57.9,42.9,56.2,46.4,54.4,49.2),(56.8,42.2,53.6,43.4,50,43.6),(57.4,41.6,55,39.4,52.6,35.2),(57,42.5,53,44.6,49.4,45)])}
    {wh([(48.6,43.6,46.6,46.4,44.8,48.6),(48.2,43.4,45.8,45.2,43.4,46.6),(52.4,37,51.6,34.6,50,32.6)], .5)}</g>'''

# ---------- feet: hand-like, pink, five spread digits with small pale claws ----------
def digits(root, tips, far=False, claws=True):
    c, hi = (PINKSH, "#c08e98") if far else (PINK, PINKHI)
    d = "".join(f"M{root[0]+i*.12:.2f} {root[1]-.3+i*.22:.2f}Q{(root[0]+x)/2:.2f} {(root[1]+y)/2-.5:.2f} {x} {y}" for i, (x, y) in enumerate(tips))
    out = f'<path d="{d}" fill="none" stroke="#3b2433" stroke-opacity=".7" stroke-width=".72" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{c}" stroke-width=".44" stroke-linecap="round"/>'
    out += f'<path d="{"".join(f"M{(root[0]+x)/2:.2f} {(root[1]+y)/2-.45:.2f}l.5 0" for x, y in tips)}" fill="none" stroke="{hi}" stroke-opacity=".85" stroke-width=".22" stroke-linecap="round"/>'
    if claws: out += f'<path d="{"".join(f"M{x+.2:.2f} {y:.2f}l.55 .22" for x, y in tips)}" fill="none" stroke="{"#9b93a0" if far else "#f7f1e8"}" stroke-width=".24" stroke-linecap="round"/>'
    return out
def hand(far=False):
    return (f'<path d="M39.8 55.7 C40.6 55.2 41.5 55.4 42.1 56 L42.1 57 L39.6 57Z" fill="{PINKSH if far else "#c98890"}"/>'
            + digits((41.7, 56.1), [(44.2, 54.2), (45.2, 55), (45.6, 56), (45.1, 56.8)], far)
            + f'<path d="M40.4 56.6 L39.5 56.9" stroke="{PINKSH if far else PINK}" stroke-width=".6" stroke-linecap="round"/>'
            + ('' if far else '<path d="M38.2 53.6 C37.8 55 37.9 56.2 38.5 56.8" fill="none" stroke="#7f8bb2" stroke-opacity=".5" stroke-width=".25" stroke-linecap="round"/>'))
def hindfoot(far=False):
    return (f'<path d="M24.2 55.9 C25.2 55.4 26.4 55.6 27 56.2 L27 57 L23.4 57Z" fill="{PINKSH if far else "#c98890"}"/>'
            + digits((26.6, 56.2), [(29, 54.5), (30, 55.3), (30.3, 56.1), (29.7, 56.8)], far)
            + f'<path d="M24.8 56.5 L23.7 56.85" stroke="{PINKSH if far else PINK}" stroke-width=".72" stroke-linecap="round"/>')

def leg_pal(x, y):
    y = jit(y, 1.2)
    return UNDER[:4] + MIDG if y < 46.5 else MIDG[1:4] + GUARD if y < 49 else LEGD
def far_pal(x, y):
    y = jit(y, 1.2)
    return MIDG[1:4:2] + GUARD[2:] if y < 44 else FARD
def leg_front(far=False):
    c = "possum-far" if far else "possum-near"; k = .65 if far else 1; pal = far_pal if far else leg_pal
    f = lambda d, n, fl, ln=(.8, 1.7): fur(d, int(n * k), fl, lambda x, y: ln, pal, widths=(.22, .34), opacity=.75)
    g = "url(#possum-farleg)" if far else "url(#possum-leg)"
    edge = "" if far else '<path d="M39.7 47.6 C40.3 50 40.8 52.4 40.8 54.6" fill="none" stroke="#8f9bc4" stroke-opacity=".5" stroke-width=".28" stroke-linecap="round"/>'
    return f'''<g class="possum-fa {c}"><path d="{F_UP}" fill="{g}"/>{f(F_UP, 330, lambda x, y: 112, (1.2, 2.6))}
      <g class="possum-fb {c}"><path d="{F_FORE}" fill="{g}"/>{f(F_FORE, 260, lambda x, y: 78)}{edge}
        {fur("M35.6 47.6 L36.8 47.4 L38.2 55 L37.4 55Z", int(30*k), lambda x, y: 130, lambda x, y: (.7, 1.4), pal, opacity=.7)}
        <g class="possum-fc {c}"><path d="{F_PAW}" fill="{'#17151d' if far else '#22202a'}"/>{f(F_PAW, 70, lambda x, y: 60, (.5, 1))}{hand(far)}</g></g></g>'''
def leg_hind(far=False):
    c = "possum-far" if far else "possum-near"; k = .65 if far else 1; pal = far_pal if far else leg_pal
    f = lambda d, n, fl, ln=(.8, 1.7): fur(d, int(n * k), fl, lambda x, y: ln, pal, widths=(.22, .34), opacity=.75)
    g = "url(#possum-farleg)" if far else "url(#possum-leg)"
    extra = "" if far else (fur(H_THIGH, 170, lambda x, y: 128, lambda x, y: (2, 3.6), lambda x, y: GUARD, widths=(.16, .24), opacity=.6, curl=.8)
                            + '<path d="M28.6 48.8 C27.4 50.8 25.8 53 24.6 55" fill="none" stroke="#8f9bc4" stroke-opacity=".45" stroke-width=".28" stroke-linecap="round"/>'
                            + '<path d="M18.9 41 C18.6 45 21.2 48.8 25.2 50.5" fill="none" stroke="#24222c" stroke-opacity=".5" stroke-width="1.1" stroke-linecap="round" filter="url(#possum-soft2)"/>'
                            + '<path d="M27.6 38 C29.8 41.4 30.4 45.8 29.3 49.2" fill="none" stroke="#ffffff" stroke-opacity=".42" stroke-width=".7" stroke-linecap="round" filter="url(#possum-soft2)"/>')
    over = (f'<path d="M19.6 40.6 C19.4 44.4 21.6 47.8 25.4 49.8 L28.8 48.8 C29.8 45.6 29.2 41.8 27.6 38.8 C24.6 37.4 21.2 38 19.6 40.6Z" fill="{g}"/>' + f(H_THIGH, 620, lambda x, y: 134, (1.6, 3.2))
            + ("" if far else fur(H_THIGH, 150, lambda x, y: 138, lambda x, y: (2.4, 4.2), lambda x, y: ["#ffffff", "#f3f0ea", "#e4e1dc"], widths=(.13, .2), opacity=.7, curl=.9)
               + fur("M19 39.6 C21 36.6 25 36.2 28.4 38 L28.8 40 C25.4 38.6 22 39 20 41.4Z", 160, lambda x, y: 160, lambda x, y: (2, 3.8), body_pal, widths=(.24, .36), opacity=.7)))
    return f'''<g class="possum-ha {c}"><path d="{H_THIGH}" fill="{g}"/>{f(H_THIGH, 520, lambda x, y: 132, (1.4, 3))}
      <g class="possum-hb {c}"><path d="{H_SHANK}" fill="{'#17151d' if far else '#22202a'}"/>{f(H_SHANK, 260, lambda x, y: 118)}
        <g class="possum-hc {c}"><path d="{H_PAW}" fill="{'#17151d' if far else '#22202a'}"/>{f(H_PAW, 90, lambda x, y: 50, (.5, 1))}{hindfoot(far)}</g></g>{over}{extra}</g>'''

# ---------- skeleton: one rig, posed by joint angles; the legs are solved by inverse kinematics ----------
K = 1.06          # the whole animal is drawn 1.06x, standing on the same ground line
W = 1.0           # seconds per walk cycle
S = 8             # seconds per idle loop
RISE = 1.0        # seconds to stand up; sitting down takes the same
PS = -52          # trunk angle when sitting (tips back about the shoulder)
NECK_SIT, NECK_WALK = 47, 0
HP, PT = (24, 46), (6.5, 8.6)      # the trunk tips back about the hips and the rump drops to the ground
def pose_pt(p, k=1):
    q = rot(p, PS * k, HP); return (q[0] + PT[0] * k, q[1] + PT[1] * k)
def unpose_pt(p, k=1): return rot((p[0] - PT[0] * k, p[1] - PT[1] * k), -PS * k, HP)
OFF = {('h', 'near'): (0, 0), ('h', 'far'): (3.2, 0), ('f', 'near'): (0, 0), ('f', 'far'): (-3.2, 0)}
PHASE = {('h', 'near'): 0, ('f', 'near'): .75, ('h', 'far'): .5, ('f', 'far'): .25}     # lateral-sequence walk
LEG = {'f': (FS, FE, FW), 'h': (HH, HK, HA)}
STANCE, STRIDE, LIFT = .6, 6.0, 2.2
SIT_ANKLE = {('h', 'near'): (31, 54.5), ('h', 'far'): (33.4, 54.5), ('f', 'near'): (41.2, 48.4), ('f', 'far'): (39.4, 49.6)}      # world positions; front paws held just off the ground
SIT_FOOT = {'h': 0, 'f': 38}

lerp = lambda a, b, e: a + (b - a) * e
ang = lambda a, b: math.atan2(b[1] - a[1], b[0] - a[0])
norm = lambda d: (d + 180) % 360 - 180
def rot(p, deg, o):
    a = math.radians(deg); x, y = p[0] - o[0], p[1] - o[1]
    return (o[0] + x * math.cos(a) - y * math.sin(a), o[1] + x * math.sin(a) + y * math.cos(a))
def ik(kind, target):
    """Joint angles (deg) of the upper and lower segment that put the wrist/ankle at target (in the leg's own frame)."""
    s, e, w = LEG[kind]; l1 = math.dist(s, e); l2 = math.dist(e, w)
    d = max(abs(l1 - l2) + .05, min(l1 + l2 - .02, math.dist(s, target))); base = ang(s, target)
    a = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    th1 = base + (a if kind == 'f' else -a)          # elbow points back, knee points forward
    el = (s[0] + l1 * math.cos(th1), s[1] + l1 * math.sin(th1))
    tx, ty = s[0] + d * math.cos(base), s[1] + d * math.sin(base)
    A = norm(math.degrees(th1 - ang(s, e))); B = norm(math.degrees(math.atan2(ty - el[1], tx - el[0]) - ang(e, w)) - A)
    return A, B
def walk_foot(kind, p):
    """Where the wrist/ankle is, and how the foot is tilted, at cycle position p (0 = touch-down)."""
    x0, y0 = LEG[kind][2]; p %= 1
    if p <= STANCE: return (x0 + STRIDE / 2 - STRIDE * p / STANCE, y0), 0
    u = (p - STANCE) / (1 - STANCE); sn = math.sin(math.pi * u)
    return (x0 - STRIDE / 2 + STRIDE * (1 - math.cos(math.pi * u)) / 2, y0 - LIFT * sn - .5 * math.sin(math.pi * min(1, u * 2.2))), 34 * sn * (1 - 1.45 * u)
def walk_angles(kind, p):
    t, foot = walk_foot(kind, p); A, B = ik(kind, t); return A, B, foot - A - B
smooth = lambda u: u * u * (3 - 2 * u)
def rise_pose(u):
    e = smooth(max(0, (u - .12) / .88)); return PS * (1 - e), e
def rise_angles(kind, side, u):
    P, e = rise_pose(u); k = 1 - e; off = OFF[(kind, side)]; ph = PHASE[(kind, side)]
    tw, fw = walk_foot(kind, ph); tw = (tw[0] + off[0], tw[1] + off[1]); ts = SIT_ANKLE[(kind, side)]
    hop = math.sin(math.pi * e) * (.9 if kind == 'h' else 0)
    t = (ts[0] + (tw[0] - ts[0]) * e, ts[1] + (tw[1] - ts[1]) * e - hop); foot = lerp(SIT_FOOT[kind], fw, e)
    if kind == 'h': t = unpose_pt(t, k); foot -= P          # hind legs hang from the tipped trunk
    else: d = pose_pt(FS, k); t = (t[0] - d[0] + FS[0], t[1] - d[1] + FS[1])      # front legs hang from the raised shoulder, upright
    A, B = ik(kind, (t[0] - off[0], t[1] - off[1])); return A, B, foot - A - B

def frames(name, fn, n):
    return f'@keyframes {name} {{ ' + ' '.join(f'{100*k/n:.2f}% {{ transform: {fn(k/n)}; }}' for k in range(n + 1)) + ' }'
r_ = lambda a: f'rotate({a:.2f}deg)'
NW, NR = 25, 16
PIV = {'fa': FS, 'fb': FE, 'fc': FW, 'ha': HH, 'hb': HK, 'hc': HA}
css = ['.an-possum * { transform-box: view-box; }']
for kind in 'fh':
    for i, j in enumerate('abc'):
        css.append(frames(f'possum-{kind}{j}', lambda u, i=i, kind=kind: r_(walk_angles(kind, u)[i]), NW))
        for side in ('near', 'far'):
            ph = PHASE[(kind, side)]; sel = f'.an-possum .possum-{kind}{j}.possum-{side}'; nm = f'possum-{kind}{j}-{side}-up'
            sit = rise_angles(kind, side, 0)[i]; ox, oy = PIV[kind + j]
            css += [f'{sel} {{ transform-origin: {ox}px {oy}px; transform: {r_(sit)}; }}',
                    f'.moving {sel} {{ animation: possum-{kind}{j} {W}s linear infinite; animation-delay: -{ph*W:.3f}s; }}',
                    f'.rising {sel} {{ animation: {nm} {RISE}s linear both; }}',
                    f'.settling {sel} {{ animation: {nm} {RISE}s linear both reverse; }}',
                    frames(nm, lambda u, i=i, kind=kind, side=side: r_(rise_angles(kind, side, u)[i]), NR)]

def part(cls, origin, sit, walk, rise=None, idle='', walk_period=W, n=12):
    """A part with a sitting transform, a walk-loop transform walk(t) and a tween between them. sit: str; walk(u): str; rise(e): str."""
    out = [f'.an-possum .{cls} {{ transform-origin: {origin}; transform: {sit}; {idle} }}',
           f'.moving .an-possum .{cls} {{ animation: {cls}-walk {walk_period}s linear infinite; }}',
           f'.rising .an-possum .{cls} {{ animation: {cls}-up {RISE}s linear both; }}',
           f'.settling .an-possum .{cls} {{ animation: {cls}-up {RISE}s linear both reverse; }}',
           frames(f'{cls}-walk', walk, n), frames(f'{cls}-up', rise, NR)]
    return out
sn = lambda u, ph=0: math.sin(2 * math.pi * u - ph)
sh = f'{FS[0]}px {FS[1]}px'
pz = lambda k: f'translate({PT[0]*k:.2f}px, {PT[1]*k:.2f}px) rotate({PS*k:.2f}deg)'
css += part('possum-pose', f'{HP[0]}px {HP[1]}px', pz(1), lambda u: pz(0), lambda u: pz(1 - rise_pose(u)[1]), n=1)
css += part('possum-unpose', sh, r_(-PS), lambda u: 'rotate(0deg)', lambda u: r_(-rise_pose(u)[0]), n=1)
neck_w = lambda u: -1 + 1.6 * sn(u * 2, .6)
def neck_rise(u):
    e = rise_pose(u)[1]; return r_(lerp(NECK_SIT, neck_w(0), e) + 9 * math.sin(math.pi * smooth(u)) ** 2)
css += part('possum-neck', '45px 39.4px', r_(NECK_SIT), lambda u: r_(neck_w(u)), neck_rise, idle=f'animation: possum-sniff {S}s ease-in-out infinite;')
# tail: every piece has a heading (degrees, 0 = pointing forward along the ground, 180 = straight out behind).
def tail_sit(f, curl=0):
    """Sitting: out of the rump, round and down onto the ground, then forward in front of the near haunch, tip turned up."""
    sl = f * T_LEN
    if sl < 5.9: return lerp(176, 0, smooth(max(0, (sl - .3) / 5.6)))
    if sl < T_LEN - 9: return -1.0 * (sl - 5.9) / 4
    return -1.0 * (T_LEN - 14.9) / 4 - (215 + curl) * ((sl - T_LEN + 9) / 9) ** 1.25
def tail_walk(i, u): return T_REST[i] + (.6 + 2.4 * i / NT) * sn(u, 2.6 * i / NT)
def tail_rise(i, u):
    e = rise_pose(u)[1]; w = smooth(max(0, min(1, e * 1.5 - .5 * (i + .5) / NT)))      # it lifts from the root outwards
    return lerp(tail_sit((i + .5) / NT), tail_walk(i, 0), w)
def tail_css():
    out = []
    for i in range(NT):
        def joint(head, P, i=i):                     # head(i) -> world heading of piece i; P = trunk angle
            return (head(i) - T_REST[i]) - ((head(i - 1) - T_REST[i - 1]) if i else P)
        sit = joint(lambda k: tail_sit((k + .5) / NT), PS); cls = f'possum-t{i}'; o = T_SEG[i][0]
        idle = ''
        if i >= NT - 6:
            sit2 = joint(lambda k: tail_sit((k + .5) / NT, 30), PS)
            idle = f'animation: {cls}-idle {S/2}s ease-in-out infinite;'; out.append(f'@keyframes {cls}-idle {{ 0%, 100% {{ transform: {r_(sit)}; }} 50% {{ transform: {r_(sit2)}; }} }}')
        out += [f'.an-possum .{cls} {{ transform-origin: {o[0]:.2f}px {o[1]:.2f}px; transform: {r_(sit)}; {idle} }}',
                f'.moving .an-possum .{cls} {{ animation: {cls}-walk {W}s linear infinite; }}',
                f'.rising .an-possum .{cls} {{ animation: {cls}-up {RISE}s linear both; }}',
                f'.settling .an-possum .{cls} {{ animation: {cls}-up {RISE}s linear both reverse; }}',
                frames(f'{cls}-walk', lambda u: r_(joint(lambda k: tail_walk(k, u), 0)), 12),
                frames(f'{cls}-up', lambda u: r_(joint(lambda k: tail_rise(k, u), rise_pose(u)[0])), 32)]
    return out
css += tail_css()
css += part('possum-bob', '32px 40px', 'translateY(0px)', lambda u: f'translateY({-.3 + .3 * math.cos(4 * math.pi * u):.3f}px)', lambda u: 'translateY(0px)')
css.append(f"""
  .an-possum .possum-rock {{ transform-origin: 32px 52px; animation: possum-breathe {S/4}s ease-in-out infinite; }}
  .moving .an-possum .possum-rock, .rising .an-possum .possum-rock, .settling .an-possum .possum-rock {{ animation: none; }}
  .an-possum .possum-blink {{ transform-origin: 52.2px 38.3px; animation: possum-blink {S/2}s linear infinite; }}
  .an-possum .possum-nose {{ transform-origin: 58.6px 42px; animation: possum-nose {S}s linear infinite; }}
  .an-possum .possum-whisk {{ transform-origin: 57.4px 42.6px; animation: possum-whisk {S}s linear infinite; }}
  .an-possum .possum-earn {{ transform-origin: 47.5px 34.8px; animation: possum-ear {S}s ease-in-out infinite; }}
  .an-possum .possum-earf {{ transform-origin: 43.1px 35.9px; animation: possum-ear {S}s ease-in-out infinite; animation-delay: -{S*.06:.2f}s; }}
  .moving .an-possum .possum-nose, .moving .an-possum .possum-whisk, .moving .an-possum .possum-earn, .moving .an-possum .possum-earf,
  .rising .an-possum .possum-nose, .rising .an-possum .possum-whisk, .rising .an-possum .possum-earn, .rising .an-possum .possum-earf,
  .settling .an-possum .possum-nose, .settling .an-possum .possum-whisk, .settling .an-possum .possum-earn, .settling .an-possum .possum-earf {{ animation: none; }}
  @keyframes possum-breathe {{ 0%, 100% {{ transform: scale(1, 1); }} 50% {{ transform: scale(1.012, 1.02); }} }}
  @keyframes possum-blink {{ 0%, 60%, 65%, 100% {{ transform: scaleY(1); }} 62.5% {{ transform: scaleY(.08); }} }}
  @keyframes possum-sniff {{ 0%, 16%, 44%, 100% {{ transform: rotate({NECK_SIT}deg); }} 22%, 27% {{ transform: rotate({NECK_SIT-12}deg); }} 31%, 37% {{ transform: rotate({NECK_SIT-7}deg); }} }}
  @keyframes possum-nose {{ 0%, 18%, 42%, 100% {{ transform: translate(0, 0) rotate(0deg); }} {' '.join(f'{p}% {{ transform: translate({.12 if i%2 else 0}px, {-.3 if i%2 else .05}px) rotate({-9 if i%2 else 2}deg); }}' for i, p in enumerate(range(20, 41, 2)))} }}
  @keyframes possum-whisk {{ 0%, 18%, 42%, 100% {{ transform: rotate(0deg); }} {' '.join(f'{p}% {{ transform: rotate({-6 if i%2 else 4}deg); }}' for i, p in enumerate(range(20, 41, 2)))} }}
  @keyframes possum-ear {{ 0%, 62%, 82%, 100% {{ transform: rotate(0deg) scaleX(1); }} 68%, 74% {{ transform: rotate(-17deg) scaleX(.78); }} }}""")
CSS = '\n  '.join(c for c in css if c)

wrap = lambda inner: f'<g class="possum-bob"><g class="possum-pose"><g class="possum-rock">{inner}</g></g></g>'
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" class="an an-possum" viewBox="0 0 64 64" data-walk="{W}" data-sit="{S}" data-rise="{RISE}">
<defs>
  <linearGradient id="possum-coat" gradientUnits="userSpaceOnUse" x1="0" y1="31" x2="0" y2="49"><stop offset="0" stop-color="#4d4a56"/><stop offset=".3" stop-color="#8d8a94"/><stop offset=".7" stop-color="#bdb9bc"/><stop offset="1" stop-color="#ded7cd"/></linearGradient>
  <linearGradient id="possum-face" gradientUnits="userSpaceOnUse" x1="0" y1="32" x2="0" y2="46"><stop offset="0" stop-color="#c9c6cc"/><stop offset=".4" stop-color="#f1eee9"/><stop offset="1" stop-color="#cfccd6"/></linearGradient>
  <linearGradient id="possum-leg" gradientUnits="userSpaceOnUse" x1="0" y1="38" x2="0" y2="50"><stop offset="0" stop-color="#a9a6ae"/><stop offset=".6" stop-color="#85828c"/><stop offset=".85" stop-color="#4a4752"/><stop offset="1" stop-color="#22202a"/></linearGradient>
  <linearGradient id="possum-farleg" gradientUnits="userSpaceOnUse" x1="0" y1="38" x2="0" y2="50"><stop offset="0" stop-color="#55525d"/><stop offset=".5" stop-color="#2b2933"/><stop offset="1" stop-color="#15131a"/></linearGradient>
  <radialGradient id="possum-earn" gradientUnits="userSpaceOnUse" cx="47.9" cy="31.2" r="4.2"><stop offset="0" stop-color="#96687a"/><stop offset=".55" stop-color="#553c48"/><stop offset="1" stop-color="#2a2027"/></radialGradient>
  <radialGradient id="possum-earf" gradientUnits="userSpaceOnUse" cx="47.9" cy="31.2" r="4.2"><stop offset="0" stop-color="#4c3742"/><stop offset=".6" stop-color="#2b2028"/><stop offset="1" stop-color="#17121a"/></radialGradient>
  <filter id="possum-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.1"/></filter>
  <filter id="possum-soft2" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation=".55"/></filter>
  <clipPath id="possum-ground"><rect x="-10" y="-10" width="84" height="67.5"/></clipPath>
  <clipPath id="possum-wclip"><path d="{WBODY}"/></clipPath>
</defs>
<style>
  {CSS}
</style>
<!-- An adult Virginia opossum in profile, facing right. One rig: the wrapper's class (moving, rising, settling, or none = sitting) poses it. -->
<g transform="translate({60.8 - 61.2 * K:.2f} {57 - 57 * K:.2f}) scale({K})">
<ellipse cx="32" cy="57.7" rx="17" ry="1.4" fill="#000" opacity=".42"/>
<g clip-path="url(#possum-ground)">
{wrap(f"""
  {tail_chain(0, 3)}
  <g transform="translate({OFF[('h','far')][0]} 0)">{leg_hind(True)}</g>
  <g class="possum-unpose"><g transform="translate({OFF[('f','far')][0]} 0)">{leg_front(True)}</g></g>
  <path d="{WBODY}" fill="url(#possum-coat)"/>
  <g clip-path="url(#possum-wclip)">
    <ellipse cx="30" cy="31.4" rx="13" ry="2.6" fill="#2b2933" opacity=".6" filter="url(#possum-soft)"/>
    <ellipse cx="31" cy="47.6" rx="11" ry="2" fill="#f6efe4" opacity=".6" filter="url(#possum-soft)"/>
    <ellipse cx="33" cy="39" rx="8" ry="3.4" fill="#f3f0ea" opacity=".45" filter="url(#possum-soft)"/>
  </g>
  {fur(WBODY, 3000, body_flow, lambda x, y: (1.4, 2.8), body_pal, widths=(.26, .4), opacity=.7)}
  {fur(WBODY, 1300, body_flow, lambda x, y: (2.6, 4.6), guard_pal, widths=(.16, .24), opacity=.62, curl=.8)}
  {fur(WBODY, 520, body_flow, lambda x, y: (2.8, 5), lambda x, y: ["#ffffff", "#f3f0ea", "#e4e1dc"], widths=(.13, .2), opacity=.7, curl=.9)}
  {fur("M19 38 C20.4 34 24.6 32 29 31.6 C34 31.4 38.6 32.2 42 33.8 L45.6 36 L45.2 37.4 L41.6 35.4 C38 34 34 33.2 29 33.4 C25 33.6 21.6 35.6 20.4 38.6Z", 110, lambda x, y: 180, lambda x, y: (1.2, 2.4), lambda x, y: [RIM, "#aab6d6"], widths=(.18, .28), opacity=.5)}
  {leg_hind()}
  <g class="possum-unpose">{leg_front()}</g>
  {fur("M41.8 35 L45.6 36.6 L46 43.4 C45 45.2 43.8 46.4 42.4 47 L41.6 43 C42.4 40.4 42.4 37.6 41.8 35Z", 220, lambda x, y: 128, lambda x, y: (1.4, 2.6), lambda x, y: MIDG + UNDER if jit(y) < 41 else UNDER + BELLY[:2], widths=(.22, .34), opacity=.75, curl=.8)}
  <g class="possum-neck">{head()}</g>""")}
{wrap(tail_chain(3, NT))}
</g></g>
</svg>
'''
(HERE / 'possum.svg').write_text(svg, encoding='utf-8')
# where the tail joints end up when sitting (to check it lies on the ground, y about 56)
_p = pose_pt(T_BASE); _pts = [_p]
for _i in range(NT):
    _h = math.radians(tail_sit((_i + .5) / NT)); _l = math.dist(T_SEG[_i][0], T_SEG[_i][-1]); _p = (_p[0] + _l * math.cos(_h), _p[1] + _l * math.sin(_h)); _pts.append(_p)
print(len(svg), 'tail length', round(T_LEN, 1), 'sit shoulder', pose_pt(FS), 'rump', pose_pt((20, 46.4)), 'sitting tail:', ' '.join(f'{x:.1f},{y:.1f}' for x, y in _pts))
