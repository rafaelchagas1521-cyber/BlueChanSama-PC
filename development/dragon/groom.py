"""Dress D's existing guide curves with original, two-sided hair cards."""
from geometry import *
from collections import Counter

def comb():
    # Each binding is a grid from hair.locks. Keep its centreline and twist.
    # The cap goes first because frame() tucks it away from the brow.
    v,faces,_,mats,groups=D.pop('Hair')
    group('Hair','head')
    rng=Random(65179)
    ink=material('Ink',(.015,.013,.048),.46)
    gloss=material('IrisSilk',(.031,.026,.094),.42)
    report=Counter()
    def card(rows,band,shade,closed=False):
        # Blender v=1 is the root. Leave a gutter between adjacent UV islands.
        length=[0.]
        for a,b in zip(rows,rows[1:]):
            length.append(length[-1]+max(.0001,sum((q-p).length for p,q in zip(a,b))/len(a)))
        n=len(rows[0])
        pad=.028 if band<2 else .011
        uv=[ [((band+pad+(1-2*pad)*j/(n-1))/8,1-(.004+.992*d/length[-1])) for j in range(n)] for d in length]
        if closed:
            # Keep the original closed ring and smooth normals across its UV seam.
            grid(rows,shade)
            uvbuf=D['Hair'][2]
            start=len(uvbuf)-4*n*(len(rows)-1)
            for i in range(len(rows)-1):
                for j in range(n):
                    u=(band+pad+(1-2*pad)*j/n)/8
                    w=u+(1-2*pad)/(8*n)
                    a=uv[i][0][1]; b=uv[i+1][0][1]
                    k=start+4*(i*n+j)
                    uvbuf[k:k+4]=[(u,a),(w,a),(w,b),(u,b)]
        else:grid(rows,shade,loop=False,uv=uv)
        report['bundle_'+str(band)]+=1

    def fringe(rows):
        # Open, gently vaulted sheets with a central parting and varied ends.
        # Cross sections come from the hand-authored fringe and temple guides.
        centre=[(r[0]+r[5])*.5 for r in rows]
        across=[r[0]-p for r,p in zip(rows,centre)]
        normal=[(r[2]-r[8]).normalized() for r in rows]
        peak=max(a.length for a in across)
        tilt=rng.uniform(-.32,.32)
        for k in range(5):
            offset=(0.,-.27,.34,-.78,.82)[k]+rng.uniform(-.12,.12)
            width=(1.22,.85,.71,.28,.21)[k]
            phase=rng.random()*TAU
            bias=rng.uniform(-.24,.24)
            drift=rng.uniform(-.47,.47)
            layer=[]
            count=(5,4,4,2,2)[k]
            for i,(p,a,n) in enumerate(zip(centre,across,normal)):
                t=i/(len(rows)-1)
                wave=sin(t*4+phase)
                pos=p+a*(offset+.102*wave)+a.normalized()*(bias*t**4+.047*wave)
                pos+=n*((.032*k-.061)+(.09+.014*k)*sin(pi*t))
                pos+=V((tilt*t**5,0,drift*t**5))
                half=a.normalized()*(width*a.length+.021+peak*.083*t**3)
                row=[]
                for j in range(count):
                    f=1-2*j/(count-1)
                    row.append(pos+half*f+n*(.105*(1-f*f)+.023*f*wave)*min(1,half.length*2.8))
                layer.append(row)
            card(layer,(2,3,4,6,7)[k],gloss if k in (2,4) else ink)

    def fall(rows):
        # A dark continuous cortex under three overlapping veils. Extra edge
        # cards peel away, then gather toward the tip along the original arc.
        centre=[sum(r,V())/9 for r in rows]
        core=[]
        for i,(r,c) in enumerate(zip(rows,centre)):
            t=i/(len(rows)-1)
            # Taper the opaque volume early. The ends break into strands.
            radius=.75-.42*smooth((t-.68)/.32)
            core.append([c+(p-c)*radius for p in r])
        card(core,rng.randrange(2),ink,True)
        for k in range(6):
            layer=[]
            phase=rng.random()*TAU
            sway=rng.uniform(.06,.42)
            for i,(r,p) in enumerate(zip(rows,centre)):
                t=i/(len(rows)-1)
                a=k*1.5+.23*sin(6*t+phase)
                def point(f):
                    u=(a+f)%9
                    d=r[int(u)].lerp(r[(int(u)+1)%9],u-int(u))-p
                    bulge=(sway*sin(pi*t)**2+.063*t**3) if k%2 else .012
                    offset=V((1.57*cos(phase),.91*sin(phase),2.47*cos(phase+.19)))*t**5
                    return p+offset+d*(1.05+.047*sin(6*t+phase))+d.normalized()*bulge
                layer.append([point(f) for f in ((-.54,0,.54) if k%2 else (-1.86,-.84,0,.84,1.86))])
            card(layer,rng.choice([5,6,7] if k%2 else [2,3,4]),gloss if k%2 else ink)

    cursor=0
    for first,last,bind in groups:
        assert bind=='head' and faces[cursor][0]==first
        n=faces[cursor][-1]-first
        assert n>2 and (last-first)%n==0
        mat=mats[cursor]
        while cursor<len(faces) and first<=faces[cursor][0]<last:cursor+=1
        rows=[[V(q) for q in v[j:j+n]] for j in range(first,last,n)]
        if mat==gold or n in (36,22) or (n==10 and len(rows)==9):
            # Keep original precision for the fillets and their beads.
            grid([v[j:j+n] for j in range(first,last,n)],mat if mat==gold else raven,caps=n!=6)
        elif n==10:
            fringe(rows)
            report['fringe']+=1
        elif n==9:
            fall(rows)
            report['length']+=1
        elif n in (5,7,8):
            card(rows,rng.randrange(2),ink if mat==raven else gloss,True)
            report['plaits']+=1
            # Short arcs follow the helix. Break the highlight at crossings,
            # and feather the outline of the coil with irregular loose loops.
            for k in range(0,len(rows)-13,9):
                for ridge in range(3):
                    start=TAU*(ridge/3+.037*sin(k+ridge))
                    curl=.091+.027*cos(k*4+ridge)
                    strip=[]
                    for j,r in enumerate(rows[k:k+14]):
                        t=j/13
                        p=sum(r,V())/n
                        a=r[0]-p
                        b=(r[1]-p-a*cos(TAU/n))/sin(TAU/n)
                        theta=start+.67*t+.164*sin(k+ridge+5*t)
                        radial=a*cos(theta)+b*sin(theta)
                        side=b*cos(theta)-a*sin(theta)
                        pos=p+radial*(.97+curl*sin(pi*t))
                        d=side*(.07+.33*sin(pi*t)**.67)
                        strip.append([pos+d,pos-d])
                    card(strip,5+ridge,ink if ridge==0 else gloss)
                    report['loops']+=1
        elif n==4:
            # Vary the plane of the fine flyaways over the outer cards.
            j=rng.randrange(2)
            side=[]
            for r in rows:
                p=(r[0]+r[2])*.5
                a=r[j]-p
                a=a*2.65+a.normalized()*.015
                side.append([p+a,p-a])
            card(side,rng.choice([4,5,6]),gloss if mat==filament else ink)
            report['wisps']+=1
        else:raise ValueError((first,n,mat))
    # Separate S-shaped strands cross the outside of the curtain and
    # narrow toward the jaw. Guide positions are before the socket transform.
    for s in (-1,1):
        for k in range(48):
            u=k/47
            a=rng.uniform(-1,1)
            drift=rng.uniform(-1,1)
            side=rng.uniform(-1,1)
            fan=k<24
            if fan:
                u*=2
                points=[(s*5.6,1,174),(s*(8.3+u),1.4,169),
                        (s*(8.5+2.28*u),2.36+u,162),(s*(9.62+3.51*u),3+1.84*u+a,155),
                        (s*(10.81+5.9*u+1.62*a),3.14+1.12*side,146+3*a),
                        (s*(15.26+7.1*u+1.66*a),4.38+1.65*side,135+3*side),
                        (s*(21.7+6.34*u+2.4*side),7.28+2*side,119+6*drift),
                        (s*(23.08+7.6*u+3.8*a),10.34+2*side,102+6*a),
                        (s*(20+6.22*u+5*drift),13.06+2*a,81+8*side)]
            else:
                u=(u-.5)*2
                points=[(s*(2+3*u),-3.9,175.21),(s*(5.22+1.43*u),-6.72+2*u,171.04),
                        (s*(7.15+1.14*u),-5.92+1.19*u,165.7+.67*a),
                        (s*(7.4+1.07*u+.51*side),-5.28+.87*u,160.73+1.39*a),
                        (s*(6.89+1.12*u+.7*a),-5.64+.83*u,156.24+.67*a),
                        (s*(5.91+2*u+1.13*drift),-6.6+.84*side,153+.94*a),
                        (s*(5.08+1.82*u+1.67*drift),-7.06+1.18*side,151.27+2.39*a)]
            pts=path(points,39 if fan else 26)
            strip=[]
            for i,p in enumerate(pts):
                t=i/(len(pts)-1)
                w=.016+(.063+.12*u if not fan else .38+.28*a)*sin(pi*t)**.7
                d=V((s*w,.65*w*side,0.))
                strip.append([p+d,p-d])
            card(strip,6 if k%3 else 5,gloss if k%4==0 else ink)
            report['outline']+=1
        # Shorter temple strands sweep back between the bangs and the ear.
        for k in range(18):
            u=k/17
            phase=rng.random()*TAU
            pts=path([(s*6.2,-4,171.81),(s*(7.43+.56*u),-3.45,168.64),
                      (s*(7.76+.22*u),-2.73,165.7+2.71*u),
                      (s*(7.99+.29*u),-.28,165.38+2.6*u),
                      (s*8.69,2,166.31+2.49*u),(s*9.12,3.41,168.77)],23)
            strip=[]
            for i,p in enumerate(pts):
                t=i/(len(pts)-1)
                d=V((.11*s,0,.42))*(.21+sin(pi*t)**.64)
                p+=V((s*.074*sin(phase+t*5),0,.12*cos(phase+4*t)))
                strip.append([p+d,p-d])
            card(strip,3+k%4,gloss if k%5==0 else ink)
            report['temple']+=1
        # A few distinct hairs at the hairline, not long enough to cover
        # the pupils. Leave paired windows over the brows.
        for k in range(14):
            u=k/13
            a=sin(k*3.73+s)
            pts=path([(s*1.21,-5.1,175.12),(s*3.92,-8.2,172.09),
                      (s*(5.2+1.32*u),-8.47+.9*u,168.4+a*.35),
                      (s*(5.31+1.86*u),-8.02+.61*u,165.62+.77*a),
                      (s*(5.56+1.79*u+.27*a),-7.66+.62*u,163.82+.5*a),
                      (s*(5.81+1.65*u+.35*a),-7.25+u,163.58+.54*a)],23)
            strip=[]
            for i,p in enumerate(pts):
                d=V((s,.32,-.12))*(.016+.118*sin(pi*i/23)**.67)
                strip.append([p+d,p-d])
            card(strip,5+k%3,gloss)
            report['hairline']+=1
    assert cursor==len(faces)
    print('FIBRES',dict(report))
    return dict(report)
