"""Layered bangs, side locks and braided coils. Artist space in centimetres."""
from geometry import *

def fringe(side):
    # Tapered, slightly arched sheets. Width follows the scalp and the curved
    # cross section carries fine longitudinal lines without tubular highlights.
    s=side
    rng=Random(5907+side)
    def sheet(points,widths,mat,tilt=0,detail=3,steps=23):
        curve=path(points,steps)
        rows=[];edges=[]
        for i,p in enumerate(curve):
            t=i/steps
            w=interp(t*(len(widths)-1),list(enumerate(widths)))[0]
            d=(curve[min(i+1,steps)]-curve[max(0,i-1)]).normalized()
            across=V((1,tilt*(.36+.64*smooth(t*2)),0))
            front=d.cross(across).normalized()
            across=front.cross(d).normalized()
            thick=min(.161,w*.22)
            row=[]
            for j in range(10):
                a=j*TAU/10
                row.append(p+across*(w*cos(a))+front*(thick*sin(a)))
            rows.append(row)
            edges.append((across,front,w,thick))
        grid(rows,mat,caps=True)
        for k in range(detail):
            pts=[]
            u=rng.uniform(-.97,.97)
            amp=rng.uniform(.018,.079)
            drift=rng.uniform(-.47,.47)
            for i,(p,(across,front,w,th)) in enumerate(zip(curve,edges)):
                t=i/steps
                f=u+.038*sin(4*t+2*k)
                pts.append(p+across*(w*f+drift*t**4)+front*(th*sqrt(max(0,1-f*f))+amp*sin(pi*t))-V((0,0,.55*t**6)))
            tube(pts,lambda t:.003+.021*sin(pi*t)**.52,filament if k%4==0 else indigo,4,caps=False)
    # Guide tips are edited individually to let light through over the brows.
    # Keep the inner lock off-centre, letting the other side flow under it.
    tips=[(.22,163.27),(.79,164.06),(1.35,164.47),(1.81,165.24),
          (2.12,165.62),(3.43,165.87),(4.36,165.37),(5.02,164.82),
          (5.49,164.47),(5.86,163.72),(6.43,161.53),(7.24,160.28)]
    for i,(x,z) in enumerate(tips):
        u=x/7.5
        sway=.25*sin(i*2.38+.29*s)
        side=1.1*smooth((u-.62)/.32)
        end=s*x+.34*(1-u)+.14*sin(i*1.87+s)
        tip=z+sway+.15*s
        w=rng.uniform(.72,1.05)
        y=-9.56+4.73*u*u
        pts=[(-.55+.13*s+.37*u,.24+1.3*u,176.27-.09*u),
             (-.97+s*(.82+2.02*u),-2.96+1.71*u,175.68-.54*u),
             (-.68+s*(.67+4.39*u),-6.67+2.32*u,173.73-.91*u+sway*.27),
             (-.39+s*(.55+5.98*u),-8.96+3.63*u*u,170.68+.21*sway-side),
             (s*(x+.38)+.06,y-.18,168.36+.21*sway-side),
             (end-.49+s*.23,y-.09,tip+1.36),(end+.26*(1-u)+.24*s*bell(u-.5,.18),y+.04,tip)]
        sheet(pts,[.14,w*.81,w*1.14,w*1.15,w*.88,w*.385,.012],
              raven if i%3==0 else indigo,s*u*.92,4,27)
        # Wisps sweep past their parent lock instead of ending in a blunt line.
        if i<10:
            for j in range(2):
                slip=.36*cos(1.27*i+2.4*j+s)
                curl=.31*sin(2.34*i+1.66*j+s)
                line=[(a+slip+.057*sin(k),b-.301-.065*j,c) for k,(a,b,c) in enumerate(pts[-4:])]
                a,b,c=line[-1]
                line.append((a+curl+.25*(1-u),b+.02,max(162.87,c-.409-.36*j+.25*curl)))
                tube(line,[.013,.033,.026,.018,.003],indigo if i%2 else raven,4,16,caps=False)
        # An irregular outer veil of thin points breaks the scalloped lower edge.
        if i%3!=2:
            cover=[(a+.24*sin(j*.88+s),b-.24,c+.16*cos(j+s)) for j,(a,b,c) in enumerate(pts)]
            cover[-1]=(end+.25*s+.21*sin(i*4),y-.09,tip-.63-.43*sway)
            sheet(cover,[.055,.22,.39,.49,.35,.17,.018],indigo if i%2 else raven,s*u,2,23)
    # Thin separators skim the brow edges without closing the two windows.
    for i,(x,end,z) in enumerate(((2.66,3.47,163.82),(3.15,3.83,163.21),(3.94,4.82,163.5),(4.44,5.32,163.19),(1.74,1.51,163.91))):
        f=sin(i*1.7+s)*.16
        y=-9.91+4.79*(end/7.65)**2
        pts=[(-.3+s*.93,-3.13,175.48),(s*(x*.63)-.57,-6.98,173.55),
             (s*(x*.85)-.26,-9.31+.052*x*x,170.82),
             (s*x,-9.98+.068*x*x,167.88),(s*(.71*end+.29*x),y-.22,165.3+f),
             (s*(end+f),y, z+f)]
        sheet(pts,[.076,.29,.36,.26,.145,.018],indigo if i%2 else raven,s*.52,1,19)
    # Sweeps under the horn hide the opening between the fringe and side hair.
    for i in range(5):
        u=i/4
        pts=[(-.41+s*.18,.53+u,176.19),(s*3.28,-2.48+2.28*u,175.06),
             (s*6.25,-4.21+3.11*u,172.5),(s*(7.72+.45*u),-4.16+3.78*u,168.46),
             (s*(8.04+.57*u),-3.42+3.92*u,164.26),(s*(7.83+1.11*u),-1.55+3.17*u,161.93)]
        sheet(pts,[.14,1.35,1.59,1.17,.87,.025],raven if i%2 else indigo,s*1.35,2,21)
    for i in range(5):
        t=i/4
        f=sin(i*1.72+s)
        pts=[(s*.15,.21,176.09),(s*4.82,-3,174.25),(s*(7+.8*t),-5.1+1.64*t,169.1),
             (s*(7.48+.72*t),-4.51+.91*t,162.13),(s*(7.21+.78*t),-4.22+1.04*t,157.61),
             (s*(5.99+1.38*t),-5.67+.76*t,154.71+f),(s*(5.27+1.09*t+.37*f),-6.01+.64*t,152.47+1.42*f)]
        sheet(pts,[.098,1.16,1.27,1.05,.74,.35,.017],indigo if i%2 else raven,s*.83,3,28)
    for i in range(6):
        t=i/5
        wave=sin(i*1.48+s)
        end=143.73+2.73*wave
        pts=[(s*.78,1.33,176.18),(s*6,-1.8,173.77),(s*(8.06+.58*t),-3.81,166.39),
             (s*(8.26+.68*t),-4.17,158.46),(s*(7.49+.76*t+.31*wave),-5.73,152.9),
             (s*(6.18+1.63*t+.36*wave),-7.67,148.37+.69*wave),
             (s*(7.73+2.19*t+1.72*wave),-10.62,end)]
        sheet(pts,[.39,1.13,1.13,1.03,.87,.38,.017],raven if i%3==1 else indigo,s*.43,3,28)
    for i in range(6):
        d=sin(i*8.9+s)
        tube([(s*7.32,-4.52,169),(s*(7.3+.7*d),-5.41,164),
              (s*(7.17+.35*d),-5.07,158.63),(s*(6.78+1.22*d),-6.53,153.03),
              (s*(6.49+1.82*d),-8.93,148),(s*(8.82+1.83*d),-11.16,141.7+2*sin(i))],
              [.012,.031,.026,.023,.019,.003],indigo,4,26,caps=False)

