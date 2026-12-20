"""Paints the rock pigeon (blue-bar): writes pigeon.svg next to this file.

One rig drawn in the flight pose (body level, facing right). The wing is painted twice per side, pointing up from the
shoulder (under surface) and mirrored down (upper surface); a flap is that wing squashed through zero, the hand
folding at the wrist and the primaries closing like a fan. The folded resting wing is the same upper-surface wing,
squashed flat against the body with the hand folded right back. All keyframes are sampled from functions below.
"""
import math, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from furlib import fur, flatten, inside
random.seed(11)
R = random
RIM = '#cfe0ff'
NIGHT = '#171430'

# ---------- timing ----------
W = 0.72         # one wingbeat
S = 8            # idle loop
RT = 1.2         # take-off / landing
NF, NR = 24, 40  # keyframe samples

# ---------- small maths ----------
def D(a): return math.cos(math.radians(a)), math.sin(math.radians(a))
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def seg(u, a, b): return clamp((u-a)/(b-a))
def smooth(u): return u*u*(3-2*u)
def keys(t, ks):
    """Smooth interpolation through [(t, v), ...]."""
    if t <= ks[0][0]: return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t0 <= t <= t1:
            return v0+(v1-v0)*smooth((t-t0)/(t1-t0)) if t1 > t0 else v1
    return ks[-1][1]
