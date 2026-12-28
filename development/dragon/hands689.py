"""D 6.8.9. Centre the articulated hands and cuff on the rig, then sculpt the pads."""
import numpy as np
import bpy as b
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from body68 import coords
from geometry import cheek
import hands684


def ease(t):
    u=np.clip(t,0.,1.)
    return u*u*(3-2*u)


def bell(t):
    return np.exp(-t*t)


def sleeve(points):
    """Apply the same correction to skin, the inner cuff and all outer ornaments."""
    out=points.copy()
    x,y,z=points.T
    near=ease((np.abs(x)-19.)/5.3)
    out[:,0]-=np.sign(x)*.835*ease((118.-z)/19.)*near
    return out


def forearm(points):
    """Move the hidden end cap 1.4 mm along the wrist axis into the hand."""
    p=points.copy()
    x,y,z=p.T
    wrist=np.array(hands684.pos['Bip001-L-Hand'])
    axis=np.array((.52208,-.22469,-.82277))
    d=(np.column_stack((np.abs(x),y,z))-wrist)@axis
    t=.14*ease((d+2.5)/2.5)*(np.abs(x)>26.)*(z<104.)
    delta=t[:,None]*axis
    delta[:,0]*=np.sign(x)
    return p+delta


def align(points):
    # Centres for the proximal and distal thumb plus a soft arc on the index.
    # Operate in rest space (cm), leaving the animated pivots untouched.
    x0,y,z=points.T
    x=np.abs(x0)
    side=np.sign(x0)
    w=ease((96.-z)/5.6)
    thumb=ease((38.10-x)/2.0)*ease((-y-2.14)/2.82)
    down=ease((97.42-z)/4.78)
    distal=ease((93.58-z)/3.13)
    out=sleeve(points)
    out[:,0]-=side*(.005*w+thumb*down*(.48+.82*distal))
    out[:,1]+=thumb*down*(.115+.465*distal)
    # Keep the thumb base inside the thenar pad throughout wrist flexion.
    out[:,0]-=side*.358*bell((z-96.54)/1.27)*ease((37.4-x)/2.)*ease((-y-1.65)/1.9)
    tip=thumb*ease((91.25-z)/2.8)
    out[:,0]+=side*(-.88*tip+.40*ease((85.79-z)/3.14)*ease((-y+.4)/1.4))
    out[:,2]+=.51*tip
    inner=ease((y+2.28)/1.24)*bell((z-88.44-.47*y)/1.52)
    out[:,0]+=side*inner*.08
    out[:,1]+=.28*tip
    return out


def shape(points):
    """Taper each finger about its own centreline, preserving creases and webbing."""
    x0,y,z=points.T
    side=np.sign(x0)
    x=np.abs(x0)
    out=align(points)
    # The palm sweeps in from the wrist, narrowing slightly behind the outer
    # knuckles. The pad at the base of the thumb must remain clear of the cuff.
    palm=ease((97.35-z)/2.95)*ease((z-89.5)/2.2)
    outer=ease((x-35.7)/2.25)
    out[:,1]-=.058*(y+2.)*palm*outer
    dorsal=ease((x-38.65+.38*(93-z))/.94)
    out[:,0]-=side*.13*dorsal*palm
    # Four low extensor ridges. The ring finger sits between two shallow furrows.
    for i in range(1,5):
        mark=hands684.profile(i)[0]
        along=bell((z-93.4)/2.5)
        across=y-mark.y-.16*(i-2.5)*(92.-z)
        out[:,0]+=side*.066*dorsal*along*(1.6*bell(across/.31)-bell(across/.66))

    # Thenar and hypothenar pads flank a gently hollow palm.
    inside=(1.-dorsal)*ease((38.33-x)/1.21)*palm
    out[:,0]+=side*inside*(.115*bell((y+2.18)/1.35)*bell((z-93.32)/1.25)
                            -.088*bell((y-.2)/.85)*bell((z-94.4)/1.88)
                            -.057*bell((y+3.53)/.93)*bell((z-94.24)/1.52)
                            +.07*bell((z-91.92+.18*(y+1.9))/.28))
    # Follow the five separate centre lines over the old control cage. Blend
    # to zero in the interdigital webs so their shared vertices stay joined.
    shift=np.zeros_like(points)
    for i in range(5):
        guide=np.array(hands684.profile(i),dtype=float)
        zz=guide[::-1,2]
        cx=np.interp(z,zz,guide[::-1,0])
        cy=np.interp(z,zz,guide[::-1,1])
        phase=np.interp(z,zz,[3.,2.,1.,0.])
        dx=x-cx
        dy=y-cy
        radius=np.sqrt(dx*dx+dy*dy)
        influence=ease((1.15-radius)/.35)*ease((phase-(.73 if i==0 else .05))/.65)
        knuckle=bell((phase-1.)/.19)+.76*bell((phase-2.)/.2)
        base=(.058,.097,.103,.116,.125)[i]
        amount=base*(.78+.40*ease((phase-.7)/1.9))+.024*knuckle
        shift[:,1]-=influence*dy*amount
        shift[:,0]-=side*influence*dx*(amount+.016*knuckle)
        if i:
            # Touch of inward rotation and stagger. Preserve clearance of
            # the index tip in a closed grip.
            turn=ease((phase-1.34)/1.59)
            shift[:,1]+=influence*turn*(.076,.055,-.02,-.175)[i-1]
            shift[:,0]-=side*influence*turn*(.03,.05,.119,.17)[i-1]
            shift[:,2]-=influence*turn*(.024,.115,.048,.014)[i-1]
    return out+shift


