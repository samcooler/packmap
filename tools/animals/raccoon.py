"""Paints the raccoon: writes raccoon.svg next to this file.

One rig (nested groups rotating about their joints). Every pose is solved by inverse kinematics in this file, so the
feet stay planted in the walk and during the rise, and the hands meet in front of the chest in the sit.
"""
import math, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from furlib import fur, flatten, inside
random.seed(41)
R = random
RIM = '#cfe0ff'
NIGHT = '#1a1430'

def mix(c1, c2, t):
    a = [int(c1[i:i+2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x+(y-x)*t):02x}' for x, y in zip(a, b))
def shade(pal, t=.52): return [mix(c, NIGHT, t) for c in pal]
jit = lambda v, s=1.2: v + R.gauss(0, s)

DARK = ["#17141b", "#221e26", "#2f2a31", "#3d373d"]
GRIZ = ["#50463f", "#665950", "#7e6f62", "#968675", "#ac9c89"]
BUFF = ["#bfae97", "#d1c1a9", "#e0d4be", "#ede5d4"]
WHITE = ["#e7e0d4", "#f4eee3", "#ffffff", "#d6cec4"]
BROWN = ["#70573f", "#8a7056", "#5c4838"]
BACK = DARK + DARK + DARK[:2] + GRIZ[:3] + [GRIZ[3]] + BROWN[2:]          # grizzled: black-tipped guard hairs over grey, a few pale tips
FLANK = GRIZ + GRIZ[1:] + BUFF[:2] + DARK[2:] + BROWN[:2]
MIDB = DARK[1:] + GRIZ[:4] + BROWN
BELLY = BUFF + BUFF[1:] + WHITE[:2] + GRIZ[3:]
PAW = ["#3a343c", "#4a434b", "#5b535b", "#6d646b"]
LEGLO = GRIZ[2:] + BUFF[:3]

# ---------- skeleton (bind pose = standing on all fours, facing right, ground at y=57) ----------
GY = 60    # ground line while painting; the outer group moves it to y=57
H, K, A, B = (20.5, 39), (26, 47), (20, 56.8), (26, 59.3)       # hip, knee, ankle (heel), ball of the hind foot
S, E, WR, BF = (41, 38.5), (37.3, 46.2), (40.5, 56.8), (43.8, 59.3)  # shoulder, elbow, wrist, ball of the hand
N = (43, 37)                                                         # neck
TB, TM = (16.5, 38), (9, 40.9)                                       # tail base and its middle joint
HIND = dict(J=(H, K, A, B), bend=-1, off=(2.6, -.4), tag='h')
FRONT = dict(J=(S, E, WR, BF), bend=1, off=(-2.4, -.3), tag='f')

# ---------- shapes (bind pose) ----------
WBODY = "M15.4 44 C13.6 41 13.6 36.6 15.6 33.6 C17.4 29.8 21 28.2 24.6 28.7 C29.4 29.5 34.4 31.9 38.6 33.2 C41 33.8 43 33.6 44.6 33.4 L47 44.4 C45.6 46.6 43.4 47.8 40.6 48 C36 48.4 30 48 25.6 47.4 C21.4 47.4 17.4 46.6 15.4 44Z"
THIGH = "M14 39 C14 35 17 32.5 20.5 32.5 C24.6 32.5 27.4 35.6 27.8 39.6 C28.6 42 29 44.6 28.6 46.8 C28.2 49 26.4 50 24.6 49.6 C22.8 49.2 22 47.6 21.6 45.4 C17.2 45 14 42.6 14 39Z"
SHANK = "M22.6 46 C22.2 49.4 20 52.6 18.4 55.2 C17.7 56.8 18.3 58.4 19.8 58.7 C21.3 58.8 22.5 57.9 23.1 56.6 C25 54 28 50.6 28.8 47.6 C29 45.2 26 43.8 22.6 46Z"
HFOOT = "M18.1 53.4 C17.7 54.8 17.9 56.4 18.8 57 L26.6 57 C27.4 56.4 27.3 55.2 26.4 54.6 C25 53.8 23.6 52.9 22.4 52.2 C20.9 51.6 18.9 51.9 18.1 53.4Z"
HTOES = "M25 54.3 C26.8 54.4 28.8 55 29.7 55.8 C30.2 56.4 29.8 57 29 57 L25.2 57Z"
UPARM = "M36.4 38 C36.6 35 39 33.6 41.4 33.8 C44.2 34.2 45.8 36.6 45.6 39.4 C45 42.6 42.4 45.6 40.6 47.6 C39.2 48.8 36.4 48.4 35.4 46.6 C34.6 44.6 35.6 41 36.4 38Z"
FOREARM = "M35 45.4 C35.1 49 37.2 53.4 38.7 56.7 C39.3 58.1 41.4 58.3 42.2 57 C42.8 54 41.6 49 40.3 45.4 C39.1 43.5 35.5 43.5 35 45.4Z"
HAND = "M38.9 53.5 C38.5 54.9 38.7 56.4 39.6 57 L44.2 57 C45 56.4 44.8 55.2 43.9 54.6 C43 53.3 41.7 52.4 40.5 52.4 C39.7 52.4 39.1 52.8 38.9 53.5Z"
TAIL_A = "M18.2 34.4 C15.6 34.6 10.6 36 7 37.4 L9.8 44.8 C13.4 43.6 16.4 42.2 18.9 40.8Z"
TAIL_B = "M8.1 37.1 C6.6 37.6 5 38.4 4 38.9 C2.6 39.6 1.4 40.4 .8 41.4 C0 42.6 -.3 43.8 .2 44.6 C.9 46 2.4 46.4 3.6 46.2 C5 46.1 5.8 46 6.6 45.8 C8 45.4 9.6 44.9 10.9 44.3Z"
HEADP = "M43.6 33.6 C45.5 31.6 49 31.2 52 32.6 C53.8 33.6 55.2 35.4 56.4 37 C57.6 37.9 59.2 39 60 40 C60.7 40.8 60.6 42 59.8 42.5 L58.6 43 C58.4 43.8 57.6 44.4 56.6 44.6 C54.8 45.4 53 46 51 46.6 C48.6 48 45.6 47.6 44 45.6 C42.6 43 42.4 37 43.6 33.6Z"
MASK = "M57.6 39.8 C56.4 37.6 54.6 36.3 52.6 36.4 C50.4 36.6 48.4 38.4 47 40.8 C46.2 42.4 46.6 44 47.8 44.4 C49.8 43.8 52 42.6 54 41.8 C55.4 41.4 56.8 40.8 57.6 39.8Z"
BROW = "M57.2 38 C55.8 35.6 53.6 34.3 51.4 34.5 C48.8 34.9 46.4 37 45.2 39.8 C44.6 41.6 44.8 43.8 46 45.2 C46.2 43.2 46.6 41.6 47.4 40.2 C48.8 38 50.6 36.6 52.6 36.4 C54.4 36.3 56.2 37.2 57.2 38Z"
MUZZ = "M57.4 39.6 C58.4 39.6 59.4 40.2 60 41 C60.6 42 60.2 42.6 59.4 42.8 L58.6 43.1 C58.4 43.9 57.6 44.4 56.6 44.6 C54.6 45.4 52.6 46.2 50.6 46.8 C49.4 46.6 48.4 45.6 47.8 44.6 C50 43.9 52.2 42.8 54.2 42 C55.6 41.6 56.8 40.8 57.4 39.6Z"
BACKB = "M21 33.6 C23 30.6 28 30 32 31 C36 32 40 33.4 42 35 C40 38 34 39.4 29 39 C25 38.6 21.6 36.6 21 33.6Z"
BELLYB = "M22 44.6 C25 42.6 36 42.6 41 44.4 C40 47.6 35 48.6 31 48.4 C27 48.4 23 47.6 22 44.6Z"
EAR_N = "M45 33.6 C44.3 30.4 45.2 28 47 27.5 C48.9 27.5 50.2 29.6 50.2 32.6Z"
EAR_F = "M48.8 32.4 C48.8 29.8 49.9 28.2 51.3 28.2 C52.7 28.6 53.4 30.4 53.1 33.2Z"
P_MASK, P_BROW, P_MUZZ = flatten(MASK), flatten(BROW), flatten(MUZZ)

# ---------- coat ----------
def back_y(x): return 28.7 + (24 - x)**2 * .08 if x < 24 else 28.7 + (x - 24) * .27
def trunk_v(x, y): return (y - back_y(x)) / (47.6 - back_y(x))
def trunk_pal(x, y):
    v = jit(trunk_v(x, y), .09)
    if x > 42 and v > .45: return BUFF + GRIZ[2:]
    return BACK if v < .3 else MIDB if v < .46 else FLANK if v < .74 else BELLY
def trunk_flow(x, y):
    v = max(0, min(1, trunk_v(x, y)))
    a = 186 - v * 58
    if x < 21: a -= (21 - x) * 7
    if x > 40: a = 150 - v * 40
    return a
def trunk_len(x, y): return (1.8, 3.4)
def thigh_pal(x, y):
    r = math.hypot(x - H[0], y - H[1])
    if jit(r, .8) < 5.2 and y < 42: return trunk_pal(x, y)
    return FLANK if jit(y, 1) < 44.5 else GRIZ[2:] + BUFF
def uparm_pal(x, y):
    if jit(y, 1) < 40.5: return trunk_pal(x, y)
    return FLANK if jit(y, 1) < 44 else GRIZ[2:] + BUFF
def far(pal): return lambda x, y: shade(pal(x, y))
const = lambda v: (lambda x, y: v)

def digits(pts, far_side=False):
    """Long slender fingers or toes: dark skin, a pale line of light along the top, knuckles and a claw."""
    skin, lite, claw = ("#2e2935", "#686274", "#8a8494") if far_side else ("#3a333b", "#aaa5b6", "#dcd6d0")
    out = ''
    for (x0, y0, x1, y1, x2, y2) in pts:
        out += f'<path d="M{x0} {y0} Q{x1} {y1} {x2} {y2}" fill="none" stroke="{skin}" stroke-width=".84" stroke-linecap="round"/>'
        out += f'<path d="M{x0+.2} {y0-.2:.2f} Q{x1} {y1-.24:.2f} {x2-.3:.2f} {y2-.2:.2f}" fill="none" stroke="{lite}" stroke-opacity=".85" stroke-width=".26" stroke-linecap="round"/>'
        out += f'<circle cx="{x1}" cy="{y1-.05:.2f}" r=".36" fill="{lite}" opacity=".7"/>'
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
        out += f'<path d="M{x2} {y2} l{dx/L*.75:.2f} {dy/L*.75+.18:.2f}" fill="none" stroke="{claw}" stroke-width=".26" stroke-linecap="round"/>'
    return out
FINGERS = [(43.2, 55.2, 45.2, 54.5, 47, 55), (43.4, 55.7, 45.8, 55.2, 47.8, 55.9), (43.4, 56.2, 45.9, 56, 47.9, 56.6), (42.4, 56.5, 44.2, 56.7, 45.6, 56.8)]
TOES = [(26, 55, 27.9, 54.9, 29.6, 55.5), (26.2, 55.6, 28.3, 55.6, 30.2, 56.1), (26.2, 56.2, 28.4, 56.3, 30.3, 56.7), (25.2, 56.5, 27, 56.7, 28.6, 56.8)]

def leg_hind(far_side=False):
    s = 'f' if far_side else 'n'; k = .6 if far_side else 1
    w = (lambda p: far(p)) if far_side else (lambda p: p)
    g = ('url(#raccoon-farg)',) * 3 if far_side else ('url(#raccoon-coat)', 'url(#raccoon-leg)', 'url(#raccoon-pawg)')
    f = lambda d, n, flow, pal, ln=(1, 2.2): fur(d, int(n * k), flow, const(ln), w(pal), widths=(.26, .4), opacity=.72)
    pawp = const(PAW + PAW[1:] + GRIZ[1:3])
    return f'''<g class="raccoon-ha-{s}">
      <g class="raccoon-hb-{s}">
        <g class="raccoon-hc-{s}"><g transform="translate(0 3)">
          <g class="raccoon-hd-{s}" style="transform-origin: {B[0]}px {B[1]-3}px"><path d="{HTOES}" fill="{g[2]}"/>{digits(TOES, far_side)}</g>
          <path d="{HFOOT}" fill="{g[2]}"/>{f(HFOOT, 200, lambda x, y: 20 if y > 54 else 35, pawp, (.6, 1.3))}
          <path d="M18.6 53 C19.6 52.2 21.2 52 22.4 52.5 C23.8 53.2 25.2 54 26.2 54.7" fill="none" stroke="{'#6d6a80' if far_side else RIM}" stroke-opacity=".7" stroke-width=".32" stroke-linecap="round"/>
          <path d="M18.6 56.95 L26.4 56.95" stroke="#1d1822" stroke-opacity=".7" stroke-width=".3" stroke-linecap="round"/>
        </g></g>
        <path d="{SHANK}" fill="{g[1]}"/>{f(SHANK, 420, const(124), lambda x, y: (LEGLO + GRIZ[:2]) if x > 20.5 + (56 - y) * .45 else GRIZ[:4], (.7, 1.5))}
        {f("M22.6 46.2 L24 47.2 C22.8 51 20.8 54 19.4 56.6 L18.4 55.4 C20 52.6 22.2 49.4 22.6 46.2Z", 40, const(160), const(GRIZ[:3]), (.8, 1.5))}
      </g>
      <g class="raccoon-haunch-{s}"><path d="M27.4 37.6 C28.8 40.6 29.6 44 29 47.2 C28.6 49.4 26.6 50.6 24.6 50.2" fill="none" stroke="#141018" stroke-width="2.2" opacity=".5" filter="url(#raccoon-soft)"/>
      <path d="{THIGH}" fill="{g[0]}"/>{f(THIGH, 950, lambda x, y: 150 - max(0, y - 40) * 4, thigh_pal, (1.6, 3.2))}
      {f(THIGH, 160, lambda x, y: 150 - max(0, y - 40) * 4, const(BUFF[:2] + DARK[1:3]), (2.4, 4))}
      {f("M25 35.4 C27 37.4 28 40 28.4 43 C28.8 45.4 28.4 47.6 27 49 L25.4 48 C26.4 46 26.6 43.6 26.2 41.4 C25.8 39.4 25 37.6 23.6 36.4Z", 60, lambda x, y: 135 - max(0, y - 40) * 4, const(GRIZ[3:] + BUFF[:1]), (1.4, 2.6))}</g>
    </g>'''

def leg_front(far_side=False):
    s = 'f' if far_side else 'n'; k = .6 if far_side else 1
    w = (lambda p: far(p)) if far_side else (lambda p: p)
    g = ('url(#raccoon-farg)',) * 3 if far_side else ('url(#raccoon-coat)', 'url(#raccoon-leg)', 'url(#raccoon-pawg)')
    f = lambda d, n, flow, pal, ln=(1, 2.2): fur(d, int(n * k), flow, const(ln), w(pal), widths=(.26, .4), opacity=.72)
    pawp = const(PAW + PAW[1:] + GRIZ[1:3])
    return f'''<g class="raccoon-fa-{s}">
      <g class="raccoon-fb-{s}">
        <g class="raccoon-fc-{s}"><g transform="translate(0 3)">
          <g class="raccoon-fd-{s}" style="transform-origin: {BF[0]}px {BF[1]-3}px">{digits(FINGERS, far_side)}</g>
          <path d="{HAND}" fill="{g[2]}"/>{f(HAND, 150, lambda x, y: 25 if y > 54.6 else 50, pawp, (.6, 1.2))}
          <path d="M39.3 53 C40 52.5 41.2 52.6 42.2 53.4 C42.9 54 43.5 54.5 43.9 54.9" fill="none" stroke="{'#6d6a80' if far_side else RIM}" stroke-opacity=".7" stroke-width=".32" stroke-linecap="round"/>
        </g></g>
        <path d="{FOREARM}" fill="{g[1]}"/>{f(FOREARM, 400, const(80), lambda x, y: (LEGLO + GRIZ[1:3]) if x > 36.6 + (y - 45) * .28 else GRIZ[:4], (.7, 1.5))}
        {f("M35.1 45.6 L36.4 45.4 C36.8 49.6 38.4 53.4 39.5 56.6 L38.7 56.8 C37 53.4 35.3 49.4 35.1 45.6Z", 40, const(128), const(GRIZ[:3]), (.8, 1.6))}
      </g>
      <path d="M36.2 39 C35.2 42 34.4 45 35.2 47 C36.2 48.8 38.6 49.4 40.4 48.2" fill="none" stroke="#141018" stroke-width="1.8" opacity=".4" filter="url(#raccoon-soft)"/>
      <path d="{UPARM}" fill="{g[0]}"/>{f(UPARM, 620, lambda x, y: 118 + (41 - x) * 3, uparm_pal, (1.6, 3))}
      {f(UPARM, 100, const(120), const(BUFF[:2] + DARK[1:3]), (2.2, 3.6))}
    </g>'''

# ---------- tail: bushy, ringed ----------
TAX = (-.933, .36)
RINGS = [(1.6, 2.85), (4.3, 5.55), (7, 8.25), (9.7, 10.95), (12.4, 13.65), (15.2, 18)]
def tail_pt(s, n): return (TB[0] + TAX[0] * s + .36 * n, TB[1] + TAX[1] * s + .933 * n)
def tail_s(x, y): return (x - TB[0]) * TAX[0] + (y - TB[1]) * TAX[1]
def tail_n(x, y): return (x - TB[0]) * .36 + (y - TB[1]) * .933
def tail_hw(s): return 3.3 + .7 * math.sin(math.pi * clamp(s / 14)) if s < 14 else 3.3 * max(.2, 1 - ((s - 14) / 3.8) ** 2) ** .5
def tail_pal(x, y):
    return (BUFF + GRIZ[4:] + BROWN[1:2]) if tail_n(x, y) < 1 else (GRIZ[3:] + BUFF[:2] + BROWN[1:2])
def tail_flow(x, y): return 159 - max(-1, min(1, tail_n(x, y) / 2.6)) * 40
def ring(x, y):
    sv, n = tail_s(x, y), tail_n(x, y)
    sv += .22 * math.sin(n * 1.9 + sv * .7) + R.gauss(0, .14)          # wavy, furry edges
    return any(s0 <= sv <= (s1 if s1 - s0 > 2 else s0 + .6) for s0, s1 in RINGS)
def tail_part(d, cid, n):
    pale = lambda x, y: (FLANK if jit(tail_s(x, y), .6) < 1.5 else tail_pal(x, y))
    dark = lambda x, y: (DARK[:3] + ([mix(DARK[2], RIM, .3)] if tail_n(x, y) < -2 else [])) if ring(x, y) and tail_s(x, y) > 1.3 else ['none']
    return f'''<path d="{d}" fill="url(#raccoon-tailg)"/>
      {fur(d, n, tail_flow, const((1.1, 2)), pale, widths=(.3, .44), opacity=.8, curl=.3)}
      {fur(d, int(n * 3.2), tail_flow, const((.6, 1.15)), dark, widths=(.3, .44), opacity=.88, curl=.25)}'''

# ---------- head (drawn level; the neck joint tilts it) ----------
def top_y(x): return 32.6 + (x - 52) * .93
def head_pal(x, y):
    if inside(P_MASK, x, y): return DARK[:3]
    if x > 53.4 and y < top_y(x) + 1.25: return ["#2a2228", "#3a3034", "#4c4246", "#221c22"]
    if inside(P_BROW, x, y) or inside(P_MUZZ, x, y): return WHITE
    if x > 56: return WHITE
    if jit(y, .5) > 43.2: return BUFF[1:] + WHITE[:1] + GRIZ[3:]
    if x < 46.4 and y < 37: return BACK
    return GRIZ + DARK[1:3] + BUFF[:2]
def head_flow(x, y): return math.degrees(math.atan2(y - 41, x - 61.5))
def head_len(x, y):
    d = math.hypot(x - 60, y - 41)
    return (.3, .6) if d < 5 else (.5, 1) if d < 9 else (.9, 1.8)

def head():
    return f'''<path d="{EAR_F}" fill="#2a252d"/>
  {fur(EAR_F, 50, const(265), const((.6, 1.2)), const(shade(WHITE + GRIZ[2:], .3)), opacity=.75)}
  <g class="raccoon-ear"><path d="{EAR_N}" fill="#4a4347"/>
  <path d="M46 32.8 C45.7 30.6 46.2 29.2 47.2 28.8 C48.4 29 49.1 30.6 49.2 32.4Z" fill="#231e25"/>
  {fur(EAR_N, 150, lambda x, y: 268 + (x - 47.4) * 9, const((.6, 1.3)), lambda x, y: (DARK[1:] + GRIZ[:2]) if 46.1 < x < 49 and y > 29.3 else WHITE, opacity=.8)}
  <path d="M45 33.2 C44.5 30.4 45.3 28.2 47 27.7 C48.8 27.8 50 29.8 50.1 32.4" fill="none" stroke="#f6f1e8" stroke-opacity=".9" stroke-width=".5" stroke-linecap="round"/>
  <path d="M45 32.6 C44.6 30.2 45.4 28.2 47 27.6" fill="none" stroke="{RIM}" stroke-opacity=".8" stroke-width=".3" stroke-linecap="round"/></g>
  <path d="{HEADP}" fill="url(#raccoon-face)"/>
  <path d="{BROW}" fill="#efe9de"/><path d="{MUZZ}" fill="#f1ebe0"/><path d="{MASK}" fill="#19151c"/>
  <path d="M53.2 33.4 C54.6 34.6 55.6 36 56.6 37.2 C57.8 38 59 39 59.8 39.9 L58.6 40.2 C57.4 39.4 56.2 38.6 55.2 37.6 C54.4 36.4 53.4 35.2 52.2 34.4Z" fill="#30282d"/>
  <path d="M43.4 34 C44.8 32.6 46 33.4 46.8 34.6 C46.2 36.2 44.6 37 43.2 36.6Z" fill="#1d1920" opacity=".8"/>
  {fur(HEADP, 2600, head_flow, head_len, head_pal, widths=(.15, .22, .28), opacity=.8, curl=.2)}
  {fur("M43.4 40 L47.6 43.6 L51 46.8 C48.6 48.2 45.4 47.8 43.8 45.6Z", 170, const(152), const((1.6, 3)), const(BUFF[1:] + WHITE[:2] + GRIZ[3:]), widths=(.24, .36), opacity=.8)}
  {fur("M43.6 33.8 C45.6 31.8 49 31.4 52 32.8 L51.6 33.8 C49 32.8 46 33 44.2 34.6Z", 22, const(186), const((.7, 1.3)), const([RIM, "#aab6d6"]), widths=(.18, .26), opacity=.35)}
  <g class="raccoon-nose"><path d="M58.9 39.9 C60.1 39.5 61.2 40.4 61.1 41.4 C61 42.4 60.2 42.9 59.4 42.7 C58.5 42.4 58.2 40.8 58.9 39.9Z" fill="#0f0c12"/>
  <path d="M59.4 40.3 C59.9 40.1 60.4 40.2 60.7 40.6" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width=".26" stroke-linecap="round"/></g>
  <path d="M59 43 C57.8 43.9 56.2 44.3 54.8 44.5" fill="none" stroke="#2a2228" stroke-width=".34" stroke-linecap="round"/>
  <path d="M57.8 42.3 q-2.2 1.9 -5 2.9 M58 42.6 q-1.4 2.4 -3.6 3.9 M57.6 41.9 q-2.8 .8 -5.4 1" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width=".13" stroke-linecap="round"/>
  <g class="raccoon-blink">
    <ellipse cx="53.6" cy="38.5" rx="1.08" ry=".98" fill="#08060a"/>
    <ellipse cx="53.6" cy="38.5" rx=".86" ry=".8" fill="#3b2516"/>
    <circle cx="53.7" cy="38.5" r=".52" fill="#08060a"/>
    <circle cx="53.3" cy="38.15" r=".24" fill="#fff"/>
    <path d="M52.7 39.1 C53.2 39.5 54 39.5 54.5 39.1" fill="none" stroke="#8b8088" stroke-opacity=".8" stroke-width=".18" stroke-linecap="round"/>
  </g>
  <path d="M52.5 38.1 C53 37.3 54.2 37.2 54.8 37.9" fill="none" stroke="#5f555c" stroke-opacity=".9" stroke-width=".2" stroke-linecap="round"/>'''

# ---------- kinematics ----------
def rot(v, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)
add = lambda a, b: (a[0] + b[0], a[1] + b[1])
sub = lambda a, b: (a[0] - b[0], a[1] - b[1])
ang = lambda v: math.degrees(math.atan2(v[1], v[0]))
def norm(a):
    while a > 180: a -= 360
    while a <= -180: a += 360
    return a
def world(p, trunk):
    """Where a point of the trunk lands; trunk = (tx, ty, rotation about the hip)."""
    return add(add(H, rot(sub(p, H), trunk[2])), trunk[:2])

def solve(leg, far_side, trunk, ball=None, ankle=None, phi=0, psi=0):
    """Joint angles (root, middle, ankle, digits) putting the foot at a world target. phi/psi: tilt of foot and digits."""
    J0, J1, J2, J3 = leg['J']
    root = world(add(J0, leg['off']) if far_side else J0, trunk)
    if ankle is None: ankle = add(ball, rot(sub(J2, J3), phi))
    L1, L2 = math.dist(J0, J1), math.dist(J1, J2)
    v = sub(ankle, root); d0 = math.hypot(*v) or 1e-6
    d = max(abs(L1 - L2) + .05, min((L1 + L2) * .998, d0))
    u = (v[0] / d0, v[1] / d0); ankle = add(root, (u[0] * d, u[1] * d))
    a = math.degrees(math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))
    for sgn in (1, -1):
        knee = add(root, rot((u[0] * L1, u[1] * L1), sgn * a))
        k = sub(knee, root)
        if (u[0] * k[1] - u[1] * k[0]) * leg['bend'] >= 0: break
    a1 = ang(sub(knee, root)) - ang(sub(J1, J0)); a2 = ang(sub(ankle, knee)) - ang(sub(J2, J1))
    return [norm(a1 - trunk[2]), norm(a2 - a1), norm(phi - a2), norm(psi - phi)]

