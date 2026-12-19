from geometry import *

outline=[(151.6,.46,6.92,5.83),(151.8,1.48,7.73,4.29),(152.18,2.27,8.13,3.18),(153,3.4,8.36,1.86),
    (154.6,5.08,8.55,-.25),(156,6.04,8.71,-2.93),(158.3,7.21,8.95,-5.96),
    (160.3,7.87,8.86,-7.7),(162.5,7.97,8.99,-8.4),(165.5,8,9.15,-8.9),
    (168.7,7.68,8.34,-8.55),(171.5,6,6.6,-7),(173.5,3.1,3.5,-3.8),(174.2,.25,.4,-.6)]
def depth(x,z):
    a=abs(x)
    r,front,back=interp(z,outline)
    side=(front+back)*.5
    y=-(side+(front-side)*sqrt(max(0,1-(x/r)**2)))
    y+=.4*bell(a-3.5,1.8)*bell(z-162.2,1)
    y-=.34*bell(a-4.42,1.68)*bell(z-160.25,1.1)
    y-=.23*bell(a-3.61,2.1)*bell(z-164.35,.68)
    y-=.86*bell(x,.75)*bell(z-159.87,1.69)
    y-=1.08*bell(x,.83)*bell(z-158.59,.71)
    y-=.19*bell(x,.49)*bell(z-158.13,.54)
    y-=.54*bell(a-1.04,.41)*bell(z-158.23,.41)
    y+=.16*bell(a-.75,.29)*bell(z-157.92,.19)
    y-=.47*bell(x,1.35)*bell(z-155.97,.34)
    y-=.13*bell(a-.55,.31)*bell(z-156.25,.21)
    y-=.49*bell(x,1.15)*bell(z-154.91,.33)
    y-=.17*bell(x,1.25)*bell(z-153,.71)
    return y

def portrait():
    group('Visage','head')
    # The profile sets the jaw, chin and forehead. Local displacements define the orbits and mouth.
    rows=[];uv=[]
    for i in range(143):
        z=151.6+i*22.6/142
        r,front,back=interp(z,outline)
        row=[];coords=[]
        for j in range(152):
            a=TAU*j/152
            x=r*sin(a)
            y=depth(x,z) if cos(a)>0 else -((front+back)*.5+(front-back)*.5*cos(a))
            row.append((x,y,z))
            limit=interp(z,[(151,3),(152,11),(153,32),(154,53),(155,67),(157,91),(159,112),(160,119),(162,115),(165,108),(175,85)])[0]
            ux=abs(x)*18.15
            if ux>limit*.89:ux=limit*(.89+.11*(1-exp(-.091*(ux-limit*.89))))
            # Fade the projected region toward a clean skin patch at the jaw and temples.
            outer=smooth((abs(sin(a))-.86)/.14)*smooth((161.8-z)/2.1)
            ux*=1-.28*outer
            py=590.5-(z-151.85)*19.85
            py-=max(0,py-481)*outer*.21
            coords.append(((374+math.copysign(ux,x))/2172,1-py/724))
        rows.append(row);uv.append(coords)
    grid(rows,lambda i,j:face if (j<38 or j>=114) and i<109 else skin,uv=uv,caps=True)
    for s in (-1,1):
        # Almond-shaped upper lids, individual lashes and catchlights.
        def eye(t):
            x=s*(1.98+4.24*t)
            z=161.52+.92*t+.87*sin(t*pi)
            return V((x,depth(x,z)-.075,z))
        tube([eye(i/20) for i in range(21)],lambda t:.018+.088*sin(pi*t)**.7,navy,6)
        for j in range(10):
            t=.37+j*.064
            p=eye(t)
            tube([p,p+V((s*.15,-.21,.04)),p+V((s*(.24+t*.42),-.32,.25+t*.16))],[.035,.025,.003],navy,4)
        ball((s*3.77-.29,depth(s*3.77-.29,162.52)-.065,162.52),(.075,.063,.074),white,8,5)
        tube([(s*6.85,-.51,160.94),(s*8.9,-.39,161.49),(s*12.16,.22,162.12),(s*14.19,1.4,162.65)],[2.46,1.81,.67,.035],skin,18,20,.42)
        tube([(s*7.4,-1.45,161.01),(s*8.97,-1.13,161.65),(s*11.51,-.41,162.13),(s*13.67,1.04,162.52)],[1.25,.87,.34,.025],cheek,12,14,.16)
        tube([(s*7.15,-1.31,162.99),(s*9,-1.13,163.21),(s*11.8,-.4,162.96),(s*14,1.24,162.68)],[.31,.27,.145,.024],skin,12,16)
        tube([(s*7.6,-1.34,160.18),(s*8.85,-1.25,160.86),(s*10.05,-.88,161.82),(s*12.6,.23,162.54)],[.22,.19,.125,.02],skin,9,13)
        for xx,zz,r in [(4.8,160.22,.085),(5.37,159.88,.068),(5.79,160.33,.067),(5.22,159.1,.05),(6.06,159.6,.06),(6.23,158.96,.044)]:
            ball((s*xx,depth(xx,zz)-.012,zz),(r,.038,r*.79),ice,6,4)
    group('Crystal','head')
    for s in (-1,1):
        points=[(s*x,y,z) for x,y,z in [(6.67,-4,166.75),(8.91,-3.7,169.3),(9.56,-3.7,171.8),(8.64,-3.63,174.47),(7.83,-3.2,177.45),(7.91,-2.49,179.55),(8.95,-1.61,182.55)]]
        radii=[1.48,2.13,2.03,1.72,1.21,.72,.028]
        tube(points,radii,prism,19,37)
        curve=path(points,37)
        def gem(i,a):
            p=curve[i]
            tangent=(curve[i+1]-curve[i-1]).normalized()
            side=tangent.cross(V((0,1,0))).normalized()
            front=tangent.cross(side)
            r=interp(i/37*6,list(enumerate(radii)))[0]
            return p+(side*sin(a)+front*cos(a))*(r+.009)
        for i in range(3,27,4):
            for j in range(4):
                a=(j-1.5)*.53+.16*sin(i)
                track=[gem(i-1,a-.25),gem(i,a-.04),gem(i+1,a+.025),gem(i+2,a+.24)]
                tube(track,[.005,.017,.014,.003],ice if (i+j)%5==0 else cyan,4,5)
        for i,a,r in [(4,.02,.17),(7,-.91,.08),(9,.39,.1),(12,.02,.05),(18,-.55,.068),(22,.46,.037)]:
            p=gem(i,a*s)
            ball(p,(r*.67,r*.68,r),ice,6,4)
            if i==4:
                for d in [V((.37,0,0)),V((.05,0,.68))]:
                    tube([p-d,p,p+d],[.002,.039,.002],ice,5)

