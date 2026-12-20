from geometry import *
import ocular

outline=[(151.6,.46,6.92,5.83),(151.8,1.48,7.73,4.29),(152.18,2.27,8.13,3.18),(153,3.21,8.34,1.86),
    (154.6,4.68,8.55,-.25),(156,5.64,8.71,-2.93),(158.3,6.95,8.95,-5.96),
    (160.3,7.87,8.86,-7.7),(162.5,7.97,8.99,-8.4),(165.5,8,9.15,-8.9),
    (168.7,7.68,8.34,-8.55),(171.5,6,6.6,-7),(173.5,3.1,3.5,-3.8),(174.2,.25,.4,-.6)]
def depth(x,z):
    a=abs(x)
    r,front,back=interp(z,outline)
    side=(front+back)*.5
    y=-(side+(front-side)*sqrt(max(0,1-(x/r)**2)))
    y+=.95*bell(a-3.66,1.8)*bell(z-162.2,1.26)
    y-=.64*bell(a-3.76,1.48)*bell(z-162.22,1.58)
    y-=.34*bell(a-4.42,1.68)*bell(z-160.25,1.1)
    y-=.23*bell(a-3.61,2.1)*bell(z-164.35,.68)
    y-=.81*bell(x,.702)*bell(z-159.87,1.69)
    y-=.99*bell(x,.72)*bell(z-158.66,.655)
    y-=.19*bell(x,.49)*bell(z-158.13,.54)
    y-=.46*bell(a-.957,.367)*bell(z-158.23,.41)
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
            ux=abs(x)*(19.97-.72*bell(z-159.4,1.7))
            if ux>limit*.89:ux=limit*(.89+.11*(1-exp(-.091*(ux-limit*.89))))
            # Fade the projected region toward a clean skin patch at the jaw and temples.
            outer=smooth((abs(sin(a))-.86)/.14)*smooth((161.8-z)/2.1)
            ux*=1-.28*outer
            py=590.5-(z-151.85)*19.85
            py+=.8*bell(z-162.4,1.2)
            py-=max(0,py-481)*outer*.21
            coords.append(((374+math.copysign(ux,x))/2172,1-py/724))
        rows.append(row);uv.append(coords)
    grid(rows,lambda i,j:face if (j<38 or j>=114) and i<109 else skin,uv=uv,caps=True)
    for s in (-1,1):
        ocular.build(s,depth)
        tube([(s*6.85,-.51,160.94),(s*8.9,-.39,161.49),(s*12.16,.22,162.12),(s*14.04,1.18,162.53)],[2.46,1.81,.67,.035],skin,18,20,.42)
        tube([(s*7.4,-1.45,161.01),(s*8.97,-1.13,161.65),(s*11.51,-.41,162.13),(s*13.67,1.04,162.52)],[1.25,.87,.34,.025],cheek,12,14,.16)
        tube([(s*7.15,-1.31,162.99),(s*9,-1.13,163.21),(s*11.8,-.4,162.96),(s*14,1.24,162.68)],[.31,.27,.145,.024],skin,12,16)
        tube([(s*7.6,-1.34,160.18),(s*8.85,-1.25,160.86),(s*10.05,-.88,161.82),(s*12.6,.23,162.54)],[.22,.19,.125,.02],skin,9,13)
        # Overlapping enamel scales hug the cheek instead of stretching a decal.
        for k,(cx,cz,w,h,mat) in enumerate([
            (5.26,157.59,.208,.55,opal),(5.76,158.20,.296,.53,lilac),
            (5.06,158.44,.33,.563,opal),(5.74,158.91,.42,.61,opal),
            (4.59,159.04,.397,.449,lilac),(5.11,159.40,.48,.51,opal),
            (5.84,159.83,.438,.48,opal),(4.69,159.96,.3,.315,opal),
            (5.39,160.32,.342,.364,opal)]):
            rows=[]
            for u,width in [(-1,.101),(-.36,.79),(.28,1),(.72,.74),(1,.156)]:
                row=[]
                for v in (-1,-.57,0,.57,1):
                    x=s*(cx+w*v*width+.182*u)
                    # Taper the shear too. A constant slant folds both pointed ends.
                    z=cz+h*u+.086*v*width
                    y=depth(x,z)-.064-.011*k-.072*width*(1-abs(v))
                    row.append(V((x,y,z)))
                rows.append(row)
            grid(rows,mat,loop=False,reverse=s<0)
            wire([row[0] for row in rows],.009,indigo,4)
            wire([row[-1] for row in rows],.011,indigo,4)
            if k>1:
                wire([rows[j][i]+V((0,-.023,.009)) for j,i in [(2,1),(3,2),(3,3)]],.024,ice if k%2 else white,4)
        for xx,zz,r in [(4.35,160.39,.057),(5.37,159.64,.079),(5.79,160.33,.066),(4.82,159.36,.049),(6.06,159.6,.065),(5.91,158.98,.043)]:
            ball((s*xx,depth(xx,zz)-.166,zz),(r,.055,r*.9),ice if r>.06 else white,8,4)
    group('Crystal','head')
    for s in (-1,1):
        points=[(s*x,y,z) for x,y,z in [(6.67,-4.67,166.75),(8.91,-4.41,169.3),(9.56,-4.28,171.8),(8.64,-3.63,174.47),(7.83,-3.2,177.45),(7.91,-2.49,179.55),(8.95,-1.61,182.55)]]
        radii=[1.37,2.04,1.97,1.64,1.15,.687,.028]
        tube(points,radii,prism,19,37)
        curve=path(points,37)
        def gem(i,a):
            p=curve[i]
            tangent=(curve[i+1]-curve[i-1]).normalized()
            side=tangent.cross(V((0,1,0))).normalized()
            front=tangent.cross(side)
            r=interp(i/37*6,list(enumerate(radii)))[0]
            return p+(side*sin(a)+front*cos(a))*(r+.051)
        for i in range(3,27,4):
            for j in range(4):
                a=(j-1.5)*.53+.16*sin(i)
                track=[gem(i-1,a-.25),gem(i,a-.04),gem(i+1,a+.025),gem(i+2,a+.24)]
                tube(track,[.006,.024,.023,.007],ice if (i+j)%5==0 else cyan,4,5)
        for i,a,r in [(4,.02,.17),(7,-.91,.08),(9,.39,.1),(12,.02,.05),(18,-.55,.068),(22,.46,.037)]:
            p=gem(i,a*s)
            ball(p,(r*.67,r*.68,r),ice,6,4)
            if i in (4,9):
                for d in [V((.32,0,0)),V((.04,0,.49))]:
                    tube([p-d,p,p+d],[.002,.039,.002],ice,5)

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
            thick=min(.245,w*.29)
            row=[]
            for j in range(12):
                a=j*TAU/12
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
    # Central seam, pointed centre and two cutaways above the eyebrows.
    for layer in range(2):
        count=10 if not layer else 8
        for i in range(count):
            u=(i+.48)/count
            x=7.96*u
            flow=.285*sin(3.27*i+.72*s)+.21*layer
            split=.86*bell(u-.27,.106)
            tip=163.11+1.38*sin(pi*u)+split+1.32*flow-5.66*smooth((u-.73)/.27)
            end=x+.38*flow+.37*sin(pi*u)-.52*bell(u-.12,.175)
            w=(1.12 if not layer else .806)*rng.uniform(.85,1.13)
            y=-.24*layer
            pts=[(s*.098+.07,-.29,176.44), (s*(.75+.28*x),-3.76+y,176.61-.65*u),
                 (s*(.5+.65*x),-7.49+1.3*u*u+y,173.95-.84*u+flow),
                 (s*(.176+.961*x),-9.61+4.47*u*u+y,170.06+.34*flow),
                 (s*(x+.28)+.17,-9.87+4.99*u*u+y,167.37+.42*flow-1.82*smooth((u-.71)/.29)),
                 (s*(end+.1)+.14,-9.52+5.02*u*u+y,tip+1.09),(s*end+.284,-9.25+4.77*u*u+y,tip)]
            sheet(pts,[.135,w*.69,w,w,.79*w,.39*w,.005],indigo if (i+layer)%3 else raven,s*u*.85,3)
    for i in range(6):
        t=i/5
        # Pull the face frame away from the eye corner and the cheek scales.
        pts=[(s*.15,.21,176.46),(s*4.82,-3,174.58),(s*(7+.8*t),-5.1+1.64*t,169.1),
             (s*(7.43+.72*t),-4.51+.91*t,162.13),(s*(7.01+.78*t),-4.22+1.04*t,157.61),
             (s*(5.25+1.38*t),-5.67+.76*t,154.69+1.16*sin(i*1.4)),(s*(4.67+1.09*t),-5.74+.64*t,153.29+1.33*sin(i*1.4))]
        sheet(pts,[.098,1.16,1.27,1.05,.81,.43,.01],indigo if i%2 else raven,s*.83,4,28)
    for i in range(6):
        t=i/5
        end=142.84+2.7*sin(i*1.48+s)
        pts=[(s*.78,1.33,176.42),(s*6,-1.8,173.77),(s*(8.06+.58*t),-3.81,166.39),
             (s*(8.26+.68*t),-4.17,158.46),(s*(7.49+.76*t),-5.73,152.9),
             (s*(5.98+1.63*t),-7.67,148.37),(s*(6.53+2.56*t+1.87*sin(i*1.48)),-10.62,end)]
        sheet(pts,[.39,1.26,1.23,1.03,.91,.64,.012],raven if i%3==1 else indigo,s*.43,3,28)

    for i in range(14):
        f=i/13
        g=sin(i*7.73)
        end=163.07+2.21*sin(pi*f)+.82*g-.7*f
        tube([(.22,-.82,176.57),(s*(1.28+3.28*f),-5.82+f,175.61-.56*f),
              (s*(.54+6.69*f),-9.89+3.67*f*f,170.55+g*.71),
              (s*(.55+7.62*f),-10.29+4.83*f*f,167.93+g*.61),
              (s*(.38+7.66*f+.75*g),-9.87+4.91*f*f,end)],
              [.014,.023,.035,.026,.002],filament if i%3==0 else raven,4,24,caps=False)
    for i in range(7):
        d=sin(i*8.9+s)
        tube([(s*7.32,-4.52,169),(s*(7.3+.7*d),-5.41,164),
              (s*(7.07+.54*d),-5.07,158.63),(s*(6.78+1.68*d),-6.53,153.03),
              (s*(5.99+2.18*d),-8.93,148),(s*(8.32+2.11*d),-11.16,141.7+2*sin(i))],
              [.012,.031,.026,.023,.019,.002],indigo,4,26,caps=False)

