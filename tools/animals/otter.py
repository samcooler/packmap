"""Paints the sea otter: writes otter.svg next to this file.

The otter floats on its back at the water surface, head toward the right. One rig; the wrapper's class
(moving, rising, settling, or none = floating at rest) poses it. Shapes are drawn in the swimming pose.
"""
import math, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from furlib import fur, flatten, inside
random.seed(41)
R = random
RIM = '#cfe0ff'
WL = 43.0                                   # the waterline
DARK = ["#120b09", "#1b110d", "#261812", "#33221a", "#402c21"]
BROWN = ["#2a1b14", "#3a271d", "#4a3427", "#5b4232", "#6b503d", "#33221a"]
LIT = ["#5b4232", "#6e533f", "#80634c", "#94775c", "#4a3427", "#77706f"]
GRIZ = ["#6b5642", "#84705a", "#9d8a72", "#b3a188", "#5b4636", "#c7b79d"]
BUFF = ["#b7a689", "#c9ba9f", "#d9ccb3", "#e6dcc6", "#a39178", "#f1e9d8"]
FARP = ["#150e0d", "#1f1614", "#2a1f1c", "#352925", "#3f3430"]
jit = lambda v, s=1.2: v + R.gauss(0, s)

# ---------- shapes (swimming pose: stretched out on its back, head right) ----------
TORSO = "M17 42 C18 38.2 22.5 35.3 27.5 34.4 C32.5 33.7 37 33.5 41 33.4 C43 33.2 45 33.3 46.4 34 L51.8 36.4 C53 38.6 52.6 41.6 50.8 44 C46 47.6 36 48.6 28 48 C22.5 47.6 17.4 46 17 42Z"
TAIL_A = "M21 39.9 C17.6 39.6 14 39.9 10.6 40.7 L10.8 45 C14.4 45.5 18 45.8 21.4 45.6Z"
TAIL_B = "M11.8 40.4 C9 41 6.4 41.8 4.7 42.8 C4 43.3 4.2 44.1 5 44.2 C7.2 44.6 9.6 44.9 11.8 45.1Z"
H_THIGH = "M25 37.6 C21.4 37.2 17.8 38.4 15.4 40 C14.5 41 14.5 42.6 15.4 43.5 C18 45 22 45.4 25.4 44.4Z"
H_FLIP = "M17.2 40.1 C14.6 39.2 11.5 37.9 8.8 37.2 L7.3 37.3 L8 38.8 L6.5 39.3 L7.4 40.6 L6.2 41.5 L7.3 42.5 L6.4 43.7 L7.7 44.5 L7.5 45.9 C10.5 45.5 14 44.5 17.2 43.4 C18.3 42.6 18.3 40.9 17.2 40.1Z"
F_UP = "M44 35 C41.2 34.6 38 36.8 36.5 39.6 C36.2 41.4 37.6 42.5 39.5 42.2 C41.8 41 43.8 39.6 44.8 37.6Z"
F_FORE = "M36 40.6 C35.6 38 35.7 35.4 36 33.7 C36.3 32.4 38.3 32.2 39 33.2 C39.6 35.6 40.6 38.2 41.2 40.6 C39.8 42.3 37.1 42.3 36.2 40.6Z"
# The head is drawn as a left-facing profile about (0,0) and then turned muzzle-up: the otter lies on its back.
HEADL = "M6.4 -2.6 C5.2 -4.8 2.6 -5.8 0 -5.6 C-2 -5.4 -3.7 -4.6 -4.9 -3.4 C-5.7 -2.8 -6.6 -2.1 -7 -1.3 C-7.3 -.4 -7.1 .6 -6.6 1.3 C-6.4 2.2 -5.7 3 -4.7 3.5 C-3 4.6 -.6 5.2 2 5.4 C4 5.6 6.2 5.2 7.4 4.2Z"
HEAD_AT, HEAD_TURN = (50.4, 31.2), 100


def clumps(d, n, flow, length, pal, base=(.5, 1.0), opacity=.85, hl=None, hl_op=.6, rnd=R):
    """Wet fur: n pointed wedges starting inside path d (tip along flow). hl(x,y) -> colour of a lit edge, or None."""
    poly = flatten(d); xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    groups = {}; lines = {}; made = tries = 0
    while made < n and tries < n * 40:
        tries += 1
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        if not inside(poly, x, y): continue
        made += 1
        a = math.radians(flow(x, y) + rnd.gauss(0, 9)); lo, hi = length(x, y); L = rnd.uniform(lo, hi); b = rnd.uniform(*base) / 2
        tx, ty = x + math.cos(a) * L, y + math.sin(a) * L
        px, py = -math.sin(a) * b, math.cos(a) * b
        groups.setdefault(rnd.choice(pal(x, y)), []).append(f"M{x+px:.1f} {y+py:.1f}L{tx:.1f} {ty:.1f}L{x-px:.1f} {y-py:.1f}Z")
        c = hl(x, y) if hl else None
        if c:
            if py > 0: px, py = -px, -py          # light the upper edge of the tuft
            lines.setdefault(c, []).append(f"M{x+px:.1f} {y+py:.1f}L{tx:.1f} {ty:.1f}")
    out = "".join(f'<path d="{"".join(v)}" fill="{c}" fill-opacity="{opacity}"/>' for c, v in groups.items())
    out += "".join(f'<path d="{"".join(v)}" fill="none" stroke="{c}" stroke-opacity="{hl_op}" stroke-width=".16" stroke-linecap="round"/>' for c, v in lines.items())
    return out


def clipx(d, lo=None, hi=None):
    """The part of path d with lo <= x <= hi, as a polygon path (the torso is two segments that share one coat)."""
    poly = flatten(d)
    for edge, keep in ((lo, lambda x, e: x >= e), (hi, lambda x, e: x <= e)):
        if edge is None: continue
        out = []
        for i, (x1, y1) in enumerate(poly):
            x0, y0 = poly[i - 1]
            if keep(x0, edge) != keep(x1, edge):
                u = (edge - x0) / (x1 - x0); out.append((edge, y0 + (y1 - y0) * u))
            if keep(x1, edge): out.append((x1, y1))
        poly = out
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in poly) + "Z"


