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
TAILT=["#35323f","#55505e","#7d7682","#978e92","#b3a79a"]
TIP=["#0f0d14","#1c1a24","#2c2a37"]

# ---------- shapes (walk pose, facing right; ground at y=57) ----------
WBODY="M14.4 31.6 C15 27.4 21.4 26 28 27 C33 27.7 36.8 26.2 39.8 23.2 L45.6 18.2 L49 29.6 C47 33 45.6 36 44 38.8 C40.8 41.6 34.4 40.8 30 39.4 C26 38.2 23 37.4 21 38.6 C16.6 39.6 13.6 36.4 14.4 31.6Z"
WTAIL="M17 29.2 C12.2 30.4 8.4 36 7.4 43.4 C7 47.6 8.4 51 10.4 51.2 C12.4 46.8 15.6 41.6 19.6 37Z"
F_UP="M35 30 C34.4 35 36 39.6 38 41.6 L42.2 41.4 C43.8 38 44 33.6 42.8 30Z"
F_FORE="M37.8 39.2 C37.5 42.4 38.4 46.4 39 49.6 C39.7 50.3 41.1 50.3 41.8 49.6 C42.3 46 42.8 42.6 42.6 39.2Z"
F_PAW="M39 48.6 C38.9 50.6 39.2 53 39.6 54.6 C38.8 55.6 38.7 57 40 57 L43.8 57 C44.6 56.2 44.2 54.9 42.9 54.5 C42.3 52.6 42 50.6 41.8 48.6Z"
H_THIGH="M14.4 30.6 C13.8 36 16.4 40.8 21.6 43.6 L26.2 41.8 C27.6 37.6 27.2 33 25.6 29.4Z"
H_GASK="M21.2 40.4 C19.4 43.4 17.6 46 16.4 48.2 C17 49.6 18.6 50.4 19.8 50 C21.8 47.6 24.6 45.2 26.4 42.6Z"
H_PAW="M16.4 47.8 C16.8 50.2 17.6 52.8 18.3 54.6 C17.5 55.6 17.4 57 18.8 57 L22.8 57 C23.7 56.2 23.2 54.9 21.8 54.5 C21 52.8 20.4 51 19.9 49.4Z"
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
def torso_len(x,y): return (1.8,3.2) if x>40 else (1.2,2.4)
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
    d=math.hypot(x-61,y-25); return (.3,.7) if d<8 else (.6,1.2) if d<13 else (1,1.9)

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
  {fur(HEADP, 620, head_flow, head_len, head_pal, widths=(.22,.32), opacity=.7, curl=.25)}
  {fur("M42.4 24 L43.2 29 L45.4 31.4 L49 32.4 L47 28 Z", 70, lambda x,y: 140, lambda x,y:(1.3,2.4), lambda x,y: CHEST, opacity=.8)}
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

TOES=lambda x: f'<path d="M{x+1.6} 55.3 q.5 .7 .3 1.6 M{x+3} 55.3 q.5 .7 .3 1.6" fill="none" stroke="#7d7268" stroke-width=".3" stroke-linecap="round"/><path d="M{x+3.9} 56.4 l.9 .5 M{x+2.6} 56.6 l.8 .4" stroke="#1d1824" stroke-width=".3" stroke-linecap="round"/>'
def leg_front(far=False):
    c="far" if far else "near"
    if far:
        f=lambda d,n: fur(d,n,lambda x,y:97,lambda x,y:(.6,1.3),lambda x,y:FARP,opacity=.7)
        fills=("url(#wolf-far)",)*3; toes=""
    else:
        f=lambda d,n: fur(d,n,lambda x,y:98,lambda x,y:(.6,1.4),leg_pal,opacity=.7)
        fills=("url(#wolf-coat)","url(#wolf-leg)","url(#wolf-leg)"); toes=TOES(39.6)
    k=.6 if far else 1
    stripe="" if far else fur("M41.6 40 L42.8 40 L42.2 49.4 L41.4 49.4Z", 22, lambda x,y:92, lambda x,y:(.7,1.4), lambda x,y:["#7d7682","#55505e"], opacity=.55)
    return f'''<g class="wolf-fa {c}"><path d="{F_UP}" fill="{fills[0]}"/>{f(F_UP,int(230*k))}
      <g class="wolf-fb {c}"><path d="{F_FORE}" fill="{fills[1]}"/>{f(F_FORE,int(170*k))}{stripe}
        <g class="wolf-fc {c}"><path d="{F_PAW}" fill="{fills[2]}"/>{f(F_PAW,int(90*k))}{toes}</g></g></g>'''
