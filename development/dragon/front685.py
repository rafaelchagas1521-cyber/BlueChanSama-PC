"""D's swept front and cheek locks, in the same head space as coverage684.

The design is drawn from the supplied front view. Each guide has a broad
underlayer and smaller overlapping fibres, all with their roots tucked into
the cap. The controls belong to the rig already used by D's Noble variant.
"""
from math import acos, cos, pi, sin, sqrt
from random import Random

from geometry import b, V, clamp, smooth, path


def remove(mesh, islands, discard):
    """Select old face-framing strips, tucking the retained shoulder roots."""
    old=set()
    shoulder=set()
    for group in islands.values():
        if group[0] in discard:
            continue
        tip=min((mesh.vertices[i].co for i in group),key=lambda v:v.z)
        # Under-bun sweeps, ear curtains, plaits and fillets end behind
        # this plane. The original brow wisps fall forward of it.
        if tip.y < -4.7:
            old.update(group)
        elif tip.y>=.1 and tip.z<152:
            shoulder.update(group)
    # The older shoulder locks start with closed rings. Those rings can
    # protrude through the parting even if all the long roots are covered.
    # Turn only their rigid ends inward. Do not move the simulated layers.
    for i in shoulder:
        x,y,z=mesh.vertices[i].co
        if z>168 and abs(x)<6 and -3.6<y<5.8:
            blend=smooth((z-168)/2.5)*smooth((6-abs(x))/1.4)
            blend*=smooth((5.8-y)/1.6)*smooth((y+3.6)/1.5)
            roof=162.28+9.03*sqrt(max(.14,1-(x/7.77)**2-((y-.21)/8.62)**2))
            excess=z-roof
            mesh.vertices[i].co.z=z-blend*.5*(excess+sqrt(excess**2+.06))
    assert len(old)==49282,("Unexpected base fringe",len(old))
    return old


def skin(key, z, amount, chains, pivots):
    """Keep each cross-section on a single pair of interpolated pivots."""
    chain=chains[key]
    j=0
    while j+1<len(chain) and z<=pivots[chain[j+1]].z:
        j+=1
    w=round(255*amount)
    if not w:
        return {"Root":1.}
    used={"Root":(255-w)/255}
    count=0
    if j+1<len(chain):
        a,c=pivots[chain[j]].z,pivots[chain[j+1]].z
        count=round(w*clamp((a-z)/(a-c)))
        if count:
            used[chain[j+1]]=count/255
    if w>count:
        used[chain[j]]=(w-count)/255
    return used


# Top guide x, tip x and z, half-width, bend, motion lane. Three sweeps
# overlap. The central one falls diagonally and the small notch to its right
# leaves the high point of the brow visible. No isolated hanging whiskers.
BROW=[
    (-5.86,-5.65,158.85,.81,-.28,"D"),
    (-5.03,-4.91,160.32,.72,-.25,"D"),
    (-4.36,-3.63,160.96,.86,-.25,"D"),
    (-3.76,-2.46,160.76,.93,-.16,"D"),
    (-3.20,-1.56,160.44,.93,-.15,"D"),
    (-2.63,-1.08,160.30,.89,-.21,"D"),
    (-2.14,-.21,160.21,.88,-.24,"A"),
    (-1.43,.28,160.53,.86,-.12,"A"),
    (-.91,1.86,160.21,.85,.09,"A"),
    (-.15,2.31,161.43,.88,.06,"B"),
    (.56,2.92,161.50,1.03,.16,"C"),
    (1.31,3.69,161.36,1.04,.28,"C"),
    (2.01,4.09,160.97,1.01,.36,"C"),
    (2.81,4.68,160.58,1.08,.33,"C"),
    (3.62,5.27,160.31,1.04,.42,"C"),
    (4.37,5.76,160.17,.91,.40,"C"),
    (5.27,6.03,159.61,.96,.31,"C"),
]

# The jaw-length layer curves towards the cheek. Two overlapping longer
# sections finish by the collarbone. The outermost curls behind the others.
CHEEK=[
    (5.69,-8.63,5.48,-8.20,4.45,-8.37,151.24,.62,'A'),
    (6.31,-7.94,6.05,-7.57,5.10,-8.17,149.86,.79,'A'),
    (6.98,-7.28,6.63,-7.46,6.07,-8.31,145.64,.85,'A'),
    (7.39,-6.41,7.14,-6.97,7.71,-8.53,144.63,.78,'B'),
    (7.69,-5.57,7.51,-6.50,8.16,-8.12,146.23,.64,'B'),
    (7.66,-4.80,7.18,-5.86,6.15,-6.95,149.14,.69,'B'),
]


