"""Paints the cat (orange mackerel tabby): writes cat.svg next to this file.

One rig. The trunk tips back about the shoulder (and bends at the loin) to sit; every leg is solved by
inverse kinematics against foot targets on the ground, for the walk, the sit and the stand-up alike,
so paws stay planted. All keyframes are sampled and played with linear timing.
"""
import math, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from furlib import fur, flatten, inside
random.seed(11)
R = random
RIM = '#cfe0ff'

# ---------- palettes ----------
ORANGE = ["#dc8a34", "#d27c28", "#e59a48", "#c97222", "#eaa556"]
BACK   = ["#b9621a", "#a95515", "#c46c1f", "#9c4c12"]
STRIPE = ["#9a4810", "#86390a", "#a9541a", "#74300a", "#b25c1c"]
LIGHT  = ["#eeb06a", "#f2bf82", "#e8a252", "#f5cd9a"]
CREAM  = ["#fbeeda", "#f6e2c4", "#fff8ec", "#efd6ae", "#e9c99e"]
FAR    = ["#7b4a2e", "#8a5632", "#6c402c", "#95603a"]
FARS   = ["#4f2c20", "#5c3424", "#452622"]
FARL   = ["#a8754c", "#b98a60", "#9a6a48"]
jit = lambda v, s=.6: v + R.gauss(0, s)

# ---------- shapes (standing, facing right; ground at y=57) ----------
REAR = "M14.6 34 C15.5 32.4 19 32 23 32.4 C26 32.7 29 32.8 31 32.8 C33 35 33.2 40.4 31.6 43.7 C27.5 43.5 24 42.4 21.6 43 C17.4 44 13.4 41 13.6 37.6 C13.7 36 14 35 14.6 34Z"
FRONT = "M26.5 32.7 C30 32.9 33.5 32.7 37 31.8 C40 31 42.8 29.8 45 28 L48.9 33.2 C48.4 36 46.6 39.6 44 43.2 C41 44.5 35 44.1 30 43.7 C28.6 43.6 27.4 43.4 26.4 43.2 C25 40.6 25 35.6 26.5 32.7Z"
F_UP = "M37 33 C36.5 37.4 37.4 41.6 38.6 44.4 L42.4 44.2 C43.6 40.8 43.8 36.6 43 33Z"
F_FORE = "M38.7 42.6 C38.7 45.8 39.5 49.6 39.9 52.8 C40.4 53.3 41.7 53.3 42.2 52.8 C42.4 49.4 42.7 45.8 42.4 42.6Z"
F_PAW = "M39.9 52 C39.8 53 39.9 54.2 40.1 55 C39.8 55.5 39.7 56.4 40 56.8 C40.2 57 40.5 57 40.9 57 L43.8 57 C44.4 56.9 44.5 56.2 44.2 55.7 C43.8 55 43 54.7 42.4 54.6 L42.2 52Z"
H_THIGH = "M14 34.6 C12.9 39 14.8 43.6 19.4 46.6 L24.6 46.5 C26.6 42.6 26.8 37.6 25.2 33.4 C21 32.4 16.6 32.6 14 34.6Z"
H_GASK = "M19.6 43.6 C18.2 45.8 16.6 48 15.8 49.6 C15.9 51 17.2 52 18.5 51.8 C20.6 50 23.4 48.2 25.2 46.2Z"
H_MET = "M15.9 49.6 C16 51.6 16.6 54.2 17.2 55.9 L19.8 56 C19.7 54 19.3 51.8 18.8 50.2Z"
H_TOE = "M17.2 54.9 C16.8 55.5 16.7 56.4 17 56.8 C17.2 57 17.6 57 18 57 L21.2 57 C21.8 56.9 21.9 56.2 21.6 55.7 C21.2 55.1 20.5 54.8 19.8 54.7Z"
HEADP = "M46.3 29 C46.1 26.3 48.5 24.1 51.6 23.9 C53.8 23.8 55.6 24.9 56.6 26.7 C57.2 27.8 58 28.8 58.6 29.7 C58.9 30.4 58.9 31.2 58.5 31.7 C58.4 32.6 57.8 33.4 57 33.7 C55.6 34.9 53.4 35.6 51.2 35.5 C48.4 35.3 46.5 33 46.3 29Z"
EAR_N = "M48.2 26.2 C47.8 22.8 48.6 20.2 49.8 18.5 C51.6 20.1 53.1 22.2 53.6 25Z"
EAR_F = "M51.3 25.2 C51.5 22.4 52.3 20.6 53.2 19.5 C54.5 20.8 55.4 22.6 55.6 24.9Z"
MID   = "M22.6 32.4 C26.6 32.8 31 32.9 36 32 C37 35 37 40 35.6 43.9 C31.6 43.9 27 43.6 23 42.6 C21.6 39.6 21.6 35.4 22.6 32.4Z"
SCAP  = "M35.2 33 C36.2 30.7 39.8 30.1 41.8 31.7 L42 34.6 L35.2 35Z"

# ---------- skeleton ----------
SH  = (40.2, 34.5)                 # shoulder; also the point the trunk tips about when sitting
SP  = (29.0, 34.5)                 # loin joint (rear trunk bends against the front trunk)
FB, FC, FTIP = (40.4, 43.6), (41.0, 52.6), (44.0, 56.9)       # elbow, wrist, toe tip
HA, HB, HC, HD, HTIP = (19.0, 37.0), (23.0, 45.0), (17.3, 50.6), (18.4, 55.6), (21.6, 56.9)   # hip, knee, hock, toe joint, toe tip
NECK = (46.8, 30.6)
TB = (15.0, 34.4)                  # tail base
FDX, HDX, HDY = 2.3, 2.6, 1.3                # how far the far-side legs are offset

W, S, RISE = 1.0, 8, 1.0           # walk cycle, idle loop, stand-up (seconds)
D = .62                            # part of the cycle each foot is on the ground
STRIDE = 9.6
DROP = .95                         # the walking cat carries its body this much lower than the straight-legged rest drawing
PA_SIT, LOIN_SIT = -37.0, -29.0    # trunk tip-back and loin bend when sitting
SIT_DY = 0.0
PHASE = {('f', 'near'): .75, ('f', 'far'): .25, ('h', 'near'): 0.0, ('h', 'far'): .5}   # lateral-sequence walk

rad, deg = math.radians, math.degrees
def rotv(v, a):
    c, s = math.cos(rad(a)), math.sin(rad(a)); return (v[0]*c - v[1]*s, v[0]*s + v[1]*c)
class Aff:                           # p -> rot(a) p + t
    def __init__(s, a=0, t=(0, 0)): s.a, s.t = a, t
    def __call__(s, p): q = rotv(p, s.a); return (q[0]+s.t[0], q[1]+s.t[1])
    def __mul__(s, o): q = s(o.t); return Aff(s.a + o.a, q)          # s after o
    def inv(s): q = rotv((-s.t[0], -s.t[1]), -s.a); return Aff(-s.a, q)
def joint(o, a, t=(0, 0)):
    q = rotv(o, a); return Aff(a, (o[0]-q[0]+t[0], o[1]-q[1]+t[1]))
def norm(a):
    while a > 180: a -= 360
    while a <= -180: a += 360
    return a