# ---------- coat ----------
def torso_pal(x, y):
    xx, yy = jit(x, 1.6), jit(y, .9)
    if xx > 47.5: return GRIZ + BUFF[:3]
    if xx > 43.5: return GRIZ + BROWN[2:5]
    if xx > 39: return BROWN[1:5] + GRIZ[:2] if yy < 40 else BROWN
    if yy < 36 + (27 - min(x, 27)) * .4: return LIT
    if yy < 41: return BROWN
    return DARK
def torso_flow(x, y): return 186 - (y - 36) * 3.2
def torso_len(x, y): return (1.4, 2.8)
def far_pal(x, y): return FARP
def limb_pal(x, y):
    return LIT if jit(y, 1) < 38.4 else BROWN if jit(y, 1) < 42 else DARK
def head_pal(x, y):
    d = jit(x, .9) + max(0, -y - 3) * .5
    if d > 4.6: return BROWN[2:5] + GRIZ[:2]
    if d > 1.8: return GRIZ
    if y > 2.6 and d > -2: return BUFF[:4] + GRIZ[2:4]
    return BUFF
def head_flow(x, y): return math.degrees(math.atan2(y - .2, x + 8.5))
def head_len(x, y):
    d = math.hypot(x + 6, y); return (.35, .8) if d < 3 else (.7, 1.4) if d < 7 else (1.1, 2.1)


def head():
    return f'''<path d="{HEADL}" fill="url(#otter-face)"/>
  <path d="M6.4 -2.6 C5.2 -4.8 2.6 -5.8 0 -5.6 C-1 -5.5 -2 -5.2 -2.8 -4.8 C0 -4.4 3 -3.2 5.4 -.6Z" fill="#4a382b" opacity=".55" filter="url(#otter-soft)"/>
  <ellipse cx="-4.6" cy="1.2" rx="2.3" ry="1.9" fill="#efe7d4" opacity=".75" filter="url(#otter-soft)"/>
  {fur(HEADL, 1000, head_flow, head_len, head_pal, widths=(.2, .3), opacity=.75, curl=.25)}
  {clumps(HEADL, 120, head_flow, lambda x, y: (1.2, 2.4), lambda x, y: ["#6b5642", "#5b4636", "#84705a"] if x > 2 else ["#8b7860", "#9d8a72", "#7a6852"], base=(.35, .7), opacity=.6, hl=lambda x, y: "#f6efe0", hl_op=.3)}
  {clumps("M-5 -3.5 C-3.6 -4.8 -2 -5.5 0 -5.7 C2.6 -5.9 5.2 -4.9 6.4 -2.8 L5.6 -2.2 C4.6 -4 2.4 -4.9 0 -4.8 C-1.8 -4.7 -3.2 -4 -4.4 -3Z", 34, lambda x, y: 318 - x * 5, lambda x, y: (1.0, 1.9), lambda x, y: GRIZ[:3] if x > 1.5 else BUFF[:3] + GRIZ[1:3], base=(.4, .7), opacity=.9, hl=lambda x, y: RIM, hl_op=.85)}
  {clumps("M-4.4 3.2 C-3 4.2 -.6 4.8 2 5 C4 5.2 6 4.8 7.2 3.9 L7.4 4.6 C6.2 5.5 4 5.9 2 5.7 C-.6 5.5 -3 4.9 -4.8 3.8Z", 30, lambda x, y: 48 + x * 3, lambda x, y: (1.0, 2.0), lambda x, y: BUFF[:4], base=(.4, .7), opacity=.9, hl=lambda x, y: RIM, hl_op=.8)}
  <path d="M3 -1.2 C2.9 -2.5 3.8 -3.3 4.8 -3 C5.5 -2.4 5.3 -1.2 4.6 -.6 C4 -.3 3.3 -.5 3 -1.2Z" fill="#6b5642"/>
  <path d="M3.6 -1.3 C3.6 -2 4 -2.5 4.6 -2.4 C4.8 -2 4.7 -1.5 4.3 -1.1Z" fill="#3f2e24" opacity=".8"/>
  <path d="M3 -1.3 C2.9 -2.5 3.8 -3.3 4.8 -3" fill="none" stroke="#d9ccb3" stroke-opacity=".75" stroke-width=".22" stroke-linecap="round"/>
  {fur("M2.6 -1 L3.6 -1.8 L4.2 -.4 L3 -.2Z", 18, lambda x, y: 10, lambda x, y: (.6, 1.2), lambda x, y: GRIZ[1:4], widths=(.18,), opacity=.8)}
  <path d="M-7 -1.4 C-6.7 -2.5 -5.6 -2.9 -4.8 -2.4 C-4.5 -1.5 -4.8 -.4 -5.5 .3 C-6.2 .7 -7 .4 -7.25 -.4Z" fill="#0f0a0d"/>
  <path d="M-6.7 -1.5 C-6.3 -2.2 -5.6 -2.4 -5.1 -2.1" fill="none" stroke="#cfd6e6" stroke-opacity=".6" stroke-width=".24" stroke-linecap="round"/>
  <path d="M-6.5 -.2 C-6.2 .1 -5.8 0 -5.6 -.3" fill="none" stroke="#3a2c30" stroke-width=".3" stroke-linecap="round"/>
  <path d="M-6.4 .6 L-6.2 1.5 M-6.5 1.5 C-5.6 2.4 -4.3 2.7 -3.2 2.3" fill="none" stroke="#2a1c18" stroke-width=".3" stroke-linecap="round"/>
  <path d="M-5.3 .8 h.01 M-4.5 .5 h.01 M-4.7 1.3 h.01 M-3.9 1.1 h.01 M-5.5 1.4 h.01 M-4 1.8 h.01" stroke="#6b5642" stroke-width=".26" stroke-linecap="round"/>
  <path d="M-5.3 .8 Q-2.6 2.8 .8 4.9 M-4.5 .5 Q-1.8 1.9 1.6 3.6 M-4.7 1.3 Q-3 4.4 -1.2 6.9 M-3.9 1.1 Q-1.6 3.6 .4 6.3 M-5.5 1.4 Q-4.6 4.4 -3.4 7 M-4 1.8 Q-3.4 4.2 -2.4 6.2 M-5.9 1.6 Q-6 3.8 -5.4 5.6 M-5.6 .2 Q-3 .6 0 2.2" fill="none" stroke="#fbf8f0" stroke-opacity=".85" stroke-width=".15" stroke-linecap="round"/>
  <g class="otter-blink">
    <path d="M-3.7 -1.7 C-3.3 -2.6 -2.1 -2.7 -1.7 -1.8 C-2.1 -1 -3.2 -.9 -3.7 -1.7Z" fill="#2a1c16"/>
    <ellipse cx="-2.7" cy="-1.75" rx=".68" ry=".62" fill="#0b0809"/>
    <circle cx="-2.95" cy="-1.98" r=".2" fill="#fff"/>
    <circle cx="-2.45" cy="-1.5" r=".1" fill="#9fb4d8" opacity=".7"/>
  </g>
  <path d="M-3.75 -1.8 C-3.3 -2.75 -2.1 -2.8 -1.65 -1.9" fill="none" stroke="#3a2a20" stroke-width=".28" stroke-linecap="round"/>
  <path d="M-6.9 -1.5 C-6.4 -2.4 -5.6 -3 -4.8 -3.5 M-6.6 1.4 C-6.3 2.3 -5.6 3.1 -4.6 3.6" fill="none" stroke="{RIM}" stroke-opacity=".7" stroke-width=".3" stroke-linecap="round"/>'''
