"""D 690. Tailor the boots to the fitted stockings in centimetres.
Use the original shoe groups so the leg and cuff retain the same skin falloff.
"""
from geometry import *
import numpy as np
from body68 import coords
from outfit_parts690 import append_geometry


def sample(panel, row, a):
    """Continuous coordinates on a circular grid, front at a=0."""
    rows, cols, _ = panel.shape
    row = max(0.,min(rows-1.,row))
    i = min(int(row),rows-2)
    col = a*cols/TAU % cols
    j = int(col)%cols
    k = (j+1)%cols
    t = col-int(col)
    low = V(panel[i,j]).lerp(V(panel[i,k]),t)
    high = V(panel[i+1,j]).lerp(V(panel[i+1,k]),t)
    return low.lerp(high,row-i)


def frame(panel,r,a):
    p = sample(panel,r,a)
    x = (sample(panel,r,a+.074)-sample(panel,r,a-.074)).normalized()
    u = sample(panel,r+.56,a)-sample(panel,r-.56,a)
    n = x.cross(u).normalized()
    return p,x,n.cross(x),n


def replace(points,index,maker,*args,**kwargs):
    # Reuse the corresponding island's original topology, UV seam and bounds.
    import geometry
    key,bind = geometry.active
    group('ShoePart',bind)
    maker(*args,**kwargs)
    v = D.pop('ShoePart')[0]
    points(index)[:] = v
    group(key,bind)


def upper(get,s):
    """Align the shaft to the centre of the stocking, shape the welt and heel."""
    x0 = s*14.85
    shoe = get(99).reshape(33,36,3)
    for i,row in enumerate(shoe):
        yback = float(row[:,1].max())
        center = .5*(yback+float(row[0,1]))
        z = float(row[0,2])
        fit = smooth((z-12)/5.2)
        for j,p in enumerate(row):
            x,y,_ = map(float,p)
            a = TAU*j/36
            if i==0:
                # The planar hidden cap terminates inside the forefoot.
                p[1] -= 5.7*smooth((y+5.5)/10.21)
                continue
            # Give the last a rounded heel counter, continuous with the shank.
            y += (9.28-yback)*smooth((y+1.6)/(yback+1.6))*(1-fit)
            h = z+3.41*smooth((y+4.6)/9.3)*(1-smooth((z-6.5)/10.5))
            # Irregular pressure folds at the ankle fade into the smooth cuff.
            wave = (.225*sin(2.04*z+2.4*cos(a))+.065*sin(z+4*cos(a)))
            wave *= bell(z-18.2,3.12)*(1-.86*smooth((cos(a)-.36)/.38))
            w = .251-.375*smooth((z-20)/8.65)+wave
            d = .105-.278*smooth((z-20)/8.65)+wave
            x += fit*(s*(15.7-.066*z)-x0+w*sin(a))
            y += fit*((5.93-.069*z)-center-d*cos(a))
            p[:] = (x,y,h)
    return shoe


