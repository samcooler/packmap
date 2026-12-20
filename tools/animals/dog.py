"""Paints the dog (an adult border collie): writes dog.svg next to this file. Then run tools/render_animal.py dog."""
import math, pathlib, random, re, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from furlib import fur
random.seed(41)
R = random
RIM = '#cfe0ff'
BLACK = ["#090a10", "#0f1018", "#161822", "#1e2130", "#272b3c"]
SHEEN = ["#343a52", "#444d6b", "#5a668c", "#7482a6"]
WHITE = ["#ffffff", "#f6f5f2", "#e9e8ec", "#d6d7e2", "#bcbfd0"]
WSHADE = ["#d6d7e2", "#bcbfd0", "#a2a6bb", "#8a8ea6"]
FARB = ["#141622", "#1b1e2d", "#232739", "#2c3046"]
FARW = ["#565a72", "#666a83", "#787c95", "#8a8ea6"]
jit = lambda v, s=1.2: v + R.gauss(0, s)

# ---------- shapes (standing pose, facing right; ground at y=57) ----------
BODY = "M14.6 31.4 C15 27.6 21 26.6 27.6 27.4 C32.6 28 36.6 26.6 39.6 23.6 L44.8 18.6 L48.6 29 C47.6 32.8 45.8 36.6 43.6 39.6 C40.6 41.6 35 40.6 30.4 39.1 C26.4 37.6 23.2 36.9 21 38.3 C16.8 39.8 13.8 36.4 14.6 31.4Z"
TAIL1 = "M18.4 28.6 C15.6 29.4 12.6 32 10.4 34.6 L12.2 39.6 C15 38.4 17.6 35.6 19 32.6Z"
TAIL2 = "M11.8 33.2 C9.4 35.4 7 38 4.8 39.6 C3.8 40.6 3.8 42.2 5 43.4 C7.6 44.6 11 43 13.4 39.6Z"
F_UP = "M35.4 30 C34.8 35 36.2 39.4 38 41.6 L42 41.4 C43.6 38 43.8 33.6 42.6 30Z"
F_FORE = "M38.1 39.2 C37.9 42.4 38.7 46.4 39.2 49.6 C39.8 50.2 41 50.2 41.6 49.6 C42 46 42.4 42.6 42.3 39.2Z"
F_PAW = "M39.2 48.4 C38.6 49.4 38.5 50.6 39.1 51.3 L39.6 53.8 C38.9 54.5 38.7 55.6 39.1 56.4 C39.3 56.9 39.8 57 40.3 57 L44.2 57 C45 56.9 45.2 56.1 44.8 55.4 C44.2 54.5 43.2 54 42.4 53.7 L41.8 48.4Z"
H_THIGH = "M15.2 31.8 C14.2 36 16.6 40.8 21.6 43.6 L26 41.8 C27.4 37.6 26.8 33.6 24.8 30.8 C21.8 29.5 17.6 29.9 15.2 31.8Z"
H_GASK = "M21.4 40.4 C19.6 43.4 17.8 46 16.7 48.2 C17.2 49.6 18.6 50.3 19.8 49.9 C21.8 47.6 24.4 45.2 26.2 42.6Z"
H_MET = "M16.7 47.8 C17 50.2 17.7 52.8 18.2 54 C18.4 55.4 19.4 56.3 20.6 56 C21.6 55.6 21.9 54.4 21.5 53.4 C20.8 52.2 20.3 51 19.9 49.4Z"
H_TOES = "M18.2 53.9 C17.4 54.6 17.1 55.6 17.6 56.4 C17.8 56.9 18.4 57 19 57 L23.4 57 C24.2 56.9 24.4 56 24 55.3 C23.4 54.4 22.4 53.9 21.6 53.6Z"
HEADP = "M42.4 23 C42.2 17.8 46.6 14.6 50.6 15.8 C52.2 16.4 53.2 17.8 53.6 19.4 C55.4 20.4 57.6 21.4 59 22.4 C60.2 23.2 60.4 24.8 59.6 25.8 L58.9 26.5 C57 27.4 55 27.8 53 27.9 C52.6 29.4 51.6 30.8 50.4 31.4 C48.6 32.4 46.4 32 45 31 C43 29.4 42.4 26 42.4 23Z"
JAW = "M50 26.4 L58.2 25.8 C59 26.6 58.9 27.9 58 28.3 L53.8 30 C52.4 30.7 51 30.8 50 30.4Z"
EAR = "M45.4 19 C45.2 16 45.8 13 47 10.8 L49.6 11.4 C50.4 13.4 50.8 15.6 50.6 17.8Z"
EARTIP = "M47 10.8 C48 10 49.2 10.2 50 11.2 C51 12 51.8 13 52.2 14.2 C51 14 49.8 13.4 48.8 12.6 C48 12 47.4 11.4 47 10.8Z"
# Legs are authored at wolf length, then stretched below the shoulder line; the whole rig is lifted by the same amount.
LEGK = 1.11; LIFT = 25 * (LEGK - 1)
my = lambda y: y if y <= 32 else 32 + (y - 32) * LEGK
imy = lambda y: y if y <= 32 else 32 + (y - 32) / LEGK
mp = lambda d: re.sub(r'(-?\d*\.?\d+) (-?\d*\.?\d+)', lambda m: f'{m.group(1)} {my(float(m.group(2))):.2f}', d)
F_UP, F_FORE, F_PAW, H_THIGH, H_GASK, H_MET, H_TOES = map(mp, (F_UP, F_FORE, F_PAW, H_THIGH, H_GASK, H_MET, H_TOES))
def lfur(d, n, flow, length, pal, **kw):
    """fur() on an already stretched leg shape, with the colour maps still reading unstretched heights."""
    return fur(d, n, lambda x, y: flow(x, imy(y)), lambda x, y: length(x, imy(y)), lambda x, y: pal(x, imy(y)), **kw)

