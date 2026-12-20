"""Paints the crow: writes crow.svg next to this file. Then run tools/render_animal.py crow.

An adult American crow in profile, facing right. One rig, drawn in the flight pose (body level, near wing raised and
spread). Standing = the trunk tipped up about the hip, legs unfolded to the ground, and the wing folded bone by bone
(humerus, forearm, hand) with every flight feather turning about its own quill.
"""
import math, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from furlib import fur, flatten, inside
random.seed(11)
R = random
RIM = '#cfe0ff'
INK = ["#05060b", "#090b13", "#0e111c", "#141826"]
BLUE = ["#151c32", "#1c2646", "#26335e", "#324478"]
VIO = ["#14122a", "#1c1a3c", "#282652"]
TEAL = ["#143a46", "#1b505e", "#236878"]
SHEEN = ["#4a5e9e", "#6079c0", "#7d93d6", "#6a5cb4", "#3d8a9a"]
HI = ["#93a9e2", "#b3c6f2", RIM]
cosd = lambda a: math.cos(math.radians(a))
sind = lambda a: math.sin(math.radians(a))
jit = lambda v, s=1.0: v + R.gauss(0, s)

# ---------- timing ----------
T = 0.72         # seconds per wingbeat
SIT = 9          # seconds per idle loop
RISE = 1.0       # seconds for take-off; landing is the same, reversed
GROUND = 1.2     # the standing bird is seen a little closer than the flying one (which needs room for its wings)
DY = 9.5         # the rig is drawn this much above its standing height
WS = .9          # the spread wing is drawn this much shorter in flight, so the body can be larger
AIR = 1.1       # the flying bird is drawn this much larger
PITCH = 4.0      # how far the trunk levels out by the bottom of the downstroke
FLY = -4.8       # how far the hip rises from standing to flight
POSE = -32       # trunk angle when standing (about the hip); 0 = level flight
P0 = -8.0        # trunk pitch at the top of the upstroke (start of the flight loop)
BOB = 0.9        # rise and fall of the body in flight
NECK = lambda pose: -pose * .94          # the head stays level whatever the trunk does
H = (31.0, 34.5)                         # hip: the trunk tips about this point, and the legs hang from it
N = (45.5, 30.3)                         # base of the neck
S = (40.5, 29.5)                         # shoulder

# ---------- feathers ----------
def feather(L, w, grad, emarg=0.0, far=False, bright=1.0, rim=0):
    """One flight feather lying along +x from its quill at the origin. +y is the narrow outer vane (the exposed, lit one)."""
    def prof(t):
        f = min(1, t / .16) ** .7
        if t > .8: f *= math.sqrt(max(0, 1 - ((t - .8) / .2) ** 2)) * .75 + .25 * (1 - (t - .8) / .2)
        if emarg:
            e = min(1, max(0, (t - (1 - emarg - .1)) / .14)); f *= 1 - .42 * e * e * (3 - 2 * e)
        return f
    ts = [i / 13 for i in range(14)]
    out = [(t * L, .4 * w * prof(t)) for t in ts]; inn = [(t * L, -.6 * w * prof(t)) for t in ts]
    d = "M0 0" + "".join(f"L{x:.2f} {y:.2f}" for x, y in inn[1:]) + "".join(f"L{x:.2f} {y:.2f}" for x, y in reversed(out[1:-1])) + "Z"
    edge = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in out[3:])
    bo, bi = [], []
    x = .14 * L
    while x < .95 * L:
        t = x / L; ho = .4 * w * prof(t) * .9; hi = .6 * w * prof(t) * .9
        bo.append(f"M{x:.2f} 0l{ho * .9:.2f} {ho:.2f}"); bi.append(f"M{x:.2f} 0l{hi * .9:.2f} {-hi:.2f}")
        x += R.uniform(.32, .5)
    k = .6 if far else bright
    return (f'<path d="{d}" fill="{grad}"/>'
            f'<path d="{"".join(bi)}" fill="none" stroke="#222d54" stroke-opacity="{.4 * k:.2f}" stroke-width=".13"/>'
            f'<path d="{"".join(bo)}" fill="none" stroke="#5a72bb" stroke-opacity="{.3 * k:.2f}" stroke-width=".13"/>'
            f'<path d="M0 0L{L * .97:.2f} 0" stroke="#8fa3da" stroke-opacity="{.6 * k:.2f}" stroke-width=".15" stroke-linecap="round"/>'
            f'<path d="{edge}" fill="none" stroke="#9db2e6" stroke-opacity="{.55 * k:.2f}" stroke-width=".16" stroke-linecap="round"/>'
            + (f'<path d="{edge}" fill="none" stroke="#7d93d6" stroke-opacity="{rim * .45:.2f}" stroke-width="1.3" stroke-linecap="round"/><path d="{edge}" fill="none" stroke="{RIM}" stroke-opacity="{rim}" stroke-width=".6" stroke-linecap="round"/>' if rim and not far else ''))

def scallops(d, n, flow, size, pal, edge, sw=.15, eop=.75):
    """Small body feathers: n overlapping rounded feather tips inside path d, shingled along the flow (front ones on top)."""
    poly = flatten(d); xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    pts = []; tries = 0
    while len(pts) < n and tries < n * 40:
        tries += 1
        x = R.uniform(min(xs), max(xs)); y = R.uniform(min(ys), max(ys))
        if inside(poly, x, y): pts.append((x, y))
    pts.sort(key=lambda p: -(p[0] * cosd(flow(*p)) + p[1] * sind(flow(*p))))
    out = []
    for x, y in pts:
        a = flow(x, y) + R.gauss(0, 7); s = R.uniform(*size(x, y)); h = s * .5
        ca, sa = cosd(a), sind(a)
        q = lambda u, v: f"{x + u * ca - v * sa:.2f} {y + u * sa + v * ca:.2f}"
        out.append(f'<path d="M{q(0, -h)}C{q(s * .55, -h)} {q(s, -h * .6)} {q(s, 0)}C{q(s, h * .6)} {q(s * .55, h)} {q(0, h)}Z" fill="{R.choice(pal(x, y))}" stroke="none"/>'
                   f'<path d="M{q(s * .45, -h * .92)}C{q(s * .8, -h * .8)} {q(s, -h * .5)} {q(s, 0)}C{q(s, h * .4)} {q(s * .9, h * .7)} {q(s * .7, h * .86)}" stroke="{R.choice(edge(x, y))}"/>')
    return f'<g fill="none" stroke-linecap="round" stroke-width="{sw}" stroke-opacity="{eop}">' + "".join(out) + '</g>'

