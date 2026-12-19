from geometry import *

def portrait():
    group('Visage','head')
    # The profile sets the jaw, chin and forehead. Local displacements define the orbits and mouth.
    outline=[(151.6,.35,6.5,5.5),(152,2.05,8.1,4.8),(153,3.8,8.3,3),
        (154.6,5.55,8.5,1),(156,6.44,8.65,-2.5),(158.3,7.39,8.83,-5.8),
        (160.3,7.87,8.86,-7.7),(162.5,7.97,8.99,-8.4),(165.5,8,9.15,-8.9),
        (168.7,7.68,8.34,-8.55),(171.5,6,6.6,-7),(173.5,3.1,3.5,-3.8),(174.2,.25,.4,-.6)]
    def depth(x,z):
        a=abs(x)
        r,front,back=interp(z,outline)
        side=(front+back)*.5
        y=-(side+(front-side)*sqrt(max(0,1-(x/r)**2)))
        y+=.63*bell(a-3.5,1.8)*bell(z-162.2,1)
        y-=.44*bell(a-4.42,1.68)*bell(z-160.25,1.1)
        y-=.36*bell(a-3.61,2.1)*bell(z-164.35,.68)
        y-=1.16*bell(x,.62)*bell(z-159.69,1.93)
        y-=1.52*bell(x,.75)*bell(z-158.58,.57)
        y-=.7*bell(a-.95,.42)*bell(z-158.05,.34)
        y+=.22*bell(a-.63,.24)*bell(z-157.8,.14)
        y-=.51*bell(x,1.36)*bell(z-155.98,.32)
        y-=.49*bell(x,1.15)*bell(z-154.91,.33)
        y-=.29*bell(x,1.14)*bell(z-153,.44)
        return y
    rows=[];uv=[]
    for i in range(95):
        z=151.6+i*22.6/94
        r,front,back=interp(z,outline)
        row=[];coords=[]
        for j in range(108):
            a=TAU*j/108
            x=r*sin(a)
            y=depth(x,z) if cos(a)>0 else -((front+back)*.5+(front-back)*.5*cos(a))
            row.append((x,y,z))
            limit=interp(z,[(151,3),(152,22),(153,47),(154,68),(155,84),(157,109),(159,130),(162,140),(167,126),(175,91)])[0]
            ux=abs(x)*18.55
            if ux>limit*.9:ux=limit*(.9+.09*(1-exp(-.13*(ux-limit*.9))))
            coords.append(((374+math.copysign(ux,x))/2172,1-(591-(z-151.85)*19.85)/724))
        rows.append(row);uv.append(coords)
    grid(rows,lambda i,j:face if (j<27 or j>=81) and i<72 else skin,uv=uv,caps=True)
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
        ball((s*3.77-.29,depth(s*3.77-.29,162.52)-.065,162.52),(.086,.068,.092),white,8,5)
        tube([(s*7.15,-.32,161.44),(s*9,-.41,161.69),(s*12.2,-.45,162.2),(s*14.25,-.84,162.6)],[2.32,1.84,.76,.055],skin,14,14,.42)
        tube([(s*7.6,-1.23,161.12),(s*9,-1.2,161.65),(s*11.5,-.92,162.13),(s*13.69,-.91,162.51)],[1.32,.88,.38,.02],cheek,10,10,.16)
        tube([(s*7.3,-1.12,163.32),(s*9,-1.19,163.29),(s*12,-.98,162.96),(s*14,-.88,162.62)],[.36,.32,.17,.035],skin,9,10)
    group('Crystal','head')
    for s in (-1,1):
        points=[(s*x,y,z) for x,y,z in [(6.67,-4,166.75),(8.91,-3.7,169.3),(9.56,-3.7,171.8),(8.64,-3.63,174.47),(7.83,-3.2,177.45),(7.91,-2.49,179.55),(8.95,-1.61,182.55)]]
        def crystal(i,j):
            if i<5:return cyan if j%4 else ice
            if i<9:return azure if j%3 else cyan
            return azure if (j+i//3)%5 else satin
        tube(points,[1.6,2.24,2.07,1.76,1.24,.77,.027],crystal,12,23)
        curve=path(points,23)
        for j in [0,1,2]:
            tube([v+V(((j-1)*.32,-r,0)) for v,r in zip(curve[2:16],[1.79,2.05,2.17,2.04,2,1.95,1.87,1.78,1.67,1.59,1.51,1.47,1.39,1.26])],lambda a:.036*sin(pi*a)+.006,cyan,4)

def locks():
    group('Hair','head')
    ball((0,1.22,166.18),(8.71,9.22,9.55),navy,36,18)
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
            length=rand.uniform(77,94)
            f=rand.uniform(0,6)
            pts=[(w*.2,1.4,start),(w*.66,6,171),(w,8+2*sin(f),154),(w*1.5+3*cos(f),13+2*sin(f+1),137),
                (w*1.85+4*sin(f),17+3*cos(f),120),(w*2+5*cos(f),19,100+5*cos(f)),(w*1.72,20+3*sin(f),length)]
            lock(pts,[.4,2.35,2.56,2.21,1.8,1.18,.02],rand.choice([navy,silk,silk]),5,32)
        for i in range(13):
            u=(i+.5)/13
            x=s*(.35+8*u)
            pts=[(s*.47,-1.35,175.48),(x*.6,-6,173.3),
                 (x,-9.84+3*u*u,169.55),(x*.91+s*.43*sin(22*u),-9.95+3*u*u,166.24),
                 (x+s*(1.18*cos(9*u)+.52),-9.28+2.65*u*u,164.72+.91*sin(i*2.4)-max(0,u-.75)*15)]
            lock(pts,[.39,1.19,.91,.6,.012],rand.choice([silk,navy]),3,15)
        for i in range(6):
            j=i/6
            end=rand.uniform(132,146)
            pts=[(s*.35,.4,175.46),(s*5,-3,173.8),(s*8.3,-4.2,168),
                 (s*(7.8+1.45*j),-5.25,160),(s*(7.1+j*2),-5.65,152),(s*(5+j*8),-10,end)]
            lock(pts,[.35,1.25,1.05,1.05,.67,.01],silk if i%2 else navy,2,21)
        for i in range(8):
            f=rand.random()*3
            pts=[(s*6,2,172),(s*9,3,159),(s*13,6,144),(s*(19+i*.8),7+2*f,125),
                 (s*(23+1.6*i),10,106+2*f),(s*(26+i*1.72),12,90+2*f),(s*(21+i*1.4),13,84+4*f)]
            lock(pts,[.23,1.46,1.26,1.09,.8,.4,.016],silk,2,27)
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