# ---------- coat colour maps ----------
def collar(x, y): return x + (y - 24) * .42      # > ~41 is the white collar and chest
def torso_pal(x, y):
    y = jit(y); c = jit(collar(x, y), .9)
    if c > 41.2: return WHITE if y > 24 else WHITE + WSHADE
    if y > 38.6 and x > 22: return WSHADE + ["#6f738c"]
    if y < 29.4: return BLACK[2:] + SHEEN[:3]
    return BLACK + SHEEN[:1] if y < 35 else BLACK
def torso_flow(x, y): return 110 if collar(x, y) > 41 else 170 - (y - 27) * 2.2
def torso_len(x, y): return (2.4, 4.2) if collar(x, y) > 40 else (2, 3.8)
def fore_pal(x, y):
    y = jit(y, 1.4)
    return BLACK + SHEEN[:1] if y < 37.5 else WSHADE + WHITE if y < 41 else WHITE + WSHADE[:2]
def hind_pal(x, y):
    y = jit(y, 1.2)
    return BLACK[2:] + SHEEN[:2] if y < 33.5 else BLACK + SHEEN[:1] if y < 38 else BLACK if y < 50.6 else WHITE + WSHADE[:2]
def far_fore_pal(x, y): return FARB if jit(y, 1.4) < 39 else FARW
def far_hind_pal(x, y): return FARB if jit(y, 1.2) < 51 else FARW
def top_y(x): return 15.6 if x < 50.6 else 15.8 + (x - 50.6) * 1.2 if x < 53.6 else 19.4 + (x - 53.6) * .56
def head_pal(x, y):
    xx, yy = jit(x, .45), jit(y, .45)
    if xx > 55.3 - (yy - 22) * .25: return WHITE + WSHADE[:1]               # muzzle
    if xx > 49.6 and yy - top_y(xx) < 1.75: return WHITE + WSHADE[:2]         # blaze up the stop and forehead
    if yy > 28.6 - max(0, 47 - xx) * .5: return WHITE + WSHADE[:2]            # throat, joining the collar
    if yy < 19: return BLACK[2:] + SHEEN[:3]
    return BLACK + SHEEN[:1]
def head_flow(x, y):
    a = math.degrees(math.atan2(y - 24.6, x - 61)) % 360
    return min(a, 188 + (x - 42) * .8) if y < 21 else a
def head_len(x, y):
    d = math.hypot(x - 60, y - 24.5); return (.4, .9) if d < 6.5 else (.8, 1.6) if d < 11 else (1.5, 3)

# ---------- head ----------
def ear(far=False):
    c = "dog-far" if far else "dog-near"
    pal = (lambda x, y: FARB + SHEEN[:1]) if far else (lambda x, y: BLACK[3:] + SHEEN[:3])
    lit = lambda x, y: [RIM, "#aab6d6", "#7482a6"]
    edge = "" if far else fur("M45.4 19 C45.2 16 45.8 13 47 10.8 L47.7 11.2 C46.6 13.4 46.2 16 46.4 19Z", 40, lambda x, y: 266, lambda x, y: (.5, 1.1), lit, widths=(.2, .3), opacity=.6)
    edge2 = "" if far else fur("M47 10.8 C48 10 49.2 10.2 50 11.2 C51 12 51.8 13 52.2 14.2 L51.4 13.6 C50.8 12.8 50.2 12.2 49.6 11.8 C48.8 11 48 11 47.4 11.3Z", 40, lambda x, y: 38, lambda x, y: (.4, .9), lit, widths=(.2, .3), opacity=.65)
    return f'''<g class="dog-ear {c}"><path d="{EAR}" fill="{'#1d2132' if far else '#262b40'}"/>
    {fur(EAR, 170 if not far else 90, lambda x, y: 268 + (x - 47.5) * 4, lambda x, y: (.6, 1.3), pal, opacity=.78, curl=.2)}
    {fur("M45.6 19 L46 16.6 L47.6 16.8 L47.8 19.2Z", 26, lambda x, y: 190, lambda x, y: (.8, 1.5), pal, opacity=.7)}{edge}
    <path d="M47.6 12 C48.6 13 50.2 13.9 52 14.4" fill="none" stroke="#05050a" stroke-opacity=".7" stroke-width=".4" stroke-linecap="round"/>
    <g class="dog-eartip {c}"><path d="{EARTIP}" fill="{'#262b40' if far else '#3a4160'}"/>
    {fur(EARTIP, 100 if not far else 44, lambda x, y: 36, lambda x, y: (.5, 1.1), (lambda x, y: FARB[2:] + SHEEN[:1]) if far else (lambda x, y: SHEEN[:3] + BLACK[4:]), opacity=.78, curl=.2)}{edge2}</g></g>'''