def pw(keys, x):
    for (x0, y0), (x1, y1) in zip(keys, keys[1:]):
        if x0 <= x <= x1: return y0 + (y1 - y0) * ((x - x0) / (x1 - x0) if x1 > x0 else 0)
    return keys[-1][1]
ease = lambda u: u * u * (3 - 2 * u)
clamp = lambda u: max(0, min(1, u))
lerp = lambda a, b, t: a + (b - a) * t

# ---------- the walk: a flat-footed amble; hind and fore of one side swing nearly together ----------
T = 1.2
RISE = 1.0
SIT = 9
DUTY = .62
PH = {('h', 'n'): 0, ('f', 'n'): .86, ('h', 'f'): .5, ('f', 'f'): .36}
WALK = {'h': dict(xf=30.2, xb=21.2, gy=B[1], lift=2.5, off=46, tilt=[(0, 46), (.25, 54), (.8, -7), (1, 0)], curl=[(0, 0), (.3, 22), (.8, 4), (1, 0)]),
        'f': dict(xf=47.8, xb=38.8, gy=BF[1], lift=3, off=34, tilt=[(0, 34), (.3, 62), (.78, 4), (1, 0)], curl=[(0, 0), (.3, 30), (.8, 8), (1, 0)])}
def bob(t): return .55 * math.cos(4 * math.pi * t / T + .6)
PITCH = 6          # the walking trunk tips forward about the hips: back arched, hips above the shoulders
def walk_trunk(t): return (0, bob(t), PITCH)
def walk_foot(kind, p):
    """Ball of the foot, foot tilt and digit tilt at phase p of the stride (0 = touch-down)."""
    w = WALK[kind]
    if p < DUTY:
        s = p / DUTY
        phi = w['off'] * clamp((s - .58) / .42) ** 1.5
        return (w['xf'] - (w['xf'] - w['xb']) * s, w['gy']), phi, 0
    s = (p - DUTY) / (1 - DUTY)
    phi = pw(w['tilt'], s)
    up = w['lift'] * math.sin(math.pi * s) ** .8
    psi = min(phi + pw(w['curl'], s), math.degrees(math.asin(min(1, up / 4.6))))     # the tips of the digits never dip below the ground
    return (w['xb'] + (w['xf'] - w['xb']) * ease(s), w['gy'] - up), phi, psi