def locks():
    navy,silk,strand=raven,indigo,filament
    group('Hair','head')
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
                (w*1.85+4*sin(f),17+3*cos(f),120),(w*2+5*cos(f),19,100+5*cos(f)),(w*1.69+3.2*sin(f),18+4*sin(f*2),length)]
            lock(pts,[.4,2.13,2.34,2.05,1.80,1.13,.014],rand.choice([navy,silk,silk]),5,32)
        fringe(s)
        for i in range(8):
            f=rand.random()*3
            pts=[(s*6,2,172),(s*9,3,159),(s*13,6,144),(s*(19+i*.8),7+2*f,125),
                 (s*(23+1.6*i),10,106+2*f),(s*(25+i*1.42+2.1*sin(f*3)),12+3*sin(i),93+2*f),(s*(19+i*1.23+3.8*sin(i)),13,74+5*f)]
            lock(pts,[.23,1.46,1.26,1.09,.66,.32,.01],silk,2,27)
        center=V((s*10.09,2.36,170.77))
        ball(center,(4.5,4.8,4.74),silk,22,15)
        for k in range(3):
            pts=[]
            for j in range(90):
                a=j*TAU/89
                r=3.98+.46*sin(10*a+TAU*k/3)
                pts.append(center+V((s*r*sin(a),-2+.57*cos(10*a+TAU*k/3),r*cos(a))))
            tube(pts,.73,silk if k else navy,7,caps=False)
        tube([center+V((s*4.52*sin(a*.06283),-2.43,4.52*cos(a*.06283))) for a in range(101)],.111,gold,5,caps=False)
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
            ball(center+V((4.52*sin(a),-2.65,4.52*cos(a))),(.155,.14,.17),gold,7,5)
    # Crown strands follow the head and separate into the long locks below.
    for i in range(25):
        u=i/12-1
        last=V((u*13,14+1.1*cos(i),130+4*sin(i)))
        lock([(u*.5,-.48,176.36),(4.7*u,5,175.55-1.83*u*u),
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
                 (s*(24.2+7.68*u+swing),9.34+4*u,111+swing),
                 (s*(27.71+5.04*u+amp*4.62),10.68+4*amp,98+amp*4),
                 (s*(21.62+9.12*u+swing),10.63+2*amp,84.3+swing),
                 (s*(20.66+8.24*u+sign*amp*5),12.24+2*amp,72.84+amp*9)]
            lock(pts,[.042,.43,.31,.42,.46,.37,.29,.163,.006],indigo if k%3 else raven,1,40)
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