def head():
    return f'''<g transform="translate(-3.9 .4)">{ear(True)}</g>
  <path d="M52 27.4 L58.4 26.3 L58 27.7 L53 28.9Z" fill="#2a0d16"/>
  <g class="dog-jaw"><path d="{JAW}" fill="url(#dog-jawg)"/>
    {fur(JAW, 90, lambda x, y: 168, lambda x, y: (.6, 1.3), lambda x, y: WSHADE + WHITE[2:], widths=(.22, .32), opacity=.7, curl=.2)}
    <g class="dog-tongue"><path d="M53 26.7 C55 26.1 57.4 25.8 58.7 26.1 C59.7 26.9 59.8 28.5 59 29.5 C58 29.4 57.3 28.2 56.4 27.4 L53 27.6Z" fill="#e06f86"/>
      <path d="M55.4 26.7 C56.8 26.5 58 26.7 58.8 27.6" fill="none" stroke="#f7a8b6" stroke-width=".35" stroke-linecap="round"/>
      <path d="M57.6 27.2 C58.3 27.9 58.7 28.7 58.9 29.5" fill="none" stroke="#b84a63" stroke-opacity=".7" stroke-width=".25" stroke-linecap="round"/></g>
    <path d="M57 26.6 l.3 -.9 l.4 .8Z" fill="#fffdf6"/>
  </g>
  <path d="{HEADP}" fill="url(#dog-face)"/>
  <g clip-path="url(#dog-hclip)">
    <ellipse cx="58" cy="24.6" rx="3.6" ry="2.6" fill="#f3f2f0" filter="url(#dog-soft2)"/>
    <path d="M49.6 15.2 L51.8 15.6 L54.6 18.8 L58 21 L57.4 22.4 L53 20.2 L51.4 18.6 L49.4 17.2Z" fill="#eeeef2" opacity=".85" filter="url(#dog-soft2)"/>
    <ellipse cx="47.4" cy="31.2" rx="4.4" ry="2" fill="#d9dae6" opacity=".9" filter="url(#dog-soft2)"/>
    <ellipse cx="47.6" cy="17" rx="4.4" ry="1.5" fill="#56628a" opacity=".55" filter="url(#dog-soft2)"/>
  </g>
  {fur(HEADP, 1050, head_flow, head_len, head_pal, widths=(.24, .36), opacity=.78, curl=.25)}
  {fur("M42.4 22 L43 28.6 L45.2 31.4 L48.6 32.4 L46.6 27.4 L45.6 22Z", 150, lambda x, y: 132, lambda x, y: (2, 3.8), lambda x, y: (BLACK[1:] + SHEEN[:1]) if jit(y, .8) < 27.2 else WHITE + WSHADE[:2], widths=(.26, .38), opacity=.8)}
  {fur("M47 24.6 L51.6 24.4 L52.4 27.6 L50.4 30.6 L47 29Z", 70, lambda x, y: 150, lambda x, y: (1.2, 2.2), lambda x, y: BLACK[1:] + SHEEN[:2], widths=(.22, .32), opacity=.6)}
  <path d="M53.4 27.9 C55.4 27.8 57.2 27.4 58.9 26.5" fill="none" stroke="#17121c" stroke-width=".42" stroke-linecap="round"/>
  <path d="M53.5 27.9 q-.5 .5 -.4 1.1" fill="none" stroke="#17121c" stroke-width=".36" stroke-linecap="round"/>
  <path d="M55.6 25.2 l.02 .02 M56.6 24.6 l.02 .02 M56.8 25.8 l.02 .02 M57.7 25.2 l.02 .02" stroke="#55586c" stroke-opacity=".7" stroke-width=".26" stroke-linecap="round"/>
  <path d="M58.1 22.5 C59.3 22 60.7 23 60.6 24.3 C60.5 25.4 59.6 26 58.8 25.8 C57.7 25.4 57.3 23.5 58.1 22.5Z" fill="#0c0a11"/>
  <path d="M58.6 22.9 C59.2 22.6 59.8 22.8 60.1 23.2" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width=".28" stroke-linecap="round"/>
  <path d="M59.7 24.5 q.4 .1 .6 -.2" fill="none" stroke="#3a3644" stroke-width=".22" stroke-linecap="round"/>
  <path d="M49.8 19.1 C50.7 18.2 52.3 18.1 53.2 18.8" fill="none" stroke="#3d4560" stroke-opacity=".9" stroke-width=".5" stroke-linecap="round"/>
  <g class="dog-blink">
    <path d="M50 20.9 C50.7 19.3 52.9 19 53.8 20.2 C53 21.7 51.1 21.9 50 20.9Z" fill="#07060b"/>
    <ellipse cx="51.95" cy="20.45" rx=".92" ry=".86" fill="#a0652a"/>
    <path d="M51.03 20.3 A.92 .86 0 0 1 52.87 20.3Z" fill="#5a3012" opacity=".75"/>
    <circle cx="52.05" cy="20.45" r=".46" fill="#07060b"/>
    <circle cx="51.6" cy="20.1" r=".26" fill="#fff"/>
    <circle cx="52.45" cy="20.85" r=".1" fill="#fff" opacity=".6"/>
  </g>
  <path d="M50 20.6 C50.8 19.3 52.8 19 53.8 20.1" fill="none" stroke="#07060b" stroke-width=".3" stroke-linecap="round"/>
  <path d="M50.3 21.4 C51.3 22 52.8 21.8 53.7 20.9" fill="none" stroke="#7482a6" stroke-opacity=".7" stroke-width=".24" stroke-linecap="round"/>
  {ear()}
  {fur("M42.6 22 C43 18.6 45.2 16.4 47.6 15.6 L48 16.6 C45.8 17.4 44 19.4 43.6 22.4Z", 36, lambda x, y: 205, lambda x, y: (.8, 1.6), lambda x, y: [RIM, "#aab6d6", "#7482a6"], widths=(.2, .3), opacity=.5)}'''
HEAD = '<g transform="translate(44 26) scale(.93) translate(-44 -26)">' + head() + '</g>'

