"""D's side hair, in centimetres. A fitted lining keeps the nape covered
when the layered outer ribbons lift. The ear geometry is read-only."""
from math import sin,cos,pi
from random import Random
from mathutils.bvhtree import BVHTree
from geometry import b,smooth,clamp,interp


# Height, (x,y) behind the ear, at mid-arc, and at the occipital seam.
# The inner edge turns under the rear of the helix before it widens.
NAPE=[
    (151,4.24,2.17,3.22,4.23,.18,5.18),
    (153,4.66,1.04,3.70,4.15,.18,5.27),
    (154.6,5.14,.08,4.32,3.74,.18,5.36),
    (155.5,5.58,.18,4.56,3.57,.15,5.56),
    (156.5,6.04,.61,4.92,3.93,.14,5.88),
    (158,6.45,.96,5.08,4.44,.11,6.82),
    (159,6.70,1.1,5.41,4.65,.11,7.13),
    (160,6.99,.92,5.70,4.78,.11,7.21),
    (160.55,7.10,.51,5.87,4.67,.11,7.20),
    (160.92,7.14,-.13,6.10,4.38,.11,7.20),
    (161.5,7.17,-1.34,6.32,4.06,.11,7.30),
    (163,7.27,-1.65,6.54,3.67,.11,7.30),
    (165,7.12,-1.62,6.11,3.51,.11,6.79),
    (167,6.34,-1.50,5.27,3.46,.11,5.90),
    (169,5.18,-1.43,4.40,2.57,.11,4.88)]
TEMPLE=[
    (155.7,5.94,-3.66,5.99,-3.45,6.04,-3.20),
    (157.6,6.36,-4.08,6.43,-3.34,6.29,-2.03),
    (159,6.54,-4.20,6.81,-3.35,6.56,-1.93),
    (160.44,6.63,-4.35,6.90,-3.37,7.01,-1.93),
    (160.88,6.69,-4.42,7.07,-3.04,7.13,-1.36),
    (161.5,6.71,-4.50,7.10,-2.90,7.19,-.81),
    (163,6.91,-4.68,7.10,-2.85,7.21,-.92),
    (165,6.43,-4.54,6.96,-2.99,7.01,-.97),
    (167,5.79,-4.14,6.02,-2.71,6.14,-1.0),
    (169,4.69,-3.86,4.96,-2.60,5.28,-1.0)]


def arc(data,z,u):
    x,y,a,c,p,q=interp(z,data)
    t=2*u
    v=1-t
    return (v*(v+1)*x*.5+(1-v*v)*a-v*t*p*.5,
            v*(v+1)*y*.5+(1-v*v)*c-v*t*q*.5)


def tuck(x,y,z,blend=1):
    # Contract each root toward the centre of D's own scalp ellipsoid.
    # The soft inward offset ends within the first two segments.
    r=((x/7.77)**2+((y-.21)/8.62)**2+((z-162.32)/9.18)**2)**.5
    scale=1-blend*max(0,1-.906/max(.001,r))
    return x*scale,.21+(y-.21)*scale,162.32+(z-162.32)*scale