HEAD = f'<g transform="translate({HEAD_AT[0]} {HEAD_AT[1]}) rotate({HEAD_TURN})">' + head() + '</g>'


def flipper(far=False):
    c = 'f' if far else 'n'
    pal = far_pal if far else (lambda x, y: BROWN[:4] + DARK[2:])
    k = .6 if far else 1
    web = "#0d0808" if far else "#170e0c"; ray = "#3a2e2a" if far else "#6b5646"
    rays = "M16.6 40.6 C13.6 39.5 10.6 38.2 7.8 37.6 M16.6 41.2 C13.4 40.5 10 39.7 7 39.4 M16.6 41.8 C13.2 41.6 9.8 41.5 6.7 41.5 M16.6 42.4 C13.4 42.7 10 43.3 6.9 43.6 M16.6 43 C13.6 43.8 10.6 45 7.9 45.5"
    claws = "M7.3 37.4 l-.6 -.15 M6.5 39.3 l-.6 -.05 M6.2 41.5 l-.6 0 M6.4 43.7 l-.6 .1 M7.5 45.8 l-.5 .2"
    return f'''<g class="otter-ha-{c}"><path d="{H_THIGH}" fill="url(#otter-{'farg' if far else 'limb'})"/>
      {fur(H_THIGH, int(420 * k), lambda x, y: 178, lambda x, y: (1.2, 2.4), far_pal if far else limb_pal, widths=(.26, .38), opacity=.72)}
      {'' if far else clumps(H_THIGH, 40, lambda x, y: 182, lambda x, y: (1.6, 2.8), lambda x, y: DARK[:3], opacity=.7, hl=lambda x, y: "#a08a70" if y < 41 else None)}
      <g class="otter-hb-{c}"><ellipse cx="16.4" cy="41.75" rx="2.1" ry="1.9" fill="{'#231815' if far else '#3a281d'}"/><path d="{H_FLIP}" fill="{web}" stroke="{web}" stroke-width=".5" stroke-linejoin="round"/>
        <path d="{rays}" fill="none" stroke="{ray}" stroke-opacity=".8" stroke-width=".62" stroke-linecap="round"/>
        {fur("M18 40 C15.6 39.4 13.6 38.8 12.4 38.5 L12 44.6 C14 44.3 15.6 43.9 18 43.5Z", int(260 * k), lambda x, y: 180, lambda x, y: (.8, 1.7), pal, widths=(.22, .32), opacity=.7)}
        {fur(H_FLIP, int(70 * k), lambda x, y: 180 + (y - 41.5) * -9, lambda x, y: (.8, 1.6), (lambda x, y: FARP[2:]) if far else (lambda x, y: ["#7a6654", "#5b4636", "#8f7c68"]), widths=(.16, .22), opacity=.55)}
        <path d="{claws}" fill="none" stroke="#0a0606" stroke-width=".32" stroke-linecap="round"/>
        <path d="M17 40 C14.4 39.1 11.4 37.8 8.8 37.1 L7.3 37.2" fill="none" stroke="{RIM}" stroke-opacity="{.25 if far else .45}" stroke-width=".24" stroke-linecap="round"/>
        <path d="M8 38.8 L6.5 39.3 M7.4 40.6 L6.2 41.5 M7.3 42.5 L6.4 43.7 M7.7 44.5 L7.5 45.8" fill="none" stroke="{RIM}" stroke-opacity="{.25 if far else .5}" stroke-width=".24" stroke-linecap="round"/>
      </g></g></g>'''


