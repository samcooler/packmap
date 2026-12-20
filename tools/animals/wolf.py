"""Paints the wolf: writes wolf.svg next to this file. Then run tools/render_animal.py wolf."""
import math, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from furlib import fur
random.seed(23)
R=random
RIM='#cfe0ff'
SADDLE=["#14121a","#22202b","#35323f","#55505e","#6d6775"]
FLANK=["#55505e","#6d6775","#7d7682","#978e92","#a8947c","#4a4654"]
BELLY=["#d9cfc0","#f4ecdf","#fffaf0","#bfb3a4","#a39a99"]
CHEST=["#f4ecdf","#ffffff","#e2d8c9","#cfc5b8","#b3a79a"]
LEGP=["#f4ecdf","#e9dfd0","#d6cbbb","#c2b6a6","#a89c90"]
FARP=["#262431","#35323f","#4a4654","#5f5a68"]
def far_pal(x,y):   # the far-side legs: the same coat in shadow, a little cooler
    y=jit(y,1.5)
    return ["#35323f","#4a4654","#5f5a68"] if y<36 else ["#4a4654","#5f5a68","#77707c","#8a838c"] if y<44 else ["#77707c","#8d8690","#a39a9c","#b3a9a6"]
TAILT=["#35323f","#55505e","#7d7682","#978e92","#b3a79a"]
TIP=["#0f0d14","#1c1a24","#2c2a37"]

# ---------- shapes (walk pose, facing right; ground at y=57) ----------
WBODY="M14.4 31.6 C15 27.4 21.4 26 28 27 C33 27.7 36.8 26.2 39.8 23.2 L45.6 18.2 L49 29.6 C47 33 45.6 36 44 38.8 C40.8 41.6 34.4 40.8 30 39.4 C26 38.2 23 37.4 21 38.6 C16.6 39.6 13.6 36.4 14.4 31.6Z"
WTAIL="M17 29.2 C12.2 30.4 8.4 36 7.4 43.4 C7 47.6 8.4 51 10.4 51.2 C12.4 46.8 15.6 41.6 19.6 37Z"
F_UP="M35 30 C34.4 35 36 39.6 38 41.6 L42.2 41.4 C43.8 38 44 33.6 42.8 30Z"
F_FORE="M37.8 39.2 C37.5 42.4 38.4 46.4 39 49.6 C39.7 50.3 41.1 50.3 41.8 49.6 C42.3 46 42.8 42.6 42.6 39.2Z"
F_PAW="M38.9 48.4 C38.1 49.4 38 50.6 38.9 51.3 L39.4 53.6 C38.6 54.4 38.3 55.6 38.8 56.4 C39 56.9 39.6 57 40.2 57 L44.6 57 C45.4 56.9 45.6 56 45.2 55.3 C44.6 54.4 43.4 53.9 42.6 53.6 L42 48.4Z"
H_THIGH="M14.4 30.6 C13.8 36 16.4 40.8 21.6 43.6 L26.2 41.8 C27.6 37.6 27.2 33 25.6 29.4Z"
H_GASK="M21.2 40.4 C19.4 43.4 17.6 46 16.4 48.2 C17 49.6 18.6 50.4 19.8 50 C21.8 47.6 24.6 45.2 26.4 42.6Z"
H_PAW="M16.4 47.8 C16.8 50.2 17.6 52.8 18.2 53.8 C17.4 54.6 17.1 55.6 17.6 56.4 C17.8 56.9 18.4 57 19 57 L23.4 57 C24.2 56.9 24.4 56 24 55.3 C23.4 54.4 22.4 53.9 21.6 53.6 C20.8 52.4 20.3 51 19.9 49.4Z"
HEADP="M42.4 23 C42.2 17.6 47.4 14.4 51.6 16 C53 16.6 54 18 54.6 19.6 C56.8 20.6 59.6 22 61.4 23.4 C62.4 24.2 62.4 25.6 61.6 26.2 L60.4 26.8 C60.6 27.4 60.2 28 59.4 28.2 L54.6 30 C52 32 47.6 32.8 45 31 C43 29.4 42.4 26 42.4 23Z"
EAR_N="M46.2 17.6 C46 13.6 47.3 11 49 9.2 C50.7 11.1 52.2 13.4 52.8 16.6Z"
EAR_F="M43.4 18.4 C43.4 14.8 44.3 12.4 45.6 10.8 C46.9 12.5 47.9 14 48.3 16.8Z"
# ---------- shapes (sit pose) ----------
SBODY="M36.6 16.6 C30 21.6 22.4 32.6 18.2 43.8 C16 50 16.4 55 19.2 57 L33.8 57 C34 53.4 32.2 50.4 29.8 48.4 C33.6 47.4 36.8 45.4 37.8 42.4 L45.8 41.6 C47 36 46.8 31 45.2 26.4 L44.8 21.4Z"
STAIL="M20 51.2 C14.6 50.4 8.4 52.2 5.4 55.4 C4.6 56.6 5.4 57.5 7 57.5 L21 57.5Z"
S_LEGN="M39.8 36 C39.2 42 40 49 40.8 54.6 C40 55.6 40 57 41.4 57 L45.6 57 C46.4 56.2 46 54.9 44.6 54.5 C44.6 49 45.8 42 46 36Z"
S_LEGF="M35.8 37 C35.4 43 36.2 49.4 36.8 54.6 C36 55.6 36 57 37.4 57 L41.4 57 C42.2 56.2 41.8 54.9 40.4 54.5 C40.4 49.4 41.2 43 41.4 37Z"
S_FOOT="M23.6 53 C27 52.4 31 52.6 33.6 53.3 C35.4 53.8 35.8 55.8 34.8 57 L21.6 57Z"