def soften(mesh,p):
    # Light relaxation across the metal-cuff transition and knuckle folds.
    # Use edge topology, never a spatial fit across two different fingers.
    edges=np.empty((len(mesh.edges),2),np.int32)
    mesh.edges.foreach_get('vertices',edges.ravel())
    u,v=np.concatenate((edges,edges[:,::-1])).T
    degree=np.bincount(u)
    x,y,z=p.T
    neck=ease((96.6-z)/2.)*ease((z-89.)/1.6)
    thumb=ease((36.3-np.abs(x))/1.6)*ease((-y-3.25)/1.37)
    grip=ease((z-85.4)/.8)*ease((90.4-z)/.85)
    k=.34*grip+.64*neck+.33*thumb*ease((z-89.4)/1.5)
    for _ in range(6):
        mean=np.column_stack([np.bincount(u,weights=c[v])/degree for c in p.T])
        p=p+(mean-p)*k[:,None]
    return p


def beds(hand,nails):
    # Keep the original eight transverse rings per nail. Taper each free edge
    # slightly, then fit both surfaces to the new bed after smoothing.
    tree=BVHTree.FromPolygons([v.co for v in hand.vertices],[tuple(f.vertices) for f in hand.polygons])
    rings=nails.reshape(10,8,9,3)
    for plate in rings:
        for i,row in enumerate(plate):
            taper=(.93,.975,1.,1.,.964,.852,.721,.68)[i]
            crown=(.004,.009,.012,.013,.014,.016,.017,.017)[i]
            for j,co in enumerate(row):
                q=Vector(row[3]+taper*(co-row[3]))
                hit,normal,_,d=tree.find_nearest(q)
                assert hit is not None and d<.22
                h=(.004,.023,.038,.042,.038,.023,.004,-.070,-.070)[j]
                row[j]=hit+normal*(h+crown)
    return nails


def assign(mesh,points):
    assert np.isfinite(points).all()
    mesh.vertices.foreach_set('co',points.astype('f').ravel())
    mesh.update()
    assert not mesh.validate(verbose=True)


def refine(objects):
    hand=objects['Hands'].data
    sleeve_mesh=objects['Arms'].data
    torso=objects['Torso'].data
    skin=coords(hand.vertices).astype(float)
    arms=coords(sleeve_mesh.vertices).astype(float)
    nails=sorted({j for f in sleeve_mesh.polygons if sleeve_mesh.materials[f.material_index].name==cheek for j in f.vertices})
    assert len(nails)==720
    new=sleeve(arms)
    assign(hand,soften(hand,shape(skin)))
    new[nails]=beds(hand,shape(arms[nails]))
    assign(sleeve_mesh,new)
    assign(torso,forearm(sleeve(coords(torso.vertices).astype(float))))
    b.context.view_layer.update()


def rebuild(objects):
    hands684.rebuild(objects)
    refine(objects)