def walk_angles(leg, far_side, t):
    kind = leg['tag']; p = (t / T + PH[(kind, 'f' if far_side else 'n')]) % 1
    ball, phi, psi = walk_foot(kind, p)
    if far_side: ball = add(ball, leg['off'])
    return solve(leg, far_side, walk_trunk(t), ball=ball, phi=phi, psi=psi)
def neck_walk(t): return 15 + 1.7 * math.sin(4 * math.pi * t / T - .5)
def tail1_walk(t): return -9 + 2.2 * math.sin(4 * math.pi * t / T - .9)
def tail2_walk(t): return 3.4 * math.sin(4 * math.pi * t / T - 2.3)

# ---------- the sit: up on the haunches, hands together in front of the chest ----------
SIT_TRUNK = (7.5, 12.6, -70)
SIT_NECK = 64
SIT_TAIL = (84, 6)
SIT_HIND = {'n': (39, B[1]), 'f': (41.6, B[1] - .4)}          # balls of the hind feet
SIT_HAND = {'n': ((42.4, 42.6), 62, 92), 'f': ((43.4, 42.2), 50, 78)}
HAND_SIT, HAUNCH_SIT = 1.3, 1.16     # hands and haunches read larger in the sit   # wrist, palm tilt, finger tilt
def wash(t):
    """How far into the paw-rubbing the animal is (0..1) and the rub phase."""
    env = ease(clamp((t - 5.1) / .5)) * ease(clamp((7.9 - t) / .5))
    return env, 2 * math.pi * 2.5 * (t - 5.1)