jit=lambda v,s=1.2: v+R.gauss(0,s)
def torso_pal(x,y):
    y=jit(y)
    if x>41.5: return (SADDLE+FLANK) if y<26 else (FLANK if y<29 else CHEST)
    return SADDLE if y<30.4 else FLANK if y<36 else BELLY
def torso_flow(x,y): return 112 if x>41 else 172-(y-27)*1.6
def torso_len(x,y): return (2.6,4.4) if x>40 else (1.6,3.2)
def leg_pal(x,y):
    y=jit(y,1.5)
    return SADDLE+FLANK if y<34 else FLANK if y<42 else LEGP
def sdist(x,y): return ((x-36.6)*27.4-(y-16.6)*(-18.6))/33.1   # distance right of the sitting back line
def sit_pal(x,y):
    d=jit(sdist(x,y),1)
    if y>45 and x<34: return FLANK if d<6 else FLANK+BELLY
    return SADDLE if d<4.8 else FLANK if d<9.6 else CHEST
def sit_flow(x,y):
    if y>45 and x<34: return 150
    return 122-min(sdist(x,y),10)*2.6
def head_pal(x,y):
    y=jit(y,.6)
    if y>26 or (x>55 and y>24.2): return CHEST
    if y<19.4+max(0,x-52.5)*.6: return SADDLE
    return FLANK+["#a89c92","#cfc5b8"]
def head_flow(x,y): return math.degrees(math.atan2(y-25.4,x-62.5))
def head_len(x,y):
    d=math.hypot(x-61,y-25); return (.4,.9) if d<8 else (.8,1.6) if d<13 else (1.3,2.5)

