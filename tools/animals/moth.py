"""Paints the luna moth: writes moth.svg next to this file. Then run tools/render_animal.py moth.

Seen from above / slightly three-quarter, head toward the upper right. One rig: every wing, tail segment, leg and
antenna is a group turning about its joint; the wingbeat is the wing's elevation angle, drawn as foreshortening.
"""
import math, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from furlib import fur, flatten
random.seed(41)
R = random
RIM = '#cfe0ff'

# ---------- palettes ----------
W_BASE = ["#f6fcee", "#e8f7da", "#d8f1c6", "#ffffff", "#cdebc4"]
W_MID = ["#c3ebaa", "#b2e49e", "#cdf0b6", "#a6dea6", "#b9e8bd", "#d9f4c4", "#9fd9b0"]
W_VEIN = ["#8ec890", "#7dbb8c", "#9bd08e", "#6fae86"]
W_OUT = ["#9dd792", "#8ecd8e", "#abde96", "#82c498", "#bbe39e", "#94d2a8"]
W_EDGE = ["#6fae7c", "#86b86a", "#c9cf6c", "#5f9f78", "#d8cf7a", "#a9c070"]
MAROON = ["#4a1530", "#6b2242", "#84304f", "#9a4263", "#5a1c3c", "#b0607c"]
BODY = ["#ffffff", "#f6f8f0", "#ecf2e6", "#dfe8dc", "#f9f6ea"]
BODY_SH = ["#c3cfd0", "#aab6cc", "#d2dcd6", "#b7c2c6", "#e3ecdf"]
ABDO = ["#fbfdf2", "#eef6e0", "#e2efd2", "#ffffff", "#d6e6cc"]

# ---------- shapes: the right-hand side, body axis x=32, head up. The left side is this mirrored. ----------
FW = "M33.2 23.4 C40 21.6 49 19.6 57.5 18.6 C58.4 18.8 58.4 19.8 57.8 20.8 C55.6 25 53 29.6 49.6 33.6 C44.6 33 38.4 31.6 33.6 30 Z"
COSTA = "M33.2 23.4 C40 21.6 49 19.6 57.5 18.6 C58 18.7 58.3 19 58.2 19.5 C49.6 20.5 41 22.7 33.4 25.1 Z"
HW = "M33.4 28.4 C39 29.4 45.6 31.4 48.6 34.4 C50.6 37.2 49 41.2 45.4 43.2 C43 44.4 41.8 45.6 41.5 47 L37.3 46.4 C37 43 35.4 39.4 33.6 36 Z"
TAIL_A = "M37.2 44.6 C37.6 47.6 38.5 50.4 39.1 52.8 L40.9 52.9 C40.8 50.4 41 47.8 41.6 45.2 Z"
TAIL_B = "M39 52.1 C39.2 53 39.4 53.7 39.5 54.3 C38.5 55.2 37.8 56.5 38.2 57.7 C38.8 58.8 40.7 58.6 41.4 57.3 C41.8 56 41 55 40 54.3 C40.4 53.6 40.8 53 41 52.2 Z"
BODYP = "M32 22.4 C34.2 22.4 34.9 24.8 34.7 27 C34.5 28.9 33.9 30.1 33.3 30.8 C33.8 33 33.3 36.2 32 37.9 C30.7 36.2 30.2 33 30.7 30.8 C30.1 30.1 29.5 28.9 29.3 27 C29.1 24.8 29.8 22.4 32 22.4Z"
HEADP = "M30.9 21.9 C30.9 20.9 31.4 20.5 32 20.5 C32.6 20.5 33.1 20.9 33.1 21.9 C33.1 22.8 32.6 23.3 32 23.3 C31.4 23.3 30.9 22.8 30.9 21.9Z"

E_F = (44.2, 24.0)      # forewing eyespot = end of the discal cell
L_F = (42.6, 26.7)      # lower corner of the cell
FW_VEINS = [((33.4, 24.9), (45, 21.8), (56.8, 19.7)),
            ((33.4, 26.2), (38.6, 24.3), E_F), ((33.5, 27.5), (38, 27.3), L_F), (E_F, (43.7, 25.5), L_F),
            (E_F, (50.5, 22.2), (57.7, 21.0)), (E_F, (50, 24.2), (56.4, 23.6)), (E_F, (49.6, 25.8), (54.9, 26.3)),
            (E_F, (48.8, 27.4), (53.3, 28.9)), (L_F, (47.6, 29), (51.6, 31.3)), (L_F, (46.4, 30.2), (49.9, 33.2)),
            ((38.4, 27.3), (43, 30.6), (47, 33.1)), ((33.6, 28.8), (39, 30.2), (44.4, 32.7))]
