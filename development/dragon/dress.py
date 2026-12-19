from geometry import *

def upper():
    group('Torso','torso')
    rings([(122,12,8,0,-1.5),(130,15.1,10.47,0,-1.24),(136,15.3,10,0,-.45),
           (140,15.65,8.7,0,.1),(143,15,7,0,.3),(145,10.9,6.8,0,.48),
           (146.3,6.6,6,0,.62),(149,5,4.9,0,.56),(154,4.58,4.6,0,.44),(157,4.8,4.7,0,.3)],skin,56,loops=32)
    group('Corsetry','torso')
    rings([(146.3,6.95,6.1,0,.35),(148,5.9,5.45,0,.27),(152.2,5.23,5.28,0,.1)],onyx,48,loops=9)
    for z,w,d in [(146.4,6.94,6.13),(152.13,5.25,5.31)]:
        wire([(w*sin(j*TAU/48),.1-d*cos(j*TAU/48),z) for j in range(49)],.105,woven)
    cross(0,-5.46,149.7,1.43)
    cross(0,-7.49,145.3,.96)
    for s in (-1,1):
        tube([(s*4.3,-4,147.2),(s*1,-6.96,145.54),(-s*5.6,-9.91,142.91),(-s*11.7,-10.25,139.27),(-s*14,-8,136)],.54,onyx,8,15,.29)
        tube([(s*5,-3.7,147.75),(s*8,-6.05,145.5),(s*12.6,-8.53,140.4),(s*14,-8.9,136)],.49,onyx,7,12,.26)
    # Fitted upper panels with a curved seam between the cup and the skin.
    for s in [-1,1]:
        rows=[]
        for i in range(37):
            p=-pi*.495+pi*.99*i/36
            row=[]
            for j in range(48):
                a=j*TAU/48
                q=p+(.36+.38*sin(a))*cos(p)
                x=s*(7.52+8.22*sin(a)*cos(q))
                y=-8.2-8.2*cos(a)*cos(q)+2.1*max(0,sin(q))**3
                z=132.6+7.85*sin(q)
                row.append((x,y,z))
            rows.append(row)
        grid(rows,lambda i,j: onyx if i<18 else skin,reverse=s<0,caps=True)
        for idx in [17,18]:
            wire(rows[idx][:17],.17 if idx==18 else .09,lace if idx==18 else woven)
            wire(rows[idx][37:]+rows[idx][:1],.16,lace)
        for i in range(15):
            a=(i-6)*.17
            q=.36+.38*sin(a)
            x=s*(7.52+8.33*sin(a)*cos(q))
            y=-8.34-8.2*cos(a)*cos(q)
            z=132.6+7.85*sin(q)
            y+=2.1*max(0,sin(q))**3
            ball((x,y,z),(.85,.28,.82),fabric,10,6)
            ball((x,y-.24,z+.04),(.54,.085,.51),woven,8,5)
        for a in [-.26,.45]:
            wire([(s*(7.52+8.4*sin(a)*cos(q)),-8.28-8.29*cos(a)*cos(q),132.6+7.85*sin(q)) for q in [-1.32+.074*j for j in range(20)]],.064,woven)
    def corset(a,t):
        w,d=interp(t,[(0,17.6,14.04),(.25,13.24,10.77),(.46,12.21,9.48),(.7,13.84,10.77),(1,16.68,12.72)])
        z=104+24*t+(3*cos(6*a)+.9*cos(12*a))*max(0,1-4.2*t)+1.9*cos(2*a)*max(0,5*t-4)
        return V((w*sin(a),-1.25-d*cos(a),z))
    grid([[corset(TAU*j/80,i/24) for j in range(80)] for i in range(25)],lambda i,j:fabric if j<9 or j>=71 else onyx)
    wire([corset(TAU*j/100,0) for j in range(101)],.38,satin)
    for s in [-1,1]:
        for a in [.61,.7,1.06,2.67]:
            wire([corset(a*s,i/20) for i in range(21)],.16 if a==.61 else .13,gold if a==.61 else woven)
        for t in [.27,.65]:
            wire([corset(s*a,t)+V((0,-.23,0)) for a in [.46,.6,.73]],.17,gold)
            for a in [.46,.73]:ball(corset(s*a,t)+V((0,-.24,0)),(.27,.27,.27),gold,7,4)
        for k in range(7):
            t=.04+k*.132
            def eyelet(s,t):return corset(s*.158,t)+V((0,-.48,0))
            ball(eyelet(s,t),(.45,.26,.45),gold,9,5)
            ball(eyelet(s,t)+V((0,-.22,0)),(.21,.16,.21),onyx,8,5)
            tube([eyelet(s,t),corset(0,t+.066)+V((0,-.51,0)),eyelet(-s,t+.132)],.158,gold,7,4)
        for k in range(7):
            t=.08+k*.125
            wire([corset(s*(pi+.137),t),corset(pi,t+.06),corset(-s*.137+pi,t+.12)],.138,gold)
        for j in range(12):
            t=.085+j*.067
            wire([corset(s*(.34+.07*sin(k*TAU/10)),t+.033*cos(k*TAU/10))+V((0,-.13,0)) for k in range(11)],.054,woven,4)
    cross(0,-14.73,104.7,1.36)