# ---------- the wing: three bones and every flight feather, drawn spread and pointing up ----------
P = lambda p, a, l: (p[0] + l * cosd(a), p[1] + l * sind(a))
HUM_S, FORE_S, HAND_S = 250, 283, 262           # bone directions with the wing spread (degrees, 270 = straight up)
HUM_F, FORE_F, HAND_F = 177, 382, 173           # ... and folded against the body
LH, LF, LK = 5.5, 8.5, 4.5                      # bone lengths
E = P(S, HUM_S, LH); WR = P(E, FORE_S, LF); HT = P(WR, HAND_S, LK)
EF = P(S, HUM_F, LH); WRF = P(EF, FORE_F, LF); HTF = P(WRF, HAND_F, LK)      # the same joints with the wing folded
D_HUM = HUM_F - HUM_S; D_FORE = FORE_F - FORE_S; D_HAND = HAND_F - HAND_S     # how far each bone has turned, in all, when folded
FEATHERS = []     # (class, bone, quill position, length, width, spread angle, folded angle (in its bone's frame), folded stretch, notch)
lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
# The spread wing is seen foreshortened; folded, the feathers lie flat to the eye, so each is stretched to reach where its tip really sits.
PL = [11.4, 12, 12.6, 13.1, 13.6, 14, 14, 13.4, 12.2]
for i in range(9):          # primaries, inner to outer, along the hand
    FEATHERS.append((f'crow-p{i}', 'hand', lerp(WR, HT, i / 8), PL[i], 2.6, 207 + i * 8.2, (186.5 - i * .75) - D_HAND, (lerp(WRF, HTF, i / 8)[0] - (25.5 - i * 1.1)) / PL[i], .36 if i >= 4 else 0))
for j in range(8):          # secondaries, outer to inner, along the forearm
    FEATHERS.append((f'crow-s{j}', 'fore', lerp(WR, E, j / 7.6), 12.4 - j * .14, 2.9, 198 - j * 3, (182.5 - j * .5) - D_FORE, (lerp(WRF, EF, j / 7.6)[0] - (28.6 - j * .55)) / (12.4 - j * .14), 0))
for m in range(3):          # tertials, along the upper arm
    FEATHERS.append((f'crow-r{m}', 'hum', lerp(E, S, .08 + m * .3), 10.6 - m, 3.0, 172 - m * 6, (183 - m * 1.5) - D_HUM, (lerp(EF, S, .08 + m * .3)[0] - (24.6 + m * 1.6)) / (10.6 - m), 0))
SPLAY = [0, 0, 0, 0, 1.5, 3.6, 6, 8.6, 11.5]      # how far the outer primaries finger apart on the downstroke
CLOSE = [0, -1, -2, -3, -4.5, -6, -8, -10, -12]   # ... and slide shut on the upstroke