sub = lambda p, q: (p[0]-q[0], p[1]-q[1]); add = lambda p, q: (p[0]+q[0], p[1]+q[1])
ang = lambda v: deg(math.atan2(v[1], v[0]))
CLAMPS = []
def ik2(M, A, B, C, target, bend, tag=''):
    """Angles (deg) at A and B so that C reaches target (world). M: parent transform."""
    T = M.inv()(target); l1 = math.dist(A, B); l2 = math.dist(B, C)
    d = math.dist(A, T); base = ang(sub(T, A))
    if d > l1 + l2 - .02: CLAMPS.append((tag, round(d - l1 - l2, 2))); d = l1 + l2 - .02
    d = max(d, abs(l1 - l2) + .05)
    T = add(A, rotv((d, 0), base))
    al = deg(math.acos(max(-1, min(1, (l1*l1 + d*d - l2*l2) / (2*l1*d)))))
    dab = base + bend*al
    B2 = add(A, rotv((l1, 0), dab))
    a1 = norm(dab - ang(sub(B, A)))
    a2 = norm(ang(sub(T, B2)) - ang(sub(C, B)) - a1)
    return a1, a2
smooth = lambda x: (lambda v: v*v*(3-2*v))(max(0., min(1., x)))
def pw(keys, u):                     # piecewise linear through (u, value) points
    for (u0, v0), (u1, v1) in zip(keys, keys[1:]):
        if u0 <= u <= u1: return v0 + (v1-v0)*((u-u0)/(u1-u0) if u1 > u0 else 0)
    return keys[-1][1]

# ---- the walk, as functions of a leg's own phase u (0 = touch-down) ----
GY = 56.9
def tip_path(u, xc, lift):
    if u < D: return (xc + STRIDE/2 - STRIDE*u/D, GY)
    v = (u - D)/(1 - D); m = -STRIDE*(1 - D)/D
    x = (2*v**3-3*v*v+1)*(xc-STRIDE/2) + (v**3-2*v*v+v)*m + (-2*v**3+3*v*v)*(xc+STRIDE/2) + (v**3-v*v)*m
    return (x, GY - lift*math.sin(math.pi*v)**1.4)
F_PAWA = [(0, -6), (.05, 0), (.50, 0), (D, 20), (.74, 62), (.88, 18), (1, -6)]      # front paw angle (abs)
H_TOEA = [(0, -5), (.06, 0), (.46, 0), (D, 30), (.74, 56), (.88, 10), (1, -5)]      # hind toes angle (abs)
H_METD = [(0, -16), (.3, -4), (.5, 8), (D, 28), (.74, 42), (.88, 2), (1, -16)]      # metatarsus angle (abs)
F_XC, H_XC = FTIP[0] - 1.6, HTIP[0] - 2.6
def front_target(u): return tip_path(u, F_XC, 2.3), pw(F_PAWA, u)
def hind_target(u):  return tip_path(u, H_XC, 1.7), pw(H_TOEA, u), pw(H_METD, u)

def solve_front(M, tip, pawa, tag=''):
    wrist = sub(tip, rotv(sub(FTIP, FC), pawa))
    a1, a2 = ik2(M, SH, FB, FC, wrist, +1, tag)
    return {'fa': a1, 'fb': a2, 'fc': norm(pawa - (M.a + a1 + a2))}
def solve_hind(M, tip, toea, metd, tag=''):
    hd = sub(tip, rotv(sub(HTIP, HD), toea))
    hock = sub(hd, rotv(sub(HD, HC), metd))
    a1, a2 = ik2(M, HA, HB, HC, hock, -1, tag)
    return {'ha': a1, 'hb': a2, 'hc': norm(metd - (M.a + a1 + a2)), 'hd': norm(toea - metd)}

bob = lambda u: DROP + .28*math.cos(4*math.pi*(u - .06))
def rig(root_t, pa, loin):
    root = Aff(0, root_t); pose = root*joint(SH, pa); lo = pose*joint(SP, loin)
    return root, pose, lo
def legs(root, lo, tg):
    """tg: {(kind, side): target tuple}. Returns {(joint, side): angle}."""
    out = {}
    for side, fdx, hdx in (('near', 0, 0), ('far', FDX, HDX)):
        tip, pa = tg[('f', side)]
        for k, v in solve_front(root*Aff(0, (fdx, 0)), tip, pa, 'f'+side).items(): out[(k, side)] = v
        tip, ta, md = tg[('h', side)]
        for k, v in solve_hind(lo*Aff(0, (hdx, HDY if hdx else 0)), tip, ta, md, 'h'+side).items(): out[(k, side)] = v
    return out
def walk_targets(u):
    tg = {}
    for side, dx in (('near', 0), ('far', 1)):
        t, a = front_target((u + PHASE[('f', side)]) % 1); tg[('f', side)] = ((t[0] + dx*FDX, t[1]), a)
        t, a, m = hind_target((u + PHASE[('h', side)]) % 1); tg[('h', side)] = ((t[0] + dx*HDX, t[1]), a, m)
    return tg
def walk_pose(u):
    root, pose, lo = rig((0, bob(u)), 0, 0)
    return legs(root, lo, walk_targets(u))

# ---- sitting ----
SIT_TG = {('f', 'near'): (FTIP, 0), ('f', 'far'): ((FTIP[0]+FDX, GY), 0),
          ('h', 'near'): ((38.9, GY), 0, -70), ('h', 'far'): ((40.2, GY), 0, -70)}
def sit_pose():
    root, pose, lo = rig((0, SIT_DY), PA_SIT, LOIN_SIT)
    return legs(root, lo, SIT_TG)

# ---- standing up: tau 0..1 ----
RWIN = {('f', 'near'): (.66, 1.0, 0), ('f', 'far'): (.12, .36, .8), ('h', 'near'): (.2, .5, 1.6), ('h', 'far'): (.38, .72, 1.6)}
def rise_frame(tau):
    e = smooth((tau - .03)/.62)
    lean = math.sin(math.pi*smooth(tau/.9))
    root_t = (1.3*lean, SIT_DY + (bob(0) - SIT_DY)*e + .5*lean)
    pa = PA_SIT*(1 - e); loin = LOIN_SIT*(1 - smooth((tau - .03)/.56)) + 5*lean
    root, pose, lo = rig(root_t, pa, loin)
    end = walk_targets(0); tg = {}
    for key, (a, b, lift) in RWIN.items():
        w = smooth((tau - a)/(b - a)); s0, s1 = SIT_TG[key], end[key]
        p = (s0[0][0] + (s1[0][0]-s0[0][0])*w, s0[0][1] + (s1[0][1]-s0[0][1])*w - lift*math.sin(math.pi*w))
        if key[0] == 'f': tg[key] = (p, s0[1] + (s1[1]-s0[1])*w + (30*math.sin(math.pi*w) if key[1] == 'far' else 0))
        else:
            wm = smooth((tau - .05)/(b - .05))
            tg[key] = (p, s0[1] + (s1[1]-s0[1])*w + 30*math.sin(math.pi*w)*(1-w), s0[2] + (s1[2]-s0[2])*wm)
    return root_t, pa, loin, legs(root, lo, tg), lo(TB), lo.a