def arm(far=False):
    c = 'f' if far else 'n'
    if far:
        f = lambda d, n, a: fur(d, int(n * .8), a, lambda x, y: (.9, 1.8), lambda x, y: ["#2a1c16", "#352419", "#412d21", "#4d382a", "#5a4434"], widths=(.24, .36), opacity=.72)
        g = "url(#otter-farg)"; toes = "#7a6654"; rim = .55
    else:
        f = lambda d, n, a: fur(d, n, a, lambda x, y: (.9, 2.0), lambda x, y: (LIT if jit(y, .8) < 36 else BROWN[1:]), widths=(.24, .36), opacity=.75)
        g = "url(#otter-limb)"; toes = "#9a846c"; rim = .7
    return f'''<g class="otter-fa-{c}"><path d="{F_UP}" fill="{g}"/>{f(F_UP, 300, lambda x, y: 150)}
      {'' if far else clumps(F_UP, 26, lambda x, y: 150, lambda x, y: (1.4, 2.4), lambda x, y: DARK[1:4], opacity=.7, hl=lambda x, y: "#a08a70")}
      <g class="otter-fb-{c}"><path d="{F_FORE}" fill="{g}"/>{f(F_FORE, 330, lambda x, y: 82 + (x - 38) * 6)}
        {'' if far else clumps(F_FORE, 22, lambda x, y: 86, lambda x, y: (1.3, 2.2), lambda x, y: DARK[1:4], opacity=.65, hl=lambda x, y: "#a08a70")}
        <path d="M36 33.9 C36.2 32.7 37 32.2 37.6 32.3 C38.4 32.2 39 32.7 39.2 33.5 C39.3 34.2 39 34.8 38.4 35 C37.6 35.4 36.4 35.1 36 34.5Z" fill="{'#1c1412' if far else '#3a2a20'}"/>
        <path d="M36.3 33.9 C36.3 33.1 36.6 32.7 37 32.6 M37.2 33.6 C37.2 32.8 37.5 32.4 37.9 32.4 M38.1 33.7 C38.2 32.9 38.5 32.6 38.8 32.8" fill="none" stroke="{toes}" stroke-width=".42" stroke-linecap="round"/>
        <path d="M36.7 34.4 C37.2 34.9 38 34.9 38.6 34.4" fill="none" stroke="#0c0808" stroke-opacity=".8" stroke-width=".5" stroke-linecap="round"/>
        <path d="M37 32.5 l-.1 -.45 M37.9 32.3 l0 -.45 M38.8 32.7 l.15 -.4" fill="none" stroke="#0a0606" stroke-width=".22" stroke-linecap="round"/>
        <path d="M35.9 36 C35.6 34.6 35.8 33.4 36.4 32.7 C37 32.1 38.2 32.1 38.9 32.8" fill="none" stroke="{RIM}" stroke-opacity="{rim * .6}" stroke-width=".2" stroke-linecap="round"/>
        <g class="otter-pads"><ellipse cx="37.55" cy="34.25" rx="1.15" ry=".8" fill="#14080b"/>
          <path d="M36.45 33.2 h.01 M37.2 32.85 h.01 M38 32.85 h.01 M38.75 33.25 h.01" stroke="#14080b" stroke-width=".66" stroke-linecap="round"/>
          <path d="M36.9 34 q.6 -.4 1.3 0 M36.4 33.05 h.01 M37.15 32.7 h.01 M37.95 32.7 h.01 M38.7 33.1 h.01" fill="none" stroke="#7b5a60" stroke-opacity=".8" stroke-width=".2" stroke-linecap="round"/></g>
      </g></g></g>'''


def tail():
    f = lambda d, n: fur(d, n, lambda x, y: 180 - (y - 42.6) * 4, lambda x, y: (1.2, 2.4), lambda x, y: (LIT[:5] if jit(y, .6) < 41.3 else BROWN if y < 43.4 else DARK), widths=(.26, .38), opacity=.72)
    return f'''<g class="otter-ta"><g transform="translate(21 0) scale(.6 1) translate(-21 0)"><path d="{TAIL_A}" fill="url(#otter-limb)"/>{f(TAIL_A, 420)}
      {clumps(TAIL_A, 30, lambda x, y: 182, lambda x, y: (1.6, 2.8), lambda x, y: DARK[:3], opacity=.7, hl=lambda x, y: "#a08a70" if y < 42 else None)}
      <path d="M20.6 39.9 C17.4 39.6 14 39.9 10.8 40.7" fill="none" stroke="{RIM}" stroke-opacity=".5" stroke-width=".3" stroke-linecap="round"/>
      <g class="otter-tb"><path d="{TAIL_B}" fill="url(#otter-limb)"/>{f(TAIL_B, 300)}
        {clumps(TAIL_B, 16, lambda x, y: 182, lambda x, y: (1.2, 2.2), lambda x, y: DARK[:3], opacity=.7)}
        <path d="M11.8 40.4 C9 41 6.4 41.8 4.8 42.7" fill="none" stroke="{RIM}" stroke-opacity=".5" stroke-width=".3" stroke-linecap="round"/>
      </g></g></g>'''


# ---------- water ----------
def ripples(period, copies, n, ylo, yhi, lmin, lmax, seed):
    """Irregular moonlit dashes that repeat every `period` units (so a drift of one period loops seamlessly)."""
    r = random.Random(seed); groups = {}
    for _ in range(n):
        x = r.uniform(0, period); y = r.uniform(ylo, yhi); k = (y - ylo) / (yhi - ylo)
        L = min(lmax, lmin * math.exp(r.uniform(0, 1.7))) * (.7 + .6 * k); h = r.uniform(.1, .5) * (.5 + k); t = r.uniform(-.25, .25)
        kind = r.random()
        if kind < .3:   d = f"q{L * .3:.1f} {-h:.2f} {L * .55:.1f} {t * .5:.2f}q{L * .2:.1f} {h * .6:.2f} {L * .45:.1f} {t * .5:.2f}"
        elif kind < .5: d = f"q{L * .5:.1f} {-h:.2f} {L:.1f} {t:.2f}m{-L * .7:.1f} {.5 + .5 * k:.2f}q{L * .2:.1f} {-h * .5:.2f} {L * .45:.1f} 0"
        else:           d = f"q{L * r.uniform(.3, .7):.1f} {-h:.2f} {L:.1f} {t:.2f}"
        key = r.choice([("#8fb9dc", .22, .2), ("#8fb9dc", .36, .26), ("#a9cdec", .3, .34), (RIM, .6, .24), (RIM, .45, .18)])
        for c in range(-1, copies):
            groups.setdefault(key, []).append(f"M{x + c * period:.1f} {y:.1f}{d}")
    return "".join(f'<path d="{"".join(v)}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{w}" stroke-linecap="round"/>' for (col, op, w), v in groups.items())