# ---------- legs ----------
def toes(dx=0, front=True):
    """Toes, knuckles and claws of a paw (front paw coordinates; dx shifts it to the hind paw)."""
    X = lambda v: f"{v + dx:.1f}"
    out = f'''<path d="M{X(40.7)} 54.6 C{X(40.3)} 55.4 {X(40.4)} 56.3 {X(40.8)} 56.9 M{X(42.1)} 54.4 C{X(41.8)} 55.3 {X(41.9)} 56.2 {X(42.3)} 56.9 M{X(43.5)} 54.7 C{X(43.3)} 55.5 {X(43.4)} 56.3 {X(43.8)} 56.9" fill="none" stroke="#8d90a6" stroke-opacity=".7" stroke-width=".24" stroke-linecap="round"/>
      <path d="M{X(39.7)} 54.7 q.5 -.7 1.1 -.2 M{X(41)} 54.2 q.6 -.6 1.2 0 M{X(42.5)} 54.3 q.6 -.5 1.1 .2 M{X(43.8)} 54.9 q.5 -.2 .8 .4" fill="none" stroke="#ffffff" stroke-opacity=".95" stroke-width=".3" stroke-linecap="round"/>
      <path d="M{X(41.2)} 56.3 l.9 .6 l-1 .1Z M{X(42.8)} 56.3 l.9 .6 l-1 .1Z M{X(44.4)} 56.2 l1 .7 l-1.1 .1Z" fill="#17131d"/>
      <path d="M{X(39.2)} 56.95 L{X(44.7)} 56.95" stroke="#2a2633" stroke-opacity=".6" stroke-width=".3" stroke-linecap="round"/>'''
    if front: out += f'''<path d="M{X(39.4)} 49.7 q1.2 .6 2.4 0" fill="none" stroke="#7b7f96" stroke-opacity=".35" stroke-width=".3" stroke-linecap="round"/>
      <path d="M{X(39.3)} 51.5 q-.9 .2 -.8 1.1 q.5 .1 .9 -.3Z" fill="#c9cbd8"/><path d="M{X(38.5)} 52.5 l-.3 .7 l.7 -.4Z" fill="#17131d"/>
      <path d="M{X(41.9)} 50.6 q.5 1.4 .4 2.8" fill="none" stroke="#9ea2b6" stroke-opacity=".55" stroke-width=".26" stroke-linecap="round"/>'''
    return f'<g transform="translate(0 {LIFT:.2f})">{out}</g>'
paw_flow = lambda x, y: 96 if y < 54 else 22

def leg_front(far=False):
    c = "dog-far" if far else "dog-near"
    pal = far_fore_pal if far else fore_pal
    k = .8 if far else 1
    f = lambda d, n, fl=lambda x, y: 98, ln=(.8, 1.8): lfur(d, int(n * 1.5 * k), fl, lambda x, y: ln, pal, widths=(.26, .4), opacity=.74)
    fill = "url(#dog-farf)" if far else "url(#dog-fore)"
    feather = lfur(mp("M37.4 38.4 L39 38.6 L39.8 49.4 L38.8 49.6Z"), 80 if not far else 44, lambda x, y: 152, lambda x, y: (1.6, 3.4), (lambda x, y: FARW) if far else (lambda x, y: WHITE + WSHADE), widths=(.22, .34), opacity=.72, curl=.8)
    elbow = "" if far else lfur(mp("M36.4 37 L38.6 37 L39 41 L37 41.4Z"), 34, lambda x, y: 140, lambda x, y: (1.6, 3), lambda x, y: BLACK + WSHADE[2:], opacity=.7)
    tendon = "" if far else '<path d="' + mp("M41.6 41.4 C41.9 44 41.7 46.8 41.3 49.2") + '" fill="none" stroke="#9ea2b6" stroke-opacity=".5" stroke-width=".3" stroke-linecap="round"/>'
    return f'''<g class="dog-fa {c}"><path d="{F_UP}" fill="{fill}"/>{f(F_UP, 240, lambda x, y: 108, (1.4, 2.8))}{elbow}
      <g class="dog-fb {c}"><path d="{F_FORE}" fill="{fill}"/>{f(F_FORE, 170)}{tendon}
{feather}
        <g class="dog-fc {c}"><path d="{F_PAW}" fill="{fill}"/>{f(F_PAW, 110, paw_flow)}{"" if far else toes()}</g></g></g>'''

def leg_hind(far=False):
    c = "dog-far" if far else "dog-near"
    pal = far_hind_pal if far else hind_pal
    k = .8 if far else 1
    f = lambda d, n, a=100, ln=(1, 2.4): lfur(d, int(n * 1.5 * k), (a if callable(a) else (lambda x, y: a)), lambda x, y: ln, pal, widths=(.26, .4), opacity=.74)
    fill = "url(#dog-farh)" if far else "url(#dog-hind)"
    breeches = lfur(mp("M14.4 31 C13.8 36 16 40.6 20.6 43.6 L22.6 42.6 C19 39.6 17 35.6 17.2 31Z"), 170 if not far else 90, lambda x, y: 122, lambda x, y: (2.8, 5), (lambda x, y: FARB) if far else (lambda x, y: BLACK + SHEEN[:2]), widths=(.24, .36), opacity=.72, curl=.9)
    hock = "" if far else '<path d="' + mp("M17 48.4 C17.3 49.4 18.2 50 19.2 49.8") + '" fill="none" stroke="#5a668c" stroke-opacity=".8" stroke-width=".32" stroke-linecap="round"/><path d="' + mp("M19.6 50.6 C20 51.8 20.6 52.8 21.2 53.6") + '" fill="none" stroke="#9ea2b6" stroke-opacity=".55" stroke-width=".28" stroke-linecap="round"/>'
    return f'''<g class="dog-ha {c}"><path d="{H_THIGH}" fill="{fill}"/>{f(H_THIGH, 400, 118, (1.6, 3.2))}{breeches}
      <g class="dog-hb {c}"><path d="{H_GASK}" fill="{fill}"/>{f(H_GASK, 160, 128)}
        <g class="dog-hc {c}"><path d="{H_MET}" fill="{fill}"/>{f(H_MET, 110, 84, (.8, 1.7))}{hock}
          <g class="dog-hd {c}"><path d="{H_TOES}" fill="{fill}"/>{f(H_TOES, 60, 20, (.7, 1.4))}{"" if far else toes(-21.2, False)}</g></g></g></g>'''