TPTS = [(15.6, 35.2), (13.2, 30.6), (11.5, 26.6), (10.4, 22.8), (10.3, 19.4), (10.9, 16), (12.4, 13.6), (14.6, 12.9)]
# ---------- CSS ----------
NW, NR = 24, 24
PIV = {'fa': SH, 'fb': FB, 'fc': FC, 'ha': HA, 'hb': HB, 'hc': HC, 'hd': HD}
css = ['.an-cat * { transform-box: view-box; }']
def unwrap(seq):
    out = [seq[0]]
    for a in seq[1:]: out.append(out[-1] + norm(a - out[-1]))
    return out
def kf(name, frames):
    n = len(frames) - 1
    return f'@keyframes {name} {{ ' + ' '.join(f'{i*100/n:.4g}% {{ {f} }}' for i, f in enumerate(frames)) + ' }'
def part(sel, origin, sit, walk, rise, fmt, idle_anim=None):
    """One animated part: resting value, a sampled walk loop and a sampled stand-up. Values go through fmt."""
    nm = sel.replace('.', '').replace(' ', '-')
    o = f'transform-origin: {origin[0]}px {origin[1]}px; ' if origin else ''
    css.append(f'.an-cat {sel} {{ {o}{fmt(sit)}' + (f' animation: {idle_anim};' if idle_anim else '') + ' }')
    css.append(f'.moving .an-cat {sel} {{ animation: {nm}-w {W:g}s linear infinite; }}')
    css.append(f'.rising .an-cat {sel} {{ animation: {nm}-r {RISE:g}s linear both; }}')
    css.append(f'.settling .an-cat {sel} {{ animation: {nm}-r {RISE:g}s linear both reverse; }}')
    css.append(kf(f'{nm}-w', [fmt(v) for v in walk]))
    css.append(kf(f'{nm}-r', [fmt(v) for v in rise]))
rotf = lambda a: f'transform: rotate({a:.2f}deg);'

US = [i/NW for i in range(NW+1)]; TS = [i/NR for i in range(NR+1)]
walk_frames = [walk_pose(u % 1) for u in US]
sitp = sit_pose()
rise_frames = [rise_frame(t) for t in TS]
if CLAMPS: print('IK out of reach:', sorted(set(CLAMPS))[:12], len(CLAMPS))
for key in walk_frames[0]:
    j, side = key
    wk = unwrap([f[key] for f in walk_frames]); assert abs(wk[0]-wk[-1]) < 1e-6, key
    rs = unwrap([sitp[key]] + [f[3][key] for f in rise_frames[1:]])
    rs[0] = sitp[key]
    assert abs(rs[-1] - wk[0]) < 1e-4, (key, rs[-1], wk[0])
    part(f'.cat-{j}.{side}', PIV[j], sitp[key], wk, rs, rotf)

# trunk, loin and the whole-body offset
part('.cat-pose', SH, PA_SIT, [0]*2, [f[1] for f in rise_frames], rotf)
part('.cat-loin', SP, LOIN_SIT, [0]*2, [f[2] for f in rise_frames], rotf)
part('.cat-mid', SP, LOIN_SIT*.5, [0]*2, [f[2]*.5 for f in rise_frames], rotf)
trf = lambda t: f'transform: translate({t[0]:.2f}px, {t[1]:.2f}px);'
part('.cat-root', None, (0, SIT_DY), [(0, bob(u)) for u in US], [f[0] for f in rise_frames], trf)

# neck: when sitting the head is carried level, up and back over the shoulders
NECK_SIT_A, NECK_SHIFT = -PA_SIT - 4, rotv((-3.4, -2.6), -PA_SIT)
nod = lambda u: 3.0 + 1.6*math.cos(4*math.pi*(u - .18))
def neck_rise(t):
    e = smooth((t - .03)/.62); dip = math.sin(math.pi*smooth(t/.95))
    k = 1 - smooth((t - .1)/.7)
    return (NECK_SIT_A + (nod(0) - NECK_SIT_A)*e + 9*dip, NECK_SHIFT[0]*k, NECK_SHIFT[1]*k)
neckf = lambda v: f'transform: translate({v[1]:.2f}px, {v[2]:.2f}px) rotate({v[0]:.2f}deg);'
part('.cat-neck', NECK, (NECK_SIT_A, *NECK_SHIFT), [(nod(u), 0, 0) for u in US], [neck_rise(t) for t in TS], neckf)

# shoulder blades: each rises while its leg carries weight
def scap(u, side): return .25 - .85*math.cos(2*math.pi*(((u + PHASE[('f', side)]) % 1) - D/2))
tyf = lambda y: f'transform: translateY({y:.2f}px);'
for side in ('near', 'far'):
    part(f'.cat-scap.{side}', None, -.7, [scap(u, side) for u in US], [-.7 + (scap(0, side) + .7)*smooth(t) for t in TS], tyf)

# tail (walking): three segments, each swaying a little later than the one before
TAIL_REST = ang(sub(TPTS[3], TPTS[0]))
TAIL_J = {'t1': (TB, 4.0, 0.0, None), 't2': ((11.5, 26.6), 5.0, .16, -7.0), 't3': ((10.3, 19.4), 9.0, .32, -10.0)}
for j, (o, amp, lag, lie) in TAIL_J.items():
    sw = lambda u, amp=amp, lag=lag: amp*math.sin(2*math.pi*(u - lag))
    if lie is None: lies = [norm(-176 - TAIL_REST - f[5]) for f in rise_frames]      # lying back along the ground, whatever the pelvis is doing
    else: lies = [lie]*len(TS)
    part(f'.cat-{j}', o, lies[0], [sw(u) for u in US], [l + (sw(0) - l)*smooth((t - .3)/.45) for l, t in zip(lies, TS)], rotf)
# the swap: the wrapped tail swings round behind along the ground (a sideways sweep seen edge-on), then the same length of upright tail lifts from there
swap = lambda t: max(0., min(1., (t - .27)/.03))
tailf = lambda v: f'transform: scale(1, {v[0]:.3f}); opacity: {v[1]:.2f};'
part('.cat-tail', TB, (.5, 0), [(1, 1)]*2, [(.5 + .5*smooth((t - .3)/.4), swap(t)) for t in TS], tailf)
tb0 = rise_frames[0][4]
wrapf = lambda v: f'transform: translate({v[0]:.2f}px, {v[1]:.2f}px) scaleX({v[2]:.3f}); opacity: {v[3]:.2f};'
part('.cat-wrap', (24.6, 56), (0, 0, 1, 1), [(0, 0, 1, 0)]*2,
     [(f[4][0]-tb0[0], min(0, f[4][1]-tb0[1]), math.cos(math.pi*smooth(t/.28)), 1 - swap(t)) for f, t in zip(rise_frames, TS)], wrapf)