E_H = (41.4, 35.8)
L_H = (39.6, 37.7)
HW_VEINS = [((33.5, 29.4), (41, 30.8), (47.6, 33.5)),
            ((33.4, 31), (37.6, 32.4), E_H), ((33.4, 31.6), (36.6, 34.6), L_H), (E_H, (40.9, 37), L_H),
            (E_H, (45, 34.2), (48.9, 35)), (E_H, (46, 36.6), (49.6, 37.9)), (E_H, (45.4, 38.8), (48.2, 41)),
            (E_H, (43.6, 40.6), (45.1, 43.2)), (E_H, (41.9, 41), (41.2, 46.6)), (L_H, (39.9, 42), (39.3, 46.6)),
            ((33.6, 33), (36, 38.6), (37.8, 45.8))]
TA_VEINS = [((39.0, 45.2), (39.3, 49), (39.7, 52.8)), ((40.9, 45.4), (40.5, 49), (40.4, 52.8))]
TB_VEINS = [((39.6, 52.2), (39.7, 53.4), (39.7, 54.3)), ((39.7, 54.3), (38.7, 55.8), (39.2, 57.8)), ((39.8, 54.3), (40.9, 55.6), (40.6, 57.6))]

# ---------- wing helpers ----------
def qpts(v, n=10):
    (x0, y0), (cx, cy), (x1, y1) = v
    return [((1-u)**2*x0+2*(1-u)*u*cx+u*u*x1, (1-u)**2*y0+2*(1-u)*u*cy+u*u*y1) for u in (i/n for i in range(n+1))]

def seg_dist(px, py, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    u = 0 if L == 0 else max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-ax-u*dx, py-ay-u*dy)