def sit_angles(leg, far_side, t=0):
    s = 'f' if far_side else 'n'
    if leg['tag'] == 'h': return solve(leg, far_side, SIT_TRUNK, ball=SIT_HIND[s])
    (wx, wy), phi, psi = SIT_HAND[s]
    env, ph = wash(t); sg = -1 if far_side else 1
    wx += env * (.6 + sg * 1.9 * math.sin(ph)); wy += env * (.4 + sg * 1.5 * math.cos(ph))
    return solve(leg, far_side, SIT_TRUNK, ankle=(wx, wy), phi=phi + env * (8 + sg * 16 * math.sin(ph + .6)), psi=psi + env * 6)
def neck_sit(t):
    sniff = ease(clamp((t - 1.3) / .5)) * ease(clamp((3.7 - t) / .6))
    env, _ = wash(t)
    return SIT_NECK - sniff * (15 + 1.6 * math.sin(2 * math.pi * 4 * t)) + env * 11
def nose_sit(t):
    sniff = ease(clamp((t - 1.3) / .5)) * ease(clamp((3.7 - t) / .6))
    return sniff * .22 * math.sin(2 * math.pi * 4 * t)
def ear_sit(t):
    a = clamp((t - 2.0) / .15) * clamp((2.5 - t) / .15); b = clamp((t - 8.2) / .12) * clamp((8.55 - t) / .12)
    return -9 * a * abs(math.sin(2 * math.pi * 4 * (t - 2))) - 7 * b