def skirt():
    group('Skirt','skirt')
    for tier,(low,top,r,d) in enumerate([(81,103,25,22),(91,103,23.2,19.3),(98,104,21.15,17.13)]):
        def point(a,t):
            phase=22*a+.44*t
            flute=(cos(phase)+.28*sin(2*phase))*(1.49-.92*t)
            w=r+(15-r)*t+flute
            depth=d+(11.86-d)*t+flute
            z=low+(top-low)*t+(.58*cos(phase)+.91*sin(a*4)+.5*sin(8*a))*(1-t)
            return V((w*sin(a),depth*(-cos(a))-.64,z))
        grid([[point(TAU*j/242,t) for j in range(242)] for t in [0,.048,.079,.11,.19,.29,.41,.54,.72,.88,1]],lambda i,j:satin if i==0 else woven if i==1 else fabric)
        wire([point(j*TAU/242,.02) for j in range(243)],.084,satin,4)
        for j in range(22):
            for k in [-1,1]:
                a=j*TAU/22
                pts=[]
                for i in range(12):
                    t=i/11
                    q=a+k*(.039*sin(t*pi)+.01*sin(2*pi*t))
                    pts.append(point(q,.13+.25*t)+V((sin(q),-cos(q),0))*.12)
                wire(pts,.075,woven,4)
            ball(point(a,.17),(.38,.36,.34),satin,7,4)
    for s in [-1,1]:
        pts=[(s*10,-11.56,105),(s*11.55,-15.69,100),(s*12.83,-17.34,96),(s*13.86,-18.7,92)]
        tube(pts,.84,onyx,8,10,.24)
        for i in range(3):
            p=path(pts,12)[2+4*i]
            cross(p.x,p.y-.29,p.z,.95)
    for z in (101,102):
        wire([(6.36*sin(j*TAU/32),14,z+5*cos(j*TAU/32)) for j in range(33)],.22,gold)