RIP_FAR = ripples(8, 11, 6, 38.4, 42.6, .8, 2.6, 3)
RIP_MID = ripples(16, 6, 12, 44.6, 52, 1.0, 6, 7)
RIP_NEAR = ripples(24, 4, 12, 52, 63.5, 1.4, 8, 11)
def surface(seed=5):
    """The near water's top edge: uneven little swells; plus wavelets that lap up over the otter's side."""
    r = random.Random(seed); x = -20.0; d = "M-20 43.1"
    while x < 84:
        w = r.uniform(2.2, 5.5); h = r.uniform(.25, .7) * r.choice((-1, 1)); x += w
        d += f"q{w / 2:.1f} {h:.2f} {w:.1f} 0"
    d += "L84 72 L-20 72Z"
    lap, crest, glint = [], [], []
    for _ in range(11):
        x0 = r.uniform(11, 53); w = r.uniform(2.6, 6); h = r.uniform(.9, 1.7); y0 = 43.4
        lap.append(f"M{x0:.1f} {y0}q{w * .45:.1f} {-h:.2f} {w:.1f} 0q{-w * .5:.1f} .6 {-w:.1f} 0Z")
        crest.append(f"M{x0 + w * .12:.1f} {y0 - h * .2:.2f}q{w * .33:.1f} {-h * .62:.2f} {w * .7:.1f} {-h * .05:.2f}")
    for _ in range(26):
        x0 = r.uniform(12, 54); glint.append(f"M{x0:.1f} {r.uniform(42.5, 43.5):.1f}l{r.uniform(-1.2, -.4):.1f} {r.uniform(-.7, -.2):.1f}")
    return d, "".join(lap), "".join(crest), "".join(glint)
SURF, LAP, CREST, GLINT = surface()

# ---------- rig: joint angles ----------
W, S, RISE = 1.2, 9, 0.9
SCALE, OX, OY = 1.18, -7.1, -8.7        # the whole scene is drawn 1.18x: canvas = SCALE * local + (OX, OY)
T = lambda a=0, x=0, y=0: f'translate({round(x, 2) + 0:.2f}px, {round(y, 2) + 0:.2f}px) rotate({round(a, 2) + 0:.2f}deg)'
def wave(fn, n=12):
    """Keyframes sampling fn(phase 0..1) -> transform string."""
    return [(round(i * 100 / n, 3), fn(i / n)) for i in range(n + 1)]
sn = lambda u: math.sin(2 * math.pi * u)
def groom(rest, up, rub=0, flip=1):
    """Idle keyframes (percent of S): paws go up to the cheeks at 56-84% and rub."""
    k = [(0, rest), (54, rest), (62, up)]
    for i, p in enumerate((65, 68, 71, 74, 77, 80)):
        k.append((p, up + rub * flip * (1 if i % 2 == 0 else -1)))
    return k + [(83, up), (91, rest), (100, rest)]
NR = T(12, 0, 1)      # neck at rest: head lolled back
PARTS = {   # class: origin, rest transform, moving keyframes (or one static transform), idle (period, keyframes) or None
  'pose':  ((30, 43), T(0, -3.4, 2.4), T(0, 0, 2.6), None),
  'bob':   ((30, 43), T(0), wave(lambda u: T(.5 * sn(u), 0, -.4 * sn(u + .15))), (3, [(0, T(0)), (50, T(.4, 0, .4)), (100, T(0))])),
  'roll':  ((30, 44), T(0), T(0), (9, [(0, T(0)), (14, T(0)), (22, T(-4, 0, .5)), (31, T(2.5, 0, -.2)), (40, T(0)), (100, T(0))])),
  'front': ((30.2, 47), T(-10), wave(lambda u: T(-17 + .9 * sn(u + .5))), None),      # chest and head: raised
  'rear':  ((30.2, 47), T(10), wave(lambda u: T(2 + 1.4 * sn(u))), None),             # hips: a relaxed banana at rest
  'ta':    ((21, 42.8), T(-48), wave(lambda u: T(-25 + 9 * sn(u + .25))), (4.5, [(0, T(-48)), (50, T(-40)), (100, T(-48))])),
  'tb':    ((11.4, 42.8), T(-8), wave(lambda u: T(-6 + 13 * sn(u + .05))), (4.5, [(0, T(-8)), (60, T(2)), (100, T(-8))])),
  'ha-n':  ((22, 41.5), T(44), wave(lambda u: T(-12 + 9 * sn(u))), None),
  'hb-n':  ((16.2, 41.7), T(32), wave(lambda u: T(-3 + 28 * sn(u - .2))), (3, [(0, T(32)), (50, T(22)), (100, T(32))])),
  'ha-f':  ((22, 41.5), T(33), wave(lambda u: T(-12 + 9 * sn(u + .5))), None),
  'hb-f':  ((16.2, 41.7), T(47), wave(lambda u: T(-3 + 28 * sn(u + .3))), (4.5, [(0, T(47)), (40, T(57)), (100, T(47))])),
  'fa-n':  ((42.6, 37), T(0), T(0), (9, [(p, T(a)) for p, a in groom(0, 104)])),
  'fb-n':  ((38.4, 40.4), T(0), T(0), (9, [(p, T(a)) for p, a in groom(0, -24, 9)])),
  'fa-f':  ((42.6, 37), T(0), T(0), (9, [(p, T(a)) for p, a in groom(0, 98)])),
  'fb-f':  ((38.4, 40.4), T(0), T(0), (9, [(p, T(a)) for p, a in groom(0, -14, 9, -1)])),
  'neck':  ((49.5, 36.5), NR, wave(lambda u: T(57 - 2 * sn(u + .1), 1, 0)),       # swimming: muzzle turned to look ahead
            (9, [(0, NR), (54, NR), (62, T(3, 0, .4)), (68, T(5, 0, .4)), (74, T(2, 0, .4)), (80, T(5, 0, .4)), (84, T(3, 0, .4)), (92, NR), (100, NR)])),
}
css = ['.an-otter * { transform-box: view-box; }']
kfs = lambda name, frames: f'@keyframes {name} {{ ' + ' '.join(f'{p}% {{ transform: {t}; }}' for p, t in frames) + ' }'
for cls, ((ox, oy), rest, mv, idle) in PARTS.items():
    sel = f'.an-otter .otter-{cls}'
    idle_css = f' animation: otter-{cls}-idle {idle[0]}s ease-in-out infinite;' if idle else ''
    css.append(f'{sel} {{ transform-origin: {ox}px {oy}px; transform: {rest};{idle_css} }}')
    if idle:
        assert idle[1][0][1] == rest and idle[1][-1][1] == rest, cls
        css.append(kfs(f'otter-{cls}-idle', idle[1]))
    if isinstance(mv, str):
        mv0 = mv; css.append(f'.moving {sel} {{ transform: {mv}; animation: none; }}')
    else:
        mv0 = mv[0][1]; assert mv[0][1] == mv[-1][1], cls
        css.append(f'.moving {sel} {{ transform: {mv0}; animation: otter-{cls}-mv {W}s linear infinite; }}')
        css.append(kfs(f'otter-{cls}-mv', mv))
    css.append(f'.rising {sel} {{ animation: otter-{cls}-up {RISE}s ease-in-out both; }}')
    css.append(f'.settling {sel} {{ animation: otter-{cls}-up {RISE}s ease-in-out both reverse; }}')
    css.append(kfs(f'otter-{cls}-up', [(0, rest), (100, mv0)]))