def tail():
    tip = lambda x, y: math.hypot(x - 11.2, y - 35.4) + R.gauss(0, .6) > 5.4
    dark = lambda x, y: BLACK[1:] + SHEEN[:2]
    lit = lambda x, y: [RIM, "#aab6d6", "#7482a6"]
    return f'''<g class="dog-tail"><path d="{TAIL1}" fill="url(#dog-tailg)"/>
    {fur(TAIL1, 520, lambda x, y: 108 + (19 - x) * 2, lambda x, y: (2.8, 5.2), dark, widths=(.28, .42), opacity=.74, curl=.8)}
    <g class="dog-tail2"><path d="{TAIL2}" fill="url(#dog-tailg)"/><path d="M7.2 38 C6.2 38.9 5.4 39.3 4.8 39.6 C3.8 40.6 3.8 42.2 5 43.4 C6.6 44.1 8.4 43.7 10 42.6Z" fill="#dcdde8"/>
    {fur(TAIL2, 640, lambda x, y: 118 + (13 - x) * 4, lambda x, y: (2.2, 4.2) if tip(x, y) else (2.8, 5.2), lambda x, y: (WHITE + WSHADE[:2]) if tip(x, y) else dark(x, y), widths=(.28, .42), opacity=.76, curl=.8)}
    {fur("M11.8 33.2 C9.8 35 8 37 6.4 38.4 L7 39 C8.8 37.6 10.6 35.8 12.4 34Z", 26, lambda x, y: 140, lambda x, y: (1.2, 2.2), lit, opacity=.4)}</g>
    {fur("M18.4 28.6 C15.6 29.4 12.6 32 10.4 34.6 L11.2 35.2 C13.4 32.8 16 30.6 18.6 29.8Z", 44, lambda x, y: 138, lambda x, y: (1.4, 2.6), lit, opacity=.45)}</g>'''

# ---------- skeleton: one rig, posed by joint angles ----------
T = 1.0          # seconds per walk cycle (brisk)
RISE = 1.0       # seconds to stand up; sitting down is the same reversed
SIT = 8          # seconds per idle loop
S_, H_, K_, C_, D_ = (38.8, 32), (20.4, 31.6), (24, my(41.6)), (18.2, my(49)), (19.6, my(55.4))   # shoulder, hip, knee, hock, toe joint
# Walk cycle per joint: (percent, degrees, drop in px). On the ground for the first 60%, then lift, fold, reach.
WALKKEYS = {
  'fa': ((38.8, 32),   [(0,-17,1.1),(28,0,0),(60,19,1.2),(80,4,0),(100,-17,1.1)]),
  'fb': ((40.2, my(40.4)), [(0,0,0),(55,0,0),(66,24,0),(80,46,0),(92,12,0),(100,0,0)]),
  'fc': ((40.4, my(49.6)), [(0,17,0),(28,0,0),(55,-15,0),(62,10,0),(78,50,0),(92,22,0),(100,17,0)]),
  'ha': (H_, [(0,-13,.9),(26,1,0),(60,19,1.1),(80,2,0),(100,-13,.9)]),
  'hb': (K_, [(0,-4,0),(30,4,0),(60,10,0),(78,34,0),(92,8,0),(100,-4,0)]),
  'hc': (C_, [(0,17,0),(30,-5,0),(52,-22,0),(60,-36,0),(70,-46,0),(84,-24,0),(100,17,0)]),
  'hd': (D_, [(0,0,0),(46,0,0),(52,7,0),(60,22,0),(72,26,0),(90,4,0),(100,0,0)]),      # toes stay on the ground as the heel lifts
}
FRONT, HIND = ('fa', 'fb', 'fc'), ('ha', 'hb', 'hc', 'hd')
# Lateral-sequence walk: near hind, near fore, far hind, far fore, a quarter cycle apart.
PH = {('h', 'near'): 0, ('f', 'near'): .75, ('h', 'far'): .5, ('f', 'far'): .25}
OFF = {('h', 'near'): 0, ('h', 'far'): 3.6}
POSE_SIT, HEAD_SIT, HEAD_WALK, RUFF_SIT = -50, 47, -1.4, 26
TAIL_SIT, TAIL2_SIT, TAIL_WALK = 10, 80, -11

def at(keys, pct):
    for (p0, a0, y0), (p1, a1, y1) in zip(keys, keys[1:]):
        if p0 <= pct <= p1:
            u = (pct - p0) / (p1 - p0) if p1 > p0 else 0
            return a0 + (a1 - a0) * u, y0 + (y1 - y0) * u
    return keys[-1][1], keys[-1][2]
tf = lambda a, y=0: (f'translateY({y:.2f}px) ' if abs(y) > .004 else '') + f'rotate({a:.1f}deg)'
def rot(p, c, a):
    r = math.radians(a); dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * math.cos(r) - dy * math.sin(r), c[1] + dx * math.sin(r) + dy * math.cos(r))
norm = lambda a: (a + 180) % 360 - 180
ang = lambda p, q: math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
def fk_toe(pose, ha, hb, hc, drop, off):
    p = rot(rot(rot(D_, C_, hc), K_, hb), H_, ha)
    return rot((p[0] + off, p[1] + drop), S_, pose)
L1, L2 = math.dist(H_, K_), math.dist(K_, C_)
def ik(pose, toe, met, drop, off):
    """Hind-leg angles that put the toe joint at world point `toe` with the metatarsus turned `met` degrees from upright."""
    p = rot(toe, S_, -pose); d = (p[0] - off, p[1] - drop); m = met - pose
    c = rot((d[0] + C_[0] - D_[0], d[1] + C_[1] - D_[1]), d, m)
    dist = math.dist(H_, c); lim = min(max(dist, abs(L1 - L2) + .05), L1 + L2 - .05)
    if lim != dist: c = (H_[0] + (c[0] - H_[0]) * lim / dist, H_[1] + (c[1] - H_[1]) * lim / dist); dist = lim
    a = math.degrees(math.acos((L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist))); base = ang(H_, c)
    for s in (1, -1):
        k = (H_[0] + L1 * math.cos(math.radians(base + s * a)), H_[1] + L1 * math.sin(math.radians(base + s * a)))
        if (c[0] - H_[0]) * (k[1] - H_[1]) - (c[1] - H_[1]) * (k[0] - H_[0]) < 0: break
    ha = norm(ang(H_, k) - ang(H_, K_)); hab = norm(ang(k, c) - ang(K_, C_))
    return {'ha': ha, 'hb': norm(hab - ha), 'hc': norm(m - hab), 'hd': norm(-met)}