def leg_hind(far=False):
    c="far" if far else "near"
    if far:
        f=lambda d,n,a=100: fur(d,n,lambda x,y:a,lambda x,y:(.6,1.4),lambda x,y:FARP,opacity=.7)
        fills=("url(#wolf-far)",)*3; toes=""
    else:
        f=lambda d,n,a=100: fur(d,n,lambda x,y:a,lambda x,y:(.7,1.7),leg_pal,opacity=.7)
        fills=("url(#wolf-coat)","url(#wolf-leg)","url(#wolf-leg)"); toes=TOES(18.4)
    k=.6 if far else 1
    return f'''<g class="wolf-ha {c}"><path d="{H_THIGH}" fill="{fills[0]}"/>{f(H_THIGH,int(380*k),118)}
      <g class="wolf-hb {c}"><path d="{H_GASK}" fill="{fills[1]}"/>{f(H_GASK,int(150*k),128)}
        <g class="wolf-hc {c}"><path d="{H_PAW}" fill="{fills[2]}"/>{f(H_PAW,int(100*k),82)}{toes}</g></g></g>'''

def tail(d, flow, tipfn):
    return f'''<path d="{d}" fill="url(#wolf-tailg)"/>{fur(d, 520, flow, lambda x,y:(1.8,3.4), lambda x,y: TIP if tipfn(x,y) else TAILT, opacity=.7, curl=.6)}'''

T=1.3
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" class="an an-wolf" viewBox="0 0 64 64" data-walk="{T}" data-sit="9">
<defs>
  <linearGradient id="wolf-coat" gradientUnits="userSpaceOnUse" x1="0" y1="24" x2="0" y2="45"><stop offset="0" stop-color="#2c2a37"/><stop offset=".35" stop-color="#676270"/><stop offset=".7" stop-color="#a39a99"/><stop offset="1" stop-color="#e2d8c9"/></linearGradient>
  <linearGradient id="wolf-scoat" gradientUnits="userSpaceOnUse" x1="20" y1="26" x2="46" y2="40"><stop offset="0" stop-color="#2c2a37"/><stop offset=".4" stop-color="#6c6774"/><stop offset=".75" stop-color="#aaa09e"/><stop offset="1" stop-color="#efe6d8"/></linearGradient>
  <linearGradient id="wolf-face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a4656"/><stop offset=".5" stop-color="#9d9498"/><stop offset="1" stop-color="#e9dfd0"/></linearGradient>
  <linearGradient id="wolf-leg" gradientUnits="userSpaceOnUse" x1="0" y1="38" x2="0" y2="57"><stop offset="0" stop-color="#a39a99"/><stop offset=".45" stop-color="#d8cdbe"/><stop offset="1" stop-color="#f4ecdf"/></linearGradient>
  <linearGradient id="wolf-far" gradientUnits="userSpaceOnUse" x1="0" y1="28" x2="0" y2="57"><stop offset="0" stop-color="#2c2a37"/><stop offset="1" stop-color="#5f5a68"/></linearGradient>
  <linearGradient id="wolf-tailg" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4f4b59"/><stop offset=".6" stop-color="#8d8690"/><stop offset="1" stop-color="#1c1a24"/></linearGradient>
  <filter id="wolf-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.1"/></filter>
  <clipPath id="wolf-wclip"><path d="{WBODY}"/></clipPath>
  <clipPath id="wolf-sclip"><path d="{SBODY}"/></clipPath>