def tail2_sit(t):
    a = ease(clamp((t - 3.9) / .5)) * ease(clamp((5.0 - t) / .6))
    return SIT_TAIL[1] - 9 * a

# ---------- the rise: drop from the sit onto all fours ----------
def rise_trunk(u):
    er, et = ease(clamp(u / .8)), ease(clamp(u / .9))
    w = walk_trunk(0)
    return (lerp(SIT_TRUNK[0], w[0], et) + 1.2 * math.sin(math.pi * u), lerp(SIT_TRUNK[1], w[1], et), lerp(SIT_TRUNK[2], w[2], er))
def rise_angles(leg, far_side, u):
    kind, s = leg['tag'], 'f' if far_side else 'n'
    if u <= 0: return sit_angles(leg, far_side)
    if u >= 1: return walk_angles(leg, far_side, 0)
    trunk = rise_trunk(u)
    p = PH[(kind, s)]; ball1, phi1, psi1 = walk_foot(kind, p)
    if far_side: ball1 = add(ball1, leg['off'])
    J0, J1, J2, J3 = leg['J']
    if kind == 'h':
        e = ease(clamp(u / .55)) if far_side else ease(clamp((u - .42) / .58))     # one foot steps back at a time
        b0 = SIT_HIND[s]
        ball = (lerp(b0[0], ball1[0], e), lerp(b0[1], ball1[1], e) - 1.5 * math.sin(math.pi * e))
        return solve(leg, far_side, trunk, ball=ball, phi=lerp(0, phi1, e) + 14 * math.sin(math.pi * e), psi=lerp(0, psi1, e))
    (w0, phi0, psi0) = SIT_HAND[s]
    w1 = add(ball1, rot(sub(J2, J3), phi1))
    e = ease(clamp((u - .06) / .62)) if far_side else ease(clamp(u / .62))
    ex = e * e
    wr = (lerp(w0[0], w1[0], ex) + 2.4 * math.sin(math.pi * e), lerp(w0[1], w1[1], e))
    return solve(leg, far_side, trunk, ankle=wr, phi=lerp(phi0, phi1, e), psi=lerp(psi0, psi1, e))