def locks():
    group('Hair','head')
    ball((0,1.22,166.18),(8.55,9.1,9.49),navy,36,18)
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
                (w*1.85+4*sin(f),17+3*cos(f),120),(w*2+5*cos(f),19,100+5*cos(f)),(w*1.69+3.2*sin(f),18+4*sin(f*2),length)]
            lock(pts,[.4,2.13,2.34,2.05,1.72,.96,.014],rand.choice([navy,silk,silk]),5,32)
        # Fan out from a small part rather than distributing the bangs in parallel.
        for i in range(16):
            u=(i+.5)/16
            x=s*(.08+8.31*u)
            a=sin(i*2.41+s*1.33)
            side=smooth((u-.66)/.34)
            end=164.57+1.33*sin(pi*u)+.54*a-6.4*side-.95*bell(u-.07,.12)
            pts=[(s*.34+.21,-1.4,175.43),(.4+x*.67,-6.23,173.54-.49*u),
                 (x*.93+.37,-9.16+4.08*u*u,169.65+.48*a),
                 (x+.17-.27*s*sin(4*u),-9.52+4.82*u*u,167.22+.25*a-1.64*side),
                 (x*(1-.043*cos(6*u))+.37+a*.33,-9.29+4.66*u*u,end)]
            lock(pts,[.28,1.08+.1*a,.91+.1*a,.68+.087*a,.009],rand.choice([silk,navy,navy]),3,20)
        for i in range(6):
            t=(i+.5)/6
            x=s*(.42+6.28*t)
            lock([(s*.75,-1.35,175.23),(x*.44,-6.9,173.23),
                  (x-.33,-9.77+2.27*t*t,169.39),(x-.28,-9.94+2.14*t*t,166.38),
                  (x+.79+.17*cos(i*1.91),-9.55+1.74*t*t,163.73+1.27*sin(t*3)+.36*cos(i*3))],
                 [.19,.67,.67,.42,.008],silk if i%2 else navy,2,17)
        for i in range(11):
            t=(i+.5)/11
            x=s*(.5+t*7.4)
            tube([(.25,-1.3,175.68),(.22+.65*x,-6.4,173.21),(x,-10.03+4.43*t*t,169.3),
                  (.95*x+.6,-9.96+4.69*t*t,166.81+.58*sin(i)),(x+.73*sin(i*1.79),-9.6+4.55*t*t,164.56+1.35*cos(i*1.4))],
                 [.03,.044,.052,.032,.001],silk if i%3 else strand,4,21,caps=False)
        for i in range(6):
            d=i/5
            lock([(s*5.08,-2.4,173.8),(s*(6.75+.86*d),-4.95,168.2),
                  (s*(6.86+.88*d),-4.67+.42*d,163.13),(s*(7.14+.71*d),-4.27+.63*d,158.11),
                  (s*(6.22+.67*d+.4*sin(i)),-5.26+.76*d,154.35+1.69*sin(i))],
                 [.27,.92,.76,.56,.02],navy if i%2 else silk,1,15)
        for i in range(6):
            j=i/6
            end=rand.uniform(127,142)
            pts=[(s*.35,.4,175.46),(s*5,-3,173.8),(s*8.3,-4.2,168),
                 (s*(7.8+1.45*j),-5.25,160),(s*(7.1+j*2),-5.65,152),(s*(5+j*8),-10,end)]
            lock(pts,[.35,1.25,1.05,1.05,.67,.01],silk if i%2 else navy,2,21)
        for i in range(8):
            f=rand.random()*3
            pts=[(s*6,2,172),(s*9,3,159),(s*13,6,144),(s*(19+i*.8),7+2*f,125),
                 (s*(23+1.6*i),10,106+2*f),(s*(25+i*1.42+2.1*sin(f*3)),12+3*sin(i),93+2*f),(s*(19+i*1.23+3.8*sin(i)),13,74+5*f)]
            lock(pts,[.23,1.46,1.26,1.09,.66,.32,.01],silk,2,27)
        center=V((s*10.12,2.65,171.72))
        ball(center,(4.5,4.8,4.74),silk,22,15)
        for k in range(3):
            pts=[]
            for j in range(90):
                a=j*TAU/89
                r=3.98+.46*sin(10*a+TAU*k/3)
                pts.append(center+V((s*r*sin(a),-2+.57*cos(10*a+TAU*k/3),r*cos(a))))
            tube(pts,.73,silk if k else navy,7,caps=False)
        tube([center+V((s*4.52*sin(a*.06283),-1.57,4.52*cos(a*.06283))) for a in range(101)],.085,gold,5,caps=False)
        for i in range(11):
            u=i/10
            # Overlap the edge of the portrait across the temples, then pass behind the ears.
            x=6.28+2.07*u
            lock([(s*3.55,-2.9,174),(s*(x-.26),-4.74+3.46*u,168.65),
                  (s*x,-5.46+3.44*u,163.85),(s*(x-.09),-5.12+2.65*u,160.09),
                  (s*(x-.62),-4.98+2.8*u,156.21),(s*(x-.95+.25*sin(i)),-5.09+2.31*u,151.9+1.6*cos(i))],
                 [.43,.83,1.12,1.04,.74,.012],navy if i%3 else silk,1,22)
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
            ball(center+V((4.52*sin(a),-1.93,4.52*cos(a))),(.155,.14,.17),gold,7,5)
    # Crown strands follow the head and separate into the long locks below.
    for i in range(25):
        u=i/12-1
        last=V((u*13,14+1.1*cos(i),130+4*sin(i)))
        lock([(u*.5,-1.8,175.56),(4.7*u,5,175.12-1.83*u*u),
              (7.4*u,9.27-2.53*u*u,171.3),(8.9*u,11.27-3.07*u*u,165),
              (11*u,12.13-1.8*u*u,155),last],[.22,1.06,1.32,1.44,1.42,.03],silk if i%3 else navy,1,18)
    for s in (-1,1):
        for k in range(13):
            w=k/12
            tube([(s*(5+3*w),4,172),(s*(8+4*w),5,159),
                  (s*(11+6*w),7,148),(s*(16+6*w),9,131),
                  (s*(25+4*w+2*sin(k)),11,116),(s*(25+9*w+sin(k)),12,94),
                  (s*(17+11*w+2*sin(k)),12,73+7*cos(k))],
                 [.045,.072,.073,.05,.042,.036,.003],strand if k%4==0 else silk,4,34,caps=False)