css.append(f"""
  .an-cat .cat-sitsh {{ opacity: 1; }}
  .moving .an-cat .cat-sitsh {{ opacity: 0; }}
  .rising .an-cat .cat-sitsh {{ animation: cat-sitsh-r {RISE:g}s linear both; }}
  .settling .an-cat .cat-sitsh {{ animation: cat-sitsh-r {RISE:g}s linear both reverse; }}
  @keyframes cat-sitsh-r {{ 0% {{ opacity: 1; }} 45%, 100% {{ opacity: 0; }} }}
  .an-cat .cat-shadow {{ transform-origin: 31px 57.7px; transform: translateX(4px) scaleX(.7); }}
  .moving .an-cat .cat-shadow {{ transform: none; }}
  .rising .an-cat .cat-shadow {{ animation: cat-shadow-r {RISE:g}s ease-in-out both; }}
  .settling .an-cat .cat-shadow {{ animation: cat-shadow-r {RISE:g}s ease-in-out both reverse; }}
  @keyframes cat-shadow-r {{ from {{ transform: translateX(4px) scaleX(.7); }} to {{ transform: translateX(0px) scaleX(1); }} }}

  .an-cat .cat-breath {{ transform-origin: 41px 36px; animation: cat-breath {S/2:g}s ease-in-out infinite; }}
  .an-cat .cat-headidle {{ transform-origin: {NECK[0]}px {NECK[1]}px; animation: cat-headidle {S:g}s ease-in-out infinite; }}
  .an-cat .cat-blink {{ transform-origin: 54.4px 28.75px; animation: cat-blink {S:g}s linear infinite; }}
  .an-cat .cat-ear {{ transform-origin: 50.8px 25.4px; animation: cat-ear {S:g}s linear infinite; }}
  .an-cat .cat-wtip {{ transform-origin: 32px 56.2px; animation: cat-wtip {S:g}s ease-in-out infinite; }}
  .moving .an-cat .cat-breath, .rising .an-cat .cat-breath, .settling .an-cat .cat-breath,
  .moving .an-cat .cat-headidle, .rising .an-cat .cat-headidle, .settling .an-cat .cat-headidle,
  .moving .an-cat .cat-blink, .rising .an-cat .cat-blink, .settling .an-cat .cat-blink,
  .moving .an-cat .cat-ear, .rising .an-cat .cat-ear, .settling .an-cat .cat-ear,
  .moving .an-cat .cat-wtip, .rising .an-cat .cat-wtip, .settling .an-cat .cat-wtip {{ animation: none; }}
  @keyframes cat-breath {{ 0%, 100% {{ transform: scale(1, 1); }} 50% {{ transform: scale(1.012, 1.035); }} }}
  @keyframes cat-headidle {{ 0%, 100% {{ transform: translateY(0px) rotate(0deg); }} 25% {{ transform: translateY(-.22px) rotate(-.6deg); }} 50% {{ transform: translateY(0px) rotate(0deg); }} 62% {{ transform: translateY(-.1px) rotate(2.4deg); }} 75% {{ transform: translateY(-.22px) rotate(1.6deg); }} 90% {{ transform: translateY(-.05px) rotate(-.4deg); }} }}
  @keyframes cat-blink {{ 0%, 30% {{ transform: scaleY(1); }} 35%, 41% {{ transform: scaleY(.08); }} 48%, 84% {{ transform: scaleY(1); }} 85.5% {{ transform: scaleY(.08); }} 87%, 100% {{ transform: scaleY(1); }} }}
  @keyframes cat-ear {{ 0%, 60% {{ transform: rotate(0deg); }} 61.5% {{ transform: rotate(-17deg) scaleX(.86); }} 63.5% {{ transform: rotate(4deg); }} 65% {{ transform: rotate(-12deg) scaleX(.9); }} 67.5%, 100% {{ transform: rotate(0deg); }} }}
  @keyframes cat-wtip {{ 0%, 8% {{ transform: rotate(0deg); }} 12% {{ transform: rotate(-20deg); }} 16% {{ transform: rotate(-3deg); }} 20% {{ transform: rotate(-15deg); }} 27%, 68% {{ transform: rotate(0deg); }} 72% {{ transform: rotate(-12deg); }} 78%, 100% {{ transform: rotate(0deg); }} }}""")
CSS = '\n  '.join(css)