class Wing:
    """A wing membrane: outline, veins, and the fields the scale strokes follow."""
    def __init__(self, d, veins, root):
        self.d, self.veins, self.root = d, veins, root
        self.poly = flatten(d)
        self.segs = [(a, b) for v in veins for a, b in zip(qpts(v), qpts(v)[1:])]
    def edge(self, x, y):
        p = self.poly
        return min(seg_dist(x, y, p[i], p[(i+1) % len(p)]) for i in range(len(p)))
    def vein(self, x, y):
        """(distance to the nearest vein, that vein's direction in degrees)"""
        best = (1e9, 0)
        for a, b in self.segs:
            dd = seg_dist(x, y, a, b)
            if dd < best[0]: best = (dd, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])))
        return best
    def flow(self, x, y):
        dd, ang = self.vein(x, y)
        rad = math.degrees(math.atan2(y-self.root[1], x-self.root[0]))
        k = min(1, dd/2.5) * .35          # far from any vein the scales lean a little toward the radial direction
        return ang + ((rad-ang+180) % 360-180)*k
    def pal(self, x, y):
        e = self.edge(x, y) + R.gauss(0, .25); dv = self.vein(x, y)[0]
        r = math.hypot(x-self.root[0], y-self.root[1]) + R.gauss(0, 1.2)
        if e < .75: return W_EDGE
        if e < 2.3: return W_OUT + (W_VEIN if dv < .3 else [])
        if r < 5.5: return W_BASE
        if dv < .32: return W_VEIN + W_OUT[:2]
        if dv > 1.1: return W_MID + W_BASE[1:3]
        return W_MID
    def vein_paths(self, w=.2):
        d = "".join(f"M{a[0]:.1f} {a[1]:.1f}Q{c[0]:.1f} {c[1]:.1f} {b[0]:.1f} {b[1]:.1f}" for a, c, b in self.veins)
        return (f'<path d="{d}" fill="none" stroke="#4f9478" stroke-opacity=".75" stroke-width="{w}" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="#f1fbe0" stroke-opacity=".5" stroke-width="{w*.5:.2f}" stroke-linecap="round" transform="translate(-.12 -.16)"/>')
    def scales(self, n, lo=.5, hi=1.3, opacity=.62, clip=None):
        """Powdery scale texture: fine strokes laid along the veins, then a second sparser, longer, paler layer."""
        a = fur(self.d, n, self.flow, lambda x, y: (lo, hi), self.pal, widths=(.2, .3), opacity=opacity, curl=.12)
        b = fur(self.d, n//5, self.flow, lambda x, y: (hi, hi*1.9), lambda x, y: W_BASE if self.edge(x, y) > 1.6 else W_OUT, widths=(.1, .14), opacity=.4, curl=.2)
        return f'<g clip-path="url(#{clip})">{a}{b}</g>' if clip else a + b

def eyespot(cx, cy, rx, ry, rot):
    """Translucent window ringed with yellow, a black crescent on the body side, a fine maroon-and-white line inside it."""
    return f'''<g transform="rotate({rot} {cx} {cy})">
      <ellipse cx="{cx}" cy="{cy}" rx="{rx+.42:.2f}" ry="{ry+.42:.2f}" fill="#231624"/>
      <ellipse cx="{cx+.16:.2f}" cy="{cy}" rx="{rx+.16:.2f}" ry="{ry+.2:.2f}" fill="#e9d45f"/>
      <ellipse cx="{cx+.3:.2f}" cy="{cy}" rx="{rx-.12:.2f}" ry="{ry-.06:.2f}" fill="#f3efcf"/>
      <path d="M{cx-rx-.3:.2f} {cy} A{rx+.3:.2f} {ry+.3:.2f} 0 0 1 {cx:.2f} {cy-ry-.3:.2f} A{rx*1.5:.2f} {ry*1.2:.2f} 0 0 0 {cx-rx+.35:.2f} {cy+.1:.2f}Z" fill="#150d18"/>
      <path d="M{cx-rx+.12:.2f} {cy+ry*.55:.2f} A{rx:.2f} {ry:.2f} 0 0 1 {cx-rx*.2:.2f} {cy-ry+.05:.2f}" fill="none" stroke="#a23a5c" stroke-width=".22" stroke-linecap="round"/>
      <path d="M{cx-rx+.38:.2f} {cy+ry*.45:.2f} A{rx-.25:.2f} {ry-.2:.2f} 0 0 1 {cx-rx*.05:.2f} {cy-ry+.3:.2f}" fill="none" stroke="#ffffff" stroke-opacity=".9" stroke-width=".16" stroke-linecap="round"/>
      <ellipse cx="{cx+.34:.2f}" cy="{cy+.05:.2f}" rx="{rx*.55:.2f}" ry="{ry*.6:.2f}" fill="#31404a" fill-opacity=".62"/>
      <ellipse cx="{cx+.5:.2f}" cy="{cy+.2:.2f}" rx="{rx*.3:.2f}" ry="{ry*.3:.2f}" fill="#8fb7a8" fill-opacity=".55"/>
      <path d="M{cx:.2f} {cy-ry*.3:.2f} q.3 -.3 .7 -.1" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width=".14" stroke-linecap="round"/>
    </g>'''

FWW = Wing(FW, FW_VEINS, (30, 26.5))
HWW = Wing(HW, HW_VEINS, (31, 31))
TAW = Wing(TAIL_A, TA_VEINS, (39.4, 40))
TBW = Wing(TAIL_B, TB_VEINS, (39.7, 50))

def forewing():
    hair = fur("M33.3 24.6 C36 24 38.4 24 40 24.6 L39.6 29.6 C37.6 30.6 35.4 30.6 33.6 30Z", 130, lambda x, y: math.degrees(math.atan2(y-26.4, x-30.5)),
               lambda x, y: (1.0, 2.2), lambda x, y: W_BASE + W_MID[:3], widths=(.14, .2), opacity=.6, curl=.5)
    costa_fur = fur(COSTA, 330, lambda x, y: -10 + R.gauss(0, 5), lambda x, y: (.7, 1.6), lambda x, y: MAROON, widths=(.2, .3), opacity=.75, curl=.1)
    return f'''<path d="{FW}" fill="#9dffb0" fill-opacity=".1" stroke="#8dffa6" stroke-opacity=".15" stroke-width="1.5" stroke-linejoin="round"/>
    <path d="{FW}" fill="url(#moth-fwg)" fill-opacity=".9"/>
    <path d="M57.8 20.8 C55.6 25 53 29.6 49.6 33.6 C44.6 33 38.4 31.6 33.6 30" fill="none" stroke="#5f9f78" stroke-opacity=".55" stroke-width="1.5" stroke-linejoin="round" clip-path="url(#moth-fwc)"/>
    {FWW.scales(1700, clip='moth-fwc')}
    {FWW.vein_paths()}
    {hair}
    <path d="M57.9 20.6 C55.7 24.9 53.1 29.5 49.7 33.6 C44.6 33 38.4 31.6 33.6 30" fill="none" stroke="#e3d873" stroke-opacity=".85" stroke-width=".3" stroke-linecap="round"/>
    <path d="M57.4 21.9 C55.3 25.8 52.9 29.7 49.9 33.3" fill="none" stroke="#a8506a" stroke-opacity=".45" stroke-width=".22" stroke-linecap="round" transform="translate(-.5 -.1)"/>
    <path d="{COSTA}" fill="url(#moth-costag)"/>
    {costa_fur}
    <path d="M33.5 25.1 C41 22.8 49.6 20.6 58.1 19.6" fill="none" stroke="#f4fbe6" stroke-opacity=".7" stroke-width=".22" stroke-linecap="round"/>
    <path d="M33.3 23.3 C40 21.5 49 19.5 57.5 18.5" fill="none" stroke="{RIM}" stroke-opacity=".7" stroke-width=".28" stroke-linecap="round"/>
    <path d="M44.3 22.9 C44.4 22.2 44.6 21.8 44.9 21.3" fill="none" stroke="#6b2242" stroke-width=".55" stroke-linecap="round"/>
    {eyespot(44.2, 24.0, .95, .7, -14)}'''

def hindwing():
    hair = fur("M33.4 28.6 C35 29 36.4 30 37 31 C37.4 35 37.4 40 37.2 43.6 C36.2 41 35 38.6 33.6 36Z", 260, lambda x, y: 70 + (x-33)*-4,
               lambda x, y: (1.2, 2.6), lambda x, y: W_BASE + W_MID[:3], widths=(.14, .2), opacity=.55, curl=.6)
    return f'''<path d="{HW}" fill="#9dffb0" fill-opacity=".1" stroke="#8dffa6" stroke-opacity=".15" stroke-width="1.5" stroke-linejoin="round"/>
    <path d="{HW}" fill="url(#moth-hwg)" fill-opacity=".9"/>
    <path d="M33.4 28.4 C39 29.4 45.6 31.4 48.6 34.4 C50.6 37.2 49 41.2 45.4 43.2 C43 44.4 41.8 45.6 41.5 47" fill="none" stroke="#5f9f78" stroke-opacity=".5" stroke-width="1.4" clip-path="url(#moth-hwc)"/>
    {HWW.scales(1500, clip='moth-hwc')}
    {HWW.vein_paths()}
    {hair}
    <path d="M47.4 33.4 C50.8 36.6 49.4 41.2 45.4 43.3 C43.2 44.4 41.9 45.6 41.6 47" fill="none" stroke="#e3d873" stroke-opacity=".85" stroke-width=".3" stroke-linecap="round"/>
    <path d="M48.2 35.2 C49.4 38 48 41 45 42.7" fill="none" stroke="#a8506a" stroke-opacity=".4" stroke-width=".22" stroke-linecap="round" transform="translate(-.45 -.1)"/>
    {eyespot(41.4, 35.8, .95, .88, 20)}'''

def tail_a():
    return f'''<path d="{TAIL_A}" fill="url(#moth-tailg)" fill-opacity=".92"/>
    <g clip-path="url(#moth-tac)">{fur(TAIL_A, 300, TAW.flow, lambda x, y: (.6, 1.5), lambda x, y: (W_EDGE if TAW.edge(x, y) < .35 else W_OUT + W_MID[:3]), widths=(.18, .26), opacity=.65, curl=.1)}</g>
    {TAW.vein_paths(.16)}
    <path d="M37.2 44.6 C37.6 47.6 38.5 50.4 39.1 52.8" fill="none" stroke="#e3d873" stroke-opacity=".8" stroke-width=".24" stroke-linecap="round"/>
    <path d="M41.6 45.2 C41 47.8 40.8 50.4 40.9 52.9" fill="none" stroke="#c9a2a4" stroke-opacity=".7" stroke-width=".22" stroke-linecap="round"/>'''

def tail_b():
    return f'''<path d="{TAIL_B}" fill="url(#moth-tailg)" fill-opacity=".92"/>
    <path d="M39.5 54.3 C38.5 55.2 37.8 56.5 38.2 57.7 C38.6 58.4 39.4 58.6 40 58.4 C39.2 57.2 39.2 55.6 39.9 54.4Z" fill="#5f9f78" fill-opacity=".55"/>
    <g clip-path="url(#moth-tbc)">{fur(TAIL_B, 240, TBW.flow, lambda x, y: (.5, 1.3), lambda x, y: (W_EDGE if TBW.edge(x, y) < .3 else (W_OUT + W_VEIN if x < 39.5 and y > 54.3 else W_MID + W_BASE[:2])), widths=(.18, .26), opacity=.68, curl=.15)}</g>
    {TBW.vein_paths(.15)}
    <path d="M39.3 54.5 C38.4 55.4 37.9 56.5 38.2 57.7 C38.8 58.8 40.7 58.6 41.4 57.3 C41.8 56 41 55 40.1 54.4" fill="none" stroke="#e8dc80" stroke-opacity=".85" stroke-width=".24" stroke-linecap="round"/>
    <path d="M39.2 53.4 L40.5 54.9 M40.6 53.4 L39.3 54.9" fill="none" stroke="#f4fbe6" stroke-opacity=".7" stroke-width=".18" stroke-linecap="round"/>'''

# ---------- legs, antennae, body ----------
def leg(pts, cls):
    """Femur, tibia, tarsus with joints, hairs on the femur, tarsal segments and a forked claw."""
    (a, b, c, d) = pts
    P = lambda p: f"{p[0]:.1f} {p[1]:.1f}"
    out = f'<g class="moth-leg {cls}">'
    for (p, q, w) in ((a, b, .78), (b, c, .52), (c, d, .32)):
        out += f'<path d="M{P(p)}L{P(q)}" stroke="#4d1526" stroke-width="{w+.22:.2f}" stroke-linecap="round"/><path d="M{P(p)}L{P(q)}" stroke="#93334a" stroke-width="{w}" stroke-linecap="round"/>'
        out += f'<path d="M{P(p)}L{P(q)}" stroke="#d27a8c" stroke-opacity=".8" stroke-width="{w*.32:.2f}" stroke-linecap="round" transform="translate(-.08 -.14)"/>'
    hairs = ""
    for i in range(14):                                 # the femur is shaggy
        u = R.uniform(0, 1); x = a[0]+(b[0]-a[0])*u; y = a[1]+(b[1]-a[1])*u; an = R.uniform(0, 6.28); l = R.uniform(.4, .9)
        hairs += f"M{x:.1f} {y:.1f}l{math.cos(an)*l:.1f} {math.sin(an)*l:.1f}"
    out += f'<path d="{hairs}" fill="none" stroke="#f1dfe2" stroke-opacity=".7" stroke-width=".14" stroke-linecap="round"/>'
    ticks = ""; dx, dy = d[0]-c[0], d[1]-c[1]; L = math.hypot(dx, dy); nx, ny = -dy/L*.26, dx/L*.26
    for u in (.3, .5, .68, .84):                        # tarsal segments
        x = c[0]+dx*u; y = c[1]+dy*u; ticks += f"M{x-nx:.2f} {y-ny:.2f}L{x+nx:.2f} {y+ny:.2f}"
    out += f'<path d="{ticks}" stroke="#3a0f1d" stroke-opacity=".6" stroke-width=".1"/>'
    out += f'<circle cx="{b[0]:.1f}" cy="{b[1]:.1f}" r=".42" fill="#6b2034"/><circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r=".3" fill="#6b2034"/>'
    ux, uy = dx/L, dy/L
    out += f'<path d="M{P(d)}l{(ux-uy*.7)*.5:.2f} {(uy+ux*.7)*.5:.2f}M{P(d)}l{(ux+uy*.7)*.5:.2f} {(uy-ux*.7)*.5:.2f}" fill="none" stroke="#2a0a14" stroke-width=".16" stroke-linecap="round"/></g>'
    return out
LEG_F = [(33.7, 23.8), (35.2, 22.3), (37.0, 21.9), (38.1, 20.4)]
LEG_M = [(34.2, 26.2), (37.2, 26.4), (40, 28.4), (41.6, 30.8)]
LEG_H = [(33.8, 29), (36, 31.2), (37.2, 34.2), (37.4, 37)]

def antenna():
    """Feathery (bipectinate) antenna: a rachis with two combs of barbs, widest in the middle."""
    b, c, e = (32.6, 21.3), (33.3, 18.9), (36.4, 16.9)
    barbs = ""; lights = ""
    N = 26
    for i in range(N):
        u = .05 + .93*i/(N-1)
        x = (1-u)**2*b[0]+2*(1-u)*u*c[0]+u*u*e[0]; y = (1-u)**2*b[1]+2*(1-u)*u*c[1]+u*u*e[1]
        tx = 2*(1-u)*(c[0]-b[0])+2*u*(e[0]-c[0]); ty = 2*(1-u)*(c[1]-b[1])+2*u*(e[1]-c[1]); L = math.hypot(tx, ty); tx /= L; ty /= L
        ln = 1.2*math.sin(math.pi*u**.8)**.7 + .12
        for s in (1, -1):
            ex = s*-ty*ln + tx*ln*.5; ey = s*tx*ln + ty*ln*.5
            seg = f"M{x:.2f} {y:.2f}q{s*-ty*ln*.6:.2f} {s*tx*ln*.6:.2f} {ex:.2f} {ey:.2f}"
            barbs += seg
            if i % 2 == 0: lights += seg
    rach = f"M{b[0]} {b[1]}Q{c[0]} {c[1]} {e[0]} {e[1]}"
    return (f'<path d="{barbs}" fill="none" stroke="#b7791f" stroke-opacity=".9" stroke-width=".24" stroke-linecap="round"/>'
            f'<path d="{lights}" fill="none" stroke="#f6d77a" stroke-opacity=".9" stroke-width=".12" stroke-linecap="round" transform="translate(-.05 -.08)"/>'
            f'<path d="{rach}" fill="none" stroke="#8a5a1a" stroke-width=".42" stroke-linecap="round"/>'
            f'<path d="{rach}" fill="none" stroke="#f3cf73" stroke-width=".16" stroke-linecap="round" transform="translate(-.06 -.08)"/>')

def body_pal(x, y):
    dx = abs(x-32) + R.gauss(0, .3)
    if y > 31:
        if (y-31.2) % 1.35 < .32 and dx < 1.5: return BODY_SH + ABDO[:2]     # segment rings of the abdomen
        return BODY_SH if dx > .95 else ABDO
    return BODY_SH if dx > 1.7 else BODY
def body():
    flow = lambda x, y: 90 - (x-32)*(17 if y < 31 else 12)
    return f'''<path d="{BODYP}" fill="url(#moth-bodyg)"/>
    {fur(BODYP, 1300, flow, lambda x, y: (.8, 1.7) if y < 31 else (.6, 1.3), body_pal, widths=(.2, .3), opacity=.72, curl=.4)}
    {fur("M29.8 23.8 C30.8 22.6 33.2 22.6 34.2 23.8 L34.5 25.2 C33.2 24.3 30.8 24.3 29.5 25.2Z", 190, lambda x, y: 90 - (x-32)*24, lambda x, y: (.7, 1.5), lambda x, y: MAROON, widths=(.22, .32), opacity=.8, curl=.3)}
    {fur("M29.6 25 C30.8 24.3 33.2 24.3 34.4 25 L34.5 27.4 L29.5 27.4Z", 200, flow, lambda x, y: (1.2, 2.2), lambda x, y: BODY, widths=(.16, .24), opacity=.75, curl=.6)}
    {fur(BODYP, 160, lambda x, y: 90 - (x-32)*22, lambda x, y: (1.2, 2.2), lambda x, y: BODY[:3], widths=(.12, .16), opacity=.5, curl=.8)}
    <path d="M29 26.8 C28.9 24.6 29.8 22.8 31.6 22.4" fill="none" stroke="{RIM}" stroke-opacity=".6" stroke-width=".28" stroke-linecap="round"/>'''
def head():
    return f'''<path d="{HEADP}" fill="#e9e6cf"/>
    {fur(HEADP, 150, lambda x, y: 90 - (x-32)*30, lambda x, y: (.5, 1.1), lambda x, y: ["#f3ecd0", "#e4d9b4", "#cfc4a2", "#fbf8e6", "#b9ad94"], widths=(.16, .24), opacity=.8, curl=.2)}
    <ellipse cx="30.95" cy="21.6" rx=".36" ry=".5" fill="#120b14"/><ellipse cx="33.05" cy="21.6" rx=".36" ry=".5" fill="#120b14"/>
    <circle cx="30.88" cy="21.42" r=".11" fill="#fff" fill-opacity=".8"/><circle cx="32.98" cy="21.42" r=".11" fill="#fff" fill-opacity=".8"/>
    <path d="M31.6 20.3 q.4 -.25 .8 0" fill="none" stroke="#b7791f" stroke-width=".2" stroke-linecap="round"/>'''

# ---------- the rig: every moving part has parameters; a state is a function of time giving all of them ----------
W = 0.8          # seconds per flight loop (two wingbeats, the second shallower and a little longer)
S = 8.0          # seconds per resting loop
RISE = 0.9       # seconds to take off; landing is the same reversed
LIFT = -2.6      # how far the flying moth hangs above its resting place
D = lambda v: f"{v:.2f}"
def wing_tf(p):
    th, rot = p                                     # elevation of the wing above the body plane, sweep in the plane
    return f"rotate({D(rot)}deg) skewY({D(-.14*th)}deg) scaleX({max(.15, math.cos(math.radians(th))):.3f})"
rot_tf = lambda p: f"rotate({D(p[0])}deg)"
PARTS = {   # name: (transform-origin, how to write its parameters as CSS)
  'fw': ((32.8, 26.6), lambda p: "transform: " + wing_tf(p)),
  'hw': ((32.8, 31.2), lambda p: "transform: " + wing_tf(p)),
  'ta': ((39.4, 45.2), lambda p: "transform: " + rot_tf(p)),
  'tb': ((40, 52.5), lambda p: "transform: " + rot_tf(p)),
  'ant': ((32.6, 21.3), lambda p: "transform: " + rot_tf(p)),
  'legf': ((33.9, 23.9), lambda p: "transform: " + rot_tf(p)),
  'legm': ((34.2, 26.2), lambda p: "transform: " + rot_tf(p)),
  'legh': ((33.8, 29), lambda p: "transform: " + rot_tf(p)),
  'bob': ((32, 29), lambda p: f"transform: translate({D(p[0])}px, {D(p[1])}px) rotate({D(p[2])}deg)"),
  'shadow': ((28.5, 57.7), lambda p: f"transform: scaleX({p[0]:.3f}); opacity: {p[1]:.3f}"),
}
sn = lambda x: math.sin(2*math.pi*x)
cs = lambda x: math.cos(2*math.pi*x)
def bump(t, a, b):          # 0 outside [a,b], smooth hill inside
    return 0 if not a < t < b else math.sin(math.pi*(t-a)/(b-a))**2

def rest(t):
    fan = (1-cs(t/4))/2                                   # slow fanning, twice per loop
    shiv = bump(t, 5.45, 6.25)
    q = bump(t, .9, 1.5) + bump(t, 3.1, 3.5) + shiv + bump(t, 7.0, 7.4)
    th = 24*fan + 9*shiv*sn((t-5.45)*11)
    return {'fw': (th, -1.5*fan), 'hw': (.7*24*(1-cs((t-.25)/4))/2 + 7*shiv*sn((t-5.5)*11), .8*fan),
            'ta': (-5 + 1.2*sn(t/4) + 2*shiv*sn((t-5.5)*11),), 'tb': (-8 + 2*sn((t-.4)/4) + 4*shiv*sn((t-5.56)*11),),
            'ant': (3.2*q*sn(t*7) + 1.5*sn(t/4),), 'legf': (0,), 'legm': (0,), 'legh': (0,),
            'bob': (0, .25*shiv*sn((t-5.45)*11), 0), 'shadow': (1, .44)}
def fly(t):
    u = t/W
    ph = 2*u + .06*sn(u)                                   # two beats per loop, unevenly timed
    amp = .92 + .08*cs(u)                                  # ... and unevenly deep
    return {'fw': (9 + amp*63*cs(ph), -4 + 4.5*cs(ph-.16)), 'hw': (5 + amp*54*cs(ph-.07), 1 + 2.5*cs(ph-.2)),
            'ta': (-3 + 9*amp*sn(ph-.3) + 2*sn(u),), 'tb': (-5 + 17*amp*sn(ph-.5) - 3*sn(u+.2),),
            'ant': (-7 + 3*cs(ph-.3),), 'legf': (58,), 'legm': (38,), 'legh': (24,),
            'bob': (.35*sn(u), LIFT - 1.05*amp*cs(ph-.6), 1.6*sn(ph-.45)), 'shadow': (.62 + .03*cs(ph-.6), .27)}
R0, F0 = rest(0), fly(0)
def blend(a, b, k): return tuple(x+(y-x)*k for x, y in zip(a, b))
RISE_KEYS = {   # take-off: gather, throw the wings up, a hard first downstroke that lifts the body, then up into the first flight beat
  'fw': [(0, R0['fw']), (.2, (-7, 1)), (.46, (70, -5)), (.74, (-50, -7)), (1, F0['fw'])],
  'hw': [(0, R0['hw']), (.22, (-5, 0)), (.5, (60, 1)), (.78, (-44, 2)), (1, F0['hw'])],
  'ta': [(0, R0['ta']), (.3, (-7,)), (.6, (5,)), (.85, (-10,)), (1, F0['ta'])],
  'tb': [(0, R0['tb']), (.36, (-12,)), (.68, (10,)), (.9, (-14,)), (1, F0['tb'])],
  'ant': [(0, R0['ant']), (.2, (4,)), (1, F0['ant'])],
  'legf': [(0, R0['legf']), (.42, (-6,)), (.8, F0['legf']), (1, F0['legf'])],
  'legm': [(0, R0['legm']), (.42, (-5,)), (.8, F0['legm']), (1, F0['legm'])],
  'legh': [(0, R0['legh']), (.42, (-4,)), (.8, F0['legh']), (1, F0['legh'])],
  'bob': [(0, R0['bob']), (.2, (0, .5, 0)), (.46, (0, .7, -1)), (.74, (.1, LIFT*.8, 1.5)), (1, F0['bob'])],
  'shadow': [(0, R0['shadow']), (.46, (1, .44)), (.76, (.68, .3)), (1, F0['shadow'])],
}
def rise(u):
    out = {}
    for part, keys in RISE_KEYS.items():
        for (u0, a), (u1, b) in zip(keys, keys[1:]):
            if u0 <= u <= u1:
                k = (u-u0)/(u1-u0); out[part] = blend(a, b, (1-math.cos(math.pi*k))/2); break
    return out

def frames(name, part, samples):
    fmt = PARTS[part][1]
    return f'@keyframes {name} {{ ' + ' '.join(f'{p:.2f}% {{ {fmt(v)}; }}' for p, v in samples) + ' }'
rest_times = sorted(set([round(i*.1, 3) for i in range(81)] + [round(5.45+i*.0152, 4) for i in range(54)]
                        + [round(a+i*.024, 4) for a, n in ((.9, 26), (3.1, 18), (7.0, 18)) for i in range(n)]))
css = ['.an-moth * { transform-box: view-box; }']
for part, ((ox, oy), fmt) in PARTS.items():
    sel = f'.an-moth .moth-{part}'
    css.append(f'{sel} {{ transform-origin: {ox}px {oy}px; {fmt(R0[part])}; }}')
    rs = [(t/S*100, rest(t)[part]) for t in rest_times]
    if any(v != rs[0][1] for _, v in rs):
        css += [f'{sel} {{ animation: moth-{part}-rest {S:g}s linear infinite; }}', frames(f'moth-{part}-rest', part, rs)]
    N = 32
    fs = [(i/N*100, fly(W*i/N if i < N else 0)[part]) for i in range(N+1)]
    css += [f'.moving {sel} {{ animation: moth-{part}-fly {W}s linear infinite; }}', frames(f'moth-{part}-fly', part, fs)]
    N = 30
    us = [(i/N*100, (R0 if i == 0 else F0 if i == N else rise(i/N))[part]) for i in range(N+1)]
    css += [f'.rising {sel} {{ animation: moth-{part}-up {RISE}s linear both; }}',
            f'.settling {sel} {{ animation: moth-{part}-up {RISE}s linear both reverse; }}', frames(f'moth-{part}-up', part, us)]
CSS = '\n  '.join(css)

def side(mirror):
    inner = f'''{leg(LEG_H, 'moth-legh')}{leg(LEG_M, 'moth-legm')}{leg(LEG_F, 'moth-legf')}
  <g class="moth-hw">{hindwing()}
    <g class="moth-ta">{tail_a()}<g class="moth-tb">{tail_b()}</g></g>
  </g>
  <g class="moth-fw">{forewing()}</g>'''
    return f'<g transform="translate(64 0) scale(-1 1)">{inner}</g>' if mirror else inner

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" class="an an-moth" viewBox="0 0 64 64" data-walk="{W}" data-sit="{S:g}" data-rise="{RISE}">
<defs>
  <radialGradient id="moth-fwg" gradientUnits="userSpaceOnUse" cx="33" cy="27" r="27"><stop offset="0" stop-color="#eefbe0"/><stop offset=".3" stop-color="#c6edab"/><stop offset=".75" stop-color="#a9e09c"/><stop offset="1" stop-color="#86c895"/></radialGradient>
  <radialGradient id="moth-hwg" gradientUnits="userSpaceOnUse" cx="34" cy="32" r="18"><stop offset="0" stop-color="#eefbe0"/><stop offset=".35" stop-color="#c3ecab"/><stop offset=".8" stop-color="#a4dd9e"/><stop offset="1" stop-color="#84c696"/></radialGradient>
  <linearGradient id="moth-tailg" gradientUnits="userSpaceOnUse" x1="37" y1="0" x2="42" y2="0"><stop offset="0" stop-color="#93cf8e"/><stop offset=".5" stop-color="#c3ecab"/><stop offset="1" stop-color="#9ad596"/></linearGradient>
  <linearGradient id="moth-costag" gradientUnits="userSpaceOnUse" x1="33" y1="0" x2="58" y2="0"><stop offset="0" stop-color="#6b2242"/><stop offset=".6" stop-color="#7c2c4b"/><stop offset="1" stop-color="#93506a"/></linearGradient>
  <linearGradient id="moth-bodyg" gradientUnits="userSpaceOnUse" x1="28.5" y1="0" x2="35.5" y2="0"><stop offset="0" stop-color="#9fabc2"/><stop offset=".4" stop-color="#f4f7ee"/><stop offset=".7" stop-color="#ffffff"/><stop offset="1" stop-color="#b9c4cc"/></linearGradient>
  <radialGradient id="moth-glowg"><stop offset="0" stop-color="#8dffa6" stop-opacity=".26"/><stop offset=".55" stop-color="#7df0a0" stop-opacity=".11"/><stop offset="1" stop-color="#7df0a0" stop-opacity="0"/></radialGradient>
  <clipPath id="moth-fwc"><path d="{FW}"/></clipPath>
  <clipPath id="moth-hwc"><path d="{HW}"/></clipPath>
  <clipPath id="moth-tac"><path d="{TAIL_A}"/></clipPath>
  <clipPath id="moth-tbc"><path d="{TAIL_B}"/></clipPath>
</defs>
<style>
  {CSS}
</style>
<!-- An adult luna moth seen from above, head to the upper right. One rig: the wrapper's class (moving, rising, settling, or none = resting) poses it. -->
<g class="moth-shadow"><ellipse cx="28.5" cy="57.7" rx="15" ry="1.5" fill="#000"/></g>
<g transform="translate(31 33.5) rotate(18) scale(.94) translate(-32 -36)">
<g class="moth-bob">
  <ellipse cx="32" cy="33" rx="29" ry="25" fill="url(#moth-glowg)"/>
  {side(True)}
  {side(False)}
  {body()}
  <g transform="translate(64 0) scale(-1 1)"><g class="moth-ant">{antenna()}</g></g>
  <g class="moth-ant">{antenna()}</g>
  {head()}
</g>
</g>
</svg>
'''
(HERE / 'moth.svg').write_text(svg, encoding='utf-8')
print(len(svg))