def neck_rise(u): return lerp(SIT_NECK, neck_walk(0), ease(u)) + 9 * math.sin(math.pi * u) ** 2 * (1 - u)
def tail1_rise(u): return lerp(SIT_TAIL[0], tail1_walk(0), ease(clamp(u / .85)))
def tail2_rise(u): return lerp(SIT_TAIL[1], tail2_walk(0), ease(u)) - 8 * math.sin(math.pi * u)

# ---------- CSS ----------
def unwrap(seq):
    out = [seq[0]]
    for a in seq[1:]:
        while a - out[-1] > 180: a -= 360
        while a - out[-1] < -180: a += 360
        out.append(a)
    return out
def frames(name, pcts, vals):
    """@keyframes from sampled transforms, dropping the middles of runs that do not change."""
    keep = [i for i in range(len(vals)) if i in (0, len(vals) - 1) or not (vals[i] == vals[i - 1] == vals[i + 1])]
    return f'@keyframes {name} {{ ' + ' '.join(f'{pcts[i]:.2f}% {{ transform: {vals[i]}; }}' for i in keep) + ' }'
rt = lambda a: f'rotate({a:.1f}deg)'
NW, NR, NS = 24, 16, 180
PW, PR, PS = [100 * i / NW for i in range(NW + 1)], [100 * i / NR for i in range(NR + 1)], [100 * i / NS for i in range(NS + 1)]
css = ['.an-raccoon * { transform-box: view-box; }']
def rule(cls, origin, base, moving=None, idle=None):
    """One animated part: resting transform, optional idle loop, the moving loop, and the rise (reversed to settle)."""
    sel = f'.an-raccoon .{cls}'
    css.append(f'{sel} {{ transform-origin: {origin[0]}px {origin[1]}px; transform: {base};' + (f' animation: {idle};' if idle else '') + ' }')
    css.append(f'.moving {sel} {{ animation: {moving}; }}' if moving else f'.moving {sel} {{ animation: none; }}')
    css.append(f'.rising {sel} {{ animation: {cls}-up {RISE}s linear both; }}')
    css.append(f'.settling {sel} {{ animation: {cls}-up {RISE}s linear both reverse; }}')

for leg in (HIND, FRONT):
    kind = leg['tag']
    walk = [unwrap(col) for col in zip(*[walk_angles(leg, False, (i / NW - PH[(kind, 'n')]) * T) for i in range(NW + 1)])]
    for ji, (jn, origin) in enumerate(zip('abcd', leg['J'])):
        css.append(frames(f'raccoon-{kind}{jn}-walk', PW, [rt(a) + (' scale(1.000)' if (kind, jn) == ('f', 'c') else '') for a in walk[ji][:-1] + [walk[ji][0]]]))
    for s in 'nf':
        fs = s == 'f'
        rise = [unwrap(col) for col in zip(*[rise_angles(leg, fs, i / NR) for i in range(NR + 1)])]
        idle = [unwrap(col) for col in zip(*[sit_angles(leg, fs, SIT * i / NS) for i in range(NS + 1)])] if kind == 'f' else None
        for ji, (jn, origin) in enumerate(zip('abcd', leg['J'])):
            cls = f'raccoon-{kind}{jn}-{s}'
            sc = (lambda k: f' scale({k:.3f})') if (kind, jn) == ('f', 'c') else (lambda k: '')
            rule(cls, origin, rt(rise[ji][0]) + sc(HAND_SIT),
                 moving=f'raccoon-{kind}{jn}-walk {T}s linear infinite; animation-delay: -{PH[(kind, s)] * T:.3f}s',
                 idle=f'{cls}-idle {SIT}s linear infinite' if idle else None)
            css.append(frames(f'{cls}-up', PR, [rt(a) + sc(lerp(HAND_SIT, 1, ease(clamp(i / NR / .7)))) for i, a in enumerate(rise[ji])]))
            if idle: css.append(frames(f'{cls}-idle', PS, [rt(a) + sc(HAND_SIT) for a in idle[ji][:-1]] + [rt(idle[ji][0]) + sc(HAND_SIT)]))