def head():
    return f'''<path d="{EAR_F}" fill="#211f2a"/>
  {fur(EAR_F, 60, lambda x,y: 250, lambda x,y:(.8,1.6), lambda x,y: SADDLE[:3], opacity=.7)}
  <path d="{EAR_N}" fill="#35323f"/>
  <path d="M47.7 16.6 C47.7 13.9 48.3 12.4 49.2 11.4 C50 12.6 50.8 14.2 51.2 16.1Z" fill="#b9a591"/>
  {fur(EAR_N, 90, lambda x,y: 262, lambda x,y:(.8,1.8), lambda x,y: (["#e9dfd0","#cbb9a6","#fffaf0"] if 47.9<x<51 and y>11.5 else SADDLE[1:]), opacity=.75)}
  <path d="M46.4 17 C46.3 13.6 47.5 11.2 49 9.6" fill="none" stroke="{RIM}" stroke-opacity=".85" stroke-width=".4" stroke-linecap="round"/>
  <path d="{HEADP}" fill="url(#wolf-face)"/>
  <path d="M43 21.6 C44 17.6 48 15.4 51.4 16.4 C52.6 17 53.6 18.2 54.2 19.6 L57.4 21.2 C55 21.2 52.6 20.6 50.8 19.8 C47.6 20 45 21.6 43.4 24.4Z" fill="#2b2835" opacity=".8"/>
  <path d="M47 26.4 C50 24 54.4 23.8 57.6 24.8 L61 26.4 L60.4 26.9 C60.6 27.4 60.2 28 59.4 28.2 L54.6 30 C52 32 47.8 32.8 45.2 31 C45.2 29 45.8 27.4 47 26.4Z" fill="#f4ecdf"/>
  {fur(HEADP, 900, head_flow, head_len, head_pal, widths=(.24,.36), opacity=.72, curl=.25)}
  {fur("M42.4 24 L43.2 29 L45.4 31.4 L49 32.4 L47 28 Z", 130, lambda x,y: 140, lambda x,y:(1.8,3.4), lambda x,y: CHEST, widths=(.26,.38), opacity=.8)}
  <path d="M50.2 19.7 C51 18.9 52.4 18.8 53.4 19.3 C52.3 19.8 51.2 20 50.2 19.7Z" fill="#efe6d8" opacity=".9"/>
  <path d="M59.3 23.1 C60.8 22.7 62.3 23.8 62.1 25 C61.9 26.1 60.8 26.6 60 26.3 C58.8 25.8 58.5 24 59.3 23.1Z" fill="#100d16"/>
  <path d="M59.9 23.5 C60.5 23.2 61.1 23.4 61.4 23.8" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width=".3" stroke-linecap="round"/>
  <path d="M53.6 28.7 C55.8 28.7 58.4 27.9 60.4 26.9" fill="none" stroke="#1d1824" stroke-width=".5" stroke-linecap="round"/>
  <g class="wolf-blink">
    <path d="M50.1 21.8 C51 20.2 53.2 19.9 54.4 20.9 C53.4 22.2 51.4 22.6 50.1 21.8Z" fill="#100d16"/>
    <ellipse cx="52.4" cy="21.2" rx=".98" ry=".8" fill="#f2a92e"/>
    <path d="M51.5 20.95 A.98 .8 0 0 1 53.3 20.95Z" fill="#b8741a" opacity=".7"/>
    <circle cx="52.5" cy="21.2" r=".4" fill="#100d16"/>
    <circle cx="52.1" cy="20.85" r=".2" fill="#fff"/>
  </g>
  <path d="M49.9 21.4 C51 20.2 52.8 19.8 54.2 20.5" fill="none" stroke="#100d16" stroke-width=".35" stroke-linecap="round"/>
  <path d="M42.9 21.4 C43.8 17.6 47.8 15.2 51.4 16.2" fill="none" stroke="{RIM}" stroke-opacity=".7" stroke-width=".4" stroke-linecap="round"/>'''
HEAD='<g transform="translate(44 26) scale(.97 .88) translate(-44 -26)">'+head()+'</g>'