def arms():
    for s in (-1,1):
        prefix='Bip001-'+('L' if s==1 else 'R')+'-'
        group('Arms',prefix+'Arm')
        a=pos[prefix+'UpperArm'];e=pos[prefix+'Forearm'];w=pos[prefix+'Hand']
        tube([a+V((-s*2.4,0,.2)),a,a.lerp(e,.23),a.lerp(e,.55),e,e.lerp(w,.48),w],[4.72,5.4,5.05,4.4,3.38,3.39,2.52],skin,22,26)
        ball(a,(5.39,5.4,5.62),skin,20,12)
        tube([a.lerp(e,.32),a.lerp(e,.71),e,e.lerp(w,.31),e.lerp(w,.85),w],[5.01,4.66,3.98,4.43,4.12,2.73],tulle,26,21)
        for center,width,h in [(a.lerp(e,.32),5.01,4.53),(w,2.78,2.63)]:
            for layer in [0,1]:
                rows=[]
                for t in [0,.09,.37,.72,1]:
                    row=[]
                    for j in range(96):
                        q=TAU*j/96
                        r=width+(.37+.29*layer)+(.47*cos(12*q)+1.46)*(1-t)
                        z=(t-.63)*h+1.7*layer
                        row.append(center+V((s*(.88*r*sin(q)-.47*z),-r*cos(q),z*.88+.47*r*sin(q))))
                    rows.append(row)
                grid(rows,lambda i,j:woven if i==0 else fabric if layer else onyx,reverse=s<0)
        for i in range(13):
            t=i/13
            p=path([a.lerp(e,.48),e,e.lerp(w,.76)],12)[i]
            for k in (-1,1):
                wire([p+V((s*(k*1.25*sin(j*pi/9)+.7*sin(t*TAU)), -4.51,.34*j-1.5)) for j in range(10)],.096,lace,4)
        group('Hands',prefix+'Hand')
        middle=pos[prefix+'Finger2']
        rings([(90.48,1.4,3.51,s*38.42,-2.18),(92,1.83,3.88,s*38,-2.17),(96,2.2,3.42,s*36.4,-1.99),(99,2.49,2.67,s*35.41,-1.84)],skin,22,loops=9,caps=True)
        for finger in range(5):
            key=prefix+'Finger'+str(finger)
            group('Hands',key)
            p,q,r=(pos[key+suffix] for suffix in ('','1','2'))
            tip=r+(r-q).normalized()*(2.7 if finger<3 else 2.33)
            tube([p-(q-p)*.25,p,q,r,r.lerp(tip,.79),tip],[.95,.98,.82,.7,.6,.26],skin,10,12)
            ball(r.lerp(tip,.67)+V((s*.53,0,0)),(.18,.46,.79),woven,8,6,.2*s)