sm = lambda u: u * u * (3 - 2 * u)
def track(keys, u):
    """Piecewise eased value through (time, value) keys."""
    for (u0, v0), (u1, v1) in zip(keys, keys[1:]):
        if u0 <= u <= u1: return v0 + (v1 - v0) * sm((u - u0) / (u1 - u0)) if u1 > u0 else v1
    return keys[-1][1]
pose_at = lambda u: track([(0, POSE_SIT), (.2, POSE_SIT - 3.5), (.8, 0), (1, 0)], u)     # gather (sink back), then push up
STEPS = [i / 20 for i in range(21)]
_e = {j: at(WALKKEYS[j][1], 0) for j in HIND}; _x = fk_toe(0, _e['ha'][0], _e['hb'][0], _e['hc'][0], _e['ha'][1], 0)[0]
TOE_SIT = {'near': (_x + 2.2, D_[1] + .1), 'far': (_x + 4.6, D_[1] + .1)}   # the near hind foot sits almost where its first stride starts

def hind_rise(side, u):
    """Hind-leg joint transforms at moment u of the stand-up: feet planted while the hindquarters push up, then into stride."""
    ph = PH[('h', side)] * 100; off = OFF[('h', side)]
    end = {j: at(WALKKEYS[j][1], ph) for j in HIND}
    if u >= 1: return {j: tf(*end[j]) for j in HIND}
    drop1 = end['ha'][1]
    toe1 = fk_toe(0, end['ha'][0], end['hb'][0], end['hc'][0], drop1, off)
    met1 = end['ha'][0] + end['hb'][0] + end['hc'][0]
    t0, t1 = (.5, .82) if side == 'near' else (.62, 1)
    v = min(max((u - t0) / (t1 - t0), 0), 1)
    x0, y0 = TOE_SIT[side]
    toe = (x0 + (toe1[0] - x0) * sm(v), y0 + (toe1[1] - y0) * sm(v) - (1.3 if side == 'far' else .5) * math.sin(math.pi * v))
    met = track([(0, -82), (.2, -82), (.72, met1), (1, met1)], u)
    drop = drop1 * sm(v)
    a = ik(pose_at(u), toe, met, drop, off)
    if v > 0: a['hd'] = a['hd'] * (1 - v) + end['hd'][0] * v + 14 * math.sin(math.pi * v)
    return {j: tf(a[j], drop if j == 'ha' else 0) for j in HIND}

def front_rise(side, j, u):
    a1, y1 = at(WALKKEYS[j][1], PH[('f', side)] * 100)
    w = track([(0, 0), (.74, 0), (1, 1)], u)
    return tf(a1 * w, y1 * w)

def frames(name, fn):
    return f'@keyframes {name} {{ ' + ' '.join(f'{round(u * 100)}% {{ transform: {fn(u)}; }}' for u in STEPS) + ' }'
def both(sel, name):
    return [f'.rising {sel} {{ animation: {name} {RISE}s linear both; }}', f'.settling {sel} {{ animation: {name} {RISE}s linear both reverse; }}']

css = ['.an-dog * { transform-box: view-box; }']
for side in ('near', 'far'):
    hr = [hind_rise(side, u) for u in STEPS]
    for j in HIND + FRONT:
        (ox, oy), keys = WALKKEYS[j]
        grp = 'h' if j in HIND else 'f'; ph = PH[(grp, side)]
        sel, nm = f'.an-dog .dog-{j}.dog-{side}', f'dog-{j}-{side}-up'
        fn = (lambda u, j=j: hr[STEPS.index(u)][j]) if j in HIND else (lambda u, j=j: front_rise(side, j, u))
        css += [f'{sel} {{ transform-origin: {ox}px {oy}px; transform: {fn(0)}; }}',
                f'.moving {sel} {{ animation: dog-{j} {T}s linear infinite; animation-delay: -{ph * T:.3f}s; }}'] + both(sel, nm) + [frames(nm, fn)]
for j, (_, keys) in WALKKEYS.items():
    css.append(f'@keyframes dog-{j} {{ ' + ' '.join(f'{p}% {{ transform: {tf(a, y)}; }}' for p, a, y in keys) + ' }')

def part(cls, origin, fn, moving, idle=''):
    """A part whose angle through the stand-up is fn(u); `moving` and `idle` are its loop animations."""
    sel = f'.an-dog .{cls}'
    return [f'{sel} {{ transform-origin: {origin}; transform: rotate({fn(0):.1f}deg);{" animation: " + idle + ";" if idle else ""} }}',
            f'.moving {sel} {{ {moving} }}'] + both(sel, f'{cls}-up') + [frames(f'{cls}-up', lambda u: f'rotate({fn(u):.1f}deg)')]
css += part('dog-pose', '38.8px 32px', pose_at, 'transform: none;')
css += part('dog-unpose', '38.8px 32px', lambda u: -pose_at(u), 'transform: none;')
css += part('dog-neck', '44px 26px', lambda u: track([(0, HEAD_SIT), (.22, HEAD_SIT + 13), (.8, HEAD_WALK + 5), (1, HEAD_WALK)], u),
            f'animation: dog-nod {T / 2}s ease-in-out infinite alternate;', f'dog-look {SIT}s ease-in-out infinite')
css += part('dog-ruff', '44px 24px', lambda u: RUFF_SIT * pose_at(u) / POSE_SIT, 'transform: none;')
css += part('dog-tail', '17.4px 30.2px', lambda u: track([(0, TAIL_SIT), (.2, TAIL_SIT), (.8, TAIL_WALK - 6), (1, TAIL_WALK)], u),
            f'animation: dog-sway {T}s ease-in-out infinite;')
css += part('dog-tail2', '11.2px 35.4px', lambda u: track([(0, TAIL2_SIT), (.3, TAIL2_SIT), (.6, 46), (.85, 8), (1, 0)], u),
            f'animation: dog-sway2 {T}s ease-in-out infinite;', f'dog-thump {SIT}s ease-in-out infinite')