def toes(dx=0, front=True):
    """Toes, knuckles and claws of a paw (drawn for the front paw; dx shifts it to the hind paw). Front paws also get a wrist crease, carpal pad and dewclaw."""
    X=lambda v: f"{v+dx:.1f}"
    out=f'''<path d="M{X(40.6)} 54.5 C{X(40.2)} 55.4 {X(40.3)} 56.3 {X(40.7)} 56.9 M{X(42.2)} 54.3 C{X(41.9)} 55.3 {X(42)} 56.2 {X(42.4)} 56.9 M{X(43.7)} 54.6 C{X(43.5)} 55.5 {X(43.6)} 56.3 {X(44)} 56.9" fill="none" stroke="#5d5249" stroke-opacity=".75" stroke-width=".32" stroke-linecap="round"/>
      <path d="M{X(39.6)} 54.6 q.5 -.7 1.1 -.2 M{X(41)} 54.1 q.6 -.6 1.2 0 M{X(42.6)} 54.2 q.6 -.5 1.2 .2 M{X(44)} 54.8 q.5 -.2 .9 .4" fill="none" stroke="#fffaf0" stroke-opacity=".9" stroke-width=".3" stroke-linecap="round"/>
      <path d="M{X(41.2)} 56.3 l1 .6 l-1.1 .1Z M{X(42.9)} 56.3 l1 .6 l-1.1 .1Z M{X(44.7)} 56.2 l1.1 .7 l-1.2 .1Z" fill="#17131d"/>
      <path d="M{X(39)} 56.95 L{X(45)} 56.95" stroke="#2a2430" stroke-opacity=".6" stroke-width=".3" stroke-linecap="round"/>'''
    if front: out+=f'''<path d="M{X(39.3)} 49.7 q1.4 .6 2.8 0" fill="none" stroke="#6b6058" stroke-opacity=".55" stroke-width=".3" stroke-linecap="round"/>
      <path d="M{X(39.2)} 51.6 q-1 .2 -.9 1.2 q.5 .1 1 -.3Z" fill="#e2d8c9"/><path d="M{X(38.3)} 52.7 l-.3 .7 l.7 -.4Z" fill="#17131d"/>'''
    return out
paw_flow=lambda x,y: 96 if y<54 else 22
def leg_front(far=False):
    c="far" if far else "near"
    if far:
        f=lambda d,n,fl=lambda x,y:97: fur(d,int(n*1.3),fl,lambda x,y:(.8,1.6),far_pal,widths=(.26,.4),opacity=.7)
        fills=("url(#wolf-far)",)*3; tz=""
    else:
        f=lambda d,n,fl=lambda x,y:98: fur(d,int(n*1.5),fl,lambda x,y:(.8,1.8),leg_pal,widths=(.26,.4),opacity=.72)
        fills=("url(#wolf-coat)","url(#wolf-leg)","url(#wolf-leg)"); tz=toes()
    k=.6 if far else 1
    feather=fur("M37.6 39.2 L38.8 39.2 L39.6 49.4 L38.8 49.4Z", 46, lambda x,y:148, lambda x,y:(1.2,2.4), far_pal if far else (lambda x,y: FLANK[2:]+LEGP), opacity=.7)
    stripe="" if far else fur("M41.6 40 L42.8 40 L42.2 49.4 L41.4 49.4Z", 22, lambda x,y:92, lambda x,y:(.7,1.4), lambda x,y:["#7d7682","#55505e"], opacity=.55)
    return f'''<g class="wolf-fa {c}"><path d="{F_UP}" fill="{fills[0]}"/>{f(F_UP,int(230*k))}
      <g class="wolf-fb {c}"><path d="{F_FORE}" fill="{fills[1]}"/>{f(F_FORE,int(170*k))}{stripe}
{feather}
        <g class="wolf-fc {c}"><path d="{F_PAW}" fill="{fills[2]}"/>{f(F_PAW,int(110*k),paw_flow)}{tz}</g></g></g>'''
