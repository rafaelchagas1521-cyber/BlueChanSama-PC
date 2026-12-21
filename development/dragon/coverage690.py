"""V6.9.0. Sew the D dress interior, opaque briefs and the waist below the stays."""
from geometry import *
from body68 import coords
from outfit_parts690 import append_geometry
import binding

work=root/'build/Coverage690'
key='Lining690'
tag='briefs690'


def fit(standard):
    def bind(name,p):
        # Carry the lower folds along with each thigh. Blend higher over
        # the front of the leg to leave the knee space for a long stride.
        if name=='skirt':
            x,y,z=p
            back=smooth((y+5.)/11.)
            t=.977*smooth((104.6-5.5*back-z)/(13.2-2.8*back))*smooth(abs(x)/(2.9+1.55*back))
            # Let the front facing follow the pelvis at the top of a deep stride.
            t*=1.-.21*smooth((-y-6.)/4.)*smooth((9.-abs(x))/4.)*smooth((z-91.)/6.)
            thigh='Bip001-'+('L' if x>0 else 'R')+'-Thigh'
            return binding.mix({'Bip001-Pelvis':1.},{thigh:1.},t)
        if name!=tag:return standard(name,p)
        x,y,z=p
        # Weld the opening to the original thigh. Feather into the opposite
        # panel near the bridge, where neither leg should pull the seam open.
        spread=1.+4.4*smooth((z-83.5)/7.8)
        front=smooth((-y-1)/8)
        t=smooth(abs(x)/spread)*(1.-smooth((z-87.8+2.3*front)/(11.6+1.8*front)))
        thigh='Bip001-'+('L' if x>0 else 'R')+'-Thigh'
        return binding.mix({'Bip001-Pelvis':1.},{thigh:1.},t)
    return bind


def lining(sheet,pleated):
    # Each tier gets a distinct, inward facing fabric surface. Close the
    # narrow turned edges so face culling cannot erase the bottom of a fold.
    rows=[[V(q) for q in row] for row in sheet]
    inner=[[q-.052*V((q.x,q.y+.7,0)).normalized() for q in row] for row in rows]
    def fabric_inside(i,j):
        if not pleated:return lace
        return satin if i<2 else woven if i==2 else fabric
    grid(inner,fabric_inside,reverse=True)
    grid([inner[0],rows[0]],satin if pleated else lace)
    grid([rows[-1],inner[-1]],onyx if pleated else lace)


def leg_opening(side,edge,waist):
    # Exchange the inner eight edges at the top of each 32-wide leg for
    # a common bridge. The two outer arcs become a single 48-wide ring.
    # All meeting points use exactly the same coordinates and rig weights.
    base=[V(edge[(i*side)%32]) for i in range(32)]
    top=[]
    for i in range(32):
        if 20<i<28:
            a=pi*(i-20)/8
            q=V((0,.45+10.89*cos(a),90.9-3.85*sin(a)))
        else:
            q=waist[side*((i+4)%32)%48]
        top.append(q)
    def row(t):
        res=[]
        for p,q in zip(base,top):
            v=p.lerp(q,t*t*(2-t))
            # Round the lower tangent at the shared seam.
            lift=t+t*t*(1-t)*smooth((.8-q.x*side)/.8)
            v.z=p.z+(q.z-p.z)*lift
            res.append(v)
        return res
    rows=[row(t) for t in [0,.125,.25,.345,.39,.45,.515,.62,.74,.86,.94,1]]
    rows[0],rows[-1]=base,top
    grid(rows,lambda i,j: skin if i<3 else woven if i==3 else lace if i==4 else fabric,
         reverse=side<0)
    # Bound edge and a narrow second row of stitching like the garters.
    for q,r,m in [(rows[3],.074,lace),(rows[5],.044,woven)]:
        wire(q+[q[0]],r,m,6)


def section(z,w,d,y):
    return [V((0 if i in (0,24) else w*sin(a),y-d*cos(a),z))
            for i in range(48) for a in [TAU*i/48]]


def apply(objects):
    work.mkdir(parents=True,exist_ok=True)
    skirt=objects['Skirt']
    old=coords(skirt.data.vertices)
    legs=coords(objects['Legs'].data.vertices)
    panels={}
    cursor=len(old)
    def boundary(name):
        nonlocal cursor
        end=len(old)+len(D[key][0])
        panels[name]=[cursor,end]
        cursor=end
    group(key,'skirt')
    for num,cols in ((0,96),(1,242),(70,242)):
        start,end,_=D['Skirt'][-1][num]
        panel=old[start:end].reshape(-1,cols,3)
        lining(panel,num!=0)
        boundary('lining_'+str(num))
    # The two flounces share the same upper edge. Turn this edge in under
    # the corset as a facing. Keep the triangular cutouts above it open
    # over the skin of the fitted waist.
    group(key,'waist690')
    outer=[V(v) for v in panel[-1]]
    inside=[V((v.x*.845,(v.y+1.2)*.82-1.2,v.z-.44)) for v in outer]
    grid([outer,inside],onyx)
    boundary('facing')
    group(key,tag)
    # Solid dyed panels take over at the lower band. Continue the body
    # through the zigzag cutouts and tuck the top into the existing torso.
    profiles=[
        (90.9,17.26,10.89,.45),(93.6,16.64,10.95,-.16),
        (96.2,15.71,10.77,-.45),(98.7,14.85,10.34,-.61),
        (100.8,14.18,9.87,-.62),(102.15,13.79,9.69,-.69),
        (104,13.25,9.31,-.9),(108,12.35,8.56,-1.52),
        (111,11.38,8.17,-1.94),(114.5,10.29,7.35,-2.53),
        (117,9.08,6.97,-2.91),(120.4,8.52,6.45,-3.08),
        (123.7,8.29,5.98,-2.87)]
    rows=[section(*p) for p in path(profiles,48)]
    for side,num in ((1,111),(-1,0)):
        start,end,_=D['Legs'][-1][num]
        leg_opening(side,legs[start:end].reshape(-1,32,3)[13],rows[0])
        boundary('opening_'+str(side))
    grid(rows[:17],fabric)
    boundary('briefs')
    group(key,'waist690')
    grid(rows[16:21],lambda i,j: woven if i in (0,3) else onyx)
    boundary('waistband')
    grid(rows[20:],skin)
    boundary('abdomen')
    # The upper ends of the garters terminate on the fitted clothing.
    # Carry them on the same thigh-to-pelvis transition during a stride.
    for i in (103,214):
        a,c,k=D['Legs'][-1][i]
        assert c-a==13*9 and k.endswith('-Leg')
        D['Legs'][-1][i]=(a,c,tag)
    binding.bind_weights=fit(binding.bind_weights)
    append_geometry(skirt,key)
    assert cursor==len(skirt.data.vertices)
    (work/'panels.json').write_text(json.dumps(panels,indent=2))
    return panels