# A splash where a flipper breaks the surface: once per beat (the flippers alternate, so twice per cycle).
def splash(p):
    """State at progress p of one beat: opacity, drift, scale."""
    if p < .15: u = p / .15; return u, 0, .5 + .4 * u, .5 + .5 * u
    u = (p - .15) / .85; return 1 - u, -3.2 * u, .9 + .7 * u, 1 - .45 * u
sp = lambda p: 'opacity: {:.3f}; transform: translate({:.2f}px, 0px) scale({:.3f}, {:.3f});'.format(*splash(p))
P0 = .1          # the near flipper tops out at .45 of the cycle, so at t=0 a splash is a tenth of the way in
css.append(f"""
  .an-otter .otter-breathe {{ transform-origin: 34px 45px; animation: otter-breathe 3s ease-in-out infinite; }}
  .moving .an-otter .otter-breathe, .rising .an-otter .otter-breathe, .settling .an-otter .otter-breathe {{ animation: none; }}
  @keyframes otter-breathe {{ 0%, 100% {{ transform: scale(1, 1); }} 50% {{ transform: scale(1.006, 1.035); }} }}
  .an-otter .otter-blink {{ transform-origin: -2.7px -1.75px; animation: otter-blink 4.5s linear infinite; }}
  @keyframes otter-blink {{ 0%, 40%, 44%, 100% {{ transform: scaleY(1); }} 42% {{ transform: scaleY(.1); }} }}
  .an-otter .otter-pads {{ opacity: 0; animation: otter-pads 9s linear infinite; }}
  .moving .an-otter .otter-pads, .rising .an-otter .otter-pads, .settling .an-otter .otter-pads {{ animation: none; }}
  @keyframes otter-pads {{ 0%, 56%, 90%, 100% {{ opacity: 0; }} 62%, 84% {{ opacity: 1; }} }}
  .an-otter .otter-flow {{ animation: otter-lap 3s ease-in-out infinite; }}
  .an-otter .otter-flown {{ animation: otter-lap 4.5s ease-in-out infinite; }}
  .an-otter .otter-flowb {{ animation: otter-lap 4.5s ease-in-out infinite; }}
  .moving .an-otter .otter-flow {{ animation: otter-flow {W}s linear infinite; }}
  .moving .an-otter .otter-flown {{ animation: otter-flown {W}s linear infinite; }}
  .moving .an-otter .otter-flowb {{ animation: otter-flowb {W}s linear infinite; }}
  .rising .an-otter .otter-flow, .settling .an-otter .otter-flow, .rising .an-otter .otter-flowb, .settling .an-otter .otter-flowb, .rising .an-otter .otter-flown, .settling .an-otter .otter-flown {{ animation: none; }}
  @keyframes otter-lap {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(1.4px); }} }}
  @keyframes otter-flow {{ from {{ transform: translateX(0px); }} to {{ transform: translateX(-16px); }} }}
  @keyframes otter-flown {{ from {{ transform: translateX(0px); }} to {{ transform: translateX(-24px); }} }}
  @keyframes otter-flowb {{ from {{ transform: translateX(0px); }} to {{ transform: translateX(-8px); }} }}
  .an-otter .otter-bow {{ opacity: 0; transform-origin: 47px 43.4px; }}
  .moving .an-otter .otter-bow {{ opacity: 1; animation: otter-bow {W / 2}s ease-in-out infinite; }}
  .rising .an-otter .otter-bow {{ animation: otter-bow-up {RISE}s ease-in-out both; }}
  .settling .an-otter .otter-bow {{ animation: otter-bow-up {RISE}s ease-in-out both reverse; }}
  @keyframes otter-bow {{ 0%, 100% {{ transform: scale(1, 1); }} 50% {{ transform: scale(1.07, 1.3); }} }}
  @keyframes otter-bow-up {{ 0%, 30% {{ opacity: 0; }} 100% {{ opacity: 1; }} }}
  .an-otter .otter-splash {{ opacity: 0; transform-origin: 12px 43.3px; }}
  .moving .an-otter .otter-splash {{ animation: otter-splash {W / 2}s linear infinite; animation-delay: -{P0 * W / 2:.3f}s; }}
  .rising .an-otter .otter-splash {{ animation: otter-splash-up {RISE}s linear both; }}
  .settling .an-otter .otter-splash {{ animation: otter-splash-up {RISE}s linear both reverse; }}
  @keyframes otter-splash {{ 0% {{ {sp(0)} }} 15% {{ {sp(.15)} }} 100% {{ {sp(1)} }} }}
  @keyframes otter-splash-up {{ 0%, 85% {{ {sp(0)} }} 100% {{ {sp(P0)} }} }}
  .an-otter .otter-rings {{ opacity: 1; transform-origin: 28px 44.5px; animation: otter-rings 3s ease-in-out infinite; }}
  .moving .an-otter .otter-rings {{ opacity: 0; animation: none; }}
  .rising .an-otter .otter-rings {{ animation: otter-rings-up {RISE}s ease-in-out both; }}
  .settling .an-otter .otter-rings {{ animation: otter-rings-up {RISE}s ease-in-out both reverse; }}
  @keyframes otter-rings {{ 0%, 100% {{ transform: scale(1, 1); }} 50% {{ transform: scale(1.035, 1.12); }} }}
  @keyframes otter-rings-up {{ 0% {{ opacity: 1; }} 60%, 100% {{ opacity: 0; }} }}""")