def leg_hind(far=False):
    c="far" if far else "near"
    if far:
        f=lambda d,n,a=100: fur(d,int(n*1.3),(a if callable(a) else (lambda x,y:a)),lambda x,y:(.8,1.8),far_pal,widths=(.26,.4),opacity=.7)
        fills=("url(#wolf-far)",)*3; tz=""
    else:
        f=lambda d,n,a=100: fur(d,int(n*1.5),(a if callable(a) else (lambda x,y:a)),lambda x,y:(1,2.4),leg_pal,widths=(.26,.4),opacity=.72)
        fills=("url(#wolf-coat)","url(#wolf-leg)","url(#wolf-leg)"); tz=toes(-21.2,False)
    k=.6 if far else 1
    return f'''<g class="wolf-ha {c}"><path d="{H_THIGH}" fill="{fills[0]}"/>{f(H_THIGH,int(380*k),118)}
      <g class="wolf-hb {c}"><path d="{H_GASK}" fill="{fills[1]}"/>{f(H_GASK,int(150*k),128)}
        <g class="wolf-hc {c}"><path d="{H_PAW}" fill="{fills[2]}"/>{f(H_PAW,int(120*k),lambda x,y: 80 if y<54 else 22)}{tz}</g></g></g>'''

def tail(d, flow, tipfn):
    return f'''<path d="{d}" fill="url(#wolf-tailg)"/>{fur(d, 850, flow, lambda x,y:(2.4,4.6), lambda x,y: TIP if tipfn(x,y) else TAILT, widths=(.3,.44), opacity=.7, curl=.7)}'''

# ---------- skeleton: one rig, posed by joint angles ----------
# Each joint: pivot, its angle when sitting, and its walk cycle as (percent, degrees, lift in px).
# Legs are on the ground for the first 60% of the cycle (paw flat and level), then lift, fold and reach forward.
T = 1.3          # seconds per walk cycle
RISE = 1.0       # seconds to stand up; sitting down takes the same
JOINTS = {
  'fa': ((38.8, 32),   0, [(0,-17,1),(28,0,0),(60,19,1.1),(80,4,0),(100,-17,1)]),          # shoulder
  'fb': ((40.2, 40.4), 0, [(0,0,0),(55,0,0),(66,24,0),(80,46,0),(92,12,0),(100,0,0)]),     # elbow
  'fc': ((40.4, 49.6), 0, [(0,17,0),(28,0,0),(55,-15,0),(62,10,0),(78,50,0),(92,22,0),(100,17,0)]),   # wrist
  'ha': ((20.4, 31.6), -6, [(0,-13,.8),(26,1,0),(60,19,1),(80,2,0),(100,-13,.8)]),         # hip
  'hb': ((24, 41.6),   54, [(0,-4,0),(30,4,0),(60,10,0),(78,34,0),(92,8,0),(100,-4,0)]),   # knee
  'hc': ((18.2, 49),  -78, [(0,17,0),(30,-5,0),(58,-28,0),(70,-42,0),(84,-24,0),(100,17,0)]),   # hock
}
# Lateral-sequence walk: near hind, near fore, far hind, far fore, a quarter cycle apart.
PHASE = {('ha','near'):0, ('hb','near'):0, ('hc','near'):0, ('fa','near'):.75, ('fb','near'):.75, ('fc','near'):.75,
         ('ha','far'):.5, ('hb','far'):.5, ('hc','far'):.5, ('fa','far'):.25, ('fb','far'):.25, ('fc','far'):.25}
POSE_SIT, HEAD_SIT, TAIL_SIT = -42, 33, 96      # whole trunk tips back about the shoulder; head stays level; tail lies on the ground

def at(keys, pct):
    for (p0,a0,y0),(p1,a1,y1) in zip(keys, keys[1:]):
        if p0 <= pct <= p1:
            u = (pct-p0)/(p1-p0) if p1 > p0 else 0
            return a0+(a1-a0)*u, y0+(y1-y0)*u
    return keys[-1][1], keys[-1][2]
tf = lambda a, y=0: (f'translateY({y:.2f}px) ' if y else '') + f'rotate({a:.1f}deg)'