def mix(c1, c2, t):
    a = [int(c1[i:i+2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x+(y-x)*t):02x}' for x, y in zip(a, b))
def shade(c, far): return mix(c, NIGHT, .42) if far else c
def shl(cols, far): return [shade(c, far) for c in cols]
jit = lambda v, s=1.: v+R.gauss(0, s)

# ---------- feather helpers ----------
def vane(bx, by, ang, L, w, t0=0., t1=1., n=8, asym=.08, taper=0.):
    """Outline of a long flight feather (or a cross band of it, t0..t1 along its length) as a polygon.
    taper narrows it towards a rounded point, as on a primary."""
    ux, uy = D(ang); nx, ny = -uy, ux
    def prof(t):
        a = (t/.2)**.55 if t < .2 else 1
        b = math.sqrt(max(0, 1-((t-.84)/.16)**2)) if t > .84 else 1
        return a*b*(1-taper*smooth(clamp((t-.3)/.7)))
    ts = [t0+(t1-t0)*k/n for k in range(n+1)]
    side = [(t, prof(t)*w*(.5+asym)) for t in ts] + [(t, -prof(t)*w*(.5-asym)) for t in reversed(ts)]
    return 'M' + 'L'.join(f'{bx+ux*L*t+nx*o:.1f} {by+uy*L*t+ny*o:.1f}' for t, o in side) + 'Z'

def feather(bx, by, ang, L, w, base, bands=(), shaft='#e3e9f2', edge='#0b0d14', eo=.5, asym=.08, barb=None, taper=0.):
    """A flight feather: vane, colour bands across it, barbs, a dark edge where it overlaps its neighbour, and the shaft."""
    ux, uy = D(ang); nx, ny = -uy, ux
    s = f'<path d="{vane(bx, by, ang, L, w, asym=asym, taper=taper)}" fill="{base}" stroke="{edge}" stroke-opacity="{eo}" stroke-width=".14"/>'
    for t0, t1, c, o in bands:
        s += f'<path d="{vane(bx, by, ang, L, w, t0, t1, n=5, asym=asym, taper=taper)}" fill="{c}" fill-opacity="{o}"/>'
    if barb:
        b = ''
        for k in range(7):
            t = .2+.1*k
            for sgn in (1, -1):
                b += f'M{bx+ux*L*t:.1f} {by+uy*L*t:.1f}l{(ux*.7+nx*sgn*.6)*w*.6:.1f} {(uy*.7+ny*sgn*.6)*w*.6:.1f}'
        s += f'<path d="{b}" fill="none" stroke="{barb}" stroke-opacity=".16" stroke-width=".1"/>'
    s += f'<path d="M{bx+ux*L*.04:.1f} {by+uy*L*.04:.1f}L{bx+ux*L*.96:.1f} {by+uy*L*.96:.1f}" stroke="{shaft}" stroke-opacity=".55" stroke-width=".13" stroke-linecap="round"/>'
    return s

def leaf(bx, by, ang, L, w, f='.2f'):
    """A small contour feather: (outline, the arc of its free tip)."""
    ux, uy = D(ang); nx, ny = -uy, ux; h = w/2
    p = lambda t, o: f'{bx+ux*L*t+nx*o:{f}} {by+uy*L*t+ny*o:{f}}'
    return (f'M{p(0, -h*.7)}C{p(.6, -h*1.1)} {p(1, -h*.75)} {p(1, 0)}C{p(1, h*.75)} {p(.6, h*1.1)} {p(0, h*.7)}Z',
            f'M{p(.45, -h*.98)}C{p(.8, -h)} {p(1, -h*.65)} {p(1, 0)}C{p(1, h*.65)} {p(.8, h)} {p(.45, h*.98)}',
            f'M{p(.15, 0)}L{p(.8, 0)}')

def row(items, edge='#0b0d14', eo=.38, lw=.13, shaft=None, so=.22):
    """One overlapping row of small feathers. items: (x, y, angle, length, width, colour)."""
    fills = {}; arcs = ''; sh = ''
    for bx, by, ang, L, w, col in items:
        o, a, m = leaf(bx, by, ang, L, w)
        fills.setdefault(col, []).append(o); arcs += a; sh += m
    s = ''.join(f'<path d="{"".join(v)}" fill="{c}"/>' for c, v in fills.items())
    if arcs: s += f'<path d="{arcs}" fill="none" stroke="{edge}" stroke-opacity="{eo}" stroke-width="{lw}" stroke-linecap="round"/>'
    if shaft and sh: s += f'<path d="{sh}" fill="none" stroke="{shaft}" stroke-opacity="{so}" stroke-width=".09" stroke-linecap="round"/>'
    return s

def plumage(d, flow, size, pal, step=1., eo=.34, shaft='#e8eef6', key=lambda x, y: x, far=False):
    """Cover a shape in overlapping rows of contour feathers, laid from the tail end forwards so each row overlaps the last."""
    poly = flatten(d); xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    pts = []
    x = min(xs)
    while x < max(xs):
        y = min(ys)+R.uniform(0, step)
        while y < max(ys):
            px, py = x+R.uniform(-.3, .3)*step, y+R.uniform(-.25, .25)*step
            if inside(poly, px, py): pts.append((px, py))
            y += step*.8
        x += step*.72
    pts.sort(key=lambda p: key(*p))
    out = ''; n = max(1, len(pts)//max(1, int((max(xs)-min(xs))/(step*.72))))
    for i in range(0, len(pts), n):
        items = []
        for px, py in pts[i:i+n]:
            L, w = size(px, py)
            items.append((px, py, flow(px, py)+R.gauss(0, 5), L*R.uniform(.85, 1.15), w*R.uniform(.85, 1.1), shade(R.choice(pal(px, py)), far)))
        out += row(items, eo=eo, shaft=shaft)
    return out

def sausage(p, r, q, s, n=9):
    """Hull of two circles, as a polygon path: a jointed segment with round ends, so it can turn about either end."""
    a = math.atan2(q[1]-p[1], q[0]-p[0]); b = math.asin(clamp((r-s)/math.hypot(q[0]-p[0], q[1]-p[1]), -1, 1))
    pts = []
    for k in range(n+1):
        t = a+math.pi/2+b+(math.pi-2*b)*k/n
        pts.append((p[0]+r*math.cos(t), p[1]+r*math.sin(t)))
    for k in range(n+1):
        t = a-math.pi/2-b+(math.pi+2*b)*k/n
        pts.append((q[0]+s*math.cos(t), q[1]+s*math.sin(t)))
    return 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + 'Z'

# ---------- palettes ----------
BACK = ['#8d9cb2', '#9dabbf', '#7f8fa6', '#a9b6c8']
FLANKP = ['#8695aa', '#7a889e', '#94a2b6']
BELLYP = ['#6f7d93', '#657288', '#7b899e', '#5c687d']
BREAST = ['#676b8a', '#6f6a94', '#5d6880', '#77739c']
RUMP = ['#dde5ee', '#f2f5f9', '#c6d0dc', '#ffffff']
HEADC = ['#465165', '#536075', '#3b4556', '#5d6a80']
GREEN = ['#1f6f62', '#27836f', '#1a5552', '#2c4a58', '#35a085']
PURPLE = ['#5c4382', '#74539c', '#463865', '#8a66b0', '#514670']
WINGC = ['#a3b1c4', '#b2bfcf', '#95a4b9', '#bcc8d6']
LINING = ['#aeb8c6', '#bcc5d1', '#a0abba', '#c9d1db']
CORAL = ['#d9533f', '#e8705a', '#b83e31', '#f08a72']

# ---------- shapes (flight pose) ----------
HIP = (31., 34.5)
BODY = "M22.3 29.3 C24.5 27.7 28 26.2 32 25.4 C36 24.8 39.6 25 42 26 C44.2 27 45.2 29 44.8 31.4 C44.4 34.2 42.2 36.5 38.8 37.3 C35 38 31 37.3 28 35.9 C25.6 34.7 23.4 33.5 22.3 32.6Z"
P1, P2, P3 = (41.6, 29.8), (44.9, 28.6), (47., 28.1)
NECK1 = sausage(P1, 4.15, P2, 2.9)
NECK2 = sausage(P2, 2.9, P3, 2.5)
HEADP = "M45.1 28.5 C44.8 26.3 46.3 24.85 48.2 24.85 C49.8 24.85 50.9 25.8 51.2 27.2 L51.3 28.9 C50.9 30.1 49.7 30.85 48.1 30.85 C46.5 30.85 45.3 30 45.1 28.5Z"
SH = (36.5, 28.5)        # shoulder: the wing root line is y = 28.5
WR = (40.3, 18.5)         # wrist, with the wing held straight up
TB = (24.6, 30.9)        # tail base
ANK, FOOT = (30.4, 38.7), (30.9, 42.8)
GROUND = 44.             # y of the sole in leg space

def body_pal(x, y):
    y = jit(y, .7); x = jit(x, .7)
    if x < 28.2 and y < 29.6 and x > 23.5: return RUMP
    if x > 41: return BREAST if y > 29 else BACK[:3]+BREAST[:1]
    if y < 29: return BACK
    if y < 33.6: return FLANKP
    return BELLYP
def body_flow(x, y): return 180-(y-31)*2.2+(8 if x < 27 else 0)*(1 if y > 31 else -1)
def body_size(x, y): return (2.3, 1.35) if x < 40 else (1.7, 1.1)

def neck_pal(x, y):
    """Iridescent neck: green above and behind, purple low on the throat and towards the breast, dark blue-grey base."""
    d = math.hypot(x-P1[0], y-P1[1]); y = jit(y, .7)
    if d < 2.6 and y > 29.5: return BREAST+PURPLE[:2]
    if y > 29.6+(x-44)*.3: return PURPLE
    return GREEN
def neck_flow(x, y): return 180-(y-28.8)*6

def head_pal(x, y):
    return HEADC if jit(y, .5) < 28.6 else HEADC[:3]+['#3a4354']
def head_flow(x, y): return math.degrees(math.atan2(y-28.3, x-51.5))

def body(far=False):
    return f'''<path d="{BODY}" fill="url(#pigeon-body)"/>
  <g clip-path="url(#pigeon-bclip)">
    <ellipse cx="33" cy="36.6" rx="10" ry="2.4" fill="#262b3f" opacity=".6" filter="url(#pigeon-soft)"/>
    <ellipse cx="26" cy="28.2" rx="2" ry="1" fill="#f4f7fb" opacity=".8" filter="url(#pigeon-soft)"/>
    <ellipse cx="42" cy="32.6" rx="3" ry="3.6" fill="#5b4f86" opacity=".5" filter="url(#pigeon-soft)"/>
  </g>
  <g clip-path="url(#pigeon-bclip)">{plumage(BODY, body_flow, body_size, body_pal, step=1.05, eo=.15, shaft=None)}</g>
  {fur(BODY, 2100, body_flow, lambda x, y: (.9, 2.1), body_pal, widths=(.14, .22), opacity=.5, curl=.2)}
  {fur("M23 29 C25 27.6 28 26.4 32 25.6 C36 25 39.6 25.2 42 26.2 L42 27.2 C39 26.2 35 26.2 32 26.8 C28 27.6 25 28.8 23.4 30Z", 110, lambda x, y: 176, lambda x, y: (1., 2.), lambda x, y: [RIM, '#aebbd8'], widths=(.14, .2), opacity=.5)}'''

def flank():
    """Feathers of the flank and thigh, laid over the top of the near leg so the feathered shank comes out of the body."""
    d = "M26.4 32.4 C28.6 31.4 32.4 31.6 34.6 32.8 C35.2 34.6 34.6 36.4 33.2 37.5 C31 37.5 28.4 36.6 26.6 35.2Z"
    return plumage(d, lambda x, y: 168-(y-33)*5, lambda x, y: (2., 1.5), lambda x, y: FLANKP if y < 34.4 else BELLYP, step=.95, eo=.15, shaft=None) + \
           fur(d, 240, lambda x, y: 165, lambda x, y: (.9, 1.8), lambda x, y: FLANKP+BELLYP, widths=(.14, .2), opacity=.5)

def mantle():
    """Scapulars and mantle, laid over the root of the near wing."""
    d = "M28.6 26.9 C31 25.9 34 25.1 37.6 25 C40 25.1 41.6 25.8 42.6 26.8 C42.4 28 41.4 28.9 40 29.3 C38 28.2 35 27.7 32 27.9 C30.6 28 29.4 28 28.6 27.8Z"
    return plumage(d, lambda x, y: 177+(y-27)*3, lambda x, y: (2.2, 1.4), lambda x, y: BACK if x < 40.4 else BACK[:2]+GREEN[2:4], step=1.05, eo=.2, shaft=None) + \
           fur(d, 150, lambda x, y: 178, lambda x, y: (1., 2.), lambda x, y: BACK, widths=(.14, .2), opacity=.45) + \
           fur("M28 27 C31 25.8 35 25.2 38 25.2 L41.6 26 L41.4 26.8 C38 26 34 26.2 31 26.9 L28.4 27.8Z", 46, lambda x, y: 177, lambda x, y: (1., 2.), lambda x, y: [RIM, '#b4c2de'], widths=(.14, .2), opacity=.55)

# ---------- wing ----------
PR_ANG = [-170, -163, -156, -149, -142, -135, -129, -123, -118, -114]   # primaries 1..10 with the hand spread
PR_LEN = [9.6, 10.4, 11.3, 12.3, 13.5, 14.8, 16.1, 17.2, 17.8, 17.]     # longest near the tip: a pointed, swept hand
def pr_base(i): return WR[0]-.5*i/9, WR[1]-2.6*i/9
def pr_fold(i): return (PR_ANG[9]-PR_ANG[i])*.93     # turn that lays primary i under the outermost one

def wing(upper, far=False):
    """The whole wing, held straight up from the shoulder. upper=True paints the upper surface, else the lining."""
    c = lambda col: shade(col, far)
    if upper:
        pbase, pbands = c('#667387'), [(.35, 1, c('#2b303b'), .6), (.7, 1, c('#12141a'), .7)]
        sbase = c('#9aa8bb'); pal = shl(WINGC, far); pcov = shl(['#7b899d', '#8795a8', '#6f7d92'], far); shaft = c('#dfe6f0'); barb = c('#c9d4e2')
    else:
        pbase, pbands = c('#929dad'), [(.6, 1, c('#5b6575'), .55), (.86, 1, c('#3d4553'), .6)]
        sbase = c('#a3adbb'); pal = shl(LINING, far); pcov = shl(['#b4bdca', '#c2cad5', '#a8b2c0'], far); shaft = c('#f4f7fb'); barb = c('#8d98a8')
    black = c('#101218')
    bulge = lambda u: .55*math.sin(math.pi*u)       # the leading edge bows forward between shoulder and wrist
    # hand: ten tapering primaries, each its own fan blade about the wrist
    prim = []
    for i in range(10):
        bx, by = pr_base(i)
        prim.append(f'<g class="pigeon-p{i}">' + feather(bx, by, PR_ANG[i], PR_LEN[i], 2.7 if i < 7 else 2.3, pbase, pbands, shaft=shaft, barb=barb, asym=.16, taper=.5 if i > 4 else .38) + '</g>')
    prim = prim[::-1] if upper else prim         # seen from above each primary lies over the next one out
    pc = [(*pr_base(i), PR_ANG[i]+R.gauss(0, 1.5), 5.-.1*i, 1.8, R.choice(pcov)) for i in range(10)]
    pc2 = [(pr_base(i)[0]+.2, pr_base(i)[1], PR_ANG[i]+R.gauss(0, 2), 2.7, 1.5, R.choice(pal if not upper else pcov)) for i in range(10)]
    alula = ''.join(feather(41.-.15*k, 18.2-.5*k, -108-4*k, 4.6-.9*k, 1.3, c('#4b5567' if upper else '#9aa5b4'), [(.5, 1, c('#1c1f28'), .5)] if upper else [], shaft=shaft, taper=.4) for k in range(3))
    hedge = f'<path d="M41.3 18.6 C41.2 17 40.6 15.6 39.8 14.6" fill="none" stroke="{c("#6a778b" if upper else "#a3adbb")}" stroke-width=".7" stroke-linecap="round"/>'
    hand = f'<g class="pigeon-hand">{"".join(prim)}{row(pc, eo=.42, shaft=shaft)}{row(pc2, eo=.36, shaft=shaft)}{hedge}{alula}</g>'
    # arm: secondaries with rounded ends, tertials running into the body, then rows of coverts shingled forwards
    sec = []
    def flight(bx, by, a, L, k_bar):
        bands = []
        if upper and k_bar > 0:
            dt = R.uniform(-.03, .03)
            bands = [(.6+dt, .84+dt, black, k_bar), (.9, 1, c('#5d6879'), .6)]
        elif upper: bands = [(.86, 1, c('#566173'), .6)]
        else: bands = [(.78, 1, c('#6c7685'), .5)]
        return feather(bx, by, a, L, 2.4, sbase, bands, shaft=shaft, barb=barb, asym=.1, taper=.12)
    for j in range(10):
        u = j/9
        sec.append(flight(39.7-2.6*u, 19.2+8.4*u, -164-28*u, 9.9-1.*u, 0 if j < 1 else .25 if j < 2 else .6 if j < 3 else .92))
    for k, (a, L) in enumerate(((-190, 8.4), (-195, 7.6), (-200, 6.6))):      # tertials
        sec.append(flight(37.-.1*k, 27.3+.3*k, a, L, .92 if k < 2 else .5))
    sec = sec if upper else sec[::-1]
    panel = f'<path d="M38.4 29 C39.3 25 40.8 21.6 41.3 18.3 C41.3 17 40.6 15.9 39.6 15.5 C37.4 16.6 35 18.4 33.8 20 C32.8 23 32.2 26 32 29 C34 30 36.6 30 38.4 29Z" fill="{c("#9aa8bb" if upper else "#aeb8c6")}"/>'
    def cov(n, x0, y0, x1, y1, a0, a1, L, w, cols):
        it = []
        for k in range(n):
            u = k/(n-1)
            it.append((x0+(x1-x0)*u+bulge(u)+R.uniform(-.1, .1), y0+(y1-y0)*u, a0+(a1-a0)*u+R.gauss(0, 1.5), L*R.uniform(.93, 1.07), w, R.choice(cols)))
        return it
    gc = cov(12, 39.5, 19., 37., 28.6, -166, -200, 5.2, 2., pal)
    rows = row(gc, eo=.42, shaft=shaft)
    if upper:   # the front bar: a dark band across the end of each inner greater covert
        for k, (x, y, a, L, w, _) in enumerate(gc):
            if k >= 3:
                dt = R.uniform(-.04, .04)
                rows += f'<path d="{vane(x, y, a, L, w*.95, .52+dt, .9+dt, n=5, asym=0)}" fill="{black}" fill-opacity="{.3 if k == 3 else .65 if k == 4 else .92}"/>'
        rows += '<path d="' + ''.join(f'M{x+D(a)[0]*L*.5:.1f} {y+D(a)[1]*L*.5:.1f}L{x+D(a)[0]*L*.95:.1f} {y+D(a)[1]*L*.95:.1f}' for x, y, a, L, w, _ in gc[3:]) + f'" stroke="{shaft}" stroke-opacity=".3" stroke-width=".1"/>'
    rows += row(cov(13, 40.2, 18.8, 37.6, 28.7, -164, -196, 3.3, 1.7, pal), eo=.34, shaft=shaft)
    rows += row(cov(14, 40.7, 18.6, 38., 28.8, -160, -192, 2.4, 1.5, pal), eo=.32, shaft=shaft)
    rows += row(cov(16, 41., 18.4, 38.4, 28.9, -155, -188, 1.6, 1.2, pal[:3]), eo=.28)
    lead = f'<path d="M38.6 29 C39.4 25.2 40.9 21.6 41.35 18.3" fill="none" stroke="{c("#6a778b" if upper else "#a3adbb")}" stroke-width=".6" stroke-linecap="round"/>'
    if not far and not upper: lead += f'<path d="M38.8 28.4 C39.6 25 41 21.6 41.45 18.5" fill="none" stroke="{RIM}" stroke-opacity=".35" stroke-width=".2" stroke-linecap="round"/>'
    root = ''
    if not upper:   # axillaries: where the lining runs into the flank
        root = row(cov(9, 38., 27.6, 31.6, 28.2, -180, -200, 2.8, 1.8, shl(LINING[:3]+FLANKP[:1], far)), eo=.28)
    return hand + ''.join(sec) + panel + rows + root + lead

def wings(far=False):
    up, dn = wing(far, far), wing(not far, far)
    # near side: under surface shows when the wing is raised, upper surface otherwise. Far side: the reverse.
    return f'''<g class="pigeon-wd">{dn}</g>
  <g class="pigeon-wu">{up}</g>'''

# ---------- tail ----------
NT = 8
def tail():
    out = ''
    for k in list(range(NT)):
        w = 2.5
        out += f'<g class="pigeon-t{k}">' + feather(TB[0], TB[1], 180, 13.6-abs(k-3.5)*.25, w, '#77869c',
                    [(.3, .7, '#6b7a90', .6), (.72, .93, '#12141a', .93), (.93, 1, '#8693a6', .9)], shaft='#cfd8e4', barb='#aab6c6', asym=.1) + '</g>'
    return out

# ---------- legs ----------
def leg(far=False):
    c = lambda col: shade(col, far)
    tib = "M29.5 33.4 C28.9 35.4 29.2 37.6 29.7 39 L31.1 39 C32 37.4 32.7 35.6 32.7 33.6Z"
    tars = "M29.85 38.3 C29.8 39.8 30.05 41.4 30.3 42.7 L31.45 42.7 C31.35 41.2 31.15 39.8 30.95 38.3Z"
    scutes = ''.join(f'M{29.95+.1*k:.2f} {39.3+.55*k:.2f}l1.05 -.05' for k in range(6))
    def toe(pts, claw, w=.62):
        (x0, y0), (x1, y1), (x2, y2) = pts
        s = f'<path d="M{x0} {y0}Q{x1} {y1} {x2} {y2}" fill="none" stroke="{c("#b83e31")}" stroke-width="{w+.22}" stroke-linecap="round"/>'
        s += f'<path d="M{x0} {y0}Q{x1} {y1} {x2} {y2}" fill="none" stroke="{c("#de5a45")}" stroke-width="{w}" stroke-linecap="round"/>'
        s += f'<path d="M{x0+.3} {y0-.12}Q{x1} {y1-.2} {x2-.2} {y2-.14}" fill="none" stroke="{c("#f39a84")}" stroke-opacity=".8" stroke-width=".16" stroke-linecap="round"/>'
        for t in (.38, .68):   # the joints of the toe: a pad below, a crease above
            px = (1-t)**2*x0+2*t*(1-t)*x1+t*t*x2; py = (1-t)**2*y0+2*t*(1-t)*y1+t*t*y2
            s += f'<ellipse cx="{px:.2f}" cy="{py+.22:.2f}" rx=".34" ry=".22" fill="{c("#c4473a")}"/>'
        cx, cy = claw
        s += f'<path d="M{x2-.05} {y2-.28}Q{cx-.1} {cy-.5} {cx} {cy}Q{cx-.5} {cy-.12} {x2-.1} {y2+.22}Z" fill="{c("#1b1820")}"/>'
        return s
    toes = toe(((30.8, 42.7), (32.4, 42.3), (34., 42.5)), (34.9, 42.95), .5) \
         + toe(((31., 42.9), (30.2, 43.), (29., 43.5)), (28.2, 43.95), .5) \
         + toe(((30.9, 42.9), (33., 42.9), (35.2, 43.4)), (36.2, 43.95)) \
         + toe(((30.9, 43.05), (32.2, 43.5), (33.5, 43.72)), (34.3, 44.))
    return f'''<g class="pigeon-unp"><g class="pigeon-hip">
      <path d="{tib}" fill="{c('#77859a')}"/>
      <g class="pigeon-ank">
        <path d="{tars}" fill="{c('#d9533f')}" stroke="{c('#9c332a')}" stroke-width=".16"/>
        <path d="M30.1 38.6 C30.1 40 30.3 41.4 30.55 42.5" fill="none" stroke="{c('#f39a84')}" stroke-opacity=".8" stroke-width=".22" stroke-linecap="round"/>
        <path d="{scutes}" fill="none" stroke="{c('#8e2c24')}" stroke-opacity=".75" stroke-width=".11"/>
        <g class="pigeon-foot">{toes}
          <ellipse cx="30.9" cy="42.85" rx=".78" ry=".6" fill="{c('#d9533f')}"/><path d="M30.4 42.6 q.5 -.3 1 0" fill="none" stroke="{c('#8e2c24')}" stroke-opacity=".7" stroke-width=".11"/>
        </g>
      </g>
      <ellipse cx="30.4" cy="38.7" rx=".86" ry=".7" fill="{c('#c94b3a')}"/>
      {plumage(tib, lambda x, y: 96, lambda x, y: (1.5, 1.1), lambda x, y: BELLYP, step=.8, far=far)}
      {fur(tib, 50, lambda x, y: 95, lambda x, y: (.8, 1.5), lambda x, y: shl(BELLYP, far), widths=(.14, .2), opacity=.6)}
    </g></g>'''

# ---------- neck and head ----------
def neck_part(d, n, lo):
    """Neck feathers as fine strokes over a soft green-to-purple sheen; two brighter layers shimmer on top."""
    def pal(x, y):
        v = jit(y-(29.5+(x-44)*.3), 1.3); dd = math.hypot(x-P1[0], y-P1[1])
        if lo and dd < 3.2 and x < 42.6+R.gauss(0, .8): return BREAST+BACK[2:3] if y > 29 else BACK[:3]+GREEN[2:4]
        return PURPLE if v > .5 else GREEN if v < -.5 else GREEN[:3]+PURPLE[:3]+['#3d5f78']
    hi = lambda cols: (lambda x, y: cols)
    irg = fur(d, n, neck_flow, lambda x, y: (.5, 1.1), lambda x, y: ['#62e6b8', '#49cfa3', '#8ff5d2'] if jit(y, 1) < 29.8+(x-44)*.3 else ['#49cfa3', '#5fa8d8'], widths=(.1, .16), opacity=.6, curl=.2)
    irp = fur(d, n, neck_flow, lambda x, y: (.5, 1.1), lambda x, y: ['#c690ee', '#a877e0', '#e0b8fa'] if jit(y, 1) > 29.2+(x-44)*.3 else ['#8f86e8', '#a877e0'], widths=(.1, .16), opacity=.6, curl=.2)
    return f'''<path d="{d}" fill="url(#pigeon-neckg)"/>
      {fur(d, n*5, neck_flow, lambda x, y: (.6, 1.4), pal, widths=(.12, .18, .24), opacity=.62, curl=.2)}
      <g class="pigeon-irg">{irg}</g><g class="pigeon-irp">{irp}</g>'''

def head():
    return f'''<path d="M51 28.55 L53.5 29.15 C53 29.65 52 29.75 50.9 29.55Z" fill="#23222b"/>
      <path d="M50.8 27.35 C52 27.45 53.3 27.95 54 28.65 C54.25 29 54.1 29.4 53.7 29.35 C52.8 29.1 51.8 28.9 50.9 28.75Z" fill="#33323d"/>
      <path d="M51 27.6 C52 27.75 53 28.1 53.7 28.6" fill="none" stroke="#7d8496" stroke-opacity=".8" stroke-width=".16" stroke-linecap="round"/>
      <path d="M53.3 28.75 C53.75 28.8 54.05 29.05 53.75 29.3" fill="none" stroke="#111017" stroke-width=".2" stroke-linecap="round"/>
      <path d="M50.95 28.8 L53.5 29.2" stroke="#0d0c12" stroke-width=".14"/>
      <path d="{HEADP}" fill="url(#pigeon-headg)"/>
      {plumage(HEADP, head_flow, lambda x, y: (.85, .7), head_pal, step=.6, eo=.3, shaft=None, key=lambda x, y: -math.hypot(x-51.5, y-28.3))}
      {fur(HEADP, 300, head_flow, lambda x, y: (.4, .9), head_pal, widths=(.12, .18), opacity=.6, curl=.15)}
      {fur("M45.2 27.4 C45.4 25.8 46.8 24.9 48.2 24.9 C49.6 24.9 50.6 25.6 51 26.8 L50.3 26.9 C49.9 26 49.2 25.6 48.2 25.6 C47 25.6 46.1 26.3 45.9 27.5Z", 60, head_flow, lambda x, y: (.4, .9), lambda x, y: [RIM, '#9fb0d0'], widths=(.12, .18), opacity=.6, curl=.1)}
      <path d="M50.45 26.95 C51 26.45 52 26.75 52.35 27.55 C51.9 27.95 51.1 28 50.5 27.8 C50.3 27.5 50.3 27.2 50.45 26.95Z" fill="#e9e7ec"/>
      <path d="M50.6 27.6 C51.1 27.8 51.8 27.8 52.3 27.55" fill="none" stroke="#9a96a4" stroke-width=".14"/>
      <path d="M50.7 27 C51.1 26.75 51.7 26.85 52 27.2" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width=".16" stroke-linecap="round"/>
      <circle cx="52.2" cy="28.35" r=".13" fill="#0d0c12"/>
      <ellipse cx="48.95" cy="27.4" rx=".95" ry=".92" fill="#6d7587"/>
      <ellipse cx="48.95" cy="27.4" rx=".86" ry=".82" fill="#2a2630"/>
      <g class="pigeon-blink">
        <circle cx="48.95" cy="27.4" r=".76" fill="#f0642a"/>
        <path d="M48.19 27.4 A.76 .76 0 0 1 49.71 27.4Z" fill="#b93a1c" opacity=".55"/>
        <circle cx="48.95" cy="27.4" r=".48" fill="none" stroke="#ffb347" stroke-opacity=".7" stroke-width=".14"/>
        <circle cx="48.98" cy="27.4" r=".36" fill="#0c0a10"/>
        <circle cx="48.72" cy="27.15" r=".17" fill="#fff"/>
      </g>'''

# ---------- the rig: every joint's value at rest, through a wingbeat, and through the take-off ----------
ZR, ZF, AR, TX = 1.3, 1.12, -32., 1.5                    # resting zoom and body angle; the bird sits a little right of the hip
TYR = 57-HIP[1]-ZR*(GROUND-HIP[1])             # how far the hip drops to put the feet on the ground
REST = dict(tx=TX, ty=TYR, a=AR, z=ZR, n1=-26., n2=-22., hd=0., tail=4., fan=.22, s=-.6, lf=.22, pb=2., sx=1.3, wk=1., wx=-1.6, wy=-1.6,
            phi=0., fold=.93, nx=0., fs=1., slx=1., sly=1., unp=-AR, hip=0., ank=0., foot=0., shk=1., sho=.42, man=1., fw=0.)

def _tip(phi):
    """Where the tip of the longest primary lies (body space) with the wing folded and the hand turned by phi."""
    i = 8; bx, by = pr_base(i); ux, uy = D(PR_ANG[i]); x, y = bx+ux*PR_LEN[i], by+uy*PR_LEN[i]
    for (ox, oy), a in ((WR, pr_fold(i)*REST['fold']), (WR, phi)):
        cs, sn = D(a); x, y = ox+(x-ox)*cs-(y-oy)*sn, oy+(x-ox)*sn+(y-oy)*cs
    xm, ym = x-SH[0], SH[1]-y; b = math.radians(REST['pb'])
    return (SH[0]+REST['wx']+xm*REST['sx']*math.cos(b)+ym*REST['lf'], SH[1]+REST['wy']+xm*REST['sx']*math.sin(b)+ym*-REST['s'])
REST['phi'] = min((k/2. for k in range(-260, -100)), key=lambda a: abs(_tip(a)[1]-29.9))   # wingtips lie along the top of the tail

def fly(t):
    t %= 1
    s = .05+.9*math.cos(math.pi*t/.46) if t < .46 else .05-.9*math.cos(math.pi*(t-.46)/.54)
    c = math.cos(2*math.pi*(t-.06))
    return dict(tx=TX, ty=4.2+1.4*c, a=-5+2.2*math.cos(2*math.pi*(t-.14)), z=ZF, n1=12+1.6*c, n2=5., hd=0., nx=1.3, fs=.6, slx=1.07, sly=.94,
                tail=-1+4*math.cos(2*math.pi*(t-.2)), fan=1., s=s, sx=1.15, wk=1.05, wx=0., wy=0.,
                lf=keys(t, [(0, -.22), (.2, .42), (.46, .3), (.72, -.45), (1, -.22)]), pb=keys(t, [(0, -4), (.23, 3), (.46, 0), (.72, -3), (1, -4)]),
                phi=keys(t, [(0, -8), (.1, 0), (.46, 4), (.6, -20), (.76, -32), (.9, -18), (1, -8)]),
                fold=keys(t, [(0, .12), (.12, 0), (.46, 0), (.62, .28), (.78, .38), (.92, .2), (1, .12)]),
                unp=0., hip=76., ank=24., foot=90., fw=1., shk=.62-.03*c, sho=.32-.02*c, man=1. if s < 0 else 0.)
F0 = fly(0)

L1 = math.hypot(ANK[0]-HIP[0], ANK[1]-HIP[1]); L2 = math.hypot(FOOT[0]-ANK[0], FOOT[1]-ANK[1])
A1 = math.atan2(ANK[1]-HIP[1], ANK[0]-HIP[0]); A2 = math.atan2(FOOT[1]-ANK[1], FOOT[0]-ANK[0])
def leg_ik(vx, vy):
    """Hip, ankle and foot turns that put the foot joint at (vx, vy) from the hip, keeping the toes flat. Returns reach too."""
    d = math.hypot(vx, vy); ok = d <= L1+L2-.02; d = min(d, L1+L2-.02)
    base = math.atan2(vy, vx)
    a1 = base+math.acos(clamp((L1*L1+d*d-L2*L2)/(2*L1*d), -1, 1))
    ax, ay = L1*math.cos(a1), L1*math.sin(a1)
    a2 = math.atan2(d*math.sin(base)-ay, d*math.cos(base)-ax)
    hip = math.degrees(a1-A1); ank = math.degrees(a2-A2)-hip
    return hip, ank, -(hip+ank), ok

def rise_body(u):
    crouch = 2.1*smooth(seg(u, 0, .2))*(1-smooth(seg(u, .2, .3)))
    return dict(tx=TX, ty=TYR+crouch+(F0['ty']-TYR)*smooth(seg(u, .2, .97)),
                a=keys(u, [(0, AR), (.2, AR+5), (.46, AR-14), (1, F0['a'])]), z=ZR+(ZF-ZR)*smooth(seg(u, .12, .5)))
U_OFF = next(k/400 for k in range(401) if not leg_ik(*(lambda b: ((ZR*(FOOT[0]-HIP[0]))/b['z'], (ZR*(FOOT[1]-HIP[1])-(b['ty']-TYR))/b['z']))(rise_body(k/400)))[3])

def rise(u):
    if u <= 0: return dict(REST)
    if u >= 1: return dict(F0)
    p = rise_body(u)
    # wings: lift off the back and open (.2-.42), one full downstroke as the legs push off (.42-.7), upstroke into the loop
    if u < .42: s = keys(u, [(0, -.6), (.2, -.6), (.42, .95)])
    elif u < .7: s = .05+.9*math.cos(math.pi*(u-.42)/.28)
    else: s = .05-.9*math.cos(math.pi*(u-.7)/.3)
    p.update(s=s, sx=keys(u, [(.18, 1.3), (.36, 1.15)]), wk=keys(u, [(.18, 1), (.36, 1.05)]), wx=keys(u, [(.18, -1.6), (.36, 0)]), wy=keys(u, [(.18, -1.6), (.36, 0)]),
             lf=keys(u, [(0, .22), (.2, .22), (.3, .3), (.42, .1), (.56, .5), (.7, .3), (.86, -.5), (1, -.22)]), pb=keys(u, [(0, 2), (.2, 2), (.42, -4), (.56, 3), (.7, 0), (.86, -3), (1, -4)]),
             nx=keys(u, [(.4, 0), (1, 1.3)]), fs=keys(u, [(.5, 1), (.92, .6)]), slx=keys(u, [(.3, 1), (1, 1.07)]), sly=keys(u, [(.3, 1), (1, .94)]),
             phi=keys(u, [(0, REST['phi']), (.22, REST['phi']), (.42, -4), (.7, 4), (.78, -20), (.87, -32), (.95, -18), (1, -8)]),
             fold=keys(u, [(0, .93), (.24, .93), (.42, .08), (.5, 0), (.7, 0), (.79, .28), (.88, .38), (.96, .2), (1, .12)]),
             n1=keys(u, [(0, -26), (.2, -14), (.45, -20), (1, F0['n1'])]), n2=keys(u, [(0, -22), (.2, -12), (.45, -16), (1, F0['n2'])]), hd=0., fw=smooth(seg(u, .2, .3)),
             tail=keys(u, [(0, 4), (.2, -2), (.48, -13), (.75, 2), (1, F0['tail'])]), fan=keys(u, [(.2, .22), (.42, 1.15), (.7, 1)]),
             shk=keys(u, [(.2, 1), (1, F0['shk'])]), sho=keys(u, [(.2, .42), (1, F0['sho'])]), man=1. if s < 0 else 0.)
    # legs: planted (solved) until they are fully stretched, then they trail and tuck
    hip, ank, foot, ok = leg_ik((ZR*(FOOT[0]-HIP[0]))/p['z'], (ZR*(FOOT[1]-HIP[1])-(p['ty']-TYR))/p['z'])
    w = smooth(seg(u, U_OFF, .93))
    p.update(unp=-p['a']*(1-w), hip=hip+(F0['hip']-hip)*w, ank=ank+(F0['ank']-ank)*w, foot=foot+(F0['foot']-foot)*smooth(seg(u, U_OFF, .8)))
    return p

KMIN = .45
def wing_css(p, top):
    """The wing as a matrix about the shoulder: the chord (pitched by pb), and the span pointing at the tip (lf forward,
    s up). Both painted surfaces always share this one outline. The wing is never squashed thinner than KMIN: as s
    passes zero it steps from the foreshortened pose above the shoulder to the one below. The top layer (the surface
    seen with the wing raised) fades out over the other before that step, so the step is between like-painted poses."""
    e = max(p['s'], KMIN) if p['s'] >= 0 else min(p['s'], -KMIN); b = math.radians(p['pb'])
    near = 1+.18*(1-min(1, abs(p['s'])))          # a wing coming towards the viewer looks a little broader
    m = f"transform: matrix({near*p['sx']*math.cos(b):.3f}, {near*p['sx']*math.sin(b):.3f}, {-p['wk']*p['lf']:.3f}, {p['wk']*e:.3f}, {p['wx']:.2f}, {p['wy']:.2f})"
    return m + (f"; opacity: {smooth(seg(p['s'], KMIN+.02, .9)):.2f}" if top else '')

# how each animated part turns its values into CSS
head_turn = lambda p: p['hd']-p['a']-p['n1']-p['n2']-p.get('extra', 0)
PARTS = {
  'pose':  (HIP, lambda p: f"transform: translate({p['tx']:.2f}px, {p['ty']:.2f}px) rotate({p['a']:.1f}deg) scale({p['z']:.3f})"),
  'neck1': (P1, lambda p: f"transform: rotate({p['n1']:.1f}deg)"),
  'neck2': (P2, lambda p: f"transform: translate({p['nx']:.2f}px, 0px) rotate({p['n2']:.1f}deg)"),
  'slim':  ((33., 30.5), lambda p: f"transform: scale({p['slx']:.3f}, {p['sly']:.3f})"),
  'head':  (P3, lambda p: f"transform: translate({p['nx']*.7:.2f}px, 0px) rotate({head_turn(p):.1f}deg)"),
  'tail':  (TB, lambda p: f"transform: rotate({p['tail']:.1f}deg)"),
  'wu':    (SH, lambda p: wing_css(p, True)),
  'wd':    (SH, lambda p: wing_css(p, False)),
  'hand':  (WR, lambda p: f"transform: rotate({p['phi']:.1f}deg)"),
  'unp':   (HIP, lambda p: f"transform: rotate({p['unp']:.1f}deg)"),
  'hip':   (HIP, lambda p: f"transform: rotate({p['hip']:.1f}deg)"),
  'ank':   (ANK, lambda p: f"transform: rotate({p['ank']:.1f}deg)"),
  'foot':  (FOOT, lambda p: f"transform: rotate({p['foot']:.1f}deg) scale({p['fs']:.2f})"),
  'shadow': ((32., 57.6), lambda p: f"transform: scale({p['shk']:.3f}); opacity: {p['sho']:.3f}"),
  'mantle': (SH, lambda p: f"opacity: {p['man']:.0f}"),
  'farw': (SH, lambda p: f"opacity: {p['fw']:.2f}"),
}
for i in range(10): PARTS[f'p{i}'] = (WR, (lambda i: lambda p: f"transform: rotate({pr_fold(i)*p['fold']:.1f}deg)")(i))
for k in range(NT): PARTS[f't{k}'] = (TB, (lambda k: lambda p: f"transform: rotate({(3.5-k)*4.6*p['fan']:.1f}deg)")(k))

def frames(name, pts):
    """@keyframes from (time 0..1, declarations) samples, dropping samples that repeat their neighbours."""
    n = len(pts)-1; out = []
    for k, (t, v) in enumerate(pts):
        if 0 < k < n and pts[k-1][1] == v == pts[k+1][1]: continue
        out.append(f'{100*t:.3f}% {{ {v}; }}')
    return f'@keyframes {name} {{ ' + ' '.join(out) + ' }'
def times(fn, n):
    """Evenly spaced sample times, plus a pair hugging every moment the wing crosses the shoulder line (a step)."""
    ts = [k/n for k in range(n+1)]
    for k in range(4000):
        a, b = k/4000, (k+1)/4000
        if (fn(a)['s'] >= 0) != (fn(b)['s'] >= 0):
            for _ in range(30):
                m = (a+b)/2
                if (fn(a)['s'] >= 0) != (fn(m)['s'] >= 0): b = m
                else: a = m
            ts += [a-.0004, b+.0004]
    return sorted(ts)
TF, TR = times(lambda t: fly(t), NF), times(lambda u: rise(u), NR)

css = ['.an-pigeon * { transform-box: view-box; }']
for cls, (o, fmt) in PARTS.items():
    sel = f'.an-pigeon .pigeon-{cls}'
    fl = [(t, fmt(fly(t))) for t in TF]; ri = [(u, fmt(rise(u))) for u in TR]
    assert ri[0][1] == fmt(REST) and ri[-1][1] == fl[0][1] == fl[-1][1], cls
    css.append(f'{sel} {{ transform-origin: {o[0]}px {o[1]}px; {fmt(REST)}; }}')
    if len(set(v for _, v in fl)) == 1: css.append(f'.moving {sel} {{ {fl[0][1]}; }}')
    else: css += [f'.moving {sel} {{ animation: pigeon-{cls}-f {W}s linear infinite; }}', frames(f'pigeon-{cls}-f', fl)]
    if len(set(v for _, v in ri)) > 1:
        css += [f'.rising {sel} {{ animation: pigeon-{cls}-r {RT}s linear both; }}', f'.settling {sel} {{ animation: pigeon-{cls}-r {RT}s linear both reverse; }}', frames(f'pigeon-{cls}-r', ri)]

# ---------- the idle loop (S seconds): head-bob, look up, look down, neck-puff with the iridescence flaring ----------
def idle(pc):
    """Extra neck and head turns at pc percent of the idle loop: (neck1, neck2, head tilt, puff 0..1)."""
    K = lambda ks: keys(pc, ks)
    bob = K([(0, 0), (9, 0), (11, 1), (17, 1), (20, 0), (88, 0), (90, 1), (94, 1), (97, 0), (100, 0)])
    up = K([(0, 0), (28, 0), (30.5, 1), (40, 1), (42.5, 0), (100, 0)])
    dn = K([(0, 0), (44, 0), (46.5, 1), (53, 1), (56, 0), (100, 0)])
    puff = K([(0, 0), (60, 0), (67, 1), (71, .8), (75, 1), (80, 1), (87, 0), (100, 0)])
    return 19*bob-5*up+8*dn+7*puff, 8*bob-7*up+10*dn+9*puff, -17*up+16*dn+9*puff, puff
IDLE = [0, 9, 10, 11, 14, 17, 18.5, 20, 28, 29, 30.5, 35, 40, 41, 42.5, 44, 45, 46.5, 50, 53, 54.5, 56, 60, 62, 64, 67, 69, 71, 73, 75, 80, 83, 87, 88, 89, 90, 94, 95.5, 97, 100]
def idle_frames(name, fn): return f'@keyframes {name} {{ ' + ' '.join(f'{pc}% {{ {fn(*idle(pc))}; }}' for pc in IDLE) + ' }'
css += [
  f'.an-pigeon .pigeon-neck1 {{ animation: pigeon-neck1-i {S}s linear infinite; }}', idle_frames('pigeon-neck1-i', lambda a, b, h, f: f"transform: rotate({REST['n1']+a:.1f}deg)"),
  f'.an-pigeon .pigeon-neck2 {{ animation: pigeon-neck2-i {S}s linear infinite; }}', idle_frames('pigeon-neck2-i', lambda a, b, h, f: f"transform: translate(0.00px, 0px) rotate({REST['n2']+b:.1f}deg)"),
  f'.an-pigeon .pigeon-head {{ animation: pigeon-head-i {S}s linear infinite; }}', idle_frames('pigeon-head-i', lambda a, b, h, f: f"transform: translate(0.00px, 0px) rotate({head_turn(REST)-a-b+h:.1f}deg)"),
  f'.an-pigeon .pigeon-puff1 {{ transform-origin: {P1[0]+1}px {P1[1]}px; animation: pigeon-puff1 {S}s linear infinite; }}', idle_frames('pigeon-puff1', lambda a, b, h, f: f"transform: scale({1+.16*f:.3f}, {1+.3*f:.3f})"),
  f'.an-pigeon .pigeon-puff2 {{ transform-origin: {P2[0]}px {P2[1]}px; animation: pigeon-puff2 {S}s linear infinite; }}', idle_frames('pigeon-puff2', lambda a, b, h, f: f"transform: scale({1+.1*f:.3f}, {1+.34*f:.3f})"),
  f'.an-pigeon .pigeon-irg {{ opacity: .25; animation: pigeon-irg {S}s linear infinite; }}',
  f'.an-pigeon .pigeon-irp {{ opacity: .1; animation: pigeon-irp {S}s linear infinite; }}',
  '@keyframes pigeon-irg { ' + ' '.join(f'{pc}% {{ opacity: {clamp(.25+.2*math.sin(2*math.pi*pc/25)+.75*idle(pc)[3]*(.6+.4*math.sin(2*math.pi*pc/6))):.2f}; }}' for pc in range(0, 101, 2)) + ' }',
  '@keyframes pigeon-irp { ' + ' '.join(f'{pc}% {{ opacity: {clamp(.1-.2*math.sin(2*math.pi*pc/25)+.85*idle(pc)[3]*(.6-.4*math.sin(2*math.pi*pc/6))):.2f}; }}' for pc in range(0, 101, 2)) + ' }',
  f'.moving .an-pigeon .pigeon-irg {{ animation: pigeon-irf {W}s linear infinite; }} .moving .an-pigeon .pigeon-irp {{ animation: pigeon-irf {W}s linear infinite; animation-delay: -{W/2:.3f}s; }}',
  '@keyframes pigeon-irf { 0%, 100% { opacity: .25; } 50% { opacity: .6; } }',
  '.moving .an-pigeon .pigeon-puff1, .moving .an-pigeon .pigeon-puff2, .rising .an-pigeon .pigeon-puff1, .rising .an-pigeon .pigeon-puff2, .settling .an-pigeon .pigeon-puff1, .settling .an-pigeon .pigeon-puff2 { animation: none; }',
  '.rising .an-pigeon .pigeon-irg, .rising .an-pigeon .pigeon-irp, .settling .an-pigeon .pigeon-irg, .settling .an-pigeon .pigeon-irp { animation: none; }',
  f'.an-pigeon .pigeon-breathe {{ transform-origin: {HIP[0]}px {HIP[1]}px; animation: pigeon-breathe {S/4}s ease-in-out infinite; }}',
  '.moving .an-pigeon .pigeon-breathe, .rising .an-pigeon .pigeon-breathe, .settling .an-pigeon .pigeon-breathe { animation: none; }',
  '@keyframes pigeon-breathe { 0%, 100% { transform: scale(1, 1); } 50% { transform: scale(1.012, 1.022); } }',
  f'.an-pigeon .pigeon-blink {{ transform-origin: 48.95px 27.4px; animation: pigeon-blink {S/2}s linear infinite; }}',
  '@keyframes pigeon-blink { 0%, 61%, 66%, 100% { transform: scaleY(1); } 63.5% { transform: scaleY(.08); } }',
]
CSS = '\n  '.join(css)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" class="an an-pigeon" viewBox="0 0 64 64" data-walk="{W}" data-sit="{S}" data-rise="{RT}">
<defs>
  <linearGradient id="pigeon-body" gradientUnits="userSpaceOnUse" x1="0" y1="25" x2="0" y2="38"><stop offset="0" stop-color="#95a3b7"/><stop offset=".5" stop-color="#7f8da3"/><stop offset="1" stop-color="#566277"/></linearGradient>
  <linearGradient id="pigeon-neckg" gradientUnits="userSpaceOnUse" x1="0" y1="25" x2="0" y2="34"><stop offset="0" stop-color="#1f6159"/><stop offset=".45" stop-color="#2b5060"/><stop offset=".62" stop-color="#3d4670"/><stop offset="1" stop-color="#54407a"/></linearGradient>
  <linearGradient id="pigeon-headg" gradientUnits="userSpaceOnUse" x1="0" y1="24.8" x2="0" y2="31"><stop offset="0" stop-color="#56637a"/><stop offset="1" stop-color="#343d4e"/></linearGradient>
  <filter id="pigeon-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation=".9"/></filter>
  <clipPath id="pigeon-bclip"><path d="{BODY}"/></clipPath>
</defs>
<style>
  {CSS}
</style>
<!-- An adult blue-bar rock pigeon in profile, facing right. One rig: the wrapper's class (moving, rising, settling, or none = standing) poses it. -->
<ellipse class="pigeon-shadow" cx="32" cy="57.6" rx="15" ry="1.5" fill="#000"/>
<g class="pigeon-pose">
  <g class="pigeon-breathe">
    <g class="pigeon-farw"><g transform="translate(2.6 -.6) rotate(7 36.5 28.5)">{wings(True)}</g></g>
    <g class="pigeon-tail">{tail()}</g>
  </g>
  <g transform="translate(1.7 -.3)">{leg(True)}</g>
  <g class="pigeon-breathe"><g class="pigeon-slim">{body()}</g></g>
  {leg()}
  <g class="pigeon-breathe">
    <g class="pigeon-slim">{flank()}</g>
    <g class="pigeon-neck1"><g class="pigeon-puff1">{neck_part(NECK1, 260, True)}</g>
      <g class="pigeon-neck2"><g class="pigeon-puff2">{neck_part(NECK2, 170, False)}</g>
        <g class="pigeon-head"><g transform="translate(47 28.1) scale(.86) translate(-47 -28.1)">{head()}</g></g>
      </g>
    </g>
    {wings()}
    <g class="pigeon-mantle"><g class="pigeon-slim">{mantle()}</g></g>
  </g>
</g>
</svg>
'''
(HERE / 'pigeon.svg').write_text(svg, encoding='utf-8')
print(len(svg), 'bytes; feet leave the ground at', U_OFF)