</defs>
<style>
  .an-wolf * {{ transform-box: view-box; }}
  .an-wolf .wolf-fa {{ transform-origin: 38.8px 32px; animation: wolf-fa {T}s linear infinite; }}
  .an-wolf .wolf-fb {{ transform-origin: 40.2px 40.4px; animation: wolf-fb {T}s linear infinite; }}
  .an-wolf .wolf-fc {{ transform-origin: 40.4px 49.6px; animation: wolf-fc {T}s linear infinite; }}
  .an-wolf .wolf-ha {{ transform-origin: 20.4px 31.6px; animation: wolf-ha {T}s linear infinite; }}
  .an-wolf .wolf-hb {{ transform-origin: 24px 41.6px; animation: wolf-hb {T}s linear infinite; }}
  .an-wolf .wolf-hc {{ transform-origin: 18.2px 49px; animation: wolf-hc {T}s linear infinite; }}
  /* Lateral-sequence walk: near hind, near fore, far hind, far fore, a quarter cycle apart */
  .an-wolf .wolf-fa.near, .an-wolf .wolf-fb.near, .an-wolf .wolf-fc.near {{ animation-delay: -{T*.75:.3f}s; }}
  .an-wolf .wolf-ha.far, .an-wolf .wolf-hb.far, .an-wolf .wolf-hc.far {{ animation-delay: -{T*.5:.3f}s; }}
  .an-wolf .wolf-fa.far, .an-wolf .wolf-fb.far, .an-wolf .wolf-fc.far {{ animation-delay: -{T*.25:.3f}s; }}
  .an-wolf .wolf-bob {{ animation: wolf-bob {T/2}s ease-in-out infinite alternate; }}
  .an-wolf .wolf-rock {{ transform-origin: 30px 34px; animation: wolf-rock {T}s ease-in-out infinite; }}
  .an-wolf .wolf-nod {{ transform-origin: 44px 26px; animation: wolf-nod {T/2}s ease-in-out infinite alternate; }}
  .an-wolf .wolf-sway {{ transform-origin: 16.6px 30.6px; animation: wolf-sway {T}s ease-in-out infinite; }}
  .an-wolf .wolf-howl {{ transform-origin: 40px 21px; animation: wolf-howl 9s ease-in-out infinite; }}
  .an-wolf .wolf-breathe {{ transform-origin: 32px 57px; animation: wolf-breathe 3s ease-in-out infinite; }}
  .an-wolf .wolf-tip {{ transform-origin: 19px 55px; animation: wolf-tip 3s ease-in-out infinite; }}
  .an-wolf .wolf-blink {{ transform-origin: 52.4px 21.2px; animation: wolf-blink 4.5s linear infinite; }}
  /* Each leg: on the ground for the first 60% (paw stays flat and level), then lifts, folds and reaches forward */
  @keyframes wolf-fa {{ 0%, 100% {{ transform: translateY(1px) rotate(-17deg); }} 28% {{ transform: translateY(0) rotate(0deg); }} 60% {{ transform: translateY(1.1px) rotate(19deg); }} 80% {{ transform: translateY(0) rotate(4deg); }} }}
  @keyframes wolf-fb {{ 0%, 55%, 100% {{ transform: rotate(0deg); }} 66% {{ transform: rotate(24deg); }} 80% {{ transform: rotate(46deg); }} 92% {{ transform: rotate(12deg); }} }}
  @keyframes wolf-fc {{ 0%, 100% {{ transform: rotate(17deg); }} 28% {{ transform: rotate(0deg); }} 55% {{ transform: rotate(-15deg); }} 62% {{ transform: rotate(10deg); }} 78% {{ transform: rotate(50deg); }} 92% {{ transform: rotate(22deg); }} }}
  @keyframes wolf-ha {{ 0%, 100% {{ transform: translateY(.8px) rotate(-13deg); }} 26% {{ transform: translateY(0) rotate(1deg); }} 60% {{ transform: translateY(1px) rotate(19deg); }} 80% {{ transform: translateY(0) rotate(2deg); }} }}
  @keyframes wolf-hb {{ 0%, 100% {{ transform: rotate(-4deg); }} 30% {{ transform: rotate(4deg); }} 60% {{ transform: rotate(10deg); }} 78% {{ transform: rotate(34deg); }} 92% {{ transform: rotate(8deg); }} }}
  @keyframes wolf-hc {{ 0%, 100% {{ transform: rotate(17deg); }} 30% {{ transform: rotate(-5deg); }} 58% {{ transform: rotate(-28deg); }} 70% {{ transform: rotate(-42deg); }} 84% {{ transform: rotate(-24deg); }} }}
  @keyframes wolf-bob {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-.55px); }} }}
  @keyframes wolf-rock {{ 0%, 100% {{ transform: rotate(-.7deg); }} 50% {{ transform: rotate(.7deg); }} }}
  @keyframes wolf-nod {{ from {{ transform: rotate(-1.4deg); }} to {{ transform: rotate(2.4deg); }} }}
  @keyframes wolf-sway {{ 0%, 100% {{ transform: rotate(-6deg); }} 50% {{ transform: rotate(7deg); }} }}
  @keyframes wolf-howl {{ 0%, 58%, 100% {{ transform: rotate(0deg); }} 66%, 90% {{ transform: rotate(-40deg); }} }}
  @keyframes wolf-breathe {{ 0%, 100% {{ transform: scale(1, 1); }} 50% {{ transform: scale(1.012, 1.018); }} }}
  @keyframes wolf-tip {{ 0%, 100% {{ transform: rotate(0deg); }} 50% {{ transform: rotate(-4deg); }} }}
  @keyframes wolf-blink {{ 0%, 46%, 50%, 100% {{ transform: scaleY(1); }} 48% {{ transform: scaleY(.1); }} }}