css = ['.an-wolf * { transform-box: view-box; }']
for (j, side), ph in PHASE.items():
    (ox, oy), sit, keys = JOINTS[j]
    sel, nm = f'.an-wolf .wolf-{j}.{side}', f'wolf-{j}-{side}'
    a0, y0 = at(keys, ph*100)
    css += [f'{sel} {{ transform-origin: {ox}px {oy}px; transform: {tf(sit)}; }}',
            f'.moving {sel} {{ animation: wolf-{j} {T}s linear infinite; animation-delay: -{ph*T:.3f}s; }}',
            f'.rising {sel} {{ animation: {nm}-up {RISE}s ease-in-out both; }}',
            f'.settling {sel} {{ animation: {nm}-up {RISE}s ease-in-out both reverse; }}',
            f'@keyframes {nm}-up {{ 0%, 22% {{ transform: {tf(sit)}; }} 100% {{ transform: {tf(a0, y0)}; }} }}']
for j, (_, _, keys) in JOINTS.items():
    css.append(f'@keyframes wolf-{j} {{ ' + ' '.join(f'{p}% {{ transform: {tf(a, y)}; }}' for p, a, y in keys) + ' }')
def simple(cls, origin, sit, stand, extra='', mid=None):
    """A part with one sitting angle and one standing angle, tweened when rising or settling."""
    return [f'.an-wolf .{cls} {{ transform-origin: {origin}; transform: rotate({sit}deg); }}',
            f'.rising .an-wolf .{cls} {{ animation: {cls}-up {RISE}s ease-in-out both; }}',
            f'.settling .an-wolf .{cls} {{ animation: {cls}-up {RISE}s ease-in-out both reverse; }}',
            f'@keyframes {cls}-up {{ 0% {{ transform: rotate({sit}deg); }} ' + (f'{mid[0]}% {{ transform: rotate({mid[1]}deg); }} ' if mid else '') + f'100% {{ transform: rotate({stand}deg); }} }}', extra]
css += simple('wolf-pose', '38.8px 32px', POSE_SIT, 0, '.moving .an-wolf .wolf-pose { transform: none; }', mid=(24, POSE_SIT+3))
css += simple('wolf-unpose', '38.8px 32px', -POSE_SIT, 0, '.moving .an-wolf .wolf-unpose { transform: none; }', mid=(24, -POSE_SIT-3))
css += simple('wolf-neck', '44px 26px', HEAD_SIT, -1.4, f"""
  .an-wolf .wolf-neck {{ animation: wolf-howl 9s ease-in-out infinite; }}
  .moving .an-wolf .wolf-neck {{ animation: wolf-nod {T/2}s ease-in-out infinite alternate; }}
  @keyframes wolf-howl {{ 0%, 58%, 100% {{ transform: rotate({HEAD_SIT}deg); }} 66%, 90% {{ transform: rotate({HEAD_SIT-38}deg); }} }}
  @keyframes wolf-nod {{ from {{ transform: rotate(-1.4deg); }} to {{ transform: rotate(2.4deg); }} }}""", mid=(28, HEAD_SIT+13))
css += [f"""
  .an-wolf .wolf-tail {{ transform-origin: 16.6px 30.6px; transform: rotate(50deg); opacity: 0; }}
  .moving .an-wolf .wolf-tail {{ opacity: 1; animation: wolf-sway {T}s ease-in-out infinite; }}
  .rising .an-wolf .wolf-tail {{ animation: wolf-tail-up {RISE}s ease-in-out both; }}
  .settling .an-wolf .wolf-tail {{ animation: wolf-tail-up {RISE}s ease-in-out both reverse; }}
  .an-wolf .wolf-wrap {{ transform-origin: 20px 53px; animation: wolf-tip 3s ease-in-out infinite; }}
  .moving .an-wolf .wolf-wrap {{ opacity: 0; animation: none; }}
  .rising .an-wolf .wolf-wrap {{ animation: wolf-wrap-up {RISE}s ease-in-out both; }}
  .settling .an-wolf .wolf-wrap {{ animation: wolf-wrap-up {RISE}s ease-in-out both reverse; }}
  @keyframes wolf-tail-up {{ 0%, 18% {{ transform: rotate(50deg); opacity: 0; }} 42% {{ opacity: 1; }} 100% {{ transform: rotate(-6deg); opacity: 1; }} }}
  @keyframes wolf-wrap-up {{ 0%, 14% {{ transform: rotate(0deg); opacity: 1; }} 40%, 100% {{ transform: rotate(-24deg); opacity: 0; }} }}
  @keyframes wolf-tip {{ 0%, 100% {{ transform: rotate(0deg); }} 50% {{ transform: rotate(-2.5deg); }} }}
  @keyframes wolf-sway {{ 0%, 100% {{ transform: rotate(-6deg); }} 50% {{ transform: rotate(7deg); }} }}"""]
