"""D ear shells. Keep each complete on the hairstyle, independent from EVE's face."""
from array import array
from pathlib import Path
import struct
import numpy as np
import geometry as g


# Artist coordinates in centimetres. At the bottom, change both the sweep
# and the direction of the rim to continue over the host lobe. The front
# of the cheek and the pointed tip retain their previous clearance.
#          x   mid y  upper z lower z width  lower y
SECTIONS = (
    (5.31, -1.42, 158.88, 155.71, .23, -1.69),
    (5.71, -1.42, 159.75, 155.04, .42, -1.44),
    (6.16, -1.28, 160.20, 154.83, .58, -1.06),
    (6.84,  -.95, 160.52, 155.08, .72,  -.46),
    (7.83,  -.21, 160.62, 155.84, .79,   .18),
    (8.76,   .48, 160.66, 156.69, .72,   .63),
    (9.92,  1.21, 160.56, 157.52, .62,  1.25),
    (11.22, 2.04, 160.37, 158.30, .51,  2.04),
    (12.37, 2.86, 160.10, 158.91, .40,  2.86),
    (13.35, 3.51, 159.88, 159.32, .24,  3.51),
    (13.96, 3.92, 159.74, 159.55, .113, 3.92),
    (14.13, 4.02, 159.66, 159.60, .038, 4.02),
)
N, M = 90, 92


def section(t):
    k=t*(len(SECTIONS)-1)
    i=min(int(k),len(SECTIONS)-2)
    x=k-i
    a,b,c,d=(SECTIONS[max(0,min(len(SECTIONS)-1,j))] for j in range(i-1,i+3))
    return [q+.5*x*((r-p)+x*(2*p-5*q+4*r-u+x*(3*q-3*r+u-p))) for p,q,r,u in zip(a,b,c,d)]


def folds(t, f, bell, smooth, sharp):
    """Shared landmarks for the 3-D shape and the finer material relief."""
    r=.85-.118*smooth((t-.41)/.52)
    # A narrow top curl rolls into a concave scapha. The lower curl
    # starts clear of the bulb of the lobe so it cannot form another lip.
    roll = bell(f-r, .107*sharp)
    groove = bell(f-r+.228, .087*sharp)
    lower = bell(f+.833, .098*sharp)*smooth((t-.27)/.17)
    bowl = bell(t-.306, .088)*bell(f+.055, .344)
    canal = bell(t-.268, .030*sharp)*bell(f+.213, .089*sharp)
    # A continuous antihelix around the concha and two diverging crura.
    curve=.407+.030*f-.177*f*f
    stem = bell(t-curve,.024*sharp)*bell(f+.138,.301)*smooth((.286-f)/.173)
    fork = bell(f-(.167+.99*(t-.404)), .066*sharp)*bell(t-.515,.130)*smooth((t-.365)/.064)
    branch = bell(f-(.167+2.03*(t-.404)), .063*sharp)*bell(t-.471,.058)*smooth((t-.39)/.038)
    cross = bell(f-(.210-1.37*(t-.261)), .078*sharp)*bell(t-.286,.044)
    tragus = bell(t-(.208+.032*f), .025*sharp)*bell(f+.073,.133)
    lip = bell(t-.306, .053)*bell(f+.511, .078*sharp)
    tip = bell(t-.629,.127)*bell(f+.071,.407)
    return roll,groove,lower,bowl,canal,stem,fork,branch,cross,tragus,lip,tip


def attach_ear(s):
    rows,uv=[],[]
    for i in range(N+1):
        t=i/N
        x,y,upper,lower,width,base=section(t)
        row,tex=[],[]
        for j in range(M):
            theta=g.TAU*j/M
            f=g.cos(theta)
            z=.5*(upper+lower+f*(upper-lower))
            if j<M//2:
                roll,groove,edge,bowl,canal,stem,fork,branch,cross,tragus,lip,tip=folds(t,f,g.bell,g.smooth,1)
                q=(.82+1.26*roll-.28*groove+.62*edge-.54*bowl-.264*canal
                   +.67*stem+.56*fork+.36*branch+.54*cross+.51*tragus+.48*lip-.17*tip)
            else:
                q=.80+.086*g.bell(t-.34,.18)
            offset=width*g.sin(theta)*q
            # Smooth, rounded bulb. No rear face of the lobe should protrude
            # through the intact ear, even at the three-quarter head angle.
            sweep=y+(base-y)*g.smooth((-f-.20)/.80)
            sweep+=.18*g.bell(t-.27,.064)*g.bell(f-.85,.17)
            sweep-=.36*g.bell(t-.091,.064)*g.bell(z-156.70,.51)*max(0.,g.sin(theta))
            seat=.91*g.bell(t-.30,.153)*max(0.,-g.sin(theta))**1.4
            row.append(g.V((s*(x+.53*offset-.17*seat),sweep-offset+seat,z)))
            # Only the front uses the Auricle maps. Give it the full
            # texture width with a guard band at both ends. Return over
            # the back with the separate, neutral Porcelain material.
            tex.append((.01+.98*(1-abs(2*j/M-1)),.01+.98*t))
        rows.append(row)
        uv.append(tex)
    def tone(i,j):
        return g.skin if j>=M//2 or (i<4 and j>1) else g.auricle
    g.grid(rows,tone,reverse=s<0,caps=True,uv=uv)


