"""D's raised and side-swept fringe in the V6.8.6 salon views.

The diagonal lobes curve out above the brows and tuck back at the tips.
Each has its own highlight, with a finer edge over a broad backing.
The cheek locks, crown and rig are compatible with the V6.8.5 front.
"""
from math import atan2, acos, cos, pi, sin
from random import Random

from geometry import bell, b, V, smooth, path
from front685 import remove, skin, CHEEK


# Root spread, centre of tip (x,z), half-width, lateral bend, projection, driver.
# All guide dimensions are in D's head space, centimetres.
BROW=[
    (-5.84,-5.56,158.64,.89,-.07,.32,"D"),
    (-5.03,-4.92,161.34,.97,-.10,.33,"D"),
    (-4.42,-2.53,160.26,1.02,-.23,.65,"D"),
    (-3.76,-1.67,160.03,1.18,-.26,.97,"D"),
    (-3.27,-.74,159.87,1.12,-.21,1.04,"D"),
    (-2.79,-.19,159.41,1.07,-.18,.95,"D"),
    (-2.12,1.01,159.87,1.03,-.26,.60,"A"),
    (-1.31,1.35,159.69,1.24,-.12,1.19,"A"),
    (-.41,1.53,160.04,1.04,.03,.87,"B"),
    (.57,3.24,161.14,1.14,.04,.44,"C"),
    (1.12,4.01,160.47,1.24,.13,.72,"C"),
    (2.05,4.70,160.08,1.20,.17,1.03,"C"),
    (2.86,5.52,159.57,1.17,.26,.72,"C"),
    (3.91,5.88,159.23,1.05,.28,.48,"C"),
    (5.02,6.12,158.82,1.05,.23,.40,"C"),
]


def contour(x,y,z):
    """Keep the middle convex. Part the outer edge along the two temple arcs."""
    u=abs(x)
    a=atan2(-y,z-162.3)
    f=smooth((a-.25)/1.11)
    # The part fans out from above and behind the brow to the outside
    # of the locks at each cheek. Do not score the front down its centre.
    span=1.27+5.60*sin(min(pi*.5,max(0,a)*1.06))
    d=span-u
    crest=smooth((.45+d)/1.87)
    rim=bell(d-.97,.62)
    seam=bell(d-.08,.34+.12*f)
    ridge=1.12*crest+.53*rim-.59*seam
    root=smooth((a-.18)/.42)
    high=smooth((z-160.35)/3.52)
    temple=smooth((u-4.35)/1.84)*smooth((z-152.2)/5.62)
    raise_edge=ridge*root*high
    # The cheek guides begin further back than the brow fan. Roll their
    # first spans into the crown to prevent any upright tabs at the roots.
    tuck=.74*smooth((u-1.05)/1.43)*smooth((.86-a)/.44)
    cheek=temple*(.60*rim+.21*crest-.42*seam)
    return V((x+.042*x*raise_edge+.033*x*cheek,
              y-.54*sin(a)*raise_edge-cheek,z+cos(a)*raise_edge-tuck))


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
        # The A2 shader dissolves the low end of its fibre band. Support
        # the wider sweep until the silhouette turns back towards the brow.
        bottom=.988-.009*(1+cos(phase))
        if key and key.startswith('Ab-Front'):
            bottom-=.061-.024*layer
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
            # Anchor the entire section when its upper edge reaches the crown.
            flexible=key and max(v.z for v in row)<=168.4
            w=skin(key,z,amount(z),chains,pivots) if flexible else {"Root":1.}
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

    for g,(high,tip,zend,width,bend,arch,lane) in enumerate(BROW):
        for layer,p,f,phase in strands():
            tx=tip+width*(.412*p+.038*sin(phase))
            tz=zend+.24*p*p-.095*p+.082*sin(phase)+.089*(layer-1)
            a0=.025+.07*(1+cos(phase))
            a1=acos((tz-162.37)/9.52)
            level=(layer-1)*.105+.075*cos(1.37*g)+.038*sin(phase)
            rows=[]
            for k in range(33):
                t=k/32
                a=a0+(a1-a0)*t
                s=sin(a)
                rise=smooth(t/.22)
                # Begin the cross-sweep high enough to avoid a straight
                # curtain with just the last millimetres turning sideways.
                sweep=.41*t*t+.32*t**4+.27*t**8
                taper=1-.952*smooth((t-.785)/.215)**1.20
                w=width*f*(.205+.795*s)*taper
                x0=(high+p*width*.95)*s-.31*(1-s)
                x0+=bend*sin(pi*t)*s-.39*sin(pi*t)**2+.039*sin(6*t+phase)*s
                x0+=(tx-high*sin(a1)-p*width*.95*sin(a1)+.31*(1-sin(a1)))*sweep
                # Soft roll at the root, fullest over the forehead, with
                # the underside curving back towards the tip.
                roll=smooth((t-.22)/.49)*(1-.66*smooth((t-.76)/.24))
                crown=smooth((t-.20)/.23)*(1-smooth((t-.53)/.28))
                row=[]
                for j in range(5 if layer==0 else 3):
                    r=j/(2 if layer==0 else 1)-1
                    x=x0+r*w
                    lift=level+.038*sin(6*t+phase)+.038*(1-r*r)
                    z=162.37+(9.52+lift)*cos(a)-1.39*(1-rise)
                    z+=.27*rise*(1-smooth(t/.45))*(1-smooth(abs(x)/4.7))
                    z+=.48*arch*crown+.063*(1-r*r)*sin(pi*t)
                    z+=(.38-.6*smooth((4-high)/3))*r*w*t**3
                    y=-.59-(10.18+lift)*s+.069*x*x+.097*abs(x)*smooth((abs(x)-4.1)/2.45)
                    y-=roll*(arch+.115*(1-r*r)-.18*p*p)
                    y+=.29*smooth((t-.82)/.18)+.047*r*r
                    row.append(contour(x,y,z))
                rows.append(row)
            def amount(z):
                # The right temple sits at the far end of the C chain.
                # Keep its lateral swing clear of the outer eyelashes.
                outer=smooth((tip-3.5)/1.8)*smooth((163.0-z)/2.7)
                return (.843+.023*cos(g*2.1)+.015*layer-.335*outer)*smooth((168.07-z)/5.55)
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
                        row.append(contour(side*(x+dx),y+dy,z+.09*flow))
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