CSS = '\n  '.join(css)

# ---------- the torso: two segments (hips, chest) sharing one coat, hinged low on the back ----------
TOPBAND = "M18.4 39.2 C21 36 24.5 34.8 27.5 34.3 C32.5 33.6 37 33.4 41 33.3 C43 33.1 45 33.2 46.4 33.9 L46.2 34.9 C44.6 34.3 43 34.2 41.2 34.4 C37 34.5 32.5 34.7 27.6 35.4 C24.6 35.9 21.4 37.4 19 40Z"
def torso(seg):
    lo, hi = (None, 32) if seg == 'r' else (28.6, None)
    d = clipx(TORSO, lo, hi); band = clipx(TOPBAND, lo, hi); k = (hi - 17) / 35.6 if hi else (52.6 - lo) / 35.6
    return f'''<path d="{d}" fill="url(#otter-coat)"/>
  <g clip-path="url(#otter-tclip{seg})">
    <ellipse cx="30" cy="35.4" rx="13" ry="2" fill="#94795f" opacity=".7" filter="url(#otter-soft)"/>
    <ellipse cx="49" cy="37.4" rx="4.6" ry="4" fill="#a8977c" opacity=".85" filter="url(#otter-soft)"/>
    <ellipse cx="44" cy="35.6" rx="3.4" ry="2.2" fill="#84705a" opacity=".7" filter="url(#otter-soft)"/>
    <ellipse cx="32" cy="46.6" rx="16" ry="2.4" fill="#0b0707" opacity=".7" filter="url(#otter-soft)"/>
  </g>
  {fur(d, int(3300 * k), torso_flow, torso_len, torso_pal, widths=(.28, .42), opacity=.68)}
  {clumps(d, int(360 * k), torso_flow, lambda x, y: (1.8, 3.4), lambda x, y: (["#5b4636", "#4a382b", "#6b5642"] if x > 44.5 else DARK[:4]), base=(.5, 1.0), opacity=.72, hl=lambda x, y: (RIM if y < 37.2 and R.random() < .5 else "#b09a80" if y < 40.5 else None), hl_op=.6)}
  {clumps(band, int(90 * k), lambda x, y: 214, lambda x, y: (1.3, 2.4), lambda x, y: LIT[:4] if x < 42 else GRIZ[:4], base=(.45, .85), opacity=.92, hl=lambda x, y: RIM, hl_op=.8)}
  {fur(band, int(120 * k), lambda x, y: 196, lambda x, y: (1.2, 2.4), lambda x, y: [RIM, "#aab6d6", "#b9a890"], widths=(.2, .3), opacity=.55)}'''

MX, MY, MR = (32 - OX) / SCALE, (41 - OY) / SCALE, 36 / SCALE
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" class="an an-otter" viewBox="0 0 64 64" data-walk="{W}" data-sit="{S}" data-rise="{RISE}">
<defs>
  <linearGradient id="otter-coat" gradientUnits="userSpaceOnUse" x1="0" y1="33" x2="0" y2="48"><stop offset="0" stop-color="#6b513e"/><stop offset=".3" stop-color="#46301f"/><stop offset=".7" stop-color="#24160f"/><stop offset="1" stop-color="#120b09"/></linearGradient>
  <linearGradient id="otter-limb" gradientUnits="userSpaceOnUse" x1="0" y1="33" x2="0" y2="46"><stop offset="0" stop-color="#6e543f"/><stop offset=".45" stop-color="#412c1f"/><stop offset="1" stop-color="#170e0b"/></linearGradient>
  <linearGradient id="otter-farg" gradientUnits="userSpaceOnUse" x1="0" y1="33" x2="0" y2="46"><stop offset="0" stop-color="#4a382b"/><stop offset=".5" stop-color="#2a1c16"/><stop offset="1" stop-color="#100a09"/></linearGradient>
  <linearGradient id="otter-face" gradientUnits="userSpaceOnUse" x1="-7" y1="0" x2="7.4" y2="0"><stop offset="0" stop-color="#e2d7c0"/><stop offset=".45" stop-color="#bfae92"/><stop offset=".8" stop-color="#8a7560"/><stop offset="1" stop-color="#5b4636"/></linearGradient>
  <linearGradient id="otter-sea" gradientUnits="userSpaceOnUse" x1="0" y1="35" x2="0" y2="66"><stop offset="0" stop-color="#1b4a63" stop-opacity="0"/><stop offset=".08" stop-color="#1a4862" stop-opacity=".35"/><stop offset=".17" stop-color="#17425c" stop-opacity=".85"/><stop offset=".26" stop-color="#103450"/><stop offset=".6" stop-color="#0b2140"/><stop offset="1" stop-color="#0a1632"/></linearGradient>
  <linearGradient id="otter-over" gradientUnits="userSpaceOnUse" x1="0" y1="42.6" x2="0" y2="54"><stop offset="0" stop-color="#17486a" stop-opacity=".4"/><stop offset=".3" stop-color="#103655" stop-opacity=".66"/><stop offset="1" stop-color="#0c2442" stop-opacity=".93"/></linearGradient>
  <radialGradient id="otter-fade" gradientUnits="userSpaceOnUse" cx="{MX:.2f}" cy="{MY:.2f}" r="{MR:.2f}"><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
  <radialGradient id="otter-glow" gradientUnits="userSpaceOnUse" cx="34" cy="43" r="22" gradientTransform="translate(0 34.4) scale(1 .2)"><stop offset="0" stop-color="#7fb2d8" stop-opacity=".42"/><stop offset="1" stop-color="#7fb2d8" stop-opacity="0"/></radialGradient>
  <mask id="otter-mask" maskUnits="userSpaceOnUse" x="-10" y="28" width="84" height="46"><rect x="-10" y="28" width="84" height="46" fill="url(#otter-fade)"/></mask>
  <filter id="otter-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation=".9"/></filter>
  <clipPath id="otter-tclipr"><path d="{clipx(TORSO, None, 32)}"/></clipPath>
  <clipPath id="otter-tclipf"><path d="{clipx(TORSO, 28.6, None)}"/></clipPath>