pant = ' '.join(f'{p}% {{ transform: rotate({13 if i % 2 == 0 else 8.5}deg); }}' for i, p in enumerate(range(64, 90, 2)))
thump = ' '.join(f'{p}% {{ transform: rotate({TAIL2_SIT + (-7 if i % 2 == 0 else 0)}deg); }}' for i, p in enumerate(range(65, 90, 4)))
H = HEAD_SIT
css.append(f"""
  @keyframes dog-look {{ 0%, 22%, 46%, 60%, 92%, 100% {{ transform: rotate({H}deg); }} 27%, 41% {{ transform: rotate({H - 13}deg); }} 64%, 88% {{ transform: rotate({H - 5}deg); }} }}
  @keyframes dog-nod {{ from {{ transform: rotate({HEAD_WALK}deg); }} to {{ transform: rotate({HEAD_WALK + 3.6}deg); }} }}
  @keyframes dog-sway {{ 0%, 100% {{ transform: rotate({TAIL_WALK}deg); }} 50% {{ transform: rotate({TAIL_WALK + 8}deg); }} }}
  @keyframes dog-sway2 {{ 0%, 50%, 100% {{ transform: rotate(0deg); }} 25% {{ transform: rotate(-6deg); }} 75% {{ transform: rotate(6deg); }} }}
  @keyframes dog-thump {{ 0%, 61%, 92%, 100% {{ transform: rotate({TAIL2_SIT}deg); }} {thump} }}
  .an-dog .dog-rock {{ transform-origin: 30px 40px; animation: dog-breathe {SIT / 2}s ease-in-out infinite; }}
  .moving .an-dog .dog-rock {{ transform-origin: 30px 34px; animation: dog-rock {T}s ease-in-out infinite; }}
  .rising .an-dog .dog-rock {{ transform-origin: 30px 34px; animation: dog-rock-up {RISE}s ease-in-out both; }}
  .settling .an-dog .dog-rock {{ transform-origin: 30px 34px; animation: dog-rock-up {RISE}s ease-in-out both reverse; }}
  .moving .an-dog .dog-bob {{ animation: dog-bob {T / 2}s ease-in-out infinite alternate; }}
  @keyframes dog-rock-up {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(-.7deg); }} }}
  @keyframes dog-breathe {{ 0%, 100% {{ transform: scale(1, 1); }} 50% {{ transform: scale(1.014, 1.014); }} }}
  @keyframes dog-rock {{ 0%, 100% {{ transform: rotate(-.7deg); }} 50% {{ transform: rotate(.7deg); }} }}
  @keyframes dog-bob {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-.6px); }} }}
  .an-dog .dog-blink {{ transform-origin: 51.95px 20.45px; animation: dog-blink {SIT / 2}s linear infinite; }}
  @keyframes dog-blink {{ 0%, 45%, 50%, 86%, 90%, 100% {{ transform: scaleY(1); }} 47.5%, 88% {{ transform: scaleY(.1); }} }}
  .an-dog .dog-ear {{ transform-origin: 47.6px 18px; animation: dog-perk {SIT}s ease-in-out infinite; }}
  .an-dog .dog-eartip {{ transform-origin: 48.4px 11.2px; }}
  .moving .an-dog .dog-ear, .rising .an-dog .dog-ear, .settling .an-dog .dog-ear {{ animation: none; }}
  .moving .an-dog .dog-ear {{ animation: dog-earb {T / 2}s ease-in-out infinite alternate; }}
  .moving .an-dog .dog-ear.dog-far {{ animation-delay: -{T / 2}s; }}
  .moving .an-dog .dog-eartip {{ animation: dog-flop {T / 2}s ease-in-out infinite alternate; }}
  @keyframes dog-perk {{ 0%, 23%, 45%, 100% {{ transform: rotate(0deg); }} 28%, 40% {{ transform: rotate(-7deg); }} }}
  @keyframes dog-earb {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(4deg); }} }}
  @keyframes dog-flop {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(9deg); }} }}
  .an-dog .dog-jaw {{ transform-origin: 50px 28px; animation: dog-pant {SIT}s linear infinite; }}
  .an-dog .dog-tongue {{ opacity: 0; animation: dog-tongue {SIT}s linear infinite; }}
  .moving .an-dog .dog-jaw, .rising .an-dog .dog-jaw, .settling .an-dog .dog-jaw {{ animation: none; }}
  .moving .an-dog .dog-tongue, .rising .an-dog .dog-tongue, .settling .an-dog .dog-tongue {{ animation: none; }}
  @keyframes dog-pant {{ 0%, 60%, 93%, 100% {{ transform: rotate(0deg); }} {pant} }}
  @keyframes dog-tongue {{ 0%, 61%, 92%, 100% {{ opacity: 0; }} 63%, 90% {{ opacity: 1; }} }}""")