</style>

<!-- Walking: an adult grey wolf striding in profile, facing right -->
<g class="walk">
  <ellipse cx="30" cy="57.7" rx="17" ry="1.5" fill="#000" opacity=".4"/>
  <g class="wolf-bob"><g class="wolf-rock">
    <g class="wolf-sway">
      {tail(WTAIL, lambda x,y: 112, lambda x,y: y+R.gauss(0,1.5)>45.5)}
      <path d="M15.6 30.2 C11.6 32.4 8.8 37.4 7.8 43" fill="none" stroke="{RIM}" stroke-opacity=".55" stroke-width=".4" stroke-linecap="round"/>
    </g>
    <g transform="translate(3.6 0)">{leg_hind(True)}</g>
    <g transform="translate(-3.4 0)">{leg_front(True)}</g>
    <path d="{WBODY}" fill="url(#wolf-coat)"/>
    <g clip-path="url(#wolf-wclip)">
      <ellipse cx="28" cy="26.6" rx="15" ry="3.6" fill="#1c1a26" opacity=".7" filter="url(#wolf-soft)"/>
      <ellipse cx="42.6" cy="34" rx="4.4" ry="8" fill="#f8f1e6" opacity=".8" filter="url(#wolf-soft)"/>
      <ellipse cx="30" cy="40.6" rx="11" ry="2.2" fill="#f8f1e6" opacity=".7" filter="url(#wolf-soft)"/>
      <ellipse cx="31" cy="34.4" rx="6" ry="3.4" fill="#b89a7c" opacity=".4" filter="url(#wolf-soft)"/>
    </g>
    {fur(WBODY, 2200, torso_flow, torso_len, torso_pal, opacity=.62)}
    {fur("M15 31 C16 27.6 21.4 26.2 28 27.2 C33 27.8 37 26.4 40 23.4 L45.4 18.8 L46 20.4 L40.6 25 C37.4 28 33 29 28 28.4 C22 27.6 17 28.6 16 31.4Z", 90, lambda x,y: 178, lambda x,y:(1.4,2.6), lambda x,y:[RIM,"#aab6d6"], opacity=.5)}
    {leg_hind()}
    {leg_front()}
    {fur("M40 23.4 L45.4 18.6 L48.8 29.6 C47 33.4 46 36 44.6 39.6 L41 36 C42 32 41.4 27.4 40 23.4Z", 240, lambda x,y: 108, lambda x,y:(1.8,3.4), lambda x,y: CHEST if jit(y)>26.5 else FLANK, opacity=.7, curl=.9)}
    <g class="wolf-nod">{HEAD}</g>
  </g></g>