css.append(f"""
  .an-wolf .wolf-rock {{ transform-origin: 30px 40px; animation: wolf-breathe 3s ease-in-out infinite; }}
  .moving .an-wolf .wolf-rock {{ transform-origin: 30px 34px; animation: wolf-rock {T}s ease-in-out infinite; }}
  .rising .an-wolf .wolf-rock {{ transform-origin: 30px 34px; animation: wolf-rock-up {RISE}s ease-in-out both; }}
  .settling .an-wolf .wolf-rock {{ transform-origin: 30px 34px; animation: wolf-rock-up {RISE}s ease-in-out both reverse; }}
  .rising .an-wolf .wolf-bob {{ animation: wolf-lean {RISE}s ease-in-out both; }}
  .settling .an-wolf .wolf-bob {{ animation: wolf-lean {RISE}s ease-in-out both reverse; }}
  @keyframes wolf-rock-up {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(-.7deg); }} }}
  @keyframes wolf-lean {{ 0%, 100% {{ transform: translate(0, 0); }} 34% {{ transform: translate(1.7px, .7px); }} }}
  .moving .an-wolf .wolf-bob {{ animation: wolf-bob {T/2}s ease-in-out infinite alternate; }}
  .an-wolf .wolf-blink {{ transform-origin: 52.4px 21.2px; animation: wolf-blink 4.5s linear infinite; }}
  @keyframes wolf-breathe {{ 0%, 100% {{ transform: scale(1, 1); }} 50% {{ transform: scale(1.014, 1.014); }} }}
  @keyframes wolf-rock {{ 0%, 100% {{ transform: rotate(-.7deg); }} 50% {{ transform: rotate(.7deg); }} }}
  @keyframes wolf-bob {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-.55px); }} }}
  @keyframes wolf-blink {{ 0%, 46%, 50%, 100% {{ transform: scaleY(1); }} 48% {{ transform: scaleY(.1); }} }}""")
CSS = '\n  '.join(c for c in css if c)

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" class="an an-wolf" viewBox="0 0 64 64" data-walk="{T}" data-sit="9" data-rise="{RISE}">
<defs>
  <linearGradient id="wolf-coat" gradientUnits="userSpaceOnUse" x1="0" y1="24" x2="0" y2="45"><stop offset="0" stop-color="#2c2a37"/><stop offset=".35" stop-color="#676270"/><stop offset=".7" stop-color="#a39a99"/><stop offset="1" stop-color="#e2d8c9"/></linearGradient>
  <linearGradient id="wolf-face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a4656"/><stop offset=".5" stop-color="#9d9498"/><stop offset="1" stop-color="#e9dfd0"/></linearGradient>
  <linearGradient id="wolf-leg" gradientUnits="userSpaceOnUse" x1="0" y1="38" x2="0" y2="57"><stop offset="0" stop-color="#a39a99"/><stop offset=".45" stop-color="#d8cdbe"/><stop offset="1" stop-color="#f4ecdf"/></linearGradient>
  <linearGradient id="wolf-far" gradientUnits="userSpaceOnUse" x1="0" y1="28" x2="0" y2="57"><stop offset="0" stop-color="#33303d"/><stop offset=".55" stop-color="#5f5a68"/><stop offset="1" stop-color="#9a9197"/></linearGradient>
  <linearGradient id="wolf-tailg" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4f4b59"/><stop offset=".6" stop-color="#8d8690"/><stop offset="1" stop-color="#1c1a24"/></linearGradient>
  <filter id="wolf-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.1"/></filter>
  <clipPath id="wolf-wclip"><path d="{WBODY}"/></clipPath>