</defs>
<style>
  {CSS}
</style>
<!-- An adult sea otter on its back at the water surface, head right. One rig, posed by the wrapper's class. -->
<g transform="translate({OX} {OY}) scale({SCALE})">
<g mask="url(#otter-mask)">
  <rect x="-10" y="35" width="84" height="39" fill="url(#otter-sea)"/>
  <rect x="-10" y="36" width="84" height="14" fill="url(#otter-glow)"/>
  <g class="otter-flowb">{RIP_FAR}</g>
</g>
<g class="otter-pose"><g class="otter-bob"><g class="otter-roll">
  <g class="otter-rear">
    {tail()}
    <g transform="translate(5.6 -.5)">{flipper(True)}</g>
    {torso('r')}
  </g>
  <g class="otter-front"><g class="otter-breathe">
    <g transform="translate(3.3 -1.4)">{arm(True)}</g>
    {torso('f')}
    <g class="otter-neck">{HEAD}</g>
    {fur("M42.6 33.6 L46.6 33 L49.4 35.4 L50 39 L46.6 41.4 L43.4 38.6Z", 260, lambda x, y: 150 - (y - 36) * 4, lambda x, y: (1.4, 2.8), lambda x, y: (BUFF[:4] + GRIZ if jit(x, 1) > 46.4 else GRIZ + BROWN[3:5]), widths=(.24, .36), opacity=.75, curl=.6)}
    {clumps("M43.4 34 L46.6 33.4 L49 35.6 L49.4 38.6 L46.6 40.6 L44 38.4Z", 26, lambda x, y: 152, lambda x, y: (1.6, 2.8), lambda x, y: GRIZ[:3] + BUFF[:2], base=(.4, .8), opacity=.8, hl=lambda x, y: "#f1e9d8", hl_op=.5)}
    {arm()}
  </g></g>
  <g class="otter-rear"><g transform="translate(3 0)">{flipper()}</g></g>
</g></g></g>
<g mask="url(#otter-mask)">
  <ellipse cx="31" cy="45.3" rx="21" ry="1.7" fill="#03060e" opacity=".55" filter="url(#otter-soft)"/>
  <path d="{SURF}" fill="url(#otter-over)"/>
  <path d="{LAP}" fill="#15425f" fill-opacity=".8"/>
  <path d="{CREST}" fill="none" stroke="{RIM}" stroke-opacity=".6" stroke-width=".2" stroke-linecap="round"/>
  <path d="{GLINT}" fill="none" stroke="#eef4ff" stroke-opacity=".55" stroke-width=".16" stroke-linecap="round"/>
  <g class="otter-rings" fill="none" stroke-linecap="round">
    <path d="M7 44.6 C14 45.9 44 46 54 44.7 M10 46.7 C20 47.9 40 48 50 46.9" stroke="#9cc3e6" stroke-opacity=".4" stroke-width=".26"/>
    <path d="M14.2 43.6 C16.6 42.9 20.8 42.9 23 43.5 M13 44.5 C16 45.3 21.4 45.3 24.4 44.5" stroke="{RIM}" stroke-opacity=".55" stroke-width=".24"/>
  </g>
  <g class="otter-bow" fill="none" stroke-linecap="round">
    <path d="M40 43.6 C43 42 48.6 41.9 53 43.7 L53 44.8 L40 44.8Z" fill="#9cc3e6" opacity=".5" filter="url(#otter-soft)"/>
    <path d="M42.6 42.9 C44.6 42.1 47.6 42 50.4 43 M45.6 43.9 C47.6 43.5 50 43.8 52.4 44.9 M41.4 43.9 q1.4 -.5 2.8 -.1" stroke="#eef4ff" stroke-opacity=".7" stroke-width=".22"/>
    <path d="M46 44.6 C38 45.8 26 46 12 44.6 M44 46.3 C36 47.6 22 47.8 9 46.2" stroke="#a9cdec" stroke-opacity=".45" stroke-width=".26"/>
    <path d="M50.3 42 h.01 M52.2 43.4 h.01 M48.6 41.4 h.01" stroke="#fff" stroke-opacity=".8" stroke-width=".36"/>
  </g>
  <g class="otter-splash" fill="none" stroke-linecap="round">
    <ellipse cx="12" cy="43.4" rx="3.4" ry=".9" fill="#b9d6f0" opacity=".45" stroke="none" filter="url(#otter-soft)"/>
    <path d="M9 43.4 q1.4 -1.3 3 -.5 q1.4 -1 3 .4 M10.4 44.3 q1.6 .5 3.4 0" stroke="#eef4ff" stroke-opacity=".85" stroke-width=".24"/>
    <path d="M10.2 41.6 l-.25 -.8 M12.3 41 l0 -1 M14 41.8 l.3 -.7 M11.2 40.4 h.01 M13.3 40 h.01 M9.3 41.2 h.01 M15 41 h.01" stroke="#fff" stroke-opacity=".85" stroke-width=".28"/>
  </g>
  <g class="otter-flow">{RIP_MID}</g>
  <g class="otter-flown">{RIP_NEAR}</g>
</g>
</g>
</svg>
'''
(HERE / 'otter.svg').write_text(svg, encoding='utf-8')
print(len(svg))
