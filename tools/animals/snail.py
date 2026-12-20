"""Paints the garden snail (Cornu aspersum): writes snail.svg next to this file. Then run tools/render_animal.py snail."""
import math, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from furlib import flatten, inside
random.seed(41)
R = random
RIM = '#cfe0ff'
W, S, RISE = 1.6, 9, 1.1          # seconds: glide loop, idle loop, extend / draw back

# ---------- colour helpers ----------
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def hx(c): return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(v)))) for v in c)
def mix(a, b, t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
NIGHT, MOON = (26, 17, 44), (207, 224, 255)
def lit(base, s):
    """Shade a colour: s<1 falls into cool night shadow, s>1 picks up moonlight."""
    c = tuple(v*min(s, 1) for v in base)
    if s < 1: c = mix(c, NIGHT, (1-s)*.45)
    else: c = mix(c, MOON, min(.75, (s-1)*1.3))
    return c

# ---------- the shell: a logarithmic spiral, seen from the right side (apex toward the viewer) ----------
C = (25.5, 40.2)       # apex
R0 = 17.6              # radius at the lip
K = 2.25               # each whorl is this much wider than the one inside it
A = math.radians(40)   # direction of the lip (down and forward)
def sp(u, f=0.0):
    """Point u turns back from the lip along the spiral, f (0..1) of the way across the whorl toward the suture."""
    r = R0*K**(-(u+f)); th = A-2*math.pi*u
    return C[0]+r*math.cos(th), C[1]+r*math.sin(th)
def poly(pts, close=False, nd=1):
    return 'M'+' L'.join(f'{x:.{nd}f} {y:.{nd}f}' for x, y in pts)+('Z' if close else '')
SHELL = poly([sp(i/90) for i in range(91)], True, 2)
SCX, SCY = 27.6, 38.2  # rough middle of the shell disc, for lighting

HONEY = [rgb(h) for h in ('#c9994c', '#d6aa5c', '#bd8a40', '#cfa154')]
CHEST = [rgb(h) for h in ('#6c3d1d', '#5a3017', '#7d4a25', '#4c2812')]
FLECK = [rgb(h) for h in ('#ecd592', '#e2c57c', '#f3e2ad')]
DARKF = [rgb(h) for h in ('#33190c', '#40210f')]
STREAKS = sorted((R.uniform(-.02, 3.4), R.uniform(.003, .008), R.uniform(.008, .02)) for _ in range(62))
def tri(v): return abs((v % 1)*2-1)*2-1
def band(f):
    """Cornu aspersum: dark chestnut spiral bands on honey ground."""
    return (.09 < f < .30) or (.40 < f < .63) or (.73 < f < .88)
def shell_col(u, f):
    f2 = f+R.gauss(0, .012)
    dark = band(f2)
    fl = any(abs(u+zz*tri(f*4.5)-uc) < hw for uc, hw, zz in STREAKS)   # zigzag pale flecks cutting the bands
    if fl: base = R.choice(FLECK) if dark else R.choice(HONEY[1:2]+FLECK[:1])
    elif dark: base = R.choice(CHEST+DARKF) if R.random() < .93 else R.choice(HONEY)
    else: base = R.choice(HONEY) if R.random() < .9 else R.choice(CHEST[:1]+CHEST[2:3])
    x, y = sp(u, f)
    rnd = .5+.5*math.sin(math.pi*min(1, f*1.15)**.8)                 # each whorl is a rounded tube
    lx, ly = (x-SCX)/14, (y-SCY)/13
    s = (.5+.5*rnd)*(.86+.42*(-.5*lx-.8*ly))
    if u < .05: s *= 1.12                                            # the shell pales toward the lip
    s = round(max(.34, min(1.3, s))*9)/9
    return hx(lit(base, s))

def shell_strokes(n):
    """Short brush strokes that run along the spiral, so the banding follows the coil."""
    groups = {}; U = 3.3; lk = math.log(K)
    for _ in range(n):
        v = R.random(); u = -math.log(1-v*(1-K**(-1.25*U)))/(1.25*lk); f = R.random()
        r = R0*K**(-(u+f))
        L = R.uniform(1.6, 4.8)*(r/13)**.75; du = min(.045, L/(2*math.pi*r))
        if u-du < -.005: u = du
        p0, pm, p1 = sp(u, f), sp(u-du/2, f+R.gauss(0, .006)), sp(u-du, f+R.gauss(0, .01))
        cx, cy = 2*pm[0]-(p0[0]+p1[0])/2, 2*pm[1]-(p0[1]+p1[1])/2
        w = .4 if r > 9 else .3 if r > 4.5 else .2
        if R.random() < .4: w = round(w*.6, 2)
        groups.setdefault((shell_col(u, f), w), []).append(f'M{p0[0]:.1f} {p0[1]:.1f}Q{cx:.1f} {cy:.1f} {p1[0]:.1f} {p1[1]:.1f}')
    return ''.join(f'<path d="{"".join(v)}" fill="none" stroke="{c}" stroke-opacity=".82" stroke-width="{w}" stroke-linecap="round"/>' for (c, w), v in groups.items())

def shell_ridges():
    """Fine growth ridges: thin lines across each whorl, crowding toward the lip, alternately dark and catching light."""
    dk, lt, u = [], [], .012
    while u < 2.7:
        lean = R.uniform(.02, .035)
        pts = [sp(u+lean*math.sin(math.pi*f)+.012*f, f) for f in (.03, .2, .4, .6, .8, .97)]
        d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'+''.join(f'L{x:.1f} {y:.1f}' for x, y in pts[1:])
        (lt if R.random() < .4 else dk).append(d)
        u += R.uniform(.006, .011)*(1+u*.5)
    return (f'<path d="{"".join(dk)}" fill="none" stroke="#2a140a" stroke-opacity=".3" stroke-width=".13"/>'
            f'<path d="{"".join(lt)}" fill="none" stroke="#f6e6bb" stroke-opacity=".2" stroke-width=".12"/>')

def spiral_path(u0, u1, f=0.0, n=60):
    return poly([sp(u0+(u1-u0)*i/n, f) for i in range(n+1)], nd=2)

def shell():
    lipc = lambda f, o=0: sp(-.006-.022*math.sin(math.pi*f**.8)-o, f)
    lip = poly([lipc(i/12) for i in range(13)], nd=2)
    lip_mid = poly([lipc(i/12) for i in range(2, 10)], nd=2)
    lip_out = poly([lipc(i/12, .012) for i in range(1, 12)], nd=2)
    lip_in = poly([lipc(i/12, -.022) for i in range(13)], nd=2)
    a, b = sp(0, 0), sp(0, 1)
    fs = [i/8 for i in range(9)]
    collar = poly([sp(.02, f) for f in fs]+[lipc(f, .014+.022*math.sin(math.pi*f)) for f in reversed(fs)], True, 2)
    sheen = []
    for _ in range(46):   # wet sheen: a few pale strokes along the coil where the moon catches the upper whorl
        u = R.uniform(.3, .56); f = R.uniform(.25, .6); du = R.uniform(.006, .02)
        p0, p1 = sp(u, f), sp(u-du, f)
        sheen.append(f'M{p0[0]:.1f} {p0[1]:.1f}L{p1[0]:.1f} {p1[1]:.1f}')
    return f'''<path d="{collar}" fill="#463a31"/>
  {pebble(collar, .5, lambda x,y: 130, lambda x,y: ["#9c8d78","#ad9e88","#877864","#b9ab94","#75675a"], lambda x,y: .3)}
  <path d="{lip_out}" fill="none" stroke="#0f0910" stroke-opacity=".75" stroke-width=".8" filter="url(#snail-soft3)"/>
  <path d="{SHELL}" fill="url(#snail-shellg)"/>
  {shell_strokes(4200)}
  {shell_ridges()}
  <g clip-path="url(#snail-sclip)">
    <path d="{spiral_path(1, 3.5, n=150)}" fill="none" stroke="#1d0d08" stroke-opacity=".55" stroke-width="1.1" filter="url(#snail-soft)"/>
    <path d="{spiral_path(0, 1, .03)}" fill="none" stroke="#150a14" stroke-opacity=".5" stroke-width="1.6" filter="url(#snail-soft)"/>
    <ellipse cx="31" cy="48" rx="9" ry="3.4" fill="#150a1c" opacity=".5" filter="url(#snail-soft)"/>
    <ellipse cx="22.5" cy="31.5" rx="6" ry="3.2" transform="rotate(-38 22.5 31.5)" fill="#eef3ff" opacity=".3" filter="url(#snail-soft)"/>
    <path d="{"".join(sheen)}" fill="none" stroke="#f4f7ff" stroke-opacity=".42" stroke-width=".22" stroke-linecap="round"/>
    <ellipse class="snail-glint" cx="27" cy="37" rx="2.8" ry="12" transform="rotate(24 27 37)" fill="#f2f6ff" filter="url(#snail-soft)"/>
  </g>
  <path d="{spiral_path(1, 3.55, n=170)}" fill="none" stroke="#24100a" stroke-opacity=".75" stroke-width=".24" stroke-linecap="round"/>
  <path d="{spiral_path(1.02, 2.6, -.035, n=120)}" fill="none" stroke="#f0d9a0" stroke-opacity=".28" stroke-width=".16" stroke-linecap="round"/>
  <circle cx="{sp(3.55)[0]:.2f}" cy="{sp(3.55)[1]:.2f}" r=".28" fill="#3a1c10"/>
  <path d="{lip_in}" fill="none" stroke="#3b2012" stroke-opacity=".7" stroke-width=".5" stroke-linecap="round"/>
  <path d="{lip}" fill="none" stroke="#9c8660" stroke-width=".6" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="{lip}" fill="none" stroke="#dccfae" stroke-width=".3" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="{lip_mid}" fill="none" stroke="#e9dfc4" stroke-width=".5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="{spiral_path(.13, .64)}" fill="none" stroke="{RIM}" stroke-opacity=".75" stroke-width=".42" stroke-linecap="round"/>
  <path d="{spiral_path(.03, .13)}" fill="none" stroke="{RIM}" stroke-opacity=".3" stroke-width=".3" stroke-linecap="round"/>'''

# ---------- skin: pebbled, tessellated tubercles ----------
def pebble(d, step, flow, pal, size, hi='#dfe8fb', hi_op=.5, rnd=R):
    """Fill path d with a jittered honeycomb of tiny raised marks (tubercles), each with a wet speck on its moonward side.
    flow(x,y)->degrees the tubercles are stretched along; pal(x,y)->colours; size(x,y)->mark width."""
    pg = flatten(d); xs = [p[0] for p in pg]; ys = [p[1] for p in pg]
    groups, his = {}, []
    y = min(ys); row = 0
    while y < max(ys):
        x = min(xs)+(step/2 if row % 2 else 0)
        while x < max(xs):
            px, py = x+rnd.uniform(-.3, .3)*step, y+rnd.uniform(-.3, .3)*step
            x += step
            if not inside(pg, px, py): continue
            s = size(px, py); a = math.radians(flow(px, py)+rnd.gauss(0, 10)); L = s*rnd.uniform(.25, .95)
            dx, dy = math.cos(a)*L, math.sin(a)*L
            w = round(s*rnd.choice((.7, .85, 1)), 2)
            groups.setdefault((rnd.choice(pal(px, py)), w), []).append(f'M{px-dx/2:.2f} {py-dy/2:.2f}l{dx:.2f} {dy:.2f}')
            if rnd.random() < .42:
                his.append(f'M{px-dx/2-.05:.2f} {py-dy/2-s*.3:.2f}l{dx*.5:.2f} {dy*.5:.2f}')
        y += step*.86; row += 1
    out = ''.join(f'<path d="{"".join(v)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>' for (c, w), v in groups.items())
    return out+f'<path d="{"".join(his)}" fill="none" stroke="{hi}" stroke-opacity="{hi_op}" stroke-width=".13" stroke-linecap="round"/>'

def wet(pts, n, spread=.5, op=.75):
    """Glistening specks scattered along a polyline (the wet upper edge of the skin)."""
    out = []
    for _ in range(n):
        i = R.randrange(len(pts)-1); t = R.random()
        x = pts[i][0]+(pts[i+1][0]-pts[i][0])*t; y = pts[i][1]+(pts[i+1][1]-pts[i][1])*t+R.uniform(.15, spread+.15)
        a = math.atan2(pts[i+1][1]-pts[i][1], pts[i+1][0]-pts[i][0]); L = R.uniform(.2, .7)
        out.append(f'M{x:.2f} {y:.2f}l{math.cos(a)*L:.2f} {math.sin(a)*L:.2f}')
    return f'<path d="{"".join(out)}" fill="none" stroke="#eef4ff" stroke-opacity="{op}" stroke-width=".17" stroke-linecap="round"/>'

GROUND = 57.2
def sole_y(x): return GROUND+.11*math.sin(x*1.3)+.08*math.sin(x*3.7+1)+.05*math.sin(x*7.3)     # the sole is soft: it never sits ruler-straight
def skirt_y(x): return 55.5+.2*math.sin(x*.83+.6)+.1*math.sin(x*2.3)+.05*math.sin(x*5.9)   # the fold where the foot fringe hangs below the flank
def sole(x1, x0, step=.5):
    n = max(1, int((x1-x0)/step))
    return ' '.join(f'L{x1-(x1-x0)*i/n:.2f} {sole_y(x1-(x1-x0)*i/n):.2f}' for i in range(n+1))
TAIL = "M14 56.7 C14.3 56 15.3 55.9 16.2 55.4 C17.8 54.5 19.4 52.8 21 51.7 C22 51 22.8 50.7 23.5 50.6 "+sole(23.5, 14.7)+" C14.2 57.3 13.9 57.1 14 56.7Z"
MID = "M21.5 52.4 L23.6 50.8 L26 49.9 L30 46.4 L35 46 "+sole(35, 21.5)+" Z"
NECK = "M33 48.2 C36 47.5 39.5 47.5 43 47.8 "+sole(43, 33)+" Z"
HEADP = ("M40.5 47.7 C42.4 46.9 45 46.5 46.7 47.1 C48.4 47.8 49.2 49.6 49.1 51.2 C49 52.5 48.5 53.5 47.6 54.2 "
         "C47.9 55.2 47.6 56.3 46.6 56.9 C46 57.3 45.2 57.3 44.6 "+f"{sole_y(44.6):.2f} "+sole(44.6, 40.5)+" Z")
def top_of(d):
    pg = flatten(d)
    def f(x):
        best = GROUND
        for (x0, y0), (x1, y1) in zip(pg, pg[1:]+pg[:1]):
            if min(x0, x1) <= x <= max(x0, x1) and x0 != x1:
                best = min(best, y0+(y1-y0)*(x-x0)/(x1-x0))
        return best
    return f
SKIN_TOP = ["#a69d92", "#b7afa4", "#928678", "#c6c1bb", "#9d9aa0"]   # moonlit back
SKIN_MID = ["#7b6a57", "#8b7964", "#695949", "#98856e", "#72624f"]   # warm grey-brown flank
SKIN_LOW = ["#9b8b74", "#ab9a82", "#887863", "#b7a78f"]              # the paler foot fringe
SKIN_DK = ["#4d4136", "#5b4d40", "#40362d"]
def skin_pal(top):
    def f(x, y):
        d = y-top(x)+R.gauss(0, .4)
        if d < 1.3: return SKIN_TOP
        if y > skirt_y(x)+.1: return SKIN_LOW
        if y > skirt_y(x)-1.5: return SKIN_DK+SKIN_MID[2:3]*2
        if d < 2.8: return SKIN_MID+SKIN_TOP[:3]
        return SKIN_MID if R.random() < .85 else SKIN_DK
    return f
def skin(d, flow, step=.5, size=None):
    top = top_of(d)
    size = size or (lambda x, y: .4 if y-top(x) < 2.6 else .34 if y < 54 else .27)
    return pebble(d, step, flow, skin_pal(top), size)

def lobe(x, h):
    """One short stretch of the foot fringe: fine creases plus the passing shadow of a pedal wave. Its class carries the wave."""
    i = lobe.n; lobe.n += 1
    y0 = skirt_y(x)
    ticks = ''.join(f'M{x+o:.2f} {skirt_y(x+o)+.2:.2f}l{R.uniform(-.12,.12):.2f} {(sole_y(x+o)-skirt_y(x+o))*R.uniform(.45,.75):.2f}' for o in (-.6, .0, .55))
    LOBES.append((i, x))
    return f'''<g class="snail-lb snail-lb{i}"><path d="{ticks}" fill="none" stroke="#463c33" stroke-opacity=".45" stroke-width=".15" stroke-linecap="round"/>
      <ellipse class="snail-wv snail-wv{i}" cx="{x:.2f}" cy="{y0-h*.9:.2f}" rx="1.5" ry="{h*1.5+1.2:.2f}" fill="#140d19" filter="url(#snail-soft2)"/></g>'''
lobe.n = 0
LOBES = []
def lobes(x0, x1, top):
    out = []
    x = 15.4
    while x < 46.2:
        if x0 <= x < x1:
            out.append(lobe(x, min(2.2, (GROUND-top(x))*.3)))
        x += 1.9
    return ''.join(out)

NSEG = [0]
def segment(d, flow, x0, x1, rim_pts, extra='', shade='', gloss=0):
    """One stretch of the body: undercoat, pebbled skin, soft modelling, the skirt fold and foot fringe, wet rim."""
    top = top_of(d); NSEG[0] += 1; cid = f'snail-seg{NSEG[0]}'
    xs = [x0+(x1-x0)*i/24 for i in range(25)]
    fold = poly([(x, skirt_y(x)) for x in xs if GROUND-top(x) > 2.6], nd=2) if any(GROUND-top(x) > 2.6 for x in xs) else 'M0 0'
    back = poly([(x, top(x)+.9) for x in xs], nd=2)
    belly = poly([(x, min(skirt_y(x)-1.1, top(x)+5.5)) for x in xs if GROUND-top(x) > 3.5] or [(0, 0)], nd=2)
    streaks = ''.join(f'M{x:.2f} {top(x)+R.uniform(.45,.9):.2f}l{R.uniform(.6,1.6):.2f} {(top(x+1)-top(x))*1.0:.2f}' for x in (R.uniform(x0+.5, x1-1.5) for _ in range(gloss)))
    return f'''<clipPath id="{cid}"><path d="{d}"/></clipPath>
    <path d="{d}" fill="url(#snail-skin)"/>
    {skin(d, flow)}
    <g clip-path="url(#{cid})">
      <path d="{back}" fill="none" stroke="#e4e9f6" stroke-opacity=".22" stroke-width="1.2" filter="url(#snail-soft2)"/>
      <path d="{belly}" fill="none" stroke="#120b16" stroke-opacity=".42" stroke-width="2" filter="url(#snail-soft2)"/>
      {shade}
      <path d="{fold}" fill="none" stroke="#120b10" stroke-opacity=".75" stroke-width=".55" filter="url(#snail-soft3)"/>
      <path d="{fold}" fill="none" stroke="#1c1512" stroke-opacity=".6" stroke-width=".2"/>
      <path d="{fold}" transform="translate(0 .42)" fill="none" stroke="#d8ccb4" stroke-opacity=".5" stroke-width=".28" stroke-linecap="round"/>
      {lobes(x0, x1, top)}
    </g>
    {extra}
    <path d="{streaks or 'M0 0'}" fill="none" stroke="#f3f7ff" stroke-opacity=".6" stroke-width=".24" stroke-linecap="round"/>
    <path d="{poly(rim_pts, nd=2)}" fill="none" stroke="{RIM}" stroke-opacity=".6" stroke-width=".32" stroke-linecap="round" stroke-linejoin="round"/>
    {wet(rim_pts, max(6, int(len(rim_pts)*6)))}'''

def tentacle(cls, bx, by, L, w0, w1, bulb, far=False, bend=1.1):
    """An eye stalk (or a short feeler), drawn rising from its base with a slight forward curve; CSS tilts it and draws it in."""
    eye_stalk = L > 5
    if not eye_stalk: bend = .25
    cx = lambda v: bx+bend*v*v-bend*.3*v
    cy = lambda v: by-L*v
    wd = lambda v: (w0*1.5 if v <= 0 else w0+(w1-w0)*v**.6 + w0*.5*max(0, 1-v*5))/2
    vs = [-.06]+[i/14 for i in range(14)]+[.95]
    left = [(cx(v)-wd(v), cy(v)) for v in vs]; right = [(cx(v)+wd(v), cy(v)) for v in vs]
    tx, ty = cx(1), cy(1)
    cap = [(tx+bulb*math.cos(math.radians(a)), ty-bulb*.1+bulb*math.sin(math.radians(a))) for a in range(170, 375, 15)]
    body = poly(left+cap+right[::-1], True, 2)
    pal = (lambda x, y: ["#5c5048", "#685b51", "#4e443d"]) if far else (lambda x, y: SKIN_TOP if x < cx((by-y)/L)-.05 else SKIN_MID)
    sz = (lambda x, y: .22+.24*max(0, (y-ty)/L))
    marks = pebble(body, .38 if eye_stalk else .3, lambda x, y: 90, pal, sz, hi_op=.3 if far else .6)
    core = (f'<path d="{poly([(cx(v), cy(v)) for v in (.06, .2, .4, .6, .8, .93)], nd=2)}" fill="none" stroke="#231c1a" stroke-opacity=".4" stroke-width="{w1*.3:.2f}" stroke-linecap="round"/>') if eye_stalk else ''
    eye = (f'<circle cx="{tx:.2f}" cy="{ty-bulb*.1:.2f}" r="{bulb*.98:.2f}" fill="{"#2a2226" if far else "#3a302c"}"/><circle cx="{tx+.08:.2f}" cy="{ty-bulb*.15:.2f}" r="{bulb*.74:.2f}" fill="#0b080e"/>'
           f'<path d="M{tx-bulb*.85:.2f} {ty:.2f} A{bulb*.95:.2f} {bulb*.95:.2f} 0 0 1 {tx+bulb*.3:.2f} {ty-bulb*1.02:.2f}" fill="none" stroke="{RIM}" stroke-opacity="{.45 if far else .85}" stroke-width=".2" stroke-linecap="round"/>'
           f'<circle cx="{tx-bulb*.25:.2f}" cy="{ty-bulb*.42:.2f}" r=".16" fill="#fff" opacity=".9"/>') if eye_stalk else ''
    rimL = '' if far else f'<path d="{poly(left[3:], nd=2)}" fill="none" stroke="{RIM}" stroke-opacity=".7" stroke-width=".22" stroke-linecap="round" stroke-linejoin="round"/>'
    fill = '#3f3530' if far else 'url(#snail-stalk)'
    return f'<g class="{cls}"><path d="{body}" fill="{fill}"/>{core}{marks}{eye}{rimL}</g>'

# tentacle bases and lengths (head in the gliding pose)
T_NEAR = (46.3, 47.5, 11.6)
T_FAR = (44.9, 47.3, 11.0)
F_NEAR = (48.5, 52.3, 2.9)
F_FAR = (48.2, 51.5, 2.6)

def head():
    return f"""{tentacle('snail-tf', *T_FAR, 1.7, .8, .92, far=True)}
    {tentacle('snail-ff', *F_FAR, .95, .6, .5, far=True)}
    {segment(HEADP, lambda x,y: math.degrees(math.atan2(y-50.5, x-43.5))+90 if x > 45.2 else 2, 41, 46, [(40.9,47.55),(42.8,46.95),(45,46.7),(46.8,47.2),(48.2,48.3),(48.95,50)], gloss=5)}
    <path d="M48.9 53.2 C48.3 54 47.4 54.5 46.3 54.5 C45.6 54.5 45 54.3 44.6 53.9" fill="none" stroke="#150f10" stroke-opacity=".85" stroke-width=".36" stroke-linecap="round"/>
    <path d="M48.5 54.1 C47.9 54.7 47 55 46.2 54.9" fill="none" stroke="#c9bda6" stroke-opacity=".5" stroke-width=".2" stroke-linecap="round"/>
    <path d="M42 48.9 C44 48.4 46 48.5 47.6 49.4 M41.4 50.6 C43.6 50.1 46 50.3 48 51.3" fill="none" stroke="#2b221d" stroke-opacity=".5" stroke-width=".2" stroke-linecap="round"/>
    {tentacle('snail-fn', *F_NEAR, 1.05, .66, .56)}
    {tentacle('snail-tn', *T_NEAR, 1.85, .86, 1.0)}"""

# ---------- rig: every moving part is a group with one transform; poses and loops are generated here ----------
css = ['.an-snail * { transform-box: view-box; }']
def at(keys, pct):
    for (p0, v0), (p1, v1) in zip(keys, keys[1:]):
        if p0 <= pct <= p1:
            u = (pct-p0)/(p1-p0) if p1 > p0 else 0
            return tuple(a+(b-a)*u for a, b in zip(v0, v1))
    return keys[-1][1]
def wave(fn, n=12): return [(round(100*i/n, 2), fn(i/n)) for i in range(n+1)]
def kf(name, keys, fmt): return f'@keyframes {name} {{ '+' '.join(f'{p:g}% {{ {fmt(v)} }}' for p, v in keys)+' }'
def part(cls, origin, fmt, rest, go, phase=0.0, idle=None, idle_period=S, idle_ease='ease-in-out'):
    """cls: class. fmt(values)->CSS declarations. rest: values when resting. go: [(percent, values)] of the glide loop
    (period W, started `phase` of the way in). idle: optional [(percent, values)] resting loop; it must start and end at `rest`."""
    sel = f'.an-snail .{cls}'
    start = at(go, phase*100)
    o = f'transform-origin: {origin}; ' if origin else ''
    css.append(f'{sel} {{ {o}{fmt(rest)}' + (f' animation: {cls}-idle {idle_period}s {idle_ease} infinite;' if idle else '') + ' }')
    if len(set(v for _, v in go)) > 1:
        css.append(f'.moving {sel} {{ animation: {cls}-go {W}s linear -{phase*W:.3f}s infinite; }}')
        css.append(kf(f'{cls}-go', go, fmt))
    else:
        css.append(f'.moving {sel} {{ animation: none; {fmt(start)} }}')
    css.append(f'.rising {sel} {{ animation: {cls}-up {RISE}s ease-in-out both; }}')
    css.append(f'.settling {sel} {{ animation: {cls}-up {RISE}s ease-in-out both reverse; }}')
    css.append(kf(f'{cls}-up', [(0, rest), (100, start)], fmt))
    if idle:
        assert idle[0][1] == tuple(rest) == idle[-1][1], cls
        css.append(kf(f'{cls}-idle', idle, fmt))
sin2 = lambda p: math.sin(2*math.pi*p)
cos2 = lambda p: math.cos(2*math.pi*p)

# How far the head is drawn back when resting; the neck is squeezed to match, the tail pulls in.
PULL = 4.2
NECK0, NECK1 = 33.0, 43.0
neck_s = lambda dx: (NECK1-NECK0+dx)/(NECK1-NECK0)
f_head = lambda v: f'transform: translate({v[0]:.2f}px, {v[1]:.2f}px) rotate({v[2]:.2f}deg);'
f_sx = lambda v: f'transform: scale({v[0]:.4f}, {v[1]:.4f});'
f_rs = lambda v: f'transform: rotate({v[0]:.2f}deg) scale({v[2]:.3f}, {v[1]:.3f});'
f_shell = lambda v: f'transform: translate({v[0]:.2f}px, {v[1]:.2f}px) rotate({v[2]:.2f}deg) scale({v[3]:.4f});'
f_op = lambda v: f'opacity: {v[0]:.3f};'

# Gliding: the body gathers and stretches once per wave; the head leads, the tail follows a third of a cycle later.
head_dx = lambda p: -1.0*(1-cos2(p))
head_idle = [(0, -PULL, 0), (10, -PULL, 0), (24, -PULL+.9, -2.5), (40, -PULL+1.1, 1.5), (55, -PULL+.9, -1), (59, -PULL+.3, 1.5), (72, -PULL+.8, -1), (90, -PULL, 0), (100, -PULL, 0)]
part('snail-head', '42px 54px', f_head, (-PULL, 0, 0), wave(lambda p: (head_dx(p), 0, .6*sin2(p+.1))),
     idle=[(p, (dx, 0, r)) for p, dx, r in head_idle])
part('snail-neck', f'{NECK0}px 57.2px', f_sx, (neck_s(-PULL), 1.05), wave(lambda p: (neck_s(head_dx(p)), 1-.012*(1-cos2(p))/-2*-1)),
     idle=[(p, (neck_s(dx), 1.05)) for p, dx, r in head_idle])
part('snail-tail', '23.5px 57.2px', f_sx, (.74, 1.08), wave(lambda p: (1-.07*(1-cos2(p-.35)), 1+.035*(1-cos2(p-.35)))),
     idle=[(0, (.74, 1.08)), (50, (.75, 1.1)), (100, (.74, 1.08))], idle_period=3)
part('snail-mid', '28px 57.2px', f_sx, (1, 1.04), wave(lambda p: (1, 1+.02*(1-cos2(p-.15)))),
     idle=[(0, (1, 1.04)), (50, (1.006, 1.065)), (100, (1, 1.04))], idle_period=3)
# The shell rides the body: rocks back as the wave passes under it, settles forward over the head when resting.
part('snail-shell', '28px 51px', f_shell, (1.2, .3, 4, 1), wave(lambda p: (.3*sin2(p-.1), -.22*(1+cos2(p-.2)), 1.9*sin2(p-.18), 1)),
     idle=[(0, (1.2, .3, 4, 1)), (50, (1.2, .18, 3.5, 1.012)), (100, (1.2, .3, 4, 1))], idle_period=3)
part('snail-shadow', '30px 57.8px', f_sx, (.9, 1), wave(lambda p: (1+.012*cos2(p), 1)))
# Eye stalks: (tilt from upright, length, thickness). Slow sweeping while gliding.
tn_go = wave(lambda p: (24+5*sin2(p), 1-.03*(1-cos2(p+.2)), 1))
tf_go = wave(lambda p: (13-6*sin2(p+.3), 1-.03*(1-cos2(p+.6)), 1))
# Resting: half drawn in; they reach out, wave about, the near one flinches as if touched, creeps out again, and both sink back.
part('snail-tn', f'{T_NEAR[0]}px {T_NEAR[1]}px', f_rs, (34, .42, 1.12), tn_go,
     idle=[(0, (34, .42, 1.12)), (7, (34, .42, 1.12)), (21, (24, 1, 1)), (30, (17, 1, 1)), (40, (31, .98, 1)), (49, (22, 1, 1)), (54, (24, 1, 1)),
           (56.5, (30, .16, 1.3)), (63, (31, .14, 1.3)), (70, (29, .4, 1.15)), (80, (24, 1, 1)), (89, (27, 1, 1)), (100, (34, .42, 1.12))])
part('snail-tf', f'{T_FAR[0]}px {T_FAR[1]}px', f_rs, (12, .42, 1.12), tf_go,
     idle=[(0, (12, .42, 1.12)), (10, (12, .42, 1.12)), (25, (6, 1, 1)), (35, (15, 1, 1)), (45, (2, 1, 1)), (54, (10, 1, 1)), (58, (7, .86, 1.04)),
           (68, (13, 1, 1)), (80, (4, 1, 1)), (90, (9, 1, 1)), (100, (12, .42, 1.12))])
part('snail-fn', f'{F_NEAR[0]}px {F_NEAR[1]}px', f_rs, (118, .5, 1.1), wave(lambda p: (110+7*sin2(p+.45), 1-.08*(1-cos2(p)), 1)),
     idle=[(0, (118, .5, 1.1)), (18, (118, .5, 1.1)), (30, (108, 1, 1)), (44, (122, .9, 1)), (57, (114, .45, 1.1)), (75, (110, 1, 1)), (92, (116, .9, 1)), (100, (118, .5, 1.1))])
part('snail-ff', f'{F_FAR[0]}px {F_FAR[1]}px', f_rs, (96, .5, 1.1), wave(lambda p: (92-7*sin2(p+.2), 1-.08*(1-cos2(p+.5)), 1)),
     idle=[(0, (96, .5, 1.1)), (20, (96, .5, 1.1)), (33, (88, 1, 1)), (47, (100, .9, 1)), (60, (92, .6, 1.1)), (78, (86, 1, 1)), (92, (94, .9, 1)), (100, (96, .5, 1.1))])
# The glint that crosses the shell while resting (hidden otherwise).
f_glint = lambda v: f'transform: translate({v[0]:.2f}px, {v[1]:.2f}px); opacity: {v[2]:.3f};'
part('snail-glint', None, f_glint, (-13, 2, 0), [(0, (-13, 2, 0)), (100, (-13, 2, 0))],
     idle=[(0, (-13, 2, 0)), (30, (-13, 2, 0)), (37, (-9, 1.2, .3)), (52, (6, -1, .32)), (58, (11, -2, 0)), (99.9, (11, -2, 0)), (100, (-13, 2, 0))], idle_ease='linear')

def build_waves():
    """Pedal waves: each fringe scallop bunches and reaches in turn, and a band of contraction (shadow) runs tail to head."""
    LAMBDA = 11.5
    for i, x in LOBES:
        ph = (1-((x-10)/LAMBDA) % 1) % 1
        part(f'snail-lb{i}', f'{x:.2f}px 55.2px', lambda v: f'transform: translateX({v[0]:.3f}px) scale({v[1]:.3f}, {v[2]:.3f});', (0, 1, 1),
             wave(lambda p: (.55*sin2(p), 1-.2*cos2(p), 1+.16*cos2(p))), phase=ph)
        part(f'snail-wv{i}', None, f_op, (.1,), wave(lambda p: (.03+.72*max(0, cos2(p))**1.5,)), phase=ph)

def trail():
    """The slime trail: a thin wet film on the ground behind the foot, with glints that shimmer."""
    out = ['<path d="M11.6 57.85 C13.5 57.55 15.5 57.5 18 57.55 C15.5 58.15 13.5 58.1 11.6 57.95Z" fill="url(#snail-trailg)"/>']
    for i in range(5):
        x = 12.6+i*.95+R.uniform(-.2, .2); y = 57.75+R.uniform(-.15, .35); L = R.uniform(.25, .6); ph = R.random()
        out.append(f'<path class="snail-gl{i}" d="M{x:.2f} {y:.2f}l{L:.2f} {R.uniform(-.05,.05):.2f}" stroke="#f4f8ff" stroke-width="{R.choice((.14,.18,.22))}" stroke-linecap="round"/>')
        keys = wave(lambda p: ((.12+.8*(.5+.5*sin2(p+ph))**2)*min(1, .35+i*.22),), 8)
        nm = f'snail-gl{i}'
        css.append(f'.an-snail .{nm} {{ {f_op(keys[0][1])} animation: {nm}-sh 3s linear infinite; }}')
        css.append(f'.moving .an-snail .{nm} {{ animation: {nm}-sh {W/2}s linear infinite; }}')
        css.append(f'.rising .an-snail .{nm}, .settling .an-snail .{nm} {{ animation: none; }}')
        css.append(kf(f'{nm}-sh', keys, f_op))
    return '\n  '.join(out)

TRAIL = trail()
TAILG = segment(TAIL, lambda x, y: -32 if y < 55 else 0, 15, 23.5, [(14.1,56.5),(15.2,55.95),(16.4,55.3),(18,54),(19.6,52.7),(21,51.7),(22.2,50.95),(23.3,50.65)],
    shade='<ellipse cx="22.5" cy="52" rx="2.8" ry="2" fill="#0e0816" opacity=".6" filter="url(#snail-soft2)"/>', gloss=4)
MIDG = segment(MID, lambda x, y: 0, 23.5, 33.6, [(23.4, 50.6), (23.6, 50.6)], shade='<ellipse cx="28" cy="51" rx="8" ry="2.6" fill="#0e0816" opacity=".7" filter="url(#snail-soft2)"/>')
NECKG = segment(NECK, lambda x, y: -3, 33.6, 41, [(33.2,48.15),(35.5,47.7),(38,47.55),(40.5,47.6),(42.8,47.8)],
    extra='<path d="M33.4 49.6 C36.5 49.1 40 49.1 42.8 49.5 M33.4 51.4 C36.5 51 40 51 42.8 51.3" fill="none" stroke="#2b221d" stroke-opacity=".5" stroke-width=".2" stroke-linecap="round"/>',
    shade='<ellipse cx="35" cy="50.5" rx="3" ry="2.6" fill="#0e0816" opacity=".55" filter="url(#snail-soft2)"/>', gloss=9)
HEADG = head()
SHELLG = shell()
build_waves()
CSS = '\n  '.join(css)
SC, TX, TY = 1.3, -7.2, -19.4      # the whole animal is painted at ground 57.2, then enlarged to fill the ring (ground lands at y≈55)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" class="an an-snail" viewBox="0 0 64 64" data-walk="{W}" data-sit="{S}" data-rise="{RISE}">
<defs>
  <radialGradient id="snail-shellg" gradientUnits="userSpaceOnUse" cx="24" cy="33" r="20"><stop offset="0" stop-color="#9a6a34"/><stop offset=".6" stop-color="#734520"/><stop offset="1" stop-color="#3e2216"/></radialGradient>
  <linearGradient id="snail-skin" gradientUnits="userSpaceOnUse" x1="0" y1="48" x2="0" y2="57.2"><stop offset="0" stop-color="#40363a"/><stop offset=".5" stop-color="#33291f"/><stop offset="1" stop-color="#4a3e31"/></linearGradient>
  <linearGradient id="snail-keel" gradientUnits="userSpaceOnUse" x1="0" y1="55.2" x2="0" y2="57.3"><stop offset="0" stop-color="#9a907f"/><stop offset=".6" stop-color="#7d7365"/><stop offset="1" stop-color="#4e473e"/></linearGradient>
  <linearGradient id="snail-stalk" gradientUnits="userSpaceOnUse" x1="44.5" y1="0" x2="47.5" y2="0"><stop offset="0" stop-color="#7a7068"/><stop offset="1" stop-color="#40342c"/></linearGradient>
  <linearGradient id="snail-trailg" gradientUnits="userSpaceOnUse" x1="12" y1="0" x2="17" y2="0"><stop offset="0" stop-color="#aebbe0" stop-opacity="0"/><stop offset=".5" stop-color="#aebbe0" stop-opacity=".25"/><stop offset="1" stop-color="#c4d0f0" stop-opacity=".4"/></linearGradient>
  <filter id="snail-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation=".9"/></filter>
  <filter id="snail-soft2" x="-60%" y="-30%" width="220%" height="160%"><feGaussianBlur stdDeviation=".55"/></filter>
  <filter id="snail-soft3" x="-30%" y="-200%" width="160%" height="500%"><feGaussianBlur stdDeviation=".3"/></filter>
  <clipPath id="snail-sclip"><path d="{SHELL}"/></clipPath>
</defs>
<style>
  {CSS}
</style>
<!-- An adult garden snail in profile, facing right. One rig: the wrapper's class (moving, rising, settling, or none = resting) poses it. -->
<g transform="translate({TX} {TY}) scale({SC})">
<ellipse class="snail-shadow" cx="31" cy="57.8" rx="17.5" ry="1.25" fill="#000" opacity=".42"/>
{TRAIL}
<g class="snail-tail">{TAILG}</g>
<g class="snail-mid">{MIDG}</g>
<g class="snail-neck">{NECKG}</g>
<g class="snail-head">{HEADG}</g>
<g class="snail-shell">{SHELLG}</g>
</g>
</svg>
'''
(HERE / 'snail.svg').write_text(svg, encoding='utf-8')
print(len(svg))