def locks():
    navy,silk,strand=raven,indigo,filament
    group('Hair','head')
    rand=Random(218)
    ball((0,1.22,166.58),(8.91,9.58,9.52),navy,36,18)
    def lock(points,radii,base,detail=2,steps=16):
        ps=path(points,steps)
        radii=[interp(t/steps*(len(radii)-1),list(enumerate(radii)))[0] for t in range(steps+1)]
        tube(ps,radii,base,9,aspect=.59)
        for k in range(detail):
            u=rand.uniform(-.72,.72)
            points=[p+V((r*u,-.58*r*sqrt(1-u*u),0)) for p,r in zip(ps,radii)]
            tube(points,lambda t:.006+.022*sin(pi*t),strand if k%2==0 else silk,4,caps=False)
    for i in range(14):
        a=i/13*2-1
        lock([(a*3,3,174.4),(a*7,8,163),(a*12,12,143),(a*14+1.1*sin(i),15,119),(a*17.2,20,104),(a*16,18,91+9*sin(i*1.3))],[.5,2.2,2.52,2.45,1.52,.035],silk if i%2 else navy,3,22)
    for s in [-1,1]:
        for i in range(14):
            a=(i+.5)/14
            w=s*(2+10*a)
            start=rand.uniform(173.3,175)
            length=rand.uniform(73,90)
            f=rand.uniform(0,6)
            pts=[(w*.2,1.4,start),(w*.66,6,171),(w,8+2*sin(f),154),(w*1.5+3*cos(f),13+2*sin(f+1),137),
                (w*1.85+4*sin(f),17+3*cos(f),120),(w*1.91+5.84*cos(f),18.5+3.2*sin(f),100+5*cos(f)),(w*1.63+4.9*sin(f),19+5.72*sin(f*2),length)]
            lock(pts,[.4,2.13,2.34,2.05,1.80,1.13,.014],rand.choice([navy,silk,silk]),3,32)
        fringe(s)
        for i in range(8):
            f=rand.random()*3
            pts=[(s*6,2,172),(s*9,3,159),(s*13,6,144),(s*(19+i*.8),7+2*f,125),
                 (s*(23+1.6*i),10,106+2*f),(s*(25+i*1.42+2.1*sin(f*3)),12+3*sin(i),93+2*f),(s*(19+i*1.23+3.8*sin(i)),13,74+5*f)]
            lock(pts,[.23,1.46,1.26,1.09,.66,.32,.016],silk,2,27)
        center=V((s*10.09,2.36,170.77))
        ball(center,(4.5,4.8,4.74),silk,22,15)
        for k in range(3):
            pts=[]
            for j in range(90):
                a=j*TAU/89
                r=3.98+.46*sin(10*a+TAU*k/3)
                pts.append(center+V((s*r*sin(a),-2+.57*cos(10*a+TAU*k/3),r*cos(a))))
            tube(pts,.73,silk if k else navy,7,caps=False)
        # Pin the twin fillet at the base, tilted across the lower braid.
        # The inclined plane prevents a second ring from crossing the first.
        def fillet(a,d=0):
            r=4.69+.13*sin(3*a)+d*.109*cos(7*a)
            depth=-2.31+d*.102*sin(7*a)
            return center+V((s*(.49*depth+.872*r*sin(a)),
                             .872*depth-.49*r*sin(a),r*cos(a)-.28))
        # The face of the bun carries a small spiral underneath its rim.
        for k in range(3):
            coil=[]
            for n in range(80):
                t=n/79
                a=t*TAU*1.96+k*TAU/3
                r=.18+2.92*t
                depth=-4.76*sqrt(1-(r/4.5)**2)-.14*sin(5*a)
                coil.append(center+V((s*r*sin(a),depth,r*cos(a))))
            tube(coil,.58,navy if k==1 else silk,5,caps=False)
        for strand_id in (-1,1):
            ring=[]
            for n in range(97):
                a=TAU*n/96
                ring.append(fillet(a,strand_id))
            tube(ring,.077,gold,6,caps=False)
        for i in range(14):
            u=i/13
            lock([(s*4,1.1,174),(s*8.28,1.14+2.24*u,168.35),
                  (s*(8.66+.45*sin(i)),1.36+2.61*u,161.61),
                  (s*(9.46+1.5*u),2.65+3.46*u,154.1),
                  (s*(10.67+2.12*u),5.15+3.36*u,144.11)],
                  [.36,1.33,1.07,.95,.028],silk if i%2 else navy,1,17)
        # Loop the braid across the outside of each bun.
        for j in range(3):
            braid=[]
            for i in range(105):
                a=TAU*i/104
                phi=9*a+TAU*j/3
                r=3.5+.41*sin(phi)
                braid.append(center+V((s*(3.04+.48*cos(phi)),r*cos(a),r*sin(a))))
            tube(braid,.77,silk if j%2 else navy,7,caps=False)
        for k in range(4):
            braid=[]
            for i in range(62):
                a=TAU*i/61
                r=2.41-.59*k
                braid.append(center+V((s*(4.18+.26*k+.22*sin(6*a)),(r+.18*cos(6*a))*cos(a),(r+.18*cos(6*a))*sin(a))))
            tube(braid,.49,silk if k%2 else navy,7,caps=False)
        # Braided loops around the back of each bun.
        for k in range(3):
            points=[]
            for i in range(118):
                a=TAU*i/117
                phi=8*a+TAU*k/3
                r=3.56+.46*sin(phi)
                points.append(center+V((s*r*sin(a),2.84+.53*cos(phi),r*cos(a))))
            tube(points,.81,navy if k==0 else silk,8,caps=False)
        for layer in range(3):
            pts=[]
            for i in range(44):
                a=TAU*i/43
                pts.append(center+V((s*(1.97-.45*layer)*sin(a),4.28+.23*layer+.18*sin(a*7), (1.98-.45*layer)*cos(a))))
            tube(pts,.55,silk if layer!=1 else navy,8,caps=False)
        ball(center+V((0,4.77,0)),(.84,.39,.84),silk,10,8)
        for k in range(9):
            a=TAU*(k+.5)/9
            ball(fillet(a),(.171,.159,.18),gold,7,5)
    # Crown strands follow the head and separate into the long locks below.
    for i in range(25):
        u=i/12-1
        last=V((u*13,14+1.1*cos(i),130+4*sin(i)))
        lock([(u*.5,-.03,176.23),(4.7*u,5,175.55-1.83*u*u),
              (7.4*u,9.27-2.53*u*u,171.3),(8.9*u,11.27-3.07*u*u,165),
              (11*u,12.13-1.8*u*u,155),last],[.22,1.06,1.32,1.44,1.42,.03],silk if i%3 else navy,1,18)
    for s in (-1,1):
        for k in range(15):
            u=k/14
            sign=1 if k%2 else -1
            amp=sin(k*4.36)
            swing=3.5*sin(k*1.723+s)
            pts=[(s*(4.55+3.65*u),2,172.2),(s*(7.96+1.6*u),3.56,163.1),
                 (s*(9.5+3.65*u+amp),3.92+2.3*amp,151.12),(s*(16.86+2.6*u+swing),6.7,137.09+3*amp),
                 (s*(17.5+7.13*u+amp),8.14+3*amp,123+swing),
                 (s*(24.2+7.68*u+swing),12.34+4*u,111+swing),
                 (s*(27.71+5.04*u+amp*4.62),13.38+2*amp,98+amp*4),
                 (s*(21.62+9.12*u+swing),13.63+2*amp,84.3+swing),
                 (s*(20.66+8.24*u+sign*amp*5),12.24+2*amp,72.84+amp*9)]
            lock(pts,[.042,.43,.31,.42,.46,.37,.29,.163,.016],indigo if k%3 else raven,1,40)
            tube([V((x+.75*sign*s,y-.53,z+1.3*sin(j*1.73+k))) for j,(x,y,z) in enumerate(pts)],
                 [.016,.028,.047,.042,.028,.044,.051,.024,.002],filament if k%2 else indigo,4,45,caps=False)
        for k in range(18):
            w=k/17
            wave=sin(8*k+s*.83)
            tube([(s*(5+3*w),4,172),(s*(8+4*w),5,159),
                  (s*(11+6*w+1.71*wave),6+3*wave,148),(s*(15+6*w-3.64*wave),9,131),
                  (s*(23+6*w+4*sin(k)),11,116),(s*(24+9*w+4*wave),12,94),
                  (s*(18+11*w+4*sin(k)),15,72+9*cos(k))],
                 [.012,.038,.048,.033,.028,.021,.002],strand if k%4==0 else silk,4,37,caps=False)
        # Shallow S curves on the outside of the hair catch the backlight.
        for k in range(8):
            f=sin(k*1.52+.43*s)
            g=cos(k*2.28)
            p=[(s*(10.9+f),3,163.4),(s*(11.6+f),3.5+g,156.5),
               (s*(16.4+2.7*g),5.4,143.6+2.2*f),(s*(22.6+3.5*f),7.5,134.7+4*g),
               (s*(25.8+2.9*f),8.6+g,122.3+2.1*f),(s*(35.7+3.4*g),9.94,106+3.7*f),
               (s*(35.46+4.27*g),11.53+2.61*f,96+3.31*g),
               (s*(31.83+3*f),12.85,89+5.83*f),(s*(29+4*g),13.35+3.6*g,86.8+4.3*f)]
            tube(p,[.008,.024,.037,.052,.049,.031,.022,.019,.004],
                 indigo if k%3 else filament,4,53,caps=False)