def update_points(ob):
    """Update only the coordinates and UVs of the existing two shells."""
    assert ob.name=='Points'
    prev=g.D.pop('Points',None)
    active=getattr(g,'active',None)
    try:
        g.group('Points','head')
        for s in (-1,1):
            attach_ear(s)
        v,f,uv,ms,_=g.D['Points']
        mesh=ob.data
        assert (len(mesh.vertices),len(mesh.polygons),len(mesh.loops))==(len(v),len(f),len(uv))
        assert all(tuple(p.vertices)==face and mesh.materials[p.material_index].name==m
                   for p,face,m in zip(mesh.polygons,f,ms))
        mesh.vertices.foreach_set('co',array('f',(k for p in v for k in p)))
        mesh.uv_layers.active.data.foreach_set('uv',array('f',(a for pair in uv for a in pair)))
        mesh.update()
        assert not mesh.validate(verbose=True)
    finally:
        g.D.pop('Points',None)
        if prev is not None:g.D['Points']=prev
        g.active=active

def write_maps(folder):
    """Generate two neutral-bordered 1k top-origin TGAs in DirectX space."""
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    size=1024
    def smooth(x):
        x=np.clip(x,0,1)
        return x*x*(3-2*x)
    def bell(x,w):
        return np.exp(-.5*(x/w)**2)
    def tga(suffix,r,g,b):
        rgba=np.empty((size,size,4),np.uint8)
        for c,channel in enumerate((b,g,r)):
            rgba[:,:,c]=np.rint(np.clip(channel,0,1)*255).astype(np.uint8)
        rgba[:,:,3]=255
        header=struct.pack('<BBB9xHHBB',0,0,2,size,size,32,40)
        (folder/('T_NobleAuricle_'+suffix+'.tga')).write_bytes(header+rgba.tobytes())
    grid=((np.arange(size,dtype=np.float32)+.5)/size-.01)/.98
    t=grid[::-1,None]
    u=grid[None,:]
    f=np.cos(np.pi*u)
    roll,groove,lower,bowl,canal,stem,fork,branch,cross,tragus,lip,tip=folds(t,f,bell,smooth,.60)
    fade=smooth((t-.051)/.12)*smooth((1-t)/.165)*smooth(np.sin(np.pi*u)/.30)
    crests=np.minimum(1.18,stem+.84*fork+.58*branch+.88*cross+.82*tragus+.79*lip)
    # Cast short shadows next to the elevated rim and inferior cartilage.
    rim=.85-.118*smooth((t-.41)/.52)
    bevel=bell(f-rim+.128,.044)+.56*bell(f+.715,.053)*smooth((t-.33)/.14)
    cleft=bell(f-(.084+.99*(t-.404)),.052)*bell(t-.53,.126)
    cup=bell(t-(.366+.03*f-.177*f*f),.024)*bell(f+.112,.263)
    # Fine edges darken the protected side of the cartilage. The meatus
    # is a short curved recess, with a thin light return on the tragus.
    inner=bell(t-(.281+.034*f-.12*f*f),.015)*bell(f+.189,.121)
    sulcus=bell(f-(.124-1.37*(t-.261)),.037)*bell(t-.286,.053)
    crura=bell(f-(.115+2.03*(t-.404)),.036)*bell(t-.487,.054)
    lip_edge=bell(f+.443,.033)*bell(t-.306,.046)
    crest=bell(f-.174-.99*(t-.404),.022)*bell(t-.535,.105)
    crease=.115*inner+.168*sulcus+.135*crura+.142*lip_edge
    shade=.32*groove+.34*canal+.165*bevel+.238*cleft+.20*cup+crease-.085*crest
    rng=np.random.default_rng(682)
    grain=rng.random((size,size),dtype=np.float32)-.5
    pore=.44*grain+.14*sum(np.roll(grain,i,axis=a) for i in (-1,1) for a in (0,1))
    light=1+fade*(.213*roll+.117*lower+.236*crests-.225*bowl-.063*tip-shade+.068*pore)
    rose=fade*(.54*bell(f-.026,.674)*bell(t-.436,.485)+.27*bowl+.14*canal+.08*groove)
    def srgb(x):
        return 1.055*np.clip(x,.003131,1)**(1/2.4)-.055
    tga('A',srgb(.638*light),srgb((.342-.126*rose)*light),srgb((.282-.089*rose)*light))
    height=fade*(6.7*roll+3.4*lower+5.61*crests-3.85*bowl-9.7*shade-1.2*tip+.144*pore)
    ny,nx=np.gradient(-height)
    nz=1/np.sqrt(1+nx*nx+ny*ny)
    tga('N',.5+.5*nx*nz,.5+.5*ny*nz,.5+.5*nz)