def apply(obj, chains, pivots):
    """Append front ribbons without reordering the existing back or its weights."""
    rng=Random(1578164)
    mesh=obj.data
    mats=list(mesh.materials)
    slot=mesh.materials.find("DFringe")
    assert slot>=0
    vs=[tuple(v.co) for v in mesh.vertices]
    fs=[tuple(f.vertices) for f in mesh.polygons]
    idx=[f.material_index for f in mesh.polygons]
    uv=[tuple(q.uv) for q in mesh.uv_layers.active.data]
    first=len(vs)
    weights={}
    # Fibre bounds in the material already referenced by DFringe.
    bands=[(.678,.792),(.426,.478),(.483,.522)]
    def strands():
        # Overlap the bases. At the tips, keep the narrow layers within
        # their parent arc, with small differences in reach and twist.
        for layer,n,w in ((0,4,.76),(1,5,.40),(2,5,.19)):
            for lane in range(n):
                p=((lane+rng.uniform(.31,.69))/n*2-1)
                yield layer,p,w*rng.uniform(.90,1.09),rng.uniform(0,2*pi)

    def emit(rows,key,amount,layer,phase):
        start=len(vs)
        lo,hi=bands[layer]
        top=.046+.034*(1+sin(phase))
        bottom=.988-.009*(1+cos(phase))
        n=len(rows)-1
        cols=len(rows[0])
        # UV v follows distance on the centre, avoiding uniform-parameter
        # stretching at the slow turn from crown to forehead.
        arc=[0.]
        mid=cols//2
        for a,c in zip(rows,rows[1:]):
            arc.append(arc[-1]+(c[mid]-a[mid]).length)
        for k,row in enumerate(rows):
            z=row[mid].z
            w=skin(key,z,amount(z),chains,pivots) if key else {"Root":1.}
            for j,v in enumerate(row):
                weights[len(vs)]=w
                vs.append(v)
                if k and j:
                    # Rows travel down, columns right. Outward is -Y.
                    i=start+(k-1)*cols+j-1
                    face=(i,i+cols,i+cols+1,i+1)
                    fs.append(face)
                    idx.append(slot)
                    for q in face:
                        a,c=divmod(q-start,cols)
                        uv.append((lo+(hi-lo)*c/(cols-1),1-top-(bottom-top)*arc[a]/arc[-1]))

    for g,(high,tip,zend,width,bend,lane) in enumerate(BROW):
        for layer,p,f,phase in strands():
            tx=tip+width*(.42*p+.04*sin(phase))
            tz=zend+.21*p*p-.13*p+.04*sin(phase)+.052*(layer-1)
            if abs(tx)<4.56:
                tz=max(160.11,tz)
            a0=.025+.07*(1+cos(phase))
            a1=acos((tz-162.37)/9.52)
            level=(layer-1)*.11+.12*cos(1.37*g)+.054*sin(phase)
            rows=[]
            for k in range(29):
                t=k/28
                a=a0+(a1-a0)*t
                s=sin(a)
                tight=.13*t+.18*t**3+.11*t**7+.58*t**13
                rise=smooth(t/.21)
                taper=1-.948*smooth((t-.73)/.27)**.72
                w=width*f*(.22+.78*s)*taper
                x0=(high+p*width*.97)*s-.31*(1-s)
                x0+=bend*sin(1.25*pi*t)*s-.28*sin(pi*t)**2+.047*sin(6*t+phase)*s
                x0+=(tx-high*sin(a1)-p*width*.97*sin(a1)+.31*(1-sin(a1))-bend*sin(1.25*pi))*(tight)
                row=[]
                for j in range(5 if layer==0 else 3):
                    r=j/(2 if layer==0 else 1)-1
                    x=x0+r*w
                    lift=level+.053*sin(6*t+phase)+.038*(1-r*r)
                    z=162.37+(9.52+lift)*cos(a)-1.39*(1-rise)
                    z+=.36*rise*(1-smooth(t/.45))*(1-smooth(abs(x)/4.7))
                    z+=.063*(1-r*r)*sin(pi*t)-.32*r*w*t**3
                    y=-.59-(10.18+lift)*s+.069*x*x+.097*abs(x)*smooth((abs(x)-4.1)/2.45)
                    y+=.39*smooth((t-.73)/.27)+.037*r*r
                    row.append(V((x,y,z)))
                rows.append(row)
            def amount(z):
                return (.843+.023*cos(g*2.1)+.015*layer)*smooth((168.07-z)/5.55)
            emit(rows,'Ab-Front-'+lane+'-',amount,layer,phase)

    for side in (-1,1):
        letter='L' if side>0 else 'R'
        for g,(x0,y0,x1,y1,x2,y2,end,width,lane) in enumerate(CHEEK):
            q=g/(len(CHEEK)-1)
            for layer,p,f,phase in strands():
                finish=end+.81*p*p-.64*p+.22*cos(phase)+.41*side*sin(g)
                tx=x2+.43*p+.11*sin(phase)
                ty=y2+.37*p+.10*cos(phase)
                guide=[
                    (.14+.22*q, .03+.16*p,170.55),
                    (1.45+.96*q,-2.24+q,171.66-.17*q),
                    (3.51+1.93*q,-5.92+3.29*q,170.33-.24*q),
                    (x0*.90,y0*.94,167.08),
                    (x0,y0,162.44),
                    (x0+.08,y0+.26,158.47),
                    (x1-.18,y1,154.86),
                    ((.76*x1+.24*tx)-.26,.69*y1+.31*ty,154.86+.47*(finish-154.86)),
                    (tx,ty,finish)]
                rows=[]
                for k,(x,y,z) in enumerate(path(guide,40)):
                    t=k/40
                    taper=1-.965*smooth((t-.74)/.26)**1.28
                    w=width*f*(.19+.81*smooth(t/.36))*taper
                    theta=(.61+.82*q)*smooth(t/.56)-.45*smooth((t-.71)/.29)
                    flow=.049*sin(7*t+phase)
                    row=[]
                    for j in range(5 if layer==0 else 3):
                        r=(j/(2 if layer==0 else 1)-1)*side
                        cross=w*r+(.96*width*p+flow)*taper*smooth(t/.36)
                        lift=(.09*(layer-1)+.042*(1-r*r)+.036*cos(phase))*smooth(t/.29)
                        dx=cross*cos(theta)+lift*sin(theta)
                        dy=cross*sin(theta)-lift*cos(theta)
                        row.append(V((side*(x+dx),y+dy,z+.09*flow)))
                    rows.append(row)
                def amount(z):
                    return (.869+.023*sin(phase)+.012*layer)*smooth((165.72-z)/12.01)
                emit(rows,'Ab-Side-'+letter+'-'+lane+'-',amount,layer,phase)

    # A parting on the bridge between the back fan and the brow sweep.
    # The tips dive below the neighbouring layers. Keep the centre clear
    # of the forehead and away from the coils, even in a top-down view.
    for side in (-1,1):
        for layer,n,f in ((0,48,.111),(1,42,.071),(2,33,.039)):
            for lane in range(n):
                angle=((lane+rng.uniform(.28,.72))/n-.5)*pi
                phase=rng.random()*2*pi
                end=1.21-.33*abs(sin(angle))+rng.uniform(-.09,.045)
                level=.087*layer+.044*sin(5*angle)+.047*sin(phase)
                rows=[]
                for j in range(19):
                    t=j/18
                    a=.013+t*end
                    rise=smooth(t/.154)
                    fall=smooth((t-.44)/.54)
                    w=f*(1-.94*fall)
                    row=[]
                    for r in (-1,0,1):
                        yaw=angle+side*w*r+.07*sin(phase+5*t)*sin(pi*t)
                        lift=(level+.027*(1-r*r)+.043*sin(5*t+phase))*rise
                        x=side*(8.97+lift)*sin(a)*cos(yaw)-.21*(1-fall)
                        y=.22+(10.45+lift)*sin(a)*sin(yaw)+.14*sin(phase)
                        y+=.74*sin(angle)*(1-fall)
                        z=162.46+(9.56+lift)*cos(a)-.61*(1-rise)-1.26*fall
                        row.append(V((x,y,z)))
                    rows.append(row)
                emit(rows,None,None,layer,phase)

    new=b.data.meshes.new('D-Sweep')
    new.from_pydata(vs,[],fs)
    for mat in mats:
        new.materials.append(mat)
    new.polygons.foreach_set('material_index',idx)
    new.polygons.foreach_set('use_smooth',[True]*len(fs))
    layer=new.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',[a for v in uv for a in v])
    new.update()
    assert not new.validate() and len(new.vertices)==first+len(weights)
    obj.data=new
    print('D fringe and cheek vertices',len(weights),flush=True)
    return weights