def bottom(get,s,shoe):
    x0 = s*14.85
    for i in range(97):
        for p in get(i):
            p[1] -= 6.35*smooth((float(p[1])+5.6)/10.5)
    # The platform keeps two planar caps. The outer bevel leads into the arch.
    base = get(97).reshape(4,38,3)
    for i,row in enumerate(base):
        for p in row:
            rise = smooth((float(p[1])+5.6)/10.5)
            p[1] -= (6.33,5.6,2.59,2.59)[i]*rise
            if i==1:p[2] += rise*1.23
            if i==2:p[2] += rise*.27
    # A tapered block heel with softly squared corners and an inset heel lift.
    def block(a,z,w,d):
        def side(t):return math.copysign(abs(t)**.751,t)
        return (x0+w*side(sin(a)),5.435-d*side(cos(a)),z)
    for row,(z,w,d) in zip(get(98).reshape(4,22,3),[
            (.3,3.36,3.19),(.94,3.5,3.29),(8.84,3.76,3.51),(9.72,3.66,3.44)]):
        for j in range(22):row[j] = block(TAU*j/22,z,w,d)
    for z,w,d in [(.87,3.5,3.3),(8.69,3.8,3.53)]:
        wire([block(TAU*j/44,z,w,d) for j in range(45)],.093,woven)
    grid([[block(j*TAU/44,z,w,d) for j in range(44)]
          for z,w,d in [(8.7,3.72,3.42),(8.97,3.91,3.64),(9.49,3.91,3.65),(9.74,3.72,3.5)]],onyx)
    # Welt rising in a single curve from the toe to the heel.
    def welt(a,dz=0,off=0):
        p = sample(shoe,1.56,a)
        return p+V(((off+.17)*sin(a),-(off+.19)*cos(a),dz))
    replace(get,100,wire,[welt(TAU*j/40) for j in range(41)],.114,woven)
    grid([[welt(TAU*j/72,z,w) for j in range(72)]
          for z,w in [(-.7,-.72),(-.59,-.04),(-.42,.01),(-.12,.028),(.11,-.11)]],onyx)
    for j in range(60):
        replace(get,103+j,wire,[welt((j+k)*TAU/60,-.323,.074)
                                for k in (.06,.358,.665)],.049,woven,5)


def fittings(get,shoe):
    # Locate the tongue and eyelet tape on the finished upper, including
    # the sloping vamp. Offset by distance along the leather's local normal.
    def at(r,a,d):
        p,_,_,n = frame(shoe,r,a)
        return p+n*d

    tongue = get(191).reshape(15,16,3)
    for row,r in zip(tongue,np.linspace(11.64,32.,15)):
        for j in range(16):
            t = j*TAU/16
            row[j] = at(r,.427*sin(t),.064+.143*cos(t))
    # Trim the cuff and its narrow folded band.
    for i,r in [(101,31.92),(102,30.56)]:
        replace(get,i,wire,[at(r,j*TAU/40,.048) for j in range(41)],.112,woven)
    grid([[at(r,j*TAU/72,d) for j in range(72)] for r,d in
          [(30.45,-.084),(30.56,.06),(30.67,.096),(31.85,.096),(32,.02)]],onyx)

    def side(r):return .477+.022*bell(r-22,4.5)
    for k in (-1,1):
        grid([[at(r,k*(side(r)+a),d) for a,d in
              [(-.132,-.035),(-.114,.15),(.082,.154),(.175,.091),(.188,-.07)]]
              for r in np.linspace(11.3,31.55,28)],onyx,loop=False,reverse=k<0)
        wire([at(r,k*(side(r)+.137),.121) for r in np.linspace(11.4,31.5,32)],.061,woven,5)
        # Flat brass collar studs and a stitched leather facing.
        for a in (.906,1.29):
            ball(at(31.23,k*a,.123),(.158,.158,.158),gold,8,5)
        wire([at(31.23,k*a,.142) for a in np.linspace(.887,1.311,6)],.075,gold,5)
        for j in range(20):
            wire([at(11.51+(j+t)*.982,k*(side(11.51+(j+t)*.982)-.082),.167)
                  for t in (.04,.63)],.034,woven,4)
    holes = (12.22,15.25,18.38,21.64,25.43,27.96,29.32,30.64)
    for j,r in enumerate(holes):
        for ix,k in enumerate((-1,1)):
            i = 163+j*4+ix*2
            p,x,z,n = frame(shoe,r,k*side(r))
            def loc(a,h,rad):
                return p+h*n+rad*(cos(a)*x+sin(a)*z)
            # Brass flange with a dark recessed centre.
            rows = [[loc(a,h,radius) for a in np.arange(8)*TAU/8]
                    for h,radius in [(0.,.317),(.15,.419),(.225,.41),(.29,.352),(.29,.219),(.19,.152)]]
            if j<7:get(i)[:] = np.reshape(rows,(-1,3))
            else:grid(rows,gold,caps=True)
            grid([[loc(a,h,w) for a in np.arange(8)*TAU/8] for h,w in [(.14,.156),(.21,.172)]],onyx,caps=True)
            if j==7:continue
            path_pts = []
            for t in np.linspace(0,1,7):
                u = r+t*(holes[j+1]-r)
                a = k*(1-2*t)*side(u)
                path_pts.append(at(u,a,.231+(.288+.124*k)*sin(pi*t)**.82))
            replace(get,i+1,tube,path_pts,.123,gold,7)
    # Lock the pair of top eyelets together.
    tube([at(30.64,a,.241+.081*cos(a*pi/.954)) for a in np.linspace(-.477,.477,13)],.116,gold,7)

    # Rear keeper, counter and cap stitching. The cap seam follows the
    # break of the vamp on both sides, disappearing into the welt.
    grid([[at(r,pi+a,d) for a,d in [(-.16,-.035),(-.14,.12),(-.01,.147),(.14,.12),(.16,-.035)]] for r in np.linspace(1.44,32,33)],onyx,loop=False)
    for k in (-1,1):
        wire([at(r,pi+k*.115,.146) for r in np.linspace(1.57,32,36)],.061,woven,5)
        for offset,thickness in [(0,.07),(.064,.037)]:
            wire([at(1.55+17.9*t,pi+k*(.13+1.43*(1-t)**.64+offset),.044)
                  for t in np.linspace(0,1,25)],thickness,woven,5)
            wire([at(1.66+8.57*(1-t**2.5)+offset*3.4,k*t*1.177,.052)
                  for t in np.linspace(0,1,26)],thickness,woven,5)


