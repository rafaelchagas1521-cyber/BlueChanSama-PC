"""Corneal caps, lids and lash lines in the same coordinates as the portrait."""
from geometry import *

# Exclude the fixed cornea from blink deltas. Track each lid vertex by its
# position along the rim so even the lash tips travel with their roots.
motion={}
caps=[]
def aperture(t):
    arc=max(0,sin(pi*t))**.774
    base=161.766+.538*t-.021*sin(2*pi*t)
    return 1.816+3.898*t,base+.911*arc,base-.675*arc,base-.348*arc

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
            p=point(t,z,.056+.034*sin(pi*t)*sin(j*pi/20))
            row.append(p)
            tex.append((.5+side*(x-3.6)/4.75,.5+(z-162.27)/4.75))
        rows.append(row);uv.append(tex)
    grid(rows,iris,loop=False,uv=uv,reverse=side<0)
    x=side*3.6-.274
    z=162.618
    ball((x,depth(x,z)-.107,z),(.071,.026,.068),white,9,5)
    caps.append((first,count()))
    def mark(start,n,top,t,factor=1,lash=0):
        _,hi,lo,rest=aperture(t)
        gap=hi-lo
        travel=(rest-(hi if top else lo)+(-.021 if top else .021))*factor
        for k in range(start,start+n):
            x,y,z=D['Visage'][0][k]
            dz=travel-lash*.994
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
                z=hi+.724*f*fade if top else lo-.544*f*fade
                dep=(.231 if top else .161)*(1-f*f)*(.78+.22*fade)-.032*f**2
                row.append(point(t,z,dep))
                # Sample the baked upper/lower makeup outside the iris on both lids.
                a=math.asin(x/7.93)
                h=hi+.146+.56*f*fade if top else lo-.125-.382*f*fade
                tex.append((.5+side*a*152/(TAU*82),.04+.92*(h-151.6)/17.75))
            rows.append(row);uv.append(tex)
        start=count()
        grid(rows,face,loop=False,uv=uv,reverse=(side<0)==top)
        for j in range(len(rows)):
            for i,t in enumerate(ts):
                mark(start+j*len(ts)+i,1,top,t,1-j/8)
        # Upper liner lies almost flush on the lid. Extend it tangentially at
        # the outer corner so its silhouette remains narrow on a profile view.
        if top:
            liner=[]
            for f in (-.11,.5,1):
                row=[]
                for t in ts:
                    h=.048+.246*sin(pi*t)**.57*(.34+1.27*t)
                    row.append(point(t,aperture(t)[1]+h*f,.253+.055*sin(pi*(f+.11)/1.11)))
                liner.append(row)
            start=count()
            grid(liner,kohl,loop=False,reverse=side<0)
            for layer in range(3):
                for i,t in enumerate(ts):mark(start+layer*len(ts)+i,1,top,t)
        start=count()
        tube([rim(t) for t in ts],lambda t:(.025+.093*sin(pi*t)**.61*(.48+.92*t)) if top else .018+.023*sin(pi*t),
             kohl if top else cheek,8,caps=False)
        for i,t in enumerate(ts):
            mark(start+i*8,8,top,t)
        if not top:
            # Lower lash roots join a soft, tapered outer line, leaving the
            # inner lid and tear duct visible.
            trail=[]
            for t in ts[6:]:
                trail.append(point(t,aperture(t)[2]-.043,.189))
            start=count()
            tube(trail,[.006,.023,.043,.052,.039],kohl,6,caps=False)
            for i,t in enumerate(ts[6:]):mark(start+i*6,6,top,t)
        rng=Random(346 if top else 275)
        # Lash fans curve upward after clearing the rim. Separate shorter
        # lashes break up the bases, avoiding an unbroken strip in close-up.
        for row,total in enumerate((31,22) if top else (18,)):
            for j in range(total):
                t=.134+.854*(j+rng.uniform(.17,.84))/total
                p=rim(t)
                a=(.348+.758*t)*rng.uniform(.72,1.19)*(1-.29*row) if top else rng.uniform(.137,.276)
                spread=a*side*(1.31*t-.33+.16*sin(j*2.267))
                curve=[p,p+V((spread*.23,-a*.32,-.045*a)),
                       p+V((spread*.54,-a*.52,a*(.14 if top else -.36))),
                       p+V((spread,-a*.71,a*(.92-.34*t if top else -.98)))]
                start=count()
                tube(curve,[.041 if top else .021,.033 if top else .016,.019 if top else .01,.003],kohl,5,6,caps=False)
                for q in range(7):mark(start+q*5,5,top,t,1,a*(q/6)**2 if top else 0)
    wing=[]
    for j in range(18):
        u=j/17
        x=side*(5.23+1.392*u)
        # Start on the moving lid, then pin the tip above the outer canthus.
        z=162.746-.243*sin(pi*u)+.245*u**3
        wing.append(V((x,depth(x,z)-.269,z)))
    start=count()
    tube(wing,[.092,.116,.076,.005],kohl,7,caps=False)
    for j,p in enumerate(wing):
        t=min(.999,(abs(p.x)-1.816)/3.898)
        mark(start+j*7,7,True,t,1-smooth((j/17-.083)/.394))
    # The brow is independent of the fringe. Both drop away to fine points.
    brow=[]
    for j in range(4):
        row=[]
        for i in range(39):
            t=i/38
            x=side*(1.69+4.4*t)
            z=163.893+.613*sin(t*pi*.942)-.13*t+(.069+.381*sin(pi*t)**.57)*(j/3-.25)
            row.append(V((x,depth(x,z)-.054,z)))
        brow.append(row)
    grid(brow,raven,loop=False,reverse=side<0)
    # Short wispy hairs soften the eyebrow contour.
    for j in range(29):
        t=j/28
        h=163.976+.536*sin(t*pi*.91)-.13*t+.061*sin(7.431*j)
        points=[]
        for q in range(4):
            u=q/3
            x=side*(1.708+3.94*t+u*(.227+.543*t))
            z=h+u*(.483-.672*t)+.045*sin(pi*u)
            points.append(V((x,depth(x,z)-.083,z)))
        tube(points,[.008,.035-.014*t,.024-.013*t,.002],kohl,4,caps=False)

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
