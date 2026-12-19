"""Helpers for painting fur as thousands of short brush strokes inside a shape."""
import random, math, re

def flatten(d, steps=10):
    """Turn a path made of M, L, C and Z (absolute) into a polygon."""
    t = re.findall(r'[MLCZ]|-?\d*\.?\d+', d); pts=[]; i=0; cur=None
    while i < len(t):
        c=t[i]; i+=1
        if c in 'ML':
            cur=(float(t[i]),float(t[i+1])); i+=2; pts.append(cur)
        elif c=='C':
            while i < len(t) and t[i] not in 'MLCZ':
                p=[float(v) for v in t[i:i+6]]; i+=6
                for k in range(1,steps+1):
                    u=k/steps; a=(1-u)**3; b=3*(1-u)**2*u; cc=3*(1-u)*u*u; e=u**3
                    pts.append((a*cur[0]+b*p[0]+cc*p[2]+e*p[4], a*cur[1]+b*p[1]+cc*p[3]+e*p[5]))
                cur=(p[4],p[5])
    return pts

def inside(poly, x, y):
    n=len(poly); r=False; j=n-1
    for i in range(n):
        xi,yi=poly[i]; xj,yj=poly[j]
        if (yi>y)!=(yj>y) and x < (xj-xi)*(y-yi)/(yj-yi)+xi: r=not r
        j=i
    return r

def fur(d, n, flow, length, palette, widths=(.22,.34), opacity=.6, curl=.5, rnd=random):
    """n strokes starting inside path d. flow(x,y)->degrees; length(x,y)->(lo,hi); palette(x,y)->list of colours."""
    poly=flatten(d); xs=[p[0] for p in poly]; ys=[p[1] for p in poly]
    groups={}; made=0; tries=0
    while made<n and tries<n*30:
        tries+=1
        x=rnd.uniform(min(xs),max(xs)); y=rnd.uniform(min(ys),max(ys))
        if not inside(poly,x,y): continue
        made+=1
        a=math.radians(flow(x,y)+rnd.gauss(0,8)); lo,hi=length(x,y); L=rnd.uniform(lo,hi); c=rnd.uniform(-curl,curl)
        dx=math.cos(a)*L; dy=math.sin(a)*L
        col=rnd.choice(palette(x,y)); w=rnd.choice(widths)
        groups.setdefault((col,w),[]).append(f"M{x:.1f} {y:.1f}q{dx/2-math.sin(a)*c:.1f} {dy/2+math.cos(a)*c:.1f} {dx:.1f} {dy:.1f}")
    return "".join(f'<path d="{"".join(v)}" fill="none" stroke="{col}" stroke-opacity="{opacity}" stroke-width="{w}" stroke-linecap="round"/>' for (col,w),v in groups.items())
