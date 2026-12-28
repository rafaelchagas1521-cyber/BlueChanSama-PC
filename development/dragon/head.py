from geometry import *
import ocular
from hair import locks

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
    y-=.655*bell(x,.789)*bell(z-159.918,1.767)
    y-=.796*bell(x,.781)*bell(z-158.71,.677)
    y-=.214*bell(x,.551)*bell(z-158.175,.492)
    y-=.474*bell(a-.976,.377)*bell(z-158.199,.421)
    y+=.277*bell(a-.807,.262)*bell(z-157.912,.148)
    y-=.072*bell(a-.256,.152)*bell(z-156.848,.53)
    y-=.639*bell(x,1.359)*bell(z-155.99,.381)
    y-=.167*bell(a-.55,.31)*bell(z-156.25,.21)
    y+=.158*bell(x,1.284)*bell(z-155.411,.111)
    y+=.144*bell(a-1.844,.393)*bell(z-155.431,.25)
    y-=.642*bell(x,1.17)*bell(z-154.916,.367)
    y-=.282*bell(x,1.137)*bell(z-153.05,.62)
    return y

def ear(s):
    # The auricle sweeps backwards from the temple. Both the helix and
    # concha are part of the shell, so the outer edge stays continuous.
    section=[(0,6.53,-1.92,162.714,159.36,.72),(.15,7.51,-1.051,163.047,158.86,.94),
             (.29,8.26,-.281,163.144,158.79,1),(.47,9.65,1.049,163.152,159.57,.9),
             (.69,11.53,2.405,162.911,160.792,.644),(.9,13.38,3.907,162.695,162.071,.354),
             (1,14.29,4.59,162.561,162.453,.064)]
    def at(t,v,front=True):
        x,y,hi,lo,w=interp(t,section)
        z=(hi+lo+(hi-lo)*v)*.5
        edge=sqrt(max(0,1-v*v))
        if front:
            relief=(.56+.586*bell(v-.807,.154)+.276*bell(v+.674,.198)
                    +.231*bell(v+.21-t*.33,.241)-.592*bell(v+.096,.427)*bell(t-.282,.158))
        else:relief=-.567
        d=relief*edge*w
        return V((s*(x+.59*d),y-.807*d,z))
    rows=[]
    for i in range(37):
        rows.append([at(i/36,cos(j*TAU/44),j<22) for j in range(44)])
    grid(rows,auricle,reverse=s<0,caps=True)
    def fold(trace,radii):
        coords=[]
        for t,v in trace:
            coords.append(at(t,v)+V((s*.022,-.041,0)))
        tube(coords,radii,skin,10,18,.84)
    fold([(.109,.27),(.214,.741),(.367,.827),(.641,.791),(.86,.654),(.99,.03)],
         [.058,.217,.259,.198,.095,.01])
    fold([(.153,-.57),(.254,-.485),(.364,-.308),(.42,.04),(.55,.295),(.699,.415)],
         [.018,.169,.189,.145,.103,.009])
    fold([(.301,.442),(.405,.303),(.423,.084),(.386,-.171)],[.028,.113,.14,.049])
    fold([(.097,-.199),(.177,.099),(.247,-.08),(.22,-.344)],[.073,.192,.135,.016])

def scales(s):
    # Overlapping plates follow the actual cheek curvature and have a
    # tapered lower corner. Offset the successive rows like fish scales.
    tiles=[
        (4.61,157.076,.124,.357,pearlgrey),(5.17,157.5,.212,.494,pearlgrey),
        (5.813,157.745,.174,.472,pearlgrey),(4.776,157.819,.244,.54,pearlgrey),
        (5.414,158.17,.324,.59,pearlgrey),(6.013,158.342,.268,.531,pearlgrey),
        (4.459,158.731,.306,.44,lilac),(5.112,158.747,.386,.544,opal),
        (5.788,158.965,.409,.534,opal),(6.307,159.209,.281,.431,lilac),
        (4.283,159.38,.463,.341,lilac),(5.028,159.612,.476,.511,opal),
        (5.657,159.686,.467,.464,opal),(6.223,159.872,.334,.46,opal),
        (4.9,160.07,.241,.222,opal),(5.453,160.329,.403,.348,lilac),
        (5.978,160.548,.357,.328,opal)]
    for k,(cx,cz,w,h,mat) in enumerate(tiles):
        rows=[]
        for u,width in [(-1,.079),(-.503,.466),(.075,1),(.472,.762),(.822,.368),(1,.091)]:
            row=[]
            for v in (-1,-.526,0,.526,1):
                tilt=(.229 if k<6 else .075)+.049*cos(k*5.789)
                x=s*(cx+w*v*width+tilt*u+.044*sin(3.4*k))
                z=cz+h*u-.186*v*width+.069*abs(v)*width
                y=depth(x,z)-.035-.0052*k-.06*width*(1-abs(v))
                row.append(V((x,y,z)))
            rows.append(row)
        grid(rows,mat,loop=False,reverse=s<0)
        # The raised rim follows both lower edges and catches the sidelight.
        edge=[row[0] for row in rows[3::-1]]+[row[-1] for row in rows[:4]]
        tube([p+V((0,-.009,0)) for p in edge],[.006,.013,.018,.011,.012,.015,.012,.006],
             guipure if k<6 else indigo,5,caps=False)
        if k>5:
            highlight=[rows[j][i]+V((0,-.022,.007)) for j,i in [(2,1),(3,2),(4,3)]]
            tube(highlight,[.003,.017,.005],ice if k%3==0 else white,4,caps=False)
    for xx,zz,r in [(4.35,160.22,.038),(5.348,159.639,.067),(5.75,160.227,.084),
                    (4.81,159.433,.058),(6.029,159.721,.052),(5.493,158.821,.046)]:
        ball((s*xx,depth(xx,zz)-.151,zz),(r,.043,r*.91),ice if r>.059 else white,8,4)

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
        ear(s)
        scales(s)
    horns()

def horns():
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