def cover_crown(ribbon,locks,profile,sign):
    # Use the measured 90th percentile of the installed hairstyle only
    # for width/depth targets. Fan out from D's parting into separate,
    # tapered locks running under the bun and over the long roots.
    rng=Random(712593+sign)
    guides=[(row['z'],row['lateral'],row['back']) for row in profile if row['z']>=158]
    guides.sort()
    assert [item[0] for item in guides]==list(range(158,173,2))
    for layer,count in enumerate((39,33,24)):
        for k in range(count):
            lane=(k+rng.uniform(.22,.78))/count
            theta=-.058+lane*2.10
            phase=rng.uniform(0,2*pi)
            drift=.072*sin(phase)
            rise=rng.uniform(.015,.19)+.112*layer
            start=rng.uniform(.05,.24)
            end=1.81-.43*smooth((lane-.36)/.26)+rng.uniform(-.10,.062)
            thickness=(.070,.042,.019)[layer]*rng.uniform(.77,1.28)
            def lock(t,u):
                r=1-2*u
                w=thickness*(.46+.54*smooth(t/.32))*(1-.96*smooth((t-.65)/.35))
                a=start+(end-start)*t
                yaw=theta+.21*sin(theta*1.21)*sin(pi*t)+drift*sin(5*t)*sin(pi*t)+w*r
                z=162.29+cos(a)*9.64
                dx,dy=interp(z,guides)
                envelope=smooth((t-.06)/.19)
                lift=(rise+.035*(1-r*r)+.039*sin(7*t+phase))*envelope
                x=sin(yaw)*(.53*8.13*sin(a)+.47*dx+lift)
                y=.14+cos(yaw)*(.55*9.32*sin(a)+.45*dy+lift)
                z+=lift*cos(a)+.06*sin(phase+5*t)
                # A slight off-centre part and overlapping central locks
                # prevent a mirrored zipper down the back of the head.
                x+=sign*(-.36+.16*sin(phase))*(1-smooth(t/.53))
                y+=.23*sin(phase)*sin(pi*t)
                return tuck(x,y,z,1-smooth(t/.23))
            band=((.678,.792),(.426,.478),(.483,.522))[layer]
            ribbon(23,2,lock,locks,(*band,.04+.028*sin(phase),.992))

    # Brush the upper rim backwards into the knot. Individual flyaways
    # follow the same contour with staggered tips and an open ear window.
    for k in range(27):
        lane=(k+.5)/27
        phase=rng.random()*2*pi
        def sweep(t,u):
            r=2*u-1
            w=(.26 if k%3 else .11)*(1-.97*smooth((t-.53)/.47))
            y=-4.56+(8.64+sin(phase)*.57)*t
            z=159.41+2.98*lane+2.18*smooth(t/.48)+1.47*smooth((t-.47)/.53)
            z+=.14*sin(phase+3*t)+w*r
            x=7.16+.83*sin(t*pi)+.19*sin(phase)-.36*lane
            return tuck(x,y,z,1-smooth(t/.27))
        band=(.426,.478) if k%3 else (.483,.522)
        ribbon(20,2,sweep,locks,(*band,.055,.989))