</defs>
<style>
  {CSS}
</style>
<!-- An adult grey wolf in profile, facing right. One rig: the wrapper's class (moving, rising, settling, or none = sitting) poses it. -->
<ellipse cx="30" cy="57.7" rx="17" ry="1.5" fill="#000" opacity=".4"/>
<g class="wolf-bob"><g class="wolf-pose"><g class="wolf-rock">
  <g class="wolf-tail">
    {tail(WTAIL, lambda x,y: 112, lambda x,y: y+R.gauss(0,1.5)>45.5)}
    <path d="M15.6 30.2 C11.6 32.4 8.8 37.4 7.8 43" fill="none" stroke="{RIM}" stroke-opacity=".55" stroke-width=".4" stroke-linecap="round"/>
  </g>
  <g transform="translate(3.6 0)">{leg_hind(True)}</g>
  <g class="wolf-unpose"><g transform="translate(-3.4 0)">{leg_front(True)}</g></g>
  <path d="{WBODY}" fill="url(#wolf-coat)"/>
  <g clip-path="url(#wolf-wclip)">
    <ellipse cx="28" cy="26.6" rx="15" ry="3.6" fill="#1c1a26" opacity=".7" filter="url(#wolf-soft)"/>
    <ellipse cx="42.6" cy="34" rx="4.4" ry="8" fill="#f8f1e6" opacity=".8" filter="url(#wolf-soft)"/>
    <ellipse cx="30" cy="40.6" rx="11" ry="2.2" fill="#f8f1e6" opacity=".7" filter="url(#wolf-soft)"/>
    <ellipse cx="31" cy="34.4" rx="6" ry="3.4" fill="#b89a7c" opacity=".4" filter="url(#wolf-soft)"/>
  </g>
  {fur(WBODY, 3200, torso_flow, torso_len, torso_pal, widths=(.3,.46), opacity=.66)}
  {fur(WBODY, 520, torso_flow, lambda x,y:(3,5.2), lambda x,y: (SADDLE[2:]+["#978e92"]) if jit(y)<30.4 and x<41 else (FLANK[2:]+BELLY[:2]), widths=(.18,.26), opacity=.5, curl=.9)}
  {fur("M15 31 C16 27.6 21.4 26.2 28 27.2 C33 27.8 37 26.4 40 23.4 L45.4 18.8 L46 20.4 L40.6 25 C37.4 28 33 29 28 28.4 C22 27.6 17 28.6 16 31.4Z", 90, lambda x,y: 178, lambda x,y:(1.4,2.6), lambda x,y:[RIM,"#aab6d6"], opacity=.5)}
  {leg_hind()}
  <g class="wolf-unpose">{leg_front()}</g>
  {fur("M40 23.4 L45.4 18.6 L48.8 29.6 C47 33.4 46 36 44.6 39.6 L41 36 C42 32 41.4 27.4 40 23.4Z", 380, lambda x,y: 108, lambda x,y:(2.6,4.8), lambda x,y: CHEST if jit(y)>26.5 else FLANK, widths=(.28,.42), opacity=.72, curl=.9)}
  <g class="wolf-neck">{HEAD}</g>
</g></g></g>
<g class="wolf-wrap">
  {tail("M18.6 49.6 C17.4 53.6 20 57.3 26 57.4 L36.8 57.3 C39 56.8 38.8 54.6 36.6 54.2 C32 53.5 27.4 53.6 24 52.2 C22.2 51.2 21.2 49.6 20.8 47.8Z", lambda x,y: 8 if x>23 else 60, lambda x,y: x+R.gauss(0,1.2)>33)}
</g>
</svg>
'''
(HERE / 'wolf.svg').write_text(svg, encoding='utf-8')
print(len(svg))