tr = lambda p: f'translate({p[0]:.2f}px, {p[1]:.2f}px) rotate({p[2]:.1f}deg)'
rule('raccoon-pose', H, tr(SIT_TRUNK), moving=f'raccoon-pose-walk {T / 2}s linear infinite')
css.append(frames('raccoon-pose-walk', [100 * i / 12 for i in range(13)], [tr(walk_trunk(T / 2 * i / 12)) for i in range(13)]))
css.append(frames('raccoon-pose-up', PR, [tr(rise_trunk(i / NR)) if 0 < i < NR else tr(SIT_TRUNK if i == 0 else walk_trunk(0)) for i in range(NR + 1)]))
def part(cls, origin, sit_fn, walk_fn, rise_fn, period):
    rule(cls, origin, rt(sit_fn(0)), moving=f'{cls}-walk {period}s linear infinite', idle=f'{cls}-idle {SIT}s linear infinite')
    css.append(frames(f'{cls}-idle', PS, [rt(sit_fn(SIT * i / NS)) for i in range(NS)] + [rt(sit_fn(0))]))
    css.append(frames(f'{cls}-walk', [100 * i / 12 for i in range(13)], [rt(walk_fn(period * i / 12)) for i in range(12)] + [rt(walk_fn(0))]))
    css.append(frames(f'{cls}-up', PR, [rt(sit_fn(0))] + [rt(rise_fn(i / NR)) for i in range(1, NR)] + [rt(walk_fn(0))]))
def swell(cls, origin, sx, sy):
    """A soft part that is fuller in the sit (haunch, rounded back, belly) and flattens into the body on all fours."""
    sc = lambda e: f'scale({lerp(sx, 1, e):.3f}, {lerp(sy, 1, e):.3f})'
    rule(cls, origin, sc(0))
    css.append(f'.moving .an-raccoon .{cls} {{ transform: scale(1, 1); }}')
    css.append(frames(f'{cls}-up', PR, [sc(ease(clamp(i / NR / .8))) for i in range(NR + 1)]))
swell('raccoon-haunch-n', H, HAUNCH_SIT, HAUNCH_SIT); swell('raccoon-haunch-f', H, HAUNCH_SIT, HAUNCH_SIT)
swell('raccoon-backb', (31, 38), 1.05, 1.7); swell('raccoon-bellyb', (31, 43.5), 1.05, 2.0)
part('raccoon-neck', N, neck_sit, neck_walk, neck_rise, T / 2)
part('raccoon-tail1', TB, lambda t: SIT_TAIL[0], tail1_walk, tail1_rise, T / 2)
part('raccoon-tail2', TM, tail2_sit, tail2_walk, tail2_rise, T / 2)
css.append(f"""
  .an-raccoon .raccoon-breath {{ transform-origin: {H[0]}px {H[1] + 4}px; animation: raccoon-breathe 3s ease-in-out infinite; }}
  .moving .an-raccoon .raccoon-breath, .rising .an-raccoon .raccoon-breath, .settling .an-raccoon .raccoon-breath {{ animation: none; }}
  @keyframes raccoon-breathe {{ 0%, 100% {{ transform: scale(1, 1); }} 50% {{ transform: scale(1.018, 1.01); }} }}
  .an-raccoon .raccoon-blink {{ transform-origin: 53.6px 38.5px; animation: raccoon-blink 4.5s linear infinite; }}
  @keyframes raccoon-blink {{ 0%, 44%, 48%, 100% {{ transform: scaleY(1); }} 46% {{ transform: scaleY(.08); }} }}
  .an-raccoon .raccoon-nose {{ animation: raccoon-nose-idle {SIT}s linear infinite; }}
  .an-raccoon .raccoon-ear {{ transform-origin: 47.4px 33px; animation: raccoon-ear-idle {SIT}s linear infinite; }}
  .moving .an-raccoon .raccoon-nose, .rising .an-raccoon .raccoon-nose, .settling .an-raccoon .raccoon-nose, .rising .an-raccoon .raccoon-ear, .settling .an-raccoon .raccoon-ear {{ animation: none; }}
  .moving .an-raccoon .raccoon-ear {{ animation: raccoon-ear-walk {T / 2}s ease-in-out infinite; }}
  @keyframes raccoon-ear-walk {{ 0%, 100% {{ transform: rotate(0deg); }} 40% {{ transform: rotate(-3deg); }} }}""")
css.append(frames('raccoon-nose-idle', PS, [f'translate({nose_sit(SIT * i / NS):.2f}px, {-abs(nose_sit(SIT * i / NS)):.2f}px)' for i in range(NS)] + ['translate(0.00px, -0.00px)']))
css.append(frames('raccoon-ear-idle', PS, [rt(ear_sit(SIT * i / NS)) for i in range(NS)] + [rt(0)]))
CSS = '\n  '.join(c for c in css if c)

# ---------- assemble ----------
SX, SY = .96, 1.08
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" class="an an-raccoon" viewBox="0 0 64 64" data-walk="{T}" data-sit="{SIT}" data-rise="{RISE}">
<defs>
  <linearGradient id="raccoon-coat" gradientUnits="userSpaceOnUse" x1="0" y1="29" x2="0" y2="49"><stop offset="0" stop-color="#28232a"/><stop offset=".4" stop-color="#5f5758"/><stop offset=".78" stop-color="#8f847c"/><stop offset="1" stop-color="#b3a696"/></linearGradient>
  <linearGradient id="raccoon-leg" gradientUnits="userSpaceOnUse" x1="0" y1="44" x2="0" y2="60"><stop offset="0" stop-color="#857a74"/><stop offset=".6" stop-color="#a39789"/><stop offset="1" stop-color="#6d646b"/></linearGradient>
  <linearGradient id="raccoon-pawg" gradientUnits="userSpaceOnUse" x1="0" y1="52" x2="0" y2="57"><stop offset="0" stop-color="#5b535b"/><stop offset="1" stop-color="#2c272e"/></linearGradient>
  <linearGradient id="raccoon-farg" gradientUnits="userSpaceOnUse" x1="0" y1="30" x2="0" y2="57"><stop offset="0" stop-color="#231f2b"/><stop offset=".6" stop-color="#4a4350"/><stop offset="1" stop-color="#3a3442"/></linearGradient>
  <linearGradient id="raccoon-face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3d373d"/><stop offset=".5" stop-color="#7a706b"/><stop offset="1" stop-color="#cdbfad"/></linearGradient>
  <linearGradient id="raccoon-tailg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9ac9c"/><stop offset="1" stop-color="#857a74"/></linearGradient>
  <filter id="raccoon-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.1"/></filter>
  <clipPath id="raccoon-wclip"><path d="{WBODY}"/></clipPath>
  <clipPath id="raccoon-taclip"><path d="{TAIL_A}"/></clipPath>
  <clipPath id="raccoon-tbclip"><path d="{TAIL_B}"/></clipPath>