def wing(far=False):
    grad = lambda i: 'url(#crow-fgf)' if far else f'url(#crow-fg{i % 3})'
    cg = 'url(#crow-fgf)' if far else 'url(#crow-cg)'
    def units(bone, scale=1.0, wscale=1.0, g=None, bright=1.0, rev=False):
        fs = [f for f in FEATHERS if f[1] == bone]
        if rev: fs = fs[::-1]
        return "".join(f'<g transform="translate({b[0]:.2f} {b[1]:.2f})"><g class="crow-f {cls}">{feather(L * scale, w * wscale, g or grad(n), em if scale == 1 else 0, far, bright, .5 if scale == 1 and cls == 'crow-r2' else .75 if scale == 1 and cls in ('crow-p8', 'crow-p7') else 0)}</g></g>'
                       for n, (cls, _, b, L, w, a, af, k, em) in enumerate(fs))
    def patch(a0, p0, p1, lead, trail, n, taper=1.0):
        la, ta = a0 + 90, a0 - 90
        q = [P(p0, la, lead), P(p1, la, lead * taper), P(P(p1, a0, .6), ta, trail * taper * .4), P(p1, ta, trail * taper), P(p0, ta, trail)]
        d = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in q) + "Z"
        if far: return f'<path d="{d}" fill="#0a0d17"/>' + fur(d, n // 2, lambda x, y: ta + 14, lambda x, y: (.8, 1.6), lambda x, y: INK + BLUE[:1], opacity=.6)
        return (f'<path d="{d}" fill="#26315a"/>'
                + fur(d, n, lambda x, y: ta + 14, lambda x, y: (.8, 1.7), lambda x, y: BLUE[1:] + SHEEN[:2] + VIO[2:], widths=(.24, .36), opacity=.8)
                + scallops(d, n // 6, lambda x, y: ta + 14, lambda x, y: (1.0, 1.5), lambda x, y: INK[2:] + BLUE[:2], lambda x, y: SHEEN + BLUE[2:])
                + fur(d, n // 5, lambda x, y: ta + 14, lambda x, y: (.6, 1.2), lambda x, y: SHEEN, widths=(.16, .22), opacity=.6))
    def lead(p0, p1, a0, o):
        if far: return ''
        q = [P(p0, a0 + 90, o + .35), P(p1, a0 + 90, o + .35), P(p1, a0 + 90, o - .7), P(p0, a0 + 90, o - .7)]
        d = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in q) + "Z"
        return ('<g class="crow-lead">' + fur(d, 26, lambda x, y: a0 - 150, lambda x, y: (.9, 1.8), lambda x, y: ["#8da3e0", "#b3c6f2"], widths=(.5, .8), opacity=.3)
                + fur(d, 48, lambda x, y: a0 - 155, lambda x, y: (.8, 1.7), lambda x, y: HI, widths=(.2, .32), opacity=.75) + '</g>')
    lead_old = lambda p0, p1, a0, o: '' if far else f'<path class="crow-lead"  d="M{P(p0, a0 + 90, o)[0]:.2f} {P(p0, a0 + 90, o)[1]:.2f}L{P(p1, a0 + 90, o)[0]:.2f} {P(p1, a0 + 90, o)[1]:.2f}" stroke="{RIM}" stroke-opacity=".4" stroke-width=".26" stroke-linecap="round"/>'
    pat = f'<path d="M{S[0]:.2f} {S[1] + .6:.2f}L{E[0] - .6:.2f} {E[1]:.2f}L{WR[0]:.2f} {WR[1]:.2f}L{S[0] + 1.1:.2f} {S[1]:.2f}Z" fill="{"#090b14" if far else "#10152a"}"/>'
    return f'''<g class="crow-wa {"crow-far" if far else "crow-near"}"><g class="crow-wh">
      <g class="crow-wf">
        <g class="crow-wk">{units('hand', rev=True)}{units('hand', .46, 1.12, cg, .8, rev=True)}{patch(HAND_S, WR, HT, .55, 2.1, 60, .6)}{lead(WR, P(HT, HAND_S, 1.2), HAND_S, .5)}</g>
        {units('fore')}{units('fore', .5, 1.15, cg, .85)}{units('fore', .3, 1.2, cg, .7)}
        {pat}{patch(FORE_S, E, WR, .8, 2.4, 150)}{lead(E, WR, FORE_S, .75)}
      </g>
      {units('hum')}{units('hum', .5, 1.15, cg, .8)}{patch(HUM_S, S, E, 1.0, 2.6, 90)}
    </g></g>'''

def wing_glow():
    """A soft pale shape behind the spread wing, jointed like the wing itself so it follows the flexing wrist and elbow."""
    tips = {cls: P(b, a, L) for (cls, bn, b, L, w, a, af, k, em) in FEATHERS}
    poly = lambda pts: '<path d="M' + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + 'Z"/>'
    hand = poly([P(WR, FORE_S + 90, .8), HT] + [tips[f'crow-p{i}'] for i in range(8, -1, -1)] + [WR])
    fore = poly([P(E, HUM_S + 90, .8), P(WR, FORE_S + 90, .8), WR] + [tips[f'crow-s{j}'] for j in range(8)] + [E])
    hum = poly([S, E] + [tips[f'crow-r{m}'] for m in range(3)] + [P(S, 160, 3)])
    return (f'<g class="crow-glow" fill="{GLOW}" stroke="{GLOW}" stroke-width="3" stroke-linejoin="round" opacity=".24" filter="url(#crow-halo)">'
            f'<g class="crow-wh">{hum}<g class="crow-wf">{fore}<g class="crow-wk">{hand}</g></g></g></g>')
GLOW = '#a9bdf0'
# ---------- shapes (flight pose, body level; the flying bird's belly is at y~37) ----------
BODY = "M46.4 27.1 C43.6 25.6 39.6 25.4 35.6 26.3 C31.4 27.2 27 28.9 23.4 30.5 L23.1 33 C25 33.5 27.4 34.2 29.8 35.3 C32.8 36.8 37.2 38.9 41.8 37.5 C45 36.3 47.2 34.3 48.6 32.4 Z"
HEADP = "M43.2 27.6 C44.6 26.4 46.6 25.9 48.4 26 C49.8 26.1 50.8 26.8 51.4 28 L51.6 31.2 C50.8 32.4 49.6 33.2 48 33.8 C46.4 34.4 44.6 34.4 43.4 33.8 C42.6 31.8 42.6 29.4 43.2 27.6Z"
UPPER = "M50.8 27.7 C52.8 27.4 55.4 28.2 56.9 29.7 C57.5 30.4 57.6 31 57.4 31.5 C56.7 30.85 55.4 30.66 53.8 30.64 L50.7 30.7 Z"
LOWER = "M50.7 30.55 L53.8 30.5 C55.2 30.55 56.2 30.7 56.8 30.95 C55.6 31.9 53.6 32.3 51 32.15 Z"
HACK = "M51.2 31.5 C49.8 32.9 48 34 45.6 34.8 L43.4 33.8 L45.8 30.8 L50 30.6 Z"
TIB = "M28.5 33.4 C27.9 36.4 28.3 39 28.7 40.9 L30.3 41.1 C31.7 39.4 33.6 36.8 34 34 Z"
K = H; A = (29.4, 40.8); F = (31.2, 46.4)        # leg joints when standing: hip/knee (hidden in the feathers), heel, base of the toes

def body_flow(x, y): return 181 - (y - 31) * 2.2
def body_pal(x, y):
    y = jit(y, .8)
    return SHEEN[:3] + BLUE[2:] if y < 28 else BLUE + SHEEN[:1] if y < 31 else INK + VIO[:2] if y < 35 else INK + VIO[:1]
def head_flow(x, y): return math.degrees(math.atan2(y - 29.6, x - 52.5))
def head_len(x, y):
    d = math.hypot(x - 52, y - 29.5); return (.4, .8) if d < 3 else (.7, 1.3) if d < 6 else (1.0, 1.9)
def head_pal(x, y):
    y = jit(y, .5)
    return SHEEN[:3] + BLUE[3:] + HI[:1] if y < 27.5 else BLUE[1:] + SHEEN[:1] if y < 30 else INK + VIO[:2]

def head():
    lancets = ""
    for (x, y, a, L) in [(50.4, 31.6, 150, 2.2), (49.4, 32.2, 148, 2.5), (48.4, 32.7, 146, 2.6), (47.3, 33.1, 150, 2.6), (46.3, 33.3, 156, 2.5), (49.8, 31.2, 162, 2.2), (48.6, 31.6, 160, 2.5), (47.4, 32, 162, 2.6)]:
        lancets += f'<g transform="translate({x} {y}) rotate({a})">{feather(L, .95, "url(#crow-cg)", 0, False, .9)}</g>'
    return f'''<g class="crow-hackle">
    {fur(HACK, 190, lambda x, y: 152, lambda x, y: (1.4, 2.6), lambda x, y: INK + VIO + BLUE[:2], widths=(.26, .4), opacity=.85)}
    {lancets}
    {fur(HACK, 36, lambda x, y: 152, lambda x, y: (1.2, 2.2), lambda x, y: SHEEN[:2] + VIO[2:], widths=(.14, .2), opacity=.55)}
  </g>
  <path d="{HEADP}" fill="url(#crow-headg)"/>
  <g clip-path="url(#crow-hclip)">
    <ellipse cx="47.6" cy="26.8" rx="3.8" ry="1.9" fill="#b3c6f2" opacity=".75" filter="url(#crow-soft)"/>
    <ellipse cx="46.4" cy="30.4" rx="2.2" ry="1.9" fill="#3d8a9a" opacity=".55" filter="url(#crow-soft)"/>
    <ellipse cx="47.6" cy="32.6" rx="3" ry="1.3" fill="#6a5cb4" opacity=".4" filter="url(#crow-soft)"/>
  </g>
  {fur(HEADP, 620, head_flow, head_len, head_pal, widths=(.2, .32), opacity=.78, curl=.2)}
  {scallops("M43.4 27.8 C44.8 26.6 46.8 26.2 48.2 26.3 L48.6 28 L47.8 30.6 L46 33.4 L43.6 33.4 C43 31.6 43 29.4 43.4 27.8Z", 34, head_flow, lambda x, y: (.8, 1.2), lambda x, y: INK[2:] + BLUE[:2], lambda x, y: BLUE[2:] + SHEEN[:2] if y < 29 else VIO + BLUE[:2], sw=.12)}
  {fur("M47.2 28.6 C47.6 30 47.2 31.4 46.2 32.4 L44.6 31.6 C45.4 30.6 45.8 29.4 45.6 28.4Z", 40, lambda x, y: 170, lambda x, y: (.8, 1.4), lambda x, y: TEAL + BLUE[:2], widths=(.16, .24), opacity=.6)}
  <path d="M43.9 27 C45.3 26.2 47 25.85 48.4 25.95 C49.7 26.05 50.7 26.7 51.3 27.8" fill="none" stroke="#8da3e0" stroke-opacity=".45" stroke-width="1.7" stroke-linecap="round"/>
  <path d="M43.9 27 C45.3 26.2 47 25.85 48.4 25.95 C49.7 26.05 50.7 26.7 51.3 27.8" fill="none" stroke="{RIM}" stroke-opacity=".9" stroke-width=".5" stroke-linecap="round"/>
  {fur("M43.6 27.4 C45 26.3 47 25.9 48.6 26 C49.8 26.1 50.8 26.8 51.4 28 L50.2 28.6 C49.4 27.6 48.6 27.3 47.6 27.3 C46.2 27.3 45 27.8 44 28.6Z", 85, lambda x, y: head_flow(x, y), lambda x, y: (.7, 1.5), lambda x, y: HI + SHEEN[1:3], widths=(.18, .3), opacity=.7)}
  <path d="M51.3 30.2 L56 30.5 L56 31.2 L51.3 31.5Z" fill="#431a24"/>
  <g class="crow-jaw">
    <path d="{LOWER}" fill="url(#crow-billg)"/>
    <path d="M51.4 31.8 C53.2 31.95 55 31.7 56.4 31.1" fill="none" stroke="#4a5478" stroke-opacity=".4" stroke-width=".2" stroke-linecap="round"/>
  </g>
  <g class="crow-maxilla">
    <path d="{UPPER}" fill="url(#crow-billg)"/>
    <path d="M53 29.2 C54.6 29.4 55.9 30 56.8 30.8" fill="none" stroke="#6b7aa6" stroke-opacity=".5" stroke-width=".22" stroke-linecap="round"/>
    <path d="M51 27.65 C52.9 27.45 55.2 28.2 56.6 29.5" fill="none" stroke="#b3c6f2" stroke-opacity=".9" stroke-width=".42" stroke-linecap="round"/>
    <path d="M53.6 28.05 C54.6 28.3 55.5 28.8 56.2 29.4" fill="none" stroke="#f2f6ff" stroke-opacity=".95" stroke-width=".5" stroke-linecap="round"/>
    <path d="M53.4 29.5 C54.4 29.6 55.4 30 56.2 30.5" fill="none" stroke="#7d93d6" stroke-opacity=".5" stroke-width=".5" stroke-linecap="round"/>
    <path d="M50.8 30.66 L53.8 30.62 C55.4 30.62 56.6 30.84 57.3 31.42" fill="none" stroke="#020204" stroke-width=".2" stroke-linecap="round"/>
    {fur("M50.2 27.4 L53.6 27.9 L54.4 29.7 L52.8 30.3 L50.4 30.4Z", 120, lambda x, y: 6 + (y - 29) * 6, lambda x, y: (1.1, 2.1), lambda x, y: INK[1:] + BLUE[:3], widths=(.14, .22), opacity=.9, curl=.15)}
    {fur("M50.2 27.4 L53.6 27.9 L53.9 28.7 L50.3 28.5Z", 26, lambda x, y: 8, lambda x, y: (1.0, 1.8), lambda x, y: SHEEN[:3] + HI[:1], widths=(.12, .16), opacity=.7, curl=.15)}
  </g>
  <path d="M48.1 28.9 C48.5 27.9 49.6 27.5 50.5 27.9 C51 28.2 51.2 28.8 51 29.4 C50.5 30 49.4 30.2 48.6 29.8 C48.2 29.6 48 29.3 48.1 28.9Z" fill="#06070c" opacity=".85"/>
  <g transform="translate(49.6 28.9) scale(1.3) translate(-49.6 -28.9)"><g class="crow-blink">
    <ellipse cx="49.6" cy="28.9" rx=".82" ry=".76" fill="#56628c"/>
    <ellipse cx="49.6" cy="28.9" rx=".66" ry=".62" fill="#24140a"/>
    <path d="M48.98 29.02 A.64 .6 0 0 0 50.22 29.02Z" fill="#5a3418" opacity=".85"/>
    <circle cx="49.62" cy="28.88" r=".37" fill="#030305"/>
    <circle cx="49.34" cy="28.62" r=".3" fill="#fff"/>
    <circle cx="49.88" cy="29.14" r=".08" fill="#cfe0ff" opacity=".7"/>
  </g></g>
  <path d="M48.6 28.4 C49.1 27.9 50 27.8 50.6 28.2" fill="none" stroke="#020204" stroke-width=".26" stroke-linecap="round"/>'''

def toe(pts, claw, w=.78, dim=False):
    """A toe: jointed, scaled on top, padded underneath, ending in a curved claw. pts run from the foot outwards."""
    d = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts)
    up = "M" + "L".join(f"{x:.2f} {y - w * .28:.2f}" for x, y in pts)
    sgn = 1 if pts[-1][0] > pts[0][0] else -1
    (x, y), (cx, cy) = pts[-1], claw
    cl = f"M{x - sgn * .1:.2f} {y - w * .42:.2f}C{(x + cx) / 2:.2f} {y - w * .6:.2f} {cx - sgn * .2:.2f} {cy - .5:.2f} {cx:.2f} {cy:.2f}C{cx - sgn * .5:.2f} {cy - .32:.2f} {(x + cx) / 2:.2f} {y + w * .1:.2f} {x - sgn * .1:.2f} {y + w * .36:.2f}Z"
    ticks = ""; pads = ""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for t in (R.uniform(.2, .45), R.uniform(.6, .85)): ticks += f"M{x0 + (x1 - x0) * t:.2f} {y0 + (y1 - y0) * t - w * .44:.2f}l{sgn * .1:.2f} {w * .3:.2f}"
        pads += f'<ellipse cx="{(x0 + x1) / 2:.2f}" cy="{(y0 + y1) / 2 + w * .22:.2f}" rx="{abs(x1 - x0) * .44:.2f}" ry="{w * .36:.2f}" fill="{"#0d0e16" if dim else "#161823"}"/>'
    a, b = ("#11121a", "#3b425c") if dim else ("#1b1d2a", "#7482ad")
    return (f'<path d="{d}" fill="none" stroke="{a}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>{pads}'
            f'<path d="{up}" fill="none" stroke="{b}" stroke-opacity=".8" stroke-width="{w * .3:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{ticks}" fill="none" stroke="#06070b" stroke-opacity=".45" stroke-width=".09"/>'
            f'<path d="{cl}" fill="#07080d"/><path d="M{x:.2f} {y - w * .5:.2f}Q{(x + cx) / 2 + sgn * .1:.2f} {y - w * .62:.2f} {cx - sgn * .12:.2f} {cy - .3:.2f}" fill="none" stroke="{b}" stroke-opacity=".7" stroke-width=".12" stroke-linecap="round"/>')

def leg(far=False):
    c = 'crow-far' if far else 'crow-near'
    pal = (lambda x, y: INK) if far else (lambda x, y: INK[1:] + VIO[:2] + (BLUE[:2] if x > 30.6 else []))
    skin, lit = ("#0d0e15", "#39405a") if far else ("#191b27", "#7785b0")
    scutes = "".join(f"M{lerp(A, F, t)[0] - .1:.2f} {lerp(A, F, t)[1] - .1:.2f}l.66 -.22" for t in [i / 10 for i in range(1, 10)])
    return f'''<g class="crow-ta {c}">
      <g class="crow-tb {c}">
        <path d="M28.82 40.5 L30.02 40.2 L31.86 46.1 L30.62 46.7Z" fill="{skin}"/>
        <path d="M29.9 40.3 L31.74 46.1" stroke="{lit}" stroke-opacity=".6" stroke-width=".24" stroke-linecap="round"/>
        <path d="{scutes}" fill="none" stroke="#06070b" stroke-opacity=".85" stroke-width=".13"/>
        <path d="M28.9 40.9 L30.6 46.5" stroke="#05060a" stroke-opacity=".8" stroke-width=".22" stroke-linecap="round"/>
        <g class="crow-tc {c}">
          {toe([(31.3, 46.3), (32.6, 46.5), (34.0, 46.85), (35.5, 46.7)], (37.2, 47.4), .7, True)}
          {toe([(31.0, 46.5), (29.8, 46.9), (28.7, 46.95)], (27.1, 47.55), .76, far)}
          {toe([(31.2, 46.5), (32.8, 46.85), (34.6, 47.1), (36.3, 46.95)], (38.3, 47.55), .84, far)}
          {toe([(31.1, 46.75), (32.5, 47.1), (34.0, 47.3), (35.0, 47.2)], (36.5, 47.6), .76, far)}
          <ellipse cx="31.15" cy="46.5" rx=".8" ry=".62" fill="{skin}"/><path d="M30.7 46.15 q.5 -.3 1 .05" fill="none" stroke="{lit}" stroke-opacity=".7" stroke-width=".16" stroke-linecap="round"/>
        </g>
        <ellipse cx="29.42" cy="40.75" rx=".86" ry=".74" fill="{skin}"/><path d="M29 40.3 q.6 -.3 1.05 .2" fill="none" stroke="{lit}" stroke-opacity=".7" stroke-width=".18" stroke-linecap="round"/>
      </g>
      <path d="{TIB}" fill="{'#06070c' if far else '#0b0d16'}"/>
      {fur(TIB, 110 if far else 190, lambda x, y: 98 + (x - 30) * 5, lambda x, y: (1.2, 2.4), pal, widths=(.26, .38), opacity=.8)}
      {'' if far else fur("M31 34.5 L33.8 34.2 C33.4 36.8 31.8 39.2 30.4 41 L29.8 40.6 C30.8 38.6 31.2 36.6 31 34.5Z", 26, lambda x, y: 110, lambda x, y: (1, 1.8), lambda x, y: SHEEN[:2] + BLUE[2:], widths=(.14, .2), opacity=.5)}
    </g>'''

TAILF = []      # (class, quill, length, angle in flight, angle at rest)
for i in range(7):
    TAILF.append((f'crow-t{i}', (24.8 + abs(i - 3) * .12, 32.6 - i * .24), 16 - abs(i - 3.2) * .95, 163 + i * 5.7, 178.6 + i * .5))
def tail():
    return "".join(f'<g transform="translate({b[0]:.2f} {b[1]:.2f})"><g class="crow-f {cls}">{feather(L, 2.7, f"url(#crow-fg{(i + 1) % 3})", 0, False, .9, .85 if i == 6 else .4 if i == 5 else 0)}</g></g>' for i, (cls, b, L, af, ar) in enumerate(TAILF))

# ---------- skeleton: joint angles for standing, flying, and the take-off between them ----------
def ss(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def keyed(keys, u):
    for (u0, v0), (u1, v1) in zip(keys, keys[1:]):
        if u0 <= u <= u1: return v0 + (v1 - v0) * ss((u - u0) / (u1 - u0)) if u1 > u0 else v1
    return keys[-1][1]
U_OFF = .34                                    # the moment the feet leave the ground
def lift(u):                                    # height of the hip: 0 standing, negative = up
    if u <= .22: return 1.8 * ss(u / .22)
    if u <= U_OFF: v = (u - .22) / (U_OFF - .22); return 1.8 - 2.25 * v * v
    v = (u - U_OFF) / (1 - U_OFF); return -.45 + (FLY + BOB + .45) * (1 - (1 - v) ** 2)
def pose(u): return keyed([(0, POSE), (.1, POSE), (.24, POSE + 11), (.36, POSE + 5), (.9, P0), (1, P0)], u)
L1 = math.dist(K, A); L2 = math.dist(A, F)
A1 = math.degrees(math.atan2(A[1] - K[1], A[0] - K[0])); A2 = math.degrees(math.atan2(F[1] - A[1], F[0] - A[0]))
TUCK = (68, 47, 72, .62)                        # hip, heel, toes (and how tightly the toes are clenched) with the feet tucked in flight
def leg_ik(dy):
    """Joint angles that keep the foot planted when the hip is dy lower than its standing height."""
    dx, dyy = F[0] - K[0], F[1] - (K[1] + dy); dist = min(math.hypot(dx, dyy), L1 + L2 - 1e-6)
    phi = math.degrees(math.acos((L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist)))
    a1 = math.degrees(math.atan2(dyy, dx)) + phi
    ax, ay = K[0] + L1 * cosd(a1), K[1] + dy + L1 * sind(a1)
    a2 = math.degrees(math.atan2(F[1] - ay, F[0] - ax))
    ta = a1 - A1; tb = a2 - A2 - ta
    return ta, tb, -(ta + tb), 1.0
def legs(u):
    if u <= U_OFF: return leg_ik(lift(u))
    a = leg_ik(lift(U_OFF)); g = ss((u - U_OFF) / (.82 - U_OFF))
    return tuple(x + (y - x) * g for x, y in zip(a, TUCK))
def unpose(u): return -pose(u) * (1 - ss((u - U_OFF) / (.78 - U_OFF)) if u > U_OFF else 1)

css = ['.an-crow * { transform-box: view-box; }', '.an-crow .crow-f { transform-origin: 0px 0px; }']
def frames(name, keys): css.append(f'@keyframes {name} {{ ' + ' '.join(f'{p:g}% {{ {v} }}' for p, v in keys) + ' }')
def part(cls, origin, rest, move, rise=None, mv=None, idle=None, ease='ease-in-out', prop='transform'):
    """One joint: its value standing (rest) and at the start of the flight loop (move), the take-off between, and optional loops."""
    sel = f'.an-crow .{cls}'; nm = cls.replace('.', '-')
    o = f'transform-origin: {origin[0]:.2f}px {origin[1]:.2f}px; ' if origin else ''
    wrap = lambda v: v if ':' in v else f'{prop}: {v};'
    css.append(f'{sel} {{ {o}{wrap(rest)}' + (f' animation: {nm}-idle {idle[1]}s {idle[2]} infinite;' if idle else '') + ' }')
    css.append(f'.moving {sel} {{ {wrap(move)}' + (f' animation: {nm}-fly {mv[1]}s {mv[2]} infinite;' if mv else ' animation: none;') + ' }')
    css.append(f'.rising {sel} {{ animation: {nm}-up {RISE}s {ease} both; }}')
    css.append(f'.settling {sel} {{ animation: {nm}-up {RISE}s {ease} both reverse; }}')
    frames(f'{nm}-up', [(p, wrap(v)) for p, v in (rise or [(0, rest), (100, move)])])
    if mv: frames(f'{nm}-fly', [(p, wrap(v)) for p, v in mv[0]])
    if idle: frames(f'{nm}-idle', [(p, wrap(v)) for p, v in idle[0]])
rot = lambda a: f'rotate({a:.2f}deg)'
US = [i / 25 for i in range(26)]
sampled = lambda fn: [(round(u * 100, 2), fn(u)) for u in US]

# idle: the caw (twice), as (percent of the idle loop, how far into the caw 0..1)
CAW = [(0, 0), (58, 0), (61, 1), (65.5, 1), (68.5, .25), (70.5, 1), (75.5, 1), (80, 0), (100, 0)]
caw = lambda f: [(p, f(v)) for p, v in CAW]
# whole bird: height and bob
zoom = lambda u: GROUND + (AIR - GROUND) * ss((u - .14) / (.85 - .14))
part('crow-lift', (32, 57), f'translateY(0px) scale({GROUND})', f'translateY({FLY + BOB:.2f}px) scale({AIR})', sampled(lambda u: f'translateY({lift(u) * zoom(u):.2f}px) scale({zoom(u):.3f})'),
     mv=([(0, f'translateY({FLY + BOB:.2f}px) scale({AIR})'), (50, f'translateY({FLY - BOB:.2f}px) scale({AIR})'), (100, f'translateY({FLY + BOB:.2f}px) scale({AIR})')], T, 'ease-in-out'), ease='linear')
# trunk angle; the legs are counter-turned about the same point while on the ground, so the feet stay put
part('crow-pose', H, rot(POSE), rot(P0), sampled(lambda u: rot(pose(u))), mv=([(0, rot(P0)), (50, rot(P0 + PITCH)), (100, rot(P0))], T, 'ease-in-out'),
     idle=(caw(lambda v: rot(POSE + 9 * v)), SIT, 'ease-in-out'), ease='linear')
part('crow-unpose', H, rot(-POSE), rot(0), sampled(lambda u: rot(unpose(u))), idle=(caw(lambda v: rot(-POSE - 9 * v)), SIT, 'ease-in-out'), ease='linear')
nk = lambda a, st: f'translate({1.5 * st:.2f}px, {.2 * st:.2f}px) rotate({a:.2f}deg)'
part('crow-neck', N, nk(NECK(POSE), 0), nk(NECK(P0), 1), sampled(lambda u: nk(NECK(pose(u)) + 7 * math.sin(math.pi * ss(u / .5)) * (u < .5), ss((u - .3) / .6))),
     mv=([(0, nk(NECK(P0), 1)), (50, nk(NECK(P0 + PITCH), 1)), (100, nk(NECK(P0), 1))], T, 'ease-in-out'), ease='linear')
for side in ('crow-near', 'crow-far'):
    for n, (cls, o) in enumerate((('crow-ta', K), ('crow-tb', A), ('crow-tc', F))):
        f = (lambda n: lambda u: rot(legs(u)[n]) + (f' scaleX({legs(u)[3]:.2f})' if n == 2 else ''))(n)
        part(f'{cls}.{side}', o, f(0), f(1), sampled(f), ease='linear')
# wing bones
def ease(u):                                   # CSS ease-in-out
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        if 3 * (1 - m) ** 2 * m * .42 + 3 * (1 - m) * m * m * .58 + m ** 3 < u: lo = m
        else: hi = m
    return 3 * (1 - lo) * lo * lo + lo ** 3
T_DOWN = 50
def stroke(ph):
    """Wing root through one beat: (lean in degrees, raise). The wing sweeps forward going down and back coming up, and snaps
    through the moment it points at the viewer, so it is never a sliver for more than an instant."""
    ph %= 1; c = math.cos(2 * math.pi * ph)
    s_ = abs(c) ** .55 * (1 if c > 0 else -.82)
    w = 2 - 20 * c + 11 * math.sin(2 * math.pi * ph)          # how far the tip is swept forward
    return (w if s_ > 0 else -w, s_)
wa = lambda v, k=WS: f'rotate({v[0]:.2f}deg) scale({k}, {k * v[1]:.3f})'
NS = 28
LAG = .16         # the far wing is seen a touch behind the near one, so the two are never edge-on at the same moment
for side, lag, k in (('crow-near', 0, 0), ('crow-far', LAG, 3)):
    beat = [(i / NS, wa(stroke(i / NS - lag))) for i in range(NS + 1)]
    part(f'crow-wa.{side}', S, wa((0, 1), 1), wa(stroke(-lag)),
         [(0, wa((0, 1), 1)), (12 + k, wa((0, 1), 1))] + [(round(36 + k + (64 - k) * f, 2), v) for f, v in beat],
         mv=([(round(100 * f, 2), v) for f, v in beat], T, 'linear'), ease='linear')
def bone(cls, o, fold, flex):
    part(cls, o, rot(fold), rot(0), [(0, rot(fold)), (12, rot(fold)), (36, rot(0)), (62, rot(0)), (80, rot(flex)), (100, rot(0))],
         mv=([(0, rot(0)), (52, rot(0)), (76, rot(flex)), (100, rot(0))], T, 'ease-in-out'))
bone('crow-wh', S, D_HUM, -12)
bone('crow-wf', E, D_FORE - D_HUM, 18)
part('crow-wk', WR, rot(D_HAND - D_FORE), rot(0), [(0, rot(D_HAND - D_FORE)), (12, rot(D_HAND - D_FORE)), (36, rot(0)), (62, rot(0)), (82, rot(-30)), (100, rot(0))],
     mv=([(0, rot(0)), (52, rot(0)), (64, rot(-20)), (78, rot(-32)), (92, rot(-10)), (100, rot(0))], T, 'ease-in-out'))
for n, (cls, bn, b, L, w, a, af, k, em) in enumerate(FEATHERS):
    fold, open_ = f'{rot(af)} scaleX({k:.2f})', f'{rot(a)} scaleX(1)'
    mv = None
    if bn == 'hand':
        i = int(cls[-1]); sp = lambda d: f'{rot(a + d)} scaleX(1)'
        mv = ([(0, open_), (24, sp(SPLAY[i])), (50, sp(SPLAY[i] * .7)), (76, sp(CLOSE[i])), (100, open_)], T, 'ease-in-out')
    part(cls, None, fold, open_, [(0, fold), (12, fold), (36, open_), (100, open_)], mv=mv)
FS = (S[0] + 1.4, S[1] - .9)
part('crow-farw', S, rot(0), rot(3), [(0, rot(0)), (50, rot(0)), (90, rot(3)), (100, rot(3))])
part('crow-glow', None, 'opacity: 0;', 'opacity: .36;', [(0, 'opacity: 0;'), (30, 'opacity: 0;'), (42, 'opacity: .36;'), (100, 'opacity: .36;')])
part('crow-lead', None, 'opacity: 0;', 'opacity: 1;', [(0, 'opacity: 0;'), (20, 'opacity: 0;'), (38, 'opacity: 1;'), (100, 'opacity: 1;')])
# tail
part('crow-tail', (24.6, 31.8), rot(7), rot(3), mv=([(0, rot(3)), (50, rot(-3)), (100, rot(3))], T, 'ease-in-out'),
     idle=([(0, rot(7)), (44, rot(7)), (45.5, rot(12)), (47, rot(6)), (48.5, rot(9)), (50, rot(7))] + [(p, rot(7 - 9 * v)) for p, v in CAW[1:]], SIT, 'ease-in-out'))
for cls, b, L, af, ar in TAILF:
    part(cls, None, rot(ar), rot(af), [(0, rot(ar)), (20, rot(ar)), (70, rot(af)), (100, rot(af))],
         idle=(caw(lambda v, ar=ar: rot(ar + (ar - 180) * 1.6 * v)), SIT, 'ease-in-out'))
part('crow-shadow', (31, 57.7), 'transform: scale(1.2, 1.1); opacity: .42;', 'transform: scale(.58, .8); opacity: .26;',
     [(0, 'transform: scale(1.2, 1.1); opacity: .42;'), (30, 'transform: scale(1.24, 1.1); opacity: .44;'), (100, 'transform: scale(.58, .8); opacity: .26;')],
     mv=([(0, 'transform: scale(.58, .8); opacity: .26;'), (50, 'transform: scale(.5, .8); opacity: .22;'), (100, 'transform: scale(.58, .8); opacity: .26;')], T, 'ease-in-out'))
# idle-only actions (switched off while flying, taking off and landing)
hd = lambda x, y, a: f'transform: translate({x}px, {y}px) rotate({a}deg);'
css.append(f"""
  .an-crow .crow-head {{ transform-origin: {N[0]}px {N[1]}px; animation: crow-head-idle {SIT}s cubic-bezier(.3, 0, .2, 1) infinite; }}
  .an-crow .crow-jaw {{ transform-origin: 50.7px 30.6px; animation: crow-jaw-idle {SIT}s ease-in-out infinite; }}
  .an-crow .crow-maxilla {{ transform-origin: 50.7px 30.6px; animation: crow-maxilla-idle {SIT}s ease-in-out infinite; }}
  .an-crow .crow-hackle {{ transform-origin: 49.6px 31.2px; animation: crow-hackle-idle {SIT}s ease-in-out infinite; }}
  .an-crow .crow-breathe {{ transform-origin: 33px 34px; animation: crow-breathe {SIT / 3}s ease-in-out infinite; }}
  .an-crow .crow-blink {{ transform-origin: 49.6px 28.9px; animation: crow-blink {SIT / 2}s linear infinite; }}
  .moving .an-crow .crow-head, .rising .an-crow .crow-head, .settling .an-crow .crow-head,
  .moving .an-crow .crow-jaw, .rising .an-crow .crow-jaw, .settling .an-crow .crow-jaw,
  .moving .an-crow .crow-maxilla, .rising .an-crow .crow-maxilla, .settling .an-crow .crow-maxilla,
  .moving .an-crow .crow-hackle, .rising .an-crow .crow-hackle, .settling .an-crow .crow-hackle,
  .moving .an-crow .crow-breathe, .rising .an-crow .crow-breathe, .settling .an-crow .crow-breathe {{ animation: none; }}
  @keyframes crow-breathe {{ 0%, 100% {{ transform: scale(1, 1); }} 50% {{ transform: scale(1.012, 1.016); }} }}
  @keyframes crow-blink {{ 0%, 30%, 34%, 100% {{ transform: scaleY(1); }} 32% {{ transform: scaleY(.08); }} }}""")
frames('crow-head-idle', [(0, hd(0, 0, 0)), (19, hd(0, 0, 0)), (20.6, hd(-.3, -.2, -15)), (31, hd(-.3, -.2, -15)), (32.6, hd(.2, .1, 7)), (40, hd(.2, .1, 7)), (41.8, hd(0, 0, 0))]
       + [(p, hd(round(1.7 * v, 2), round(.5 * v, 2), round(-5 * v, 2))) for p, v in CAW[1:]])
frames('crow-jaw-idle', [(p, f'transform: rotate({15 * v:.1f}deg);') for p, v in CAW])
frames('crow-maxilla-idle', [(p, f'transform: rotate({-7 * v:.1f}deg);') for p, v in CAW])
frames('crow-hackle-idle', [(p, f'transform: rotate({-9 * v:.1f}deg) scale({1 + .22 * v:.2f}, {1 + .4 * v:.2f});') for p, v in CAW])
CSS = '\n  '.join(c for c in css if c)

MANTLE = "M46.2 27.2 C43.6 25.7 39.6 25.5 35.6 26.4 C31.4 27.3 27 29 23.6 30.6 L24.4 31.6 C28 30.2 32 29.6 36 29.6 C40 29.6 43.4 30 45.8 30.6Z"
BREAST = "M48.4 32.4 C47 34.3 44.8 36.2 41.8 37.4 C37.2 38.8 32.8 36.7 29.8 35.2 C27.4 34.1 25 33.4 23.3 32.9 L23.4 32 C28 33 34 33.4 40 32.4 C43 31.8 45.6 31 47.6 30.2Z"
SCAP = "M44.4 27.6 C41.6 26.6 38.4 26.6 35.4 27.2 C33.6 27.8 33.2 29.4 34.4 30.4 C36.6 31.4 39.8 31.8 42.6 31.4 C44.4 30.8 45.2 29 44.4 27.6Z"
COVU = "M27.6 28.5 L20.4 30.6 L19.6 32 L27 31.6Z"
COVD = "M27.4 34.9 L20.2 33.6 L19.6 32.2 L27.2 32Z"

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" class="an an-crow" viewBox="0 0 64 64" data-walk="{T}" data-sit="{SIT}" data-rise="{RISE}">
<defs>
  <linearGradient id="crow-fg0" gradientUnits="userSpaceOnUse" x1="0" y1="-1.7" x2="0" y2="1.1"><stop offset="0" stop-color="#05060b"/><stop offset=".45" stop-color="#0e111c"/><stop offset=".8" stop-color="#222c52"/><stop offset="1" stop-color="#6079c0"/></linearGradient>
  <linearGradient id="crow-fg1" gradientUnits="userSpaceOnUse" x1="0" y1="-1.7" x2="0" y2="1.1"><stop offset="0" stop-color="#05060b"/><stop offset=".45" stop-color="#0f111e"/><stop offset=".8" stop-color="#242a54"/><stop offset="1" stop-color="#6076ba"/></linearGradient>
  <linearGradient id="crow-fg2" gradientUnits="userSpaceOnUse" x1="0" y1="-1.7" x2="0" y2="1.1"><stop offset="0" stop-color="#05060b"/><stop offset=".45" stop-color="#0d121d"/><stop offset=".8" stop-color="#202e52"/><stop offset="1" stop-color="#5a7cbc"/></linearGradient>
  <linearGradient id="crow-cg" gradientUnits="userSpaceOnUse" x1="0" y1="-2" x2="0" y2="1.3"><stop offset="0" stop-color="#080a12"/><stop offset=".45" stop-color="#171d34"/><stop offset=".8" stop-color="#34457e"/><stop offset="1" stop-color="#8da3e0"/></linearGradient>
  <linearGradient id="crow-fgf" gradientUnits="userSpaceOnUse" x1="0" y1="-1.7" x2="0" y2="1.1"><stop offset="0" stop-color="#05060b"/><stop offset=".35" stop-color="#0b0e19"/><stop offset=".7" stop-color="#161c32"/><stop offset="1" stop-color="#2a3560"/></linearGradient>
  <linearGradient id="crow-bodyg" gradientUnits="userSpaceOnUse" x1="0" y1="25.5" x2="0" y2="38"><stop offset="0" stop-color="#4a5e9e"/><stop offset=".3" stop-color="#1c233c"/><stop offset=".7" stop-color="#10131f"/><stop offset="1" stop-color="#090a12"/></linearGradient>
  <linearGradient id="crow-headg" gradientUnits="userSpaceOnUse" x1="0" y1="25.8" x2="0" y2="34.4"><stop offset="0" stop-color="#6079c0"/><stop offset=".34" stop-color="#222a48"/><stop offset="1" stop-color="#0b0c15"/></linearGradient>
  <linearGradient id="crow-billg" gradientUnits="userSpaceOnUse" x1="0" y1="27.8" x2="0" y2="32"><stop offset="0" stop-color="#8090bc"/><stop offset=".35" stop-color="#2a3048"/><stop offset="1" stop-color="#07080d"/></linearGradient>
  <filter id="crow-halo" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="1.5"/></filter>
  <filter id="crow-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation=".9"/></filter>
  <clipPath id="crow-bclip"><path d="{BODY}"/></clipPath>
  <clipPath id="crow-hclip"><path d="{HEADP}"/></clipPath>
  <clipPath id="crow-sclip"><path d="{SCAP}"/></clipPath>
</defs>
<style>
  {CSS}
</style>
<!-- An adult American crow in profile, facing right. One rig: the wrapper's class (moving, rising, settling, or none = standing) poses it. -->
<ellipse class="crow-shadow" cx="31" cy="57.7" rx="13.5" ry="1.4" fill="#000"/>
<g class="crow-lift"><g transform="translate(0 {DY})"><g class="crow-pose">
  <g class="crow-breathe">
    <g transform="translate(1.4 -.9)"><g class="crow-farw"><g class="crow-wa crow-far">{wing_glow()}</g></g></g>
    <g class="crow-wa crow-near">{wing_glow()}</g>
    <g opacity=".3" filter="url(#crow-halo)" fill="{GLOW}" stroke="{GLOW}" stroke-linejoin="round">
      <g class="crow-tail"><path d="M25 30.6 L9.6 28.2 L8.6 35.4 L25 33.6Z" stroke-width="2.4"/></g>
      <path d="{BODY}" stroke-width="4.4"/>
      <g class="crow-neck"><g class="crow-head"><path d="{HEADP}" stroke-width="4"/><path d="M50.8 27.7 L57.4 30.6 L51 32.1Z" stroke-width="2.6"/></g></g>
    </g>
    <g transform="translate(1.4 -.9)"><g class="crow-farw">{wing(True)}</g></g>
  </g>
  <g class="crow-unpose"><g transform="translate(3.7 -.5)">{leg(True)}</g></g>
  <g class="crow-breathe">
    <g class="crow-tail">{tail()}</g>
    <path d="{BODY}" fill="url(#crow-bodyg)"/>
    <g clip-path="url(#crow-bclip)">
      <ellipse cx="35" cy="26.8" rx="12" ry="2.2" fill="#8da3e0" opacity=".75" filter="url(#crow-soft)"/>
      <ellipse cx="36" cy="38" rx="10" ry="1.8" fill="#020203" opacity=".6" filter="url(#crow-soft)"/>
      <ellipse cx="44" cy="33.4" rx="3.4" ry="2.2" fill="#2a2454" opacity=".5" filter="url(#crow-soft)"/>
    </g>
    {fur(BODY, 1500, body_flow, lambda x, y: (1.2, 2.4), body_pal, widths=(.26, .4), opacity=.75)}
    {scallops(BREAST, 120, body_flow, lambda x, y: (1.1, 1.7), lambda x, y: INK[1:] + VIO[:1], lambda x, y: VIO + BLUE[:3] + INK[3:])}
    {scallops(MANTLE, 80, body_flow, lambda x, y: (1.2, 1.9), lambda x, y: INK[2:] + BLUE[:2], lambda x, y: SHEEN[:2] + BLUE[2:], eop=.6)}
    {fur(BREAST, 110, body_flow, lambda x, y: (.8, 1.6), lambda x, y: VIO[1:] + BLUE[2:] + SHEEN[3:4], widths=(.14, .2), opacity=.5)}
    {fur(COVU, 110, lambda x, y: 186, lambda x, y: (2, 3.6), lambda x, y: INK[2:] + BLUE + SHEEN[:1], widths=(.26, .38), opacity=.8)}
    {fur(COVD, 110, lambda x, y: 174, lambda x, y: (2, 3.6), lambda x, y: INK + VIO[:2], widths=(.26, .38), opacity=.8)}
    {fur("M46.2 27.2 C43.6 25.7 39.6 25.5 35.6 26.4 C31.4 27.3 27 29 23.6 30.6 L24 31.2 C28 29.6 32 28.2 36 27.6 C40 27.1 43.4 27.4 45.9 28.4Z", 130, lambda x, y: 187, lambda x, y: (1.2, 2.6), lambda x, y: [RIM, "#93a9e2", "#7d93d6", "#6079c0"], widths=(.2, .32), opacity=.6, curl=.2)}
    <path d="M46 27 C43.6 25.7 39.6 25.5 35.6 26.4 C31.4 27.3 27.4 28.8 24.2 30.2" fill="none" stroke="#8da3e0" stroke-opacity=".45" stroke-width="1.7" stroke-linecap="round"/>
    <path d="M46 27 C43.6 25.7 39.6 25.5 35.6 26.4 C31.4 27.3 27.4 28.8 24.2 30.2" fill="none" stroke="{RIM}" stroke-opacity=".85" stroke-width=".5" stroke-linecap="round"/>
  </g>
  <g class="crow-unpose">{leg()}</g>
  <g class="crow-breathe">
    {wing()}
    <path d="{SCAP}" fill="#28335e" opacity=".92"/>
    <g clip-path="url(#crow-sclip)">
      <ellipse cx="39.6" cy="28" rx="5.6" ry="2" fill="#a9bdf0" opacity=".7" filter="url(#crow-soft)"/>
      <ellipse cx="37.4" cy="30" rx="3" ry="1.3" fill="#3d8a9a" opacity=".5" filter="url(#crow-soft)"/>
      <ellipse cx="42" cy="30.4" rx="2.6" ry="1.2" fill="#6a5cb4" opacity=".5" filter="url(#crow-soft)"/>
    </g>
    {fur(SCAP, 170, lambda x, y: 180 - (y - 29) * 5, lambda x, y: (1.2, 2.2), lambda x, y: (SHEEN[:3] + BLUE[2:]) if y < 29 else (BLUE + VIO[1:]), widths=(.26, .38), opacity=.8)}
    {scallops(SCAP, 36, lambda x, y: 180 - (y - 29) * 5, lambda x, y: (1.3, 2.0), lambda x, y: INK[2:] + BLUE[:2], lambda x, y: SHEEN[:3] + BLUE[3:], eop=.6)}
    {fur("M44 27.5 C41.6 26.6 38.4 26.6 35.6 27.2 L35.8 28.4 C38.6 27.9 41.4 28 43.8 28.8Z", 50, lambda x, y: 184, lambda x, y: (1, 2.2), lambda x, y: SHEEN[1:3] + HI[:2], widths=(.18, .3), opacity=.6)}
    <g class="crow-neck"><g class="crow-head">{head()}</g></g>
  </g>
</g></g></g>
</svg>
'''
(HERE / 'crow.svg').write_text(svg, encoding='utf-8')
print(len(svg))
