"""Corneal caps, lids and lash lines in the same coordinates as the portrait."""
from geometry import *

# Exclude the fixed cornea from blink deltas. Track each lid vertex by its
# position along the rim so even the lash tips travel with their roots.
motion={}
caps=[]
def aperture(t):
    arc=max(0,sin(pi*t))**.93
    base=161.714+.775*t
    return 1.78+3.92*t,base+.873*arc,base-.689*arc,base-.44*arc

def build(side,depth):
    group('Visage','head')
    def point(t,h,d=0):
        x=aperture(t)[0]*side
        return V((x,depth(x,h)-d,h))
    def count():return len(D['Visage'][0])
    segments=42
    ts=[.001+.998*i/segments for i in range(segments+1)]
    first=count()
    rows=[];uv=[]
    for j in range(21):
        row=[];tex=[]
        for t in ts:
            x,hi,lo,rest=aperture(t)
            z=lo+(hi-lo)*(-.078+1.21*j/20)
            p=point(t,z,.061)
            row.append(p)
            tex.append((.5+side*(x-3.604)/4.75,.5+(z-162.305)/4.75))
        rows.append(row);uv.append(tex)
    grid(rows,iris,loop=False,uv=uv,reverse=side<0)
    x=side*3.604-.274
    z=162.646
    ball((x,depth(x,z)-.082,z),(.082,.045,.083),white,9,5)
    caps.append((first,count()))
    def mark(start,n,top,t,factor=1,lash=0):
        _,hi,lo,rest=aperture(t)
        gap=hi-lo
        travel=(rest-(hi if top else lo)+(-.021 if top else .021))*factor
        for k in range(start,start+n):
            x,y,z=D['Visage'][0][k]
            dz=travel-lash*.58
            dy=depth(x,z+dz)-depth(x,z)+lash*.14
            motion[k]=(top,side,V((0,dy,dz)),gap*factor)
    for top in (True,False):
        def rim(t):
            _,hi,lo,_=aperture(t)
            return point(t,hi if top else lo,.191 if top else .148)
        rows=[];uv=[]
        for j in range(9):
            f=j/8
            row=[];tex=[]
            for t in ts:
                x,hi,lo,_=aperture(t)
                fade=(.26+.74*sin(pi*t)**.44)
                z=hi+.74*f*fade if top else lo-.51*f*fade
                dep=(.186 if top else .135)*(1-f*f)*(.79+.21*fade)-.031*f**2
                row.append(point(t,z,dep))
                # Sample the baked upper/lower makeup outside the iris on both lids.
                a=math.asin(x/7.93)
                h=hi+.033+.268*f*fade+.336*f**6*fade if top else lo-.035-.49*f*fade
                tex.append((.5+side*a*152/(TAU*82),.04+.92*(h-151.6)/17.75))
            rows.append(row);uv.append(tex)
        start=count()
        grid(rows,face,loop=False,uv=uv,reverse=(side<0)==top)
        for j in range(len(rows)):
            for i,t in enumerate(ts):
                mark(start+j*len(ts)+i,1,top,t,1-j/8)
        start=count()
        tube([rim(t) for t in ts],lambda t:(.033+.133*sin(pi*t)**.66*(.47+1.06*t)) if top else .017+.021*sin(pi*t),
             navy if top else cheek,8,caps=False)
        for i,t in enumerate(ts):
            mark(start+i*8,8,top,t)
        rng=Random(346 if top else 275)
        for j in range(24 if top else 14):
            t=.164+.827*(j+rng.uniform(.17,.84))/(24 if top else 14)
            p=rim(t)
            a=(.22+.74*t)*rng.uniform(.74,1.21) if top else rng.uniform(.16,.32)
            tip=p+V((side*a*(t-.25),-a*.54,a*(.63-.25*t) if top else -.74*a))
            start=count()
            tube([p,p.lerp(tip,.55)+V((0,-.118,-.054)),tip],
                 [.049 if top else .027,.029 if top else .019,.002],navy,5,5,caps=False)
            for q in range(6):
                mark(start+q*5,5,top,t,1,a*q/5 if top else 0)
    # Small sweep of dark liner outside the temporal canthus.
    p=point(1,162.49,.1)
    tube([p+V((-.35*side,-.4,.087)),p,p+V((.4*side,.34,.035)),p+V((1.11*side,1.12,.49))],
         [.058,.136,.079,.002],navy,6,10)

def move(index,point,kind,side):
    m=motion.get(index)
    if not m:return
    top,which,delta,gap=m
    if side and which!=side:return
    if kind=='eyeblink' or (kind=='upliddown' and top) or (kind=='lolidup' and not top):
        point+=delta
    elif kind in ('eyesquint','squint'):
        point+=delta*(.118 if top else .46)
    elif kind=='eyewide' or (kind=='uplidup' and top) or (kind=='loliddown' and not top):
        point.z+=gap*(.116 if top else -.063)