</defs>
<style>
  {CSS}
</style>
<!-- An adult raccoon in profile, facing right. One rig: the wrapper's class (moving, rising, settling, or none = sitting up) poses it. -->
<g transform="translate(32.2 57) scale({SX} {SY}) translate(-32 -{GY})">
<ellipse cx="30" cy="{GY+.7}" rx="18" ry="1.5" fill="#000" opacity=".4"/>
<g class="raccoon-pose"><g class="raccoon-breath">
  <g class="raccoon-tail1"><g transform="translate({TB[0]} {TB[1]}) scale(.9) translate(-{TB[0]} -{TB[1]})">
    <g class="raccoon-tail2">{tail_part(TAIL_B, 'raccoon-tbclip', 900)}
      <path d="M8.1 37 C6.6 37.5 5 38.3 4 38.8 C2.6 39.5 1.4 40.3 .8 41.3" fill="none" stroke="{RIM}" stroke-opacity=".45" stroke-width=".35" stroke-linecap="round"/></g>
    {tail_part(TAIL_A, 'raccoon-taclip', 900)}
    <path d="M17.6 34.4 C15 34.7 10.6 35.9 7.4 37.1" fill="none" stroke="{RIM}" stroke-opacity=".45" stroke-width=".35" stroke-linecap="round"/>
  </g></g>
  <g transform="translate({HIND['off'][0]} {HIND['off'][1]})">{leg_hind(True)}</g>
  <g transform="translate({FRONT['off'][0]} {FRONT['off'][1]})">{leg_front(True)}</g>
  <path d="{WBODY}" fill="url(#raccoon-coat)"/>
  <g clip-path="url(#raccoon-wclip)">
    <ellipse cx="27" cy="30.6" rx="14" ry="3.2" fill="#17141b" opacity=".7" filter="url(#raccoon-soft)"/>
    <ellipse cx="31" cy="47" rx="12" ry="2.2" fill="#c9bba8" opacity=".55" filter="url(#raccoon-soft)"/>
    <ellipse cx="44.6" cy="42" rx="3.4" ry="5" fill="#cdbfad" opacity=".6" filter="url(#raccoon-soft)"/>
    <ellipse cx="30" cy="40" rx="6" ry="3.6" fill="#8a7868" opacity=".35" filter="url(#raccoon-soft)"/>
  </g>
  {fur(WBODY, 3400, trunk_flow, trunk_len, trunk_pal, widths=(.3, .46), opacity=.68)}
  {fur(WBODY, 600, trunk_flow, const((3, 5)), lambda x, y: (DARK[1:] + GRIZ[3:] + BUFF[:2]) if trunk_v(x, y) < .6 else BUFF + GRIZ[3:], widths=(.18, .26), opacity=.5, curl=.9)}
  {fur("M14.6 38 C14 35.6 15.6 32.4 18.6 30.8 C21 29.6 24 29.6 27 30.2 C31 31 35 32.4 38.6 33.3 C41 33.9 43 33.7 44.6 33.5 L44.7 34.1 C42.6 34.4 40.6 34.4 38.4 33.9 C34.6 33 30.6 31.6 26.8 30.9 C22.6 30.2 17.6 31.6 15.4 38Z", 80, lambda x, y: 190 if x > 22 else 150, const((.8, 1.6)), const([RIM, "#aab6d6", "#8f9ab8"]), widths=(.18, .26), opacity=.34)}
  {fur("M15 36 C15 32.6 18 29.6 22 29 C28 29 34 31.4 39 33.4 L44.6 33.6 L44.9 36 C40 36.4 35 35 30 33.6 C25 32.4 19 32.6 16.6 37Z", 520, trunk_flow, const((1.4, 2.8)), const(DARK[:3] + DARK[:2] + BROWN[2:]), widths=(.2, .3), opacity=.7)}
  {fur("M13.6 36 L17.4 33.6 L18.6 41.6 L15.6 43.6Z", 110, const(166), const((2.4, 4)), const(FLANK + MIDB), widths=(.26, .4), opacity=.7)}
  <g class="raccoon-backb">{fur(BACKB, 620, trunk_flow, trunk_len, trunk_pal, widths=(.3, .46), opacity=.7)}
    {fur("M21 33.6 C23 30.6 28 30 32 31 C36 32 40 33.4 42 35 L40 35.6 C36 34 31 32.6 27 32.4Z", 160, trunk_flow, const((1.4, 2.8)), const(DARK[:3] + BROWN[2:]), widths=(.2, .3), opacity=.7)}</g>
  <g class="raccoon-bellyb">{fur(BELLYB, 520, trunk_flow, trunk_len, lambda x, y: BELLY if jit(y, .5) > 45.2 else trunk_pal(x, y), widths=(.3, .46), opacity=.72)}</g>
  {leg_hind()}
  {leg_front()}
  <g class="raccoon-neck">
    {head()}
  </g>
</g></g>
</g>
</svg>
'''
(HERE / 'raccoon.svg').write_text(svg, encoding='utf-8')
print(len(svg))

# where the extremes land on the canvas in the walk (for checking against the ring)
fin = lambda q: (32.2 + (q[0] - 32) * SX, 57 + (q[1] - GY) * SY)
tip = add(TB, rot((.9 * (0 - TB[0]), .9 * (44.4 - TB[1])), tail1_walk(0)))
print('tail tip', fin(world(tip, walk_trunk(0))), 'nose', fin(world(add(N, rot((18.1, 4.4), neck_walk(0))), walk_trunk(0))))