def lower():
    for s in [-1,1]:
        prefix='Bip001-'+('L' if s==1 else 'R')+'-'
        group('Legs',prefix+'Leg')
        def leg(z):return (s*(15.7-.066*z),5.93-.069*z)
        def shape(profile,m):
            rings([(z,w,d,*leg(z)) for z,w,d in profile],m,32,loops=28,caps=True)
        shape([(66,7.71,8.74),(73,8.9,10.1),(82,9.8,11.47),(93,9.74,11.3),(99,8.2,9.4)],skin)
        shape([(17,3.85,4),(27,4.18,4.54),(38,5.36,6),(45,5.39,5.98),(51,4.9,5.28),(55,5.25,5.57),(59,5.64,6.1),(68,8.12,9.1),(72,8.9,10.23)],tulle)
        shape([(67,8.16,9.25),(69,8.64,9.81),(71.25,9.01,10.26)],lace)
        for i in range(20):
            a=TAU*i/20
            for z,w,d in [(67.15,8.1,9.24),(71,8.94,10.21)]:
                x,y=leg(z)
                wire([(x+(w+.07)*sin(a+.145*cos(j*TAU/12)),y-(d+.07)*cos(a+.145*cos(j*TAU/12)),z+1.16*sin(j*TAU/12)) for j in range(13)],.22,lace,5)
            x,y=leg(69.3)
            wire([(x+8.76*sin(a+.085*cos(j*TAU/10)),y-9.98*cos(a+.085*cos(j*TAU/10)),69.3+.91*sin(j*TAU/10)) for j in range(11)],.073,woven,4)
        tube([(s*10.3,-8.7,67.4),(s*10.41,-9.84,73),(s*9,-12.12,84),(s*9,-11.72,90)],.69,onyx,9,12,.26)
        cross(s*10.35,-9.34,68.83,1.62)
        wire([(s*10.46+x,-10.48,74.4+z) for x,z in [(-.77,-.93),(.77,-.93),(.77,.93),(-.77,.93),(-.77,-.93)]],.14,gold)
        group('Boots',prefix+'Foot')
        x=s*14.85
        rings([(1,5.41,9.6,x,-5),(1.6,5.67,9.95,x,-5),(5.6,5.66,9.95,x,-5),(6.4,5.54,9.65,x,-5)],onyx,38,caps=True)
        rings([(.3,4.12,4.28,x,4.67),(1,4.43,4.51,x,4.67),(10,4.63,4.43,x,4.67),(11,4.29,4.2,x,4.51)],onyx,22,caps=True)
        rings([(5.6,5.51,9.71,x,-5),(8.2,5.47,10,x,-4.39),(10.4,5.16,8.9,x,-2.38),(12.26,4.9,6.59,x,.31),(15.4,4.53,5.62,x,3.53),(19,4.32,5,x,4.48),(28.68,5.02,5.52,x,4.45)],onyx,36,loops=32,caps=True)
        for z,w,d,y in [(6,5.57,9.83,-5),(28.6,5.01,5.53,4.45),(27.86,5,5.45,4.44)]:
            wire([(x+w*sin(j*TAU/40),y-d*cos(j*TAU/40),z) for j in range(41)],.129,woven)
        for j in range(7):
            for k in [-1,1]:
                def point(q,k):
                    return V((x+k*2.24,interp(q,[(0,-9.27),(1,-4.85),(2,-2.33),(3,-1.02),(7,-1.22)])[0],11+q*2.27))
                pt=point(j,k)
                ball(pt,(.39,.26,.38),gold,8,5)
                tube([pt,point(j+.5,0)+V((0,-.63,0)),point(j+1,-k)],.119,gold,6,4)
        tube([(x,-9.33,11),(x,-2.81,15),(x,-.82,20),(x,-1.21,29)],2.51,onyx,16,14,.14)

def tail():
    group('Tail','tail')
    pts=tail_curve()
    def radius(t):return 7.4-5.85*t
    tube(pts,radius,navy,24)
    for k in range(1,108,2):
        p=pts[k]
        t=k/112
        d=(pts[k+1]-pts[k-1]).normalized()
        a=V((0,-1,0)).cross(d).normalized()
        f=d.cross(a).normalized()
        r=radius(t)
        for j in range(9):
            theta=(j+.25*(k%4-1))*TAU/9
            u=cos(theta)*a+sin(theta)*f
            v=d.cross(u)
            anchor=p+u*r*.96
            rows=[]
            for h,w,bump in [(-.28,.16,-.09),(.04,.39,.08),(.47,.37,.16),(.93,.023,.2)]:
                rows.append([anchor+u*r*(bump-.117*x*x)+d*h*(4+3*(1-t))+v*x*r*w for x in (-1,-.55,0,.55,1)])
            grid(rows,scale if (j+k)%4 else silk,loop=False)
        if k%4==1:
            for side in [-1,1]:
                n=side*a
                tube([p+n*r*.72,p+n*(r+1.4)+2*d,p+n*(r+2.62)+5*d],[r*.31,1.04,.03],scale,7)
    p=pts[-1];d=(p-pts[-2]).normalized()
    for s in [-1,1]:
        for i in range(4):
            base=pts[-2-3*i]
            tube([base,base+V((s*2.4,0,3.6)),base+V((s*(4.61+.4*i),1,10))],[1.71,1.91,.024],azure if i<2 else scale,7,7,.54)
    tube([p-d*4,p+d*6,p+d*12+V((2,1,0)),p+d*18+V((6,2,0))],[1.11,3.33,1.85,.03],azure,9,11,.48)

def create():
    upper()
    skirt()
    arms()
    lower()
    tail()