# ---------- painting helpers ----------
def tube(pts, widths, per=7):
    """A tapering tube along a smooth line through pts. Returns (path, centreline)."""
    P = [pts[0]] + list(pts) + [pts[-1]]; line = []; ws = []
    for i in range(1, len(P) - 2):
        for k in range(per):
            t = k/per; p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
            line.append(tuple(.5*((2*p1[c]) + (-p0[c]+p2[c])*t + (2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t*t + (-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t**3) for c in (0, 1)))
            ws.append(widths[i-1] + (widths[i]-widths[i-1])*t)
    line.append(pts[-1]); ws.append(widths[-1])
    L, Rr = [], []
    for i, (p, w) in enumerate(zip(line, ws)):
        a = line[max(i-1, 0)]; b = line[min(i+1, len(line)-1)]
        d = math.hypot(b[0]-a[0], b[1]-a[1]) or 1; nx, ny = -(b[1]-a[1])/d, (b[0]-a[0])/d
        L.append((p[0]+nx*w/2, p[1]+ny*w/2)); Rr.append((p[0]-nx*w/2, p[1]-ny*w/2))
    a = line[-2]; b = line[-1]; th = math.atan2(b[1]-a[1], b[0]-a[0]); w = ws[-1]/2
    cap = [(b[0]+math.cos(th+k)*w, b[1]+math.sin(th+k)*w) for k in (math.pi/2*.6, math.pi/2*.2, -math.pi/2*.2, -math.pi/2*.6)]
    poly = L + cap + Rr[::-1]
    return 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in poly) + 'Z', line
def along(line):
    cum = [0]
    for a, b in zip(line, line[1:]): cum.append(cum[-1] + math.dist(a, b))
    def f(x, y):
        i = min(range(len(line)), key=lambda i: (line[i][0]-x)**2 + (line[i][1]-y)**2)
        a = line[max(i-1, 0)]; b = line[min(i+1, len(line)-1)]
        return cum[i], deg(math.atan2(b[1]-a[1], b[0]-a[0])), cum[-1]
    return f
const = lambda v: (lambda x, y: v)

def back_y(x): return 32.4 + (23-x)*.1 if x < 23 else 32.7 if x < 36 else 32.7 - (x-36)*.56
SP_PER = 3.5
def body_stripe(x, y): return ((x - .32*(y-38) + .9*math.sin(y*.55)) / SP_PER) % 1 < .4
def glaze(clip, paths, w=1.0, op=.5, col="#7a340c"):
    return f'<g clip-path="url(#{clip})">' + ''.join(line(d, col, w, op) for d in paths) + '</g>'
def body_glaze(clip):
    out = []; rr = random.Random(5)
    for k in range(3, 14):
        c = (k + .2)*SP_PER; y0 = back_y(c - 1.5) + .2; y1 = 41.6 - rr.uniform(0, 2.2)
        if c > 44: continue
        ys = [y0 + (y1-y0)*i/8 for i in range(9)]
        pts = [(c + .32*(y-38) - .9*math.sin(y*.55), y) for y in ys]
        gap = rr.choice([None, None, 3, 4, 5])
        segs = [pts[:gap], pts[gap+1:]] if gap else [pts]
        for sg in segs:
            if len(sg) > 1: out.append('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in sg))
    return glaze(clip, out, 1.05, .5) + glaze(clip, [d for d in out[::2]], .5, .45, "#5e2606")
def thigh_glaze():
    out = []
    for k in range(9, 16):
        q = (k + .2)*2.9          # .5x + .88y = q
        pts = [(x + .5*math.sin(x*.9), (q - .5*x)/.88) for x in [13 + i*1.4 for i in range(11)]]
        out.append('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts))
    return glaze('cat-tclip', out, 1.0, .5) + glaze('cat-tclip', out[::2], .45, .4, "#5e2606")
def ring_glaze(clip, x0, x1, y0, y1, slope=.25, per=2.5, off=0):
    out = []; k = int(y0/per) - 1
    while (k + .19)*per - off < y1 + 2:
        c = (k + .19)*per - off; k += 1
        if c < y0 - 1: continue
        out.append(f'M{x0:.1f} {c - slope*x0 + .25:.1f} Q{(x0+x1)/2:.1f} {c - slope*(x0+x1)/2 + .6:.1f} {x1:.1f} {c - slope*x1 + .25:.1f}')
    return glaze(clip, out, .85, .5)
def body_pal(x, y):
    x = jit(x, .25); y = jit(y, .5); d = y - back_y(x)
    if x > 46.4 - (y-31)*.42 and y > 32.2: return CREAM if x > 47 - (y-31)*.42 else CREAM + LIGHT
    if y > 43.2: return CREAM + LIGHT[:2]
    if d < 1.1: return BACK + STRIPE[:2]
    if body_stripe(x, y) and y < 42.6: return STRIPE if y < 40.6 else STRIPE[2:] + ORANGE[:2]
    if y > 41.4: return LIGHT
    return (ORANGE + BACK[:1]) if d < 5 else ORANGE + LIGHT[:1]
def body_flow(x, y):
    if x > 44: return 112 + (y-30)*1.2
    if y > 41.5: return 181
    return 177 - (y-33)*1.2 + (8 if x < 20 else 0)
def thigh_pal(x, y):
    x = jit(x, .25); y = jit(y, .4)
    if y < back_y(x) + 1.1: return BACK + STRIPE[:2]
    if ((.5*x + .88*y) / 2.9) % 1 < .4: return STRIPE
    return ORANGE if y < 43 else ORANGE + LIGHT
def ring(y, per=2.5, off=0): return ((y + off) / per) % 1 < .38
def leg_pal(x, y):
    y = jit(y, .35)
    if ring(y + .25*x): return STRIPE[2:] + STRIPE[:1]
    return ORANGE + LIGHT if y < 50 else LIGHT + ORANGE[:2]
def paw_pal(x, y):
    y = jit(y, .4)
    return LIGHT + CREAM[:2] if y > 54.6 else LIGHT + ORANGE[:2]
def far_pal(x, y):
    y = jit(y, .4)
    if y > 54.4: return FARL
    if ring(y + .25*x, off=1.2): return FARS
    return FAR
def head_pal(x, y):
    x = jit(x, .25); y = jit(y, .25)
    line = 30.2 + (58.6 - x)*.62
    if y > line + .5 and x > 49.2: return CREAM
    if y > line - .3 and x > 49.2: return CREAM[:2] + LIGHT
    if y < 25.4 + max(0, x - 53)*.5: return BACK + ORANGE[:2]
    if 52.4 < x < 56.6 and 27.2 < y < 30.2: return LIGHT + ORANGE[:1]
    return ORANGE + LIGHT[:1]
head_flow = lambda x, y: deg(math.atan2(y - 30.6, x - 60.5))
def head_len(x, y):
    d = math.hypot(x - 58.5, y - 30.5); return (.3, .7) if d < 4.5 else (.6, 1.2) if d < 8 else (.9, 1.6)

def line(d, col, w, op=1, extra=''):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'

def head():
    return f'''<path d="{EAR_F}" fill="#6a3a1e"/>
  {fur(EAR_F, 60, const(262), const((.6, 1.3)), const(FAR + FARS[:1]), opacity=.8)}
  <path d="M52.6 24.6 C52.8 22.9 53.1 21.6 53.5 20.9 C54.2 21.8 54.7 23 54.9 24.4Z" fill="#7d4a3c"/>
  <g class="cat-ear">
    <path d="{EAR_N}" fill="url(#cat-earg)"/>
    <path d="M49.5 25 C49.3 22.6 49.7 21 50.2 20 C51.4 21.2 52.4 22.8 52.8 24.6Z" fill="#d9907c"/>
    <path d="M50.3 24.9 C50.2 23.2 50.5 22 50.9 21.4 C51.6 22.3 52.2 23.4 52.5 24.6Z" fill="#b86a5e" opacity=".7"/>
    {fur(EAR_N, 130, const(263), const((.7, 1.5)), lambda x, y: (BACK + ORANGE[:2]) if not (49.4 < x < 52.7 and y > 20.6) else ["#e9b9a0", "#d9907c"], opacity=.78)}
    {fur("M49.3 25.6 L49.5 22.6 L50.6 22.4 L51.6 25.4Z", 34, const(292), const((1.2, 2.4)), const(CREAM), widths=(.14, .2), opacity=.85, curl=.3)}
    {line("M48.3 26 C47.9 22.8 48.7 20.2 49.8 18.6", RIM, .32, .6)}
    {line("M49.8 18.6 C51.5 20.2 53 22.2 53.5 24.8", "#7a3a10", .22, .7)}
  </g>
  <path d="{HEADP}" fill="url(#cat-face)"/>
  <path d="M58.6 30.3 C57.4 30 55.8 30.4 55 31.5 C54.2 32.8 53.4 34.4 51.4 35.5 C53.6 35.7 55.8 34.9 57 33.7 C57.8 33.4 58.4 32.6 58.5 31.7 C58.8 31.2 58.8 30.7 58.6 30.3Z" fill="#fbeeda"/>
  <path d="M47 27.4 C47.6 25.4 49.8 24.2 52 24.2 C53.8 24.2 55.2 25 56.2 26.4 C54 25.6 50.4 25.6 47 27.4Z" fill="#a95515" opacity=".55"/>
  <ellipse cx="49.6" cy="32.6" rx="2.6" ry="2.2" fill="#8a3f16" opacity=".28" filter="url(#cat-soft)"/>
  {fur(HEADP, 1150, head_flow, head_len, head_pal, widths=(.2, .3), opacity=.78, curl=.2)}
  {fur("M46 28.4 L46.4 33.4 L48.6 35.6 L50.6 35 L48.4 30Z", 110, const(150), const((.9, 1.7)), const(ORANGE + LIGHT[:1]), widths=(.2, .3), opacity=.75)}
  <!-- tabby marks: the M over the eye, lines back across the cheek and over the skull -->
  {line("M54.7 27 C54.3 26 53.7 25.1 52.9 24.3 M53.6 27.1 C53 26 52.2 25 51.2 24.3 M55.6 27 C55.5 26.3 55.2 25.7 54.8 25.2 M52.4 27.4 C51.4 26.4 50.2 25.6 49 25.2", "#7c360c", .28, .85)}
  {line("M51 24.6 C49.6 25 48.2 26 47.2 27.4 M51.6 26.3 C50 26.6 48.2 27.6 46.9 29", "#86390a", .3, .6)}
  {line("M52.9 29.3 C51.4 29.6 49.4 30.4 47.4 31.6 M52.8 30.5 C51.4 31.2 49.8 32.4 48.6 33.8 M53.4 31.6 C52.6 32.4 51.8 33.4 51.2 34.4", "#86390a", .3, .75)}
  {line("M55.9 28.9 C56.6 29.3 57.3 29.6 57.9 29.7", "#8a4a22", .22, .6)}
  <!-- nose, mouth, whisker pad -->
  <path d="M57.9 29.5 C58.4 29.2 58.9 29.5 58.95 30 C58.9 30.5 58.6 30.8 58.2 30.75 C57.8 30.4 57.7 29.9 57.9 29.5Z" fill="#e2848a"/>
  <path d="M58.2 29.6 C58.5 29.5 58.75 29.7 58.8 29.95" fill="none" stroke="#f7c0c0" stroke-width=".16" stroke-linecap="round"/>
  <path d="M58.3 30.45 l.35 .12" stroke="#8c3a44" stroke-width=".18" stroke-linecap="round"/>
  {line("M58.25 30.75 C58.2 31.2 58.1 31.6 57.8 31.9 C57.2 32.3 56.5 32.4 55.9 32.2", "#5a2a1a", .22, .85)}
  {line("M57.9 31.95 C57.9 32.6 57.5 33.2 56.9 33.5", "#8a5a40", .18, .5)}
  <path d="M56.2 31.1 h.01 M56.8 31.45 h.01 M56.1 31.7 h.01 M57.1 30.95 h.01 M56.6 30.8 h.01" stroke="#b98a6a" stroke-width=".2" stroke-linecap="round"/>
  <!-- eye -->
  <g transform="translate(54.4 28.8) scale(.86) translate(-54.4 -28.8)">
  <path d="M52.8 28.95 C53.5 27.5 55.2 27.3 56.1 28.3 C55.4 29.8 53.8 30.1 52.8 28.95Z" fill="#f3d9b0" opacity=".75"/>
  {line("M53.1 28.95 C53.9 28.6 55 28.5 55.8 28.6", "#4a220c", .34, .9)}
  <g class="cat-blink">
    <path d="M52.95 28.9 C53.6 27.75 55.1 27.6 55.9 28.35 C55.3 29.6 53.8 29.8 52.95 28.9Z" fill="#1c0f0a"/>
    <ellipse cx="54.45" cy="28.72" rx="1.05" ry=".88" fill="url(#cat-iris)"/>
    <path d="M53.45 28.5 A1.05 .88 0 0 1 55.45 28.5Z" fill="#4d6a1c" opacity=".55"/>
    <ellipse cx="54.6" cy="28.74" rx=".36" ry=".72" fill="#0c0806"/>
    <circle cx="54.2" cy="28.4" r=".2" fill="#fff"/>
    <circle cx="54.85" cy="29.05" r=".09" fill="#fff" opacity=".6"/>
  </g>
  {line("M52.85 28.85 C53.6 27.65 55.2 27.45 56 28.3", "#1c0f0a", .3)}
  {line("M52.9 29 C52.5 29.2 52.2 29.3 51.9 29.3", "#3a1a0a", .26, .8)}
  </g>
  <!-- whiskers and brow hairs -->
  {line("M56.9 31.2 C58.8 31 61 31 62.8 31.5 M56.8 31.5 C58.8 32 60.8 32.9 62.3 34.1 M56.6 31.8 C58 32.8 59.4 34.2 60.2 35.8 M56.4 31.9 C56.6 33.4 56.4 35.2 55.8 36.8", "#fffaf0", .11, .85)}
  {line("M54.9 27.3 C55.6 26.2 56.6 25.2 57.8 24.6 M54.4 27.2 C54.8 25.9 55.5 24.6 56.4 23.6", "#fffaf0", .09, .7)}
  {line("M47.4 25.9 C48.4 24.6 50 24 51.6 24 C53 23.95 54.3 24.4 55.3 25.3", RIM, .22, .38)}'''

def toes(near=True, hind=False):
    X = lambda v: f"{v:.1f}"
    dark, hi, claw = ("#8a4a22", "#fff3de", "#3a2418") if near else ("#3a2018", "#c9a27a", "#20120e")
    out = f'''<g transform="translate({8 - (22.6 if hind else 0)} 11.4) scale(.8)"><path d="M{X(42.3)} 55.1 C{X(42)} 55.8 {X(42.1)} 56.4 {X(42.4)} 56.9 M{X(43.4)} 55 C{X(43.2)} 55.7 {X(43.3)} 56.4 {X(43.6)} 56.9 M{X(44.3)} 55.3 C{X(44.2)} 55.9 {X(44.3)} 56.4 {X(44.5)} 56.9" fill="none" stroke="{dark}" stroke-opacity=".75" stroke-width=".24" stroke-linecap="round"/>
      <path d="M{X(41.5)} 55 q.5 -.55 1 -.1 M{X(42.6)} 54.75 q.5 -.5 1 0 M{X(43.7)} 54.9 q.5 -.35 .9 .2" fill="none" stroke="{hi}" stroke-opacity=".55" stroke-width=".22" stroke-linecap="round"/>
      <path d="M{X(43.3)} 56.6 l.4 .26 l-.45 .04Z M{X(44.3)} 56.55 l.42 .3 l-.48 .03Z M{X(45.05)} 56.5 l.34 .34 l-.42 0Z" fill="{claw}" opacity=".6"/>
      <path d="M{X(40.2)} 56.95 L{X(45)} 56.95" stroke="#2a1410" stroke-opacity=".55" stroke-width=".26" stroke-linecap="round"/></g>'''
    if not hind:   # wrist crease, the carpal pad at the back of the wrist, and the dewclaw
        out += f'''<path d="M40 53 q1.1 .4 2.2 0" fill="none" stroke="{dark}" stroke-opacity=".5" stroke-width=".24" stroke-linecap="round"/>
      <path d="M40 53.7 q-.6 .1 -.55 .7 q.35 .1 .65 -.15Z" fill="{'#c98a78' if near else '#5a3428'}"/>
      <path d="M42.2 53.8 q.4 .3 .4 .8" fill="none" stroke="{dark}" stroke-opacity=".45" stroke-width=".2" stroke-linecap="round"/>'''
    return out

def leg_front(far=False):
    c = 'far' if far else 'near'
    if far:
        f = lambda d, n, fl=const(96), pal=far_pal: fur(d, int(n*.75), fl, const((.6, 1.2)), far_pal, widths=(.22, .32), opacity=.75)
        fills = ('url(#cat-far)',)*3
    else:
        f = lambda d, n, fl=const(96), pal=leg_pal: fur(d, n, fl, const((.6, 1.2)), pal, widths=(.2, .3), opacity=.78)
        fills = ('url(#cat-coat)', 'url(#cat-leg)', 'url(#cat-leg)')
    up_pal = (lambda x, y: body_pal(x, min(y, 42.5)))
    elbow = '' if far else fur("M38.4 41.8 L39.8 41.8 L40 45.4 L38.8 45Z", 26, const(150), const((.7, 1.3)), const(ORANGE + STRIPE[2:3]), opacity=.7)
    tendon = '' if far else line("M40.4 46.5 C40.6 48.6 40.8 50.6 41 52.4", "#f6d2a0", .26, .35) + line("M42.1 45 C42.2 47.6 42.1 50 41.9 52.4", "#7a3a10", .26, .28)
    return f'''<g class="cat-fa {c}"><path d="{F_UP}" fill="{fills[0]}"/>{f(F_UP, 330, lambda x, y: 100 + (x-40)*3, up_pal)}
      <g class="cat-fb {c}"><path d="{F_FORE}" fill="{fills[1]}"/>{f(F_FORE, 260)}{'' if far else ring_glaze('cat-foclip', 38.4, 42.9, 44, 52, .25)}{tendon}{elbow}
        <g class="cat-fc {c}"><path d="{F_PAW}" fill="{fills[2]}"/>{f(F_PAW, 150, lambda x, y: 94 if y < 54.6 else 24, paw_pal)}{toes(not far)}</g></g></g>'''

def leg_hind(far=False):
    c = 'far' if far else 'near'
    if far:
        f = lambda d, n, fl, pal=far_pal: fur(d, int(n*.75), fl, const((.6, 1.2)), far_pal, widths=(.22, .32), opacity=.75)
        fills = ('url(#cat-far)',)*4
    else:
        f = lambda d, n, fl, pal=leg_pal: fur(d, n, fl, const((.6, 1.3)), pal, widths=(.2, .3), opacity=.78)
        fills = ('url(#cat-coat)', 'url(#cat-coat)', 'url(#cat-leg)', 'url(#cat-leg)')
    hock = '' if far else line("M16.4 50.2 C16.5 52 16.9 53.8 17.4 55.2", "#7a3a10", .26, .35) + line("M18.5 50.8 C18.9 52.4 19.2 54 19.4 55.4", "#f6d2a0", .24, .35) + '<path d="M16.1 49.4 C15.7 49.9 15.8 50.6 16.3 50.9 C16.9 50.6 17.1 50 16.9 49.5Z" fill="#b9621a" opacity=".8"/>'
    shade = '' if far else f'<path d="M14.6 36 C14 40 15.6 44 19.4 46.6 L21.4 46.8 C17.6 43.6 16 39.6 16.4 35.4Z" fill="#7a3410" opacity=".35" filter="url(#cat-soft)"/><ellipse cx="21.6" cy="39.4" rx="3.2" ry="4.4" fill="#f0b060" opacity=".3" filter="url(#cat-soft)"/>'
    return f'''<g class="cat-ha {c}">
      <g class="cat-hb {c}">
        <g class="cat-hc {c}"><path d="{H_MET}" fill="{fills[2]}"/>{f(H_MET, 130, const(82))}{hock}
          <g class="cat-hd {c}"><path d="{H_TOE}" fill="{fills[3]}"/>{f(H_TOE, 120, lambda x, y: 30 if y > 55 else 60, paw_pal)}{toes(not far, True)}</g></g>
        <path d="{H_GASK}" fill="{fills[1]}"/>{f(H_GASK, 230, const(128), (lambda x, y: (STRIPE if ring(y - .5*x, 2.4) else ORANGE + LIGHT[:1])) )}</g>
      <path d="{H_THIGH}" fill="{fills[0]}"/>{shade}{f(H_THIGH, 760, lambda x, y: 150 - (y-34)*3.4, thigh_pal)}{'' if far else thigh_glaze() + '<g class="cat-sitsh">' + line('M25.5 35.6 C26.6 39.6 26.2 43.6 24.5 46.4 C22.8 46.9 21 46.9 19.6 46.6', '#4a1c08', .8, .5, ' filter="url(#cat-soft2)"') + '</g>'}
      {'' if far else fur(H_THIGH, 120, lambda x, y: 150 - (y-34)*3.4, const((.9, 1.6)), lambda x, y: LIGHT[:2] + ORANGE[2:3], widths=(.14, .2), opacity=.45, curl=.6)}</g>'''

# tail held up: base, middle, and a tip that hooks forward
TWID = [3.5, 3.3, 3.0, 2.9, 2.8, 2.6, 2.3, 1.7]
def tail_up():
    whole, cl = tube(TPTS, TWID); al = along(cl)
    def pal(x, y):
        s, _, tot = al(x, y); s = jit(s, .3)
        if s > tot - 3.2: return STRIPE
        return STRIPE if (s / 3.0) % 1 < .42 else (ORANGE + LIGHT[:1])
    flow = lambda x, y: al(x, y)[1]
    segs = []
    for a, b in ((0, 3), (2, 5), (4, 8)):
        d, _ = tube(TPTS[a:b] if b < 8 else TPTS[a:], TWID[a:b] if b < 8 else TWID[a:])
        segs.append(f'<path d="{d}" fill="url(#cat-tailg)"/>{fur(d, 330, flow, const((.9, 1.9)), pal, widths=(.2, .3), opacity=.78, curl=.3)}')
    rim1 = line("M14 33.6 C12.4 30.6 11 28 10.2 25.4", RIM, .3, .45)
    rim2 = line("M9.5 24.6 C8.9 22.4 8.8 20.4 9 18.6", RIM, .3, .45)
    rim3 = line("M9 18.4 C9.4 15.6 11 13.2 13.4 12.2", RIM, .3, .5)
    return f'''<g class="cat-t1"><g class="cat-tail">{segs[0]}{rim1}<g class="cat-t2">{segs[1]}{rim2}<g class="cat-t3">{segs[2]}{rim3}</g></g></g></g>'''

# tail wrapped round the feet (sitting): drawn in front of everything
WPTS = [(23.6, 54.9), (25.6, 55.6), (27.8, 55.85), (30, 55.9), (32, 55.8), (33.8, 55.3), (35.2, 54.3)]
WWID = [3.4, 3.2, 3.0, 2.8, 2.6, 2.3, 1.7]
def tail_wrap():
    whole, cl = tube(WPTS, WWID); al = along(cl)
    def pal(x, y):
        s, _, tot = al(x, y); s = jit(s, .3)
        if s > tot - 3.2: return STRIPE
        if y > 56.3: return STRIPE[1:4] + BACK[:1]
        return STRIPE if (s / 3.0) % 1 < .42 else (ORANGE + LIGHT[:1])
    flow = lambda x, y: al(x, y)[1]
    d1, _ = tube(WPTS[:5], WWID[:5]); d2, _ = tube(WPTS[4:], WWID[4:])
    return f'''<g class="cat-wrap"><path d="{d1}" fill="url(#cat-wrapg)"/>{fur(d1, 420, flow, const((.7, 1.4)), pal, widths=(.2, .3), opacity=.8, curl=.3)}
    {line("M24.6 53.5 C26.6 54.3 29 54.6 31.6 54.5", "#ffd9a0", .24, .4)}
    <g class="cat-wtip"><path d="{d2}" fill="url(#cat-wrapg)"/>{fur(d2, 170, flow, const((.8, 1.6)), pal, widths=(.2, .3), opacity=.8, curl=.3)}</g></g>'''

def scap(far=False):
    if far: return f'<g transform="translate(1.7 -.1)"><g class="cat-scap far"><path d="{SCAP}" fill="#7b4a2e"/>{fur(SCAP, 70, const(176), const((.8, 1.5)), const(FAR + FARS[:1]), opacity=.75)}</g></g>'
    return f'''<g class="cat-scap near"><path d="{SCAP}" fill="#c46c1f"/>{fur(SCAP, 150, const(172), const((.9, 1.7)), lambda x, y: (BACK + STRIPE[:2]) if jit(y, .3) < 32.2 or body_stripe(x, y) else ORANGE, widths=(.2, .3), opacity=.76)}
      {line("M35.8 32.2 C37 30.8 39.8 30.5 41.4 31.6", RIM, .3, .4)}</g>'''

def rim(x0, x1):
    pts = [(x, back_y(x) - .1) for x in [x0 + (x1-x0)*i/12 for i in range(13)]]
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' L' + ' L'.join(f'{x:.1f} {y+.8:.1f}' for x, y in pts[::-1]) + 'Z'
    return fur(d, int((x1-x0)*2.6), const(180), const((.6, 1.2)), const([RIM, "#e9c9a6", "#c9cfe6"]), widths=(.12, .18), opacity=.42, curl=.15)
trunk_len = lambda x, y: (.7, 1.3) if x > 44 else (.45, .9) if y > 41.2 else (.7, 1.5)
def trunk(d, n, clip):
    return f'''<path d="{d}" fill="url(#cat-coat)"/>
    <g clip-path="url(#{clip})">
      <path d="M13 33 C20 31.4 30 32 37 31 C40 30.2 43 28.6 45 26.6 L46 28.6 C43.6 31 40.6 32.6 37 33.2 C30 34 20 33.6 14 35Z" fill="#8f4510" opacity=".6" filter="url(#cat-soft)"/>
      <ellipse cx="46" cy="38.6" rx="2.6" ry="6.5" fill="#fff6e6" opacity=".8" filter="url(#cat-soft)" transform="rotate(24 46 38.6)"/>
      <ellipse cx="31" cy="44.8" rx="12" ry="1.5" fill="#fff0d6" opacity=".75" filter="url(#cat-soft)"/>
      <ellipse cx="32" cy="43.2" rx="9" ry="1.6" fill="#5a2a3a" opacity=".22" filter="url(#cat-soft)"/>
      <ellipse cx="32" cy="37" rx="5.4" ry="3" fill="#f6b25e" opacity=".35" filter="url(#cat-soft)"/>
    </g>
    {fur(d, n, body_flow, trunk_len, body_pal, widths=(.2, .3), opacity=.78, curl=.3)}
    {body_glaze(clip)}
    {fur(d, n//7, body_flow, lambda x, y: (.5, 1.0) if y > 41 or x > 44 else (1.1, 1.9), lambda x, y: (LIGHT[:2] if not body_stripe(x, y) else ORANGE[:2]) if x < 44 else CREAM[:3], widths=(.13, .18), opacity=.42, curl=.6)}'''

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" class="an an-cat" viewBox="0 0 64 64" data-walk="{W:g}" data-sit="{S:g}" data-rise="{RISE:g}">
<defs>
  <linearGradient id="cat-coat" gradientUnits="userSpaceOnUse" x1="0" y1="30" x2="0" y2="46"><stop offset="0" stop-color="#a85a18"/><stop offset=".3" stop-color="#d07c2a"/><stop offset=".72" stop-color="#e39a4a"/><stop offset="1" stop-color="#f6dcb4"/></linearGradient>
  <linearGradient id="cat-leg" gradientUnits="userSpaceOnUse" x1="0" y1="42" x2="0" y2="57"><stop offset="0" stop-color="#d98a38"/><stop offset=".6" stop-color="#e8a556"/><stop offset="1" stop-color="#f5cf9c"/></linearGradient>
  <linearGradient id="cat-far" gradientUnits="userSpaceOnUse" x1="0" y1="32" x2="0" y2="57"><stop offset="0" stop-color="#5e3524"/><stop offset=".6" stop-color="#7b4a2e"/><stop offset="1" stop-color="#a06e48"/></linearGradient>
  <linearGradient id="cat-face" gradientUnits="userSpaceOnUse" x1="0" y1="24" x2="0" y2="35.5"><stop offset="0" stop-color="#b9621a"/><stop offset=".45" stop-color="#de8c36"/><stop offset="1" stop-color="#f0bc7c"/></linearGradient>
  <linearGradient id="cat-earg" gradientUnits="userSpaceOnUse" x1="0" y1="18.5" x2="0" y2="26"><stop offset="0" stop-color="#9c4c12"/><stop offset="1" stop-color="#cf7a28"/></linearGradient>
  <linearGradient id="cat-tailg" gradientUnits="userSpaceOnUse" x1="8" y1="0" x2="16" y2="0"><stop offset="0" stop-color="#a85a18"/><stop offset="1" stop-color="#dc8a34"/></linearGradient>
  <linearGradient id="cat-wrapg" gradientUnits="userSpaceOnUse" x1="0" y1="53.4" x2="0" y2="57.4"><stop offset="0" stop-color="#e39a4a"/><stop offset="1" stop-color="#8f4510"/></linearGradient>
  <radialGradient id="cat-iris" gradientUnits="userSpaceOnUse" cx="54.55" cy="28.8" r="1.1"><stop offset="0" stop-color="#e6d45a"/><stop offset=".55" stop-color="#b7c244"/><stop offset="1" stop-color="#6f9a34"/></radialGradient>
  <filter id="cat-soft2" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation=".35"/></filter>
  <filter id="cat-soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation=".9"/></filter>
  <clipPath id="cat-ground"><rect x="-10" y="-10" width="84" height="67.45"/></clipPath>
  <clipPath id="cat-tclip"><path d="{H_THIGH}"/></clipPath>
  <clipPath id="cat-foclip"><path d="{F_FORE}"/></clipPath>
  <clipPath id="cat-mclip"><path d="{MID}"/></clipPath>
  <clipPath id="cat-rclip"><path d="{REAR}"/></clipPath>
  <clipPath id="cat-fclip"><path d="{FRONT}"/></clipPath>
</defs>
<style>
  {CSS}
</style>
<!-- An adult ginger mackerel tabby in profile, facing right. One rig: the wrapper's class (moving, rising, settling, or none = sitting) poses it. -->
<ellipse class="cat-shadow" cx="31" cy="57.7" rx="17" ry="1.5" fill="#000" opacity=".42"/>
<g clip-path="url(#cat-ground)"><g class="cat-root">
  <g class="cat-pose"><g class="cat-loin">
    {tail_up()}
    <g transform="translate({HDX} {HDY})">{leg_hind(True)}</g>
    {trunk(REAR, 1700, 'cat-rclip')}
    {rim(13, 30)}
  </g>{scap(True)}</g>
  <g transform="translate({FDX} 0)">{leg_front(True)}</g>
  <g class="cat-pose">
    <g class="cat-breath">{trunk(FRONT, 2700, 'cat-fclip')}</g>
    <g class="cat-mid">{trunk(MID, 1300, 'cat-mclip')}{rim(23, 36)}</g>
    {scap()}
    {rim(28, 46)}
    <g class="cat-loin">{leg_hind()}</g>
  </g>
  <g class="cat-sitsh"><path d="M37.6 38 C37.2 44 38 50 38.6 56.6 L44.4 56.6 C43.8 50 44.2 44 44.4 39Z" fill="#3a1626" opacity=".5" filter="url(#cat-soft)"/></g>
  {leg_front()}
  <g class="cat-pose">
    {fur("M43.6 29.6 L46.4 27.2 L49.4 33.2 C48.8 36 47 39.6 44.8 42.6 L42.6 39 C43.8 36 44 32.6 43.6 29.6Z", 300, lambda x, y: 110 + (y-30)*1.2, const((.7, 1.3)), lambda x, y: body_pal(x, y), widths=(.2, .3), opacity=.76, curl=.3)}
    <g class="cat-neck"><g class="cat-headidle"><g transform="translate({NECK[0]} {NECK[1]}) scale(.84) translate({-NECK[0]} {-NECK[1]})">{head()}</g></g></g>
  </g>
</g></g>
{tail_wrap()}
</svg>
'''
(HERE / 'cat.svg').write_text(svg, encoding='utf-8')
print(len(svg), 'bytes; walk', W, 'sit', S, 'rise', RISE)