def drape(vs,fs,idx,uv,mats,rear,pair,profile,blend_nape=False):
    first=len(vs)
    start_faces=len(fs)
    names=[m.name for m in mats]
    lining,locks=names.index('Raven'),names.index('DFringe')
    rng=Random(281643)
    quiet,moving=0,0

    def ribbon(n,cols,pos,mat,band=None,weight=None):
        nonlocal quiet,moving
        offset=len(vs)
        for k in range(n+1):
            t=k/n
            for j in range(cols+1):
                u=j/cols
                x,y,z=pos(t,u)
                vs.append((sign*x,y,z))
                if weight is not None:
                    rear[len(vs)-1]=weight
                    moving+=1
                else:quiet+=1
                if not (k and j):continue
                i=offset+(k-1)*(cols+1)+j-1
                face=[i,i+cols+1,i+cols+2,i+1]
                if sign<0:face.reverse()
                fs.append(tuple(face))
                idx.append(mat)
                lo,hi,top,end=band if band else (.04,.96,.04,.96)
                for ii in face:
                    row,col=divmod(ii-offset,cols+1)
                    uv.append((lo+(hi-lo)*col/cols,1-top-(end-top)*row/n))

    for sign in (-1,1):
        cover_crown(ribbon,locks,profile,sign)
        for table in (NAPE,TEMPLE):
            def base(t,u):
                z=169+(table[0][0]-169)*t
                if table is NAPE:z+=1.94*(1-u)**3*t**5
                x,y=arc(table,z,u)
                return tuck(x,y,z,1-smooth(t/.21))
            ribbon(64,22,base,lining)

        # Follow the sweep from the temple around the rim. The narrowest
        # ornament strands curl forward into the cheek locks, clear of the lobe.
        for layer,count in enumerate((10,13,11)):
            for k in range(count):
                lane=(k+.5)/count
                phase=rng.uniform(0,2*pi)
                tilt=rng.uniform(-.16,.16)
                start=166.8+rng.uniform(-.52,.85)
                end=154.3+lane*2.8+.51*sin(phase)
                def fore(t,u):
                    z=start+(end-start)*t
                    r=2*u-1
                    f=smooth((160.5-z)/5)
                    a=lane+.08*sin(t*4+phase)*sin(t*pi)+tilt*(1-t)
                    width=(.151,.094,.041)[layer]*(1-.96*smooth((t-.48)/.52))
                    x,y=arc(TEMPLE,max(z,157.7),clamp(.015+.963*a)+r*width)
                    y+=(-.45+.27*sin(phase))*f
                    y=min(y,-2.08-.06*layer) if z<160.5 else min(y,-2.08-.06*layer+smooth((z-160.5)/1.4)*2.22)
                    x+=.175+layer*.127+.046*(1-r*r)+.08*sin(phase+4*t)
                    return tuck(x-.23*f,y,z,1-smooth(t/.24))
                band=[(.678,.792),(.426,.478),(.483,.522)][layer]
                ribbon(20,2,fore,locks,(*band,.062,.987))

        # Arc away from the pinna and into the back. Short cards shield
        # the lining even on a turn. The longer cards join the moving fall.
        for layer,count in enumerate((18,19,16,12)):
            for k in range(count):
                lane=(k+.5)/count
                phase=rng.uniform(0,2*pi)
                flutter=rng.uniform(-.55,.55)
                start=rng.uniform(165.6,168.9)
                dynamic=layer in (1,2,3)
                end=(rng.uniform(134.8,145.5) if dynamic else rng.uniform(150.6,153.1))
                width=(.062,.069,.048,.026)[layer]
                def back(t,u):
                    z=start+(end-start)*t
                    r=2*u-1
                    turn=smooth((165-z)/8.7)
                    loose=smooth((157.4-z)/10)
                    w=width*(1-.94*smooth((t-.64)/.36))
                    a=(.014+.85*lane+.043*sin(phase+5*t)*sin(t*pi)+r*w)
                    a+=.069*(turn-.6)*(1-lane)
                    x,y=arc(NAPE,max(156,z),a)
                    lift=.17+layer*.155+.097*sin(phase+4*t)+.05*(1-r*r)
                    x+=lift*(1-.46*lane)
                    y+=lift*(.61+lane*.64)
                    # Smooth curved opening along the back of the ear.
                    allowance=.45+.45*smooth((160.8-z)/1.1)*smooth((z-155.3)/1.8)
                    y=max(y,allowance+.62*(x-5.75)+a*1.12)
                    if dynamic:
                        a=clamp(a)
                        x+=(9.8-5.92*a+1.54*sin(t*3.1+lane*3)+flutter+.67*layer-x)*loose
                        y+=(9.91+3.04*a+1.15*sin(phase+3*t)+.53*layer-y)*loose
                        y+=2.08*smooth((148-z)/9)
                        if blend_nape:
                            # Let the long ribbons take over the visible
                            # surface. Keep the ear rim and scalp untouched.
                            inset=2.18+.12*sin(phase)+1.52*smooth((148-z)/9)
                            y-=inset*smooth((158-z)/12)*smooth((y-6)/3)
                    else:
                        x-=(.25+.22*lane)*loose
                        y+=loose*3.2
                    return tuck(x,y,z,1-smooth((start-z)/3.6))
                band=(.678,.792) if layer<2 else ((.426,.478) if layer==2 else (.483,.522))
                driver=(*pair(sign*(12.53-7.48*lane+flutter)),sin(phase),1) if dynamic else None
                ribbon(32 if dynamic else 22,2,back,locks,(*band,.053+.03*sin(phase),.989),driver)

    tree=BVHTree.FromPolygons(vs,fs[start_faces:])
    ear=BVHTree.FromObject(b.data.objects['Points'],b.context.evaluated_depsgraph_get())
    cross=tree.overlap(ear)
    if cross:
        print('Side / ear overlap',len(cross),[vs[fs[start_faces+i][0]] for i,_ in cross[:4]],flush=True)
    assert not cross
    assert first+quiet+moving==len(vs)
    print('Nape and temples, anchored / dynamic vertices',quiet,moving,flush=True)
    return quiet