def stockings(get):
    hose = get(1).reshape(29,32,3)
    band = get(2).reshape(29,32,3)

    # The rear seam is sewn along the existing longitudinal edge. Match its
    # subdivision at the knee to keep the seam in place under deep flexion.
    wire([V(row[16])+V((0,.031,0)) for row in hose[4:25]],.057,lace,6)

    def hem(u,a,d=.076):
        return sample(band,u,a)+V((sin(a),-cos(a),0))*d
    for u in (3.55,24.7):
        wire([hem(u,j*TAU/96) for j in range(97)],.065,woven,5)
    # Petal-shaped interlocks echo the lace around the sleeves, repeating at
    # the exact pitch of the existing scallops. Their centres stay open.
    for j in range(20):
        a = TAU*j/20
        for sign in (-1,1):
            leaf = []
            for t in np.linspace(0,1,13):
                radius = (.112*sin(pi*t)+.029*sin(TAU*t))
                leaf.append(hem(6+16*sin(pi*t)**1.55,
                                a+sign*(radius+.034*sin(TAU*t)),.096))
            wire(leaf,.054,guipure,5)
        diamond = [hem(14+5.82*cos(t),a+.067*sin(t),.12)
                   for t in np.linspace(0,TAU,11)]
        replace(get,7+5*j,wire,diamond,.065,woven,4)
        for h in (7.64,20.37):
            ball(hem(h,a+pi/20,.09),(.114,.114,.123),woven,6,3)


def apply(objects):
    for name,groups in [('Boots',192),('Legs',111)]:
        ob = objects[name]
        mesh = ob.data
        points = coords(mesh.vertices)
        ranges = D[name][-1]
        key = name+'690'
        for offset,s in ((0,-1),(groups,1)):
            def get(i):
                a,end,_ = ranges[offset+i]
                return points[a:end]
            group(key,ranges[offset][2])
            if name=='Boots':
                shoe = upper(get,s)
                bottom(get,s,shoe)
                fittings(get,shoe)
                # The V689 dark cords were obscured by the tongue.
                brass = mesh.materials.find(gold)
                first = ranges[offset+163][0]
                stop = ranges[offset+191][0]
                for poly in mesh.polygons:
                    if first<=poly.vertices[0]<stop:poly.material_index = brass
            else:
                stockings(get)
        mesh.vertices.foreach_set('co',points.ravel())
        mesh.update()
        append_geometry(ob,key)
    b.context.view_layer.update()