</g>

<!-- Sitting: upright on its haunches, gazing out; now and then it lifts its head and howls -->
<g class="sit">
  <ellipse cx="30" cy="57.7" rx="17" ry="1.5" fill="#000" opacity=".4"/>
  <g class="wolf-tip">
    {tail(STAIL, lambda x,y: 188, lambda x,y: x+R.gauss(0,1.5)<9.5)}
    <path d="M19 51.4 C14 51 9.4 52.6 6.6 54.9" fill="none" stroke="{RIM}" stroke-opacity=".55" stroke-width=".4" stroke-linecap="round"/>
  </g>
  <g class="wolf-breathe">
    <path d="{S_LEGF}" fill="url(#wolf-far)"/>{fur(S_LEGF, 170, lambda x,y:94, lambda x,y:(.6,1.3), lambda x,y:FARP, opacity=.7)}
    <path d="{SBODY}" fill="url(#wolf-scoat)"/>
    <g clip-path="url(#wolf-sclip)">
      <path d="M37 16 C30 21 22 32 17.6 45 L21.6 46 C25.6 35 33 24.6 41.4 19.4Z" fill="#1c1a26" opacity=".75" filter="url(#wolf-soft)"/>
      <ellipse cx="43" cy="32" rx="4.4" ry="10.4" fill="#f8f1e6" opacity=".85" filter="url(#wolf-soft)"/>
      <ellipse cx="25" cy="49.6" rx="7" ry="6" fill="#b89a7c" opacity=".38" filter="url(#wolf-soft)"/>
      <path d="M19.6 57 C19.4 50.6 24.6 46.4 30.2 48.6" fill="none" stroke="#1c1a26" stroke-opacity=".7" stroke-width="1.2" filter="url(#wolf-soft)"/>
    </g>
    {fur(SBODY, 2600, sit_flow, lambda x,y:(1.2,2.4) if sdist(x,y)<8 else (1.6,3), sit_pal, opacity=.62)}
    {fur("M36.2 17 C30 21.6 22.4 32.6 18.4 43.8 L20 44.6 C24 33.6 31 23.4 37.6 18.4Z", 80, lambda x,y: 124, lambda x,y:(1.4,2.6), lambda x,y:[RIM,"#aab6d6"], opacity=.5)}
    <path d="{S_FOOT}" fill="url(#wolf-leg)"/>{fur(S_FOOT, 110, lambda x,y:10, lambda x,y:(.6,1.3), lambda x,y:LEGP, opacity=.7)}
    <path d="M31 54.6 q.5 .9 .2 2 M32.8 54.6 q.5 .9 .2 2" fill="none" stroke="#7d7268" stroke-width=".3" stroke-linecap="round"/>
    <path d="{S_LEGN}" fill="url(#wolf-leg)"/>{fur(S_LEGN, 330, lambda x,y:94, lambda x,y:(.6,1.4), lambda x,y: FLANK+CHEST if jit(y)<41 else LEGP, opacity=.7)}
    {TOES(41.2)}
    {fur("M38.4 19.6 L44.8 21.4 L45.4 26.4 C46.8 31 46.8 35 46 38.6 L40.6 36 C41 30 40.4 24.6 38.4 19.6Z", 280, lambda x,y: 100, lambda x,y:(1.8,3.4), lambda x,y: CHEST if jit(sdist(x,y))>6 else FLANK, opacity=.7, curl=.9)}
  </g>
  <g class="wolf-howl"><g transform="translate(-5.2 -8) rotate(-8 44 26)">{HEAD}</g></g>
</g>
</svg>
'''
(HERE / 'wolf.svg').write_text(svg, encoding='utf-8')
print(len(svg))