CSS = '\n  '.join(c for c in css if c)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" class="an an-dog" viewBox="0 0 64 64" data-walk="{T}" data-sit="{SIT}" data-rise="{RISE}">
<defs>
  <linearGradient id="dog-coat" gradientUnits="userSpaceOnUse" x1="0" y1="22" x2="0" y2="42"><stop offset="0" stop-color="#39405a"/><stop offset=".3" stop-color="#1b1d2a"/><stop offset="1" stop-color="#0b0b12"/></linearGradient>
  <linearGradient id="dog-face" gradientUnits="userSpaceOnUse" x1="0" y1="15" x2="0" y2="32"><stop offset="0" stop-color="#343a52"/><stop offset=".4" stop-color="#13141d"/><stop offset="1" stop-color="#0c0c13"/></linearGradient>
  <linearGradient id="dog-jawg" gradientUnits="userSpaceOnUse" x1="0" y1="26" x2="0" y2="31"><stop offset="0" stop-color="#e4e3e8"/><stop offset="1" stop-color="#a2a6bb"/></linearGradient>
  <linearGradient id="dog-fore" gradientUnits="userSpaceOnUse" x1="0" y1="30" x2="0" y2="60"><stop offset="0" stop-color="#191b27"/><stop offset=".26" stop-color="#14151e"/><stop offset=".4" stop-color="#c3c5d4"/><stop offset="1" stop-color="#f4f3f1"/></linearGradient>
  <linearGradient id="dog-hind" gradientUnits="userSpaceOnUse" x1="0" y1="29" x2="0" y2="60"><stop offset="0" stop-color="#2a2f45"/><stop offset=".22" stop-color="#101119"/><stop offset=".74" stop-color="#101119"/><stop offset=".8" stop-color="#c3c5d4"/><stop offset="1" stop-color="#f4f3f1"/></linearGradient>
  <linearGradient id="dog-farf" gradientUnits="userSpaceOnUse" x1="0" y1="30" x2="0" y2="60"><stop offset="0" stop-color="#141622"/><stop offset=".3" stop-color="#191c2a"/><stop offset=".42" stop-color="#5d6178"/><stop offset="1" stop-color="#83879f"/></linearGradient>
  <linearGradient id="dog-farh" gradientUnits="userSpaceOnUse" x1="0" y1="29" x2="0" y2="60"><stop offset="0" stop-color="#191c2a"/><stop offset=".75" stop-color="#141622"/><stop offset=".81" stop-color="#5d6178"/><stop offset="1" stop-color="#83879f"/></linearGradient>
  <linearGradient id="dog-tailg" gradientUnits="userSpaceOnUse" x1="16" y1="28" x2="8" y2="44"><stop offset="0" stop-color="#2f354b"/><stop offset=".4" stop-color="#14151e"/><stop offset="1" stop-color="#0b0b12"/></linearGradient>
  <filter id="dog-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.1"/></filter>
  <filter id="dog-soft2" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation=".45"/></filter>
  <clipPath id="dog-bclip"><path d="{BODY}"/></clipPath>
  <clipPath id="dog-hclip"><path d="{HEADP}"/></clipPath>
</defs>
<style>
  {CSS}
</style>
<!-- An adult border collie in profile, facing right. One rig: the wrapper's class (moving, rising, settling, or none = sitting) poses it. -->
<ellipse cx="30" cy="57.7" rx="17" ry="1.5" fill="#000" opacity=".4"/>
<g class="dog-bob"><g transform="translate(0 -{LIFT:.2f})"><g class="dog-pose"><g class="dog-rock">
  {tail()}
  <g transform="translate(3.6 0)">{leg_hind(True)}</g>
  <g class="dog-unpose"><g transform="translate(-3.4 0)">{leg_front(True)}</g></g>
  <path d="{BODY}" fill="url(#dog-coat)"/>
  <g clip-path="url(#dog-bclip)">
    <path d="M39 23 L45.4 17.6 L50 29.4 L45 41.6 L38 41.4 C41 36 41.6 29 39 23Z" fill="#f1f0f2" opacity=".95" filter="url(#dog-soft)"/>
    <ellipse cx="31" cy="41" rx="9" ry="1.7" fill="#9ea2b6" opacity=".7" filter="url(#dog-soft)"/>
    <ellipse cx="27" cy="27.4" rx="12" ry="1.8" fill="#56628a" opacity=".55" filter="url(#dog-soft)"/>
    <ellipse cx="29" cy="33" rx="7" ry="2.4" fill="#2f3650" opacity=".5" filter="url(#dog-soft)"/>
  </g>
  {fur(BODY, 3300, torso_flow, torso_len, torso_pal, widths=(.3, .46), opacity=.7)}
  {fur(BODY, 560, torso_flow, lambda x, y: (3.2, 5.6), lambda x, y: (WHITE[1:] if collar(x, y) > 44 else SHEEN[:2] + BLACK[3:] if jit(y) < 31 else BLACK[2:] + SHEEN[:1]), widths=(.18, .26), opacity=.5, curl=.5)}
  {fur("M21 38 C23.4 36.8 26.6 37.6 30.4 39.2 C34 40.6 38 41.4 41 41 L41 41.8 C37 42 33 41.2 30 40 C26 38.6 23.6 38 21.4 39Z", 150, lambda x, y: 132, lambda x, y: (1.2, 2.4), lambda x, y: WSHADE + ["#6f738c", "#23263a"], widths=(.22, .34), opacity=.6, curl=.8)}
  {fur("M15.2 30.8 C16.2 27.8 21.2 26.8 27.6 27.6 C32.6 28.2 36.8 26.8 39.8 23.8 L40.4 25 C37.2 28 32.8 29.2 27.6 28.6 C22 27.8 17.2 28.6 16.2 31.2Z", 120, lambda x, y: 176, lambda x, y: (1.6, 3), lambda x, y: [RIM, "#aab6d6", "#7482a6"], opacity=.5)}
  {leg_hind()}
  {fur("M14.8 30.4 L26.4 28.8 L27.6 34.6 L24 36 L15.2 34.6Z", 190, torso_flow, lambda x, y: (2.4, 4.4), torso_pal, widths=(.3, .46), opacity=.66)}
  <g class="dog-unpose">{leg_front()}</g>
  <g class="dog-ruff">{fur("M39.4 23.8 L44.8 18.8 L48.6 29 C47.6 33.2 46.2 37 44.2 41 L40.8 37 C42 32.6 41.2 27.6 39.4 23.8Z", 460, lambda x, y: 106, lambda x, y: (2.4, 4.4), lambda x, y: WHITE + (WSHADE[:2] if x < 44 else WSHADE[:1]), widths=(.28, .42), opacity=.74, curl=.9)}</g>
  <g class="dog-neck">{HEAD}</g>
</g></g></g></g>
</svg>
'''
(HERE / 'dog.svg').write_text(svg, encoding='utf-8')
print(len(svg))
