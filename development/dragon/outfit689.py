"""D 6.8.9. Shape the rib cage and its fitted garment together, then add the back harness."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from geometry import *
from body68 import coords
from mathutils.bvhtree import BVHTree
import binding,hands689,outfit684
from joints689_check import softened_weights
from outfit684 import fade,gauss,source,spec

work=root/'build/Outfit689'
work.mkdir(exist_ok=True)

def sculpt(objects):
    for name in ('Torso','Corsetry','Arms'):
        mesh=objects[name].data
        points=coords(mesh.vertices)
        x,y,z=points.astype(float).T
        a=np.abs(x)
        rib=(1-fade(a,9.6,14.9)*fade(y,-8.4,-.7))
        if name=='Arms':rib[:]=0
        # Leave movement centres on the rig. Keep lining and embroidery
        # on the same contour as the chest while retaining a little ease.
        waist=fade(z,109,117)*(1-fade(z,136,142))*rib
        dx=-x*waist*(.027*gauss(z,119,4.5)+.058*gauss(z,127,3.1))
        back=fade(y,-.1,5.0)*waist
        dy=-back*(.66*gauss(z,120,5.3)+.4*gauss(z,126.7,3.2))
        # Blend the lower curve into the sternum, soften the upper slope.
        front=fade(-y,4.6,11.5)*rib
        dy+=front*(.29*gauss(z,120.5,4.6)-.62*gauss(z,135.8,2.55)*gauss(a,5.55,3.4))
        dy+=front*.22*gauss(z,132.7,2.9)*gauss(a,0,1.05)
        dz=front*(.51*gauss(z,125.7,2.55)*gauss(a,5.25,3.15)+.29*gauss(z,135.9,3.1))
        dx+=np.sign(x)*front*.32*gauss(z,126.45,2.2)*gauss(a,8.75,1.96)
        # Maintain the raised, curved profile of the 09 fitting above the
        # bodice. Leave the central clasp and the temple-lock sweep free.
        upper=fade(-y,3.5,7.65)*gauss(a,5.32,3.2)*fade(z,130,137)*(1-fade(z,138.3,142.6))
        dz+=1.16*upper
        dy-=.78*upper
        # Pair the clavicle ridge with a shallow hollow, falling into the
        # shoulder. Fade before the preserved edge of the choker.
        shoulder=fade(z,137,143)*(1-fade(z,144.8,146.3))
        clav=143.13+.125*a-.024*(a-6.2)**2
        dy+=shoulder*fade(-y,1.8,4.8)*(
            (.135*gauss(z,clav-.68,.48)-.124*gauss(z,clav,.48))*gauss(a,5.4,3.5)
            +.17*gauss(a,0,1.14)*gauss(z,144.23,.73))
        dz-=shoulder*.38*gauss(a,10.8,2.29)*fade(y,-6.9,-2.2)
        dx-=shoulder*np.sign(x)*.18*gauss(a,12.6,2.55)
        dy-=.095*fade(y,2.2,5.8)*gauss(a,0,.78)*gauss(z,138,3.4)
        result=np.stack([x+dx,y+dy,z+dz],axis=1).astype('f')
        fixed=(z<=108)|(z>=146.3)
        if name=='Corsetry':
            fixed[:D[name][-1][26][1]]=True
        result[fixed]=points[fixed]
        mesh.vertices.foreach_set('co',result.ravel())
        mesh.update()
        assert not mesh.validate(verbose=True)

def tuck_sleeves(ob):
    # Seat the inner veil nearer the arm where it was trapped between
    # two surfaces in a forward swing. Keep its original attachment points.
    mesh=ob.data
    p=coords(mesh.vertices)
    x,y,z=p.astype(float).T
    front=gauss(y,-1.93,1.19)*gauss(abs(x),13.95,1.06)*gauss(z,127.25,1.42)
    rear=gauss(y,4.93,1.19)*gauss(abs(x),14.04,1.06)*gauss(z,126.73,1.42)
    before=p.copy()
    p[:,0]+=.16*np.sign(x)*(front+rear)
    p[:,1]+=.24*(front-rear)
    lookup={tuple(new):V(old) for new,old in zip(p,before) if not np.array_equal(new,old)}
    mesh.vertices.foreach_set('co',p.ravel())
    mesh.update()
    original=binding.bind_weights
    def attached(key,point):
        if key in ('Bip001-L-Arm','Bip001-R-Arm'):
            point=lookup.get(tuple(point),point)
        return original(key,point)
    binding.bind_weights=attached

def append_trim(ob):
    # Preserve the existing topology, UV seams, material order and rig ranges.
    old=ob.data
    v,f,u,m,ranges=D.pop('Trim689')
    offset=len(old.vertices)
    mesh=b.data.meshes.new('Corsetry689')
    mesh.from_pydata([tuple(q.co) for q in old.vertices]+v,[],
        [tuple(poly.vertices) for poly in old.polygons]+[tuple(j+offset for j in poly) for poly in f])
    for mat in old.materials:mesh.materials.append(mat)
    ids=[p.material_index for p in old.polygons]+[old.materials.keys().index(k) for k in m]
    mesh.polygons.foreach_set('material_index',np.array(ids,dtype='i'))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(ids),dtype=bool))
    uv=mesh.uv_layers.new(name=old.uv_layers.active.name)
    data=[tuple(q.uv) for q in old.uv_layers.active.data]+u
    uv.data.foreach_set('uv',np.array(data,dtype='f').ravel())
    mesh.update()
    assert not mesh.validate(verbose=True)
    D['Corsetry'][-1].extend((a+offset,c+offset,k) for a,c,k in ranges)
    ob.data=mesh
    if not old.users:b.data.meshes.remove(old)

def tailoring(objects,destination):
    ob=objects['Corsetry']
    mesh=ob.data
    p=coords(mesh.vertices)
    def sub(i):
        a,c,_=D['Corsetry'][-1][i]
        return p[a:c]
    def section(i,cols):
        return sub(i).reshape(-1,cols,3)
    def surface(panels):
        vs=[];fs=[]
        for panel in panels:
            r,c,_=panel.shape
            for i in range(r-1):
                for j in range(c):
                    a=len(vs)+i*c+j
                    d=len(vs)+i*c+(j+1)%c
                    fs.append((a,d,d+c,a+c))
            vs.extend(panel.reshape(-1,3))
        return BVHTree.FromPolygons(vs,fs)
    def point(tree,x,z,side=1):
        q=tree.ray_cast((x,22*side,z),(0,-side,0))[0]
        assert q is not None,(x,z)
        return q
    skin=BVHTree.FromObject(objects['Torso'],b.context.evaluated_depsgraph_get())
    back=surface([section(198,64),section(199,108)])
    collar=surface([section(0,64)])
    group('Trim689','torso')
    # Upper and lower eyelets use the actual surface of the tapered corset.
    # Re-seat both sets of original crisscross cords, including their ends.
    for first in (235,277):
        for j in range(7):
            rings=section(first+j,6)
            for k,row in enumerate(rings):
                x,y,z=row.mean(0)
                q=point(back,x,z)
                q.y+=.174+(.074 if first==235 else -.074)*(k==1)
                row+=np.array(q)-[x,y,z]
            for k in ([0,2] if j==6 else [0]):
                x,y,z=rings[k].mean(0)
                ball((x,y-.061,z),(.34,.13,.34),gold,12,6)
                ball((x,y+.03,z),(.217,.089,.217),onyx,10,5)
    mesh.vertices.foreach_set('co',p.ravel())
    mesh.update()
    # Continue the piping all the way around the top edge of the rear yoke.
    edge=section(198,64)[-1]
    wire([V(q)+V((0,.02,.006)) for q in edge[20:45]],.097,woven,7)
    def count():
        return len(p)+len(D['Trim689'][0])
    intervals={}
    def strap(s,u,r):
        z=147.13-14.53*u
        x=s*(-1.76+11.8*u-1.92*u*u)+r
        skin_y=point(skin,x,z).y
        if z>=146.3:
            skin_y=max(skin_y,point(collar,x,z).y-.29*smooth((z-146.58)/.55))
        # Seat both ends against the collar and the top of the rear panel.
        top=smooth((z-145.04)/1.42)
        y=max(skin_y+.215,(6.56-.93*smooth((z-146.36)/.76))*top)
        bottom=smooth((u-.858)/.142)
        if bottom:
            y=max(y,point(back,x,min(z,132.24)).y*bottom+(1-bottom)*y+.12*bottom)
        if s==1:y+=.235*bell(u-.153,.068)
        return V((x,y,z))
    for s in (-1,1):
        group('Trim689','fit684')
        start=count()
        rows=[]
        for i in range(57):
            u=i/56
            q=[]
            for j in range(16):
                t=TAU*j/16
                q.append(strap(s,u,.623*cos(t))+V((0,-.089*sin(t),0)))
            rows.append(q)
        grid(rows,onyx,caps=True)
        for r in (-.537,.537):
            wire([strap(s,i/56,r)+V((0,.06,0)) for i in range(57)],.029,woven,5)
        intervals['back_tape_'+str(s)]=[start,count()]
        anchor=strap(s,.991,0)
        ball(anchor,(.23,.145,.23),gold,12,7)
    group('Trim689','torso')
    # Small four-point setting at the crossing, echoing the front pendant.
    centre=strap(1,.153,0)+V((0,.145,0))
    def bezel(x,z,depth=0):
        return centre+V((x,depth,z))
    for s in [-1,1]:
        wire([bezel(s*1.03,.78),bezel(s*.59,.22),bezel(0,0),bezel(-s*.61,-.27),bezel(-s*.88,-.66)],.092,gold,8)
        ball(bezel(s*1.03,.78),(.139,.124,.143),gold,10,6)
    wire([bezel(0,1.21),bezel(0,0),bezel(0,-1.23)],.104,gold,9)
    for h in [-1.22,1.22]:ball(bezel(0,h),(.156,.137,.172),gold,10,6)
    wire([bezel(x,z,.085) for x,z in [(0,.71),(.58,0),(0,-.71),(-.58,0),(0,.71)]],.116,gold,8)
    ball(bezel(0,0,.116),(.388,.162,.536),satin,16,10)
    # Indicate the two rear stays and bring the eyelets into the central
    # boning. The paired seams wrap around the changing waist circumference.
    for s in [-1,1]:
        for a,r,mat in [(2.31,.054,woven),(2.52,.079,filament),(3.64,.054,guipure)]:
            pts=[]
            for j in range(45):
                z=106.9+j*.496
                x=s*a*(1.+.2*bell(z-106.,4.1)+.09*bell(z-129.,3.))
                pts.append(point(back,x,z)+V((0,.045,0)))
            wire(pts,r,mat,6)
            if mat==filament:
                for end in (pts[0],pts[-1]):ball(end,(.137,.111,.153),gold,9,6)
    # Secure the lacing beneath the centre front. The little kite clasp
    # matches the stone on the collar, with no change to the neckline.
    for s in [-1,1]:
        wire([(0,-12.24,131.84),(s*.775,-12.77,130.57),(0,-12.59,129.45)],.103,gold,8)
        wire([(s*.55,-12.55,130.24),(s*1.01,-12.4,129.44),
              (s*1.17,-12.34,128.52),(s*1.85,-12.26,128.19)],.069,woven,6)
    ball((0,-12.46,130.63),(.59,.294,.89),onyx,12,8)
    ball((0,-12.7,130.66),(.35,.164,.571),satin,12,8)
    ball((0,-12.58,129.32),(.19,.145,.211),gold,10,6)
    # Follow the weave of the panel rather than projecting a flat decal.
    # Interpolate around the curved vertical darts for mirrored vine motifs.
    group('Trim689','fit684')
    for s,index in [(-1,31),(1,114)]:
        sheet=section(index,48)
        def stitch(u,h,lift=.066):
            i,j=int(np.floor(u)),int(h)
            a=V(sheet[j,i%48]).lerp(V(sheet[j,(i+1)%48]),u-i)
            d=V(sheet[j+1,i%48]).lerp(V(sheet[j+1,(i+1)%48]),u-i)
            outward=V((s*sin(u*TAU/48),-cos(u*TAU/48),.075*(h-14))).normalized()
            return a.lerp(d,h-j)+lift*outward
        begin=count()
        for i in range(7):
            c=-5.46+2.06*i
            def leaf(t,dir):
                return stitch(c+.91*t+dir*.28*sin(pi*t),16.44-1.82*t+.42*sin(t*pi),.083)
            wire([leaf(k/9,1) for k in range(10)]+[leaf(k/9,-1) for k in reversed(range(9))],.043,woven,5)
            wire([stitch(c+.9+1.14*t/10,14.64+1.8*t/10-.36*sin(t*pi/10),.08)
                  for t in range(11)],.045,guipure,5)
            ball(stitch(c+.9,14.61,.079),(.081,.073,.085),strand,7,5)
        # Finish the embroidered line where the lower vertical seams end.
        wire([stitch(-5.72+.16*j,14.38+.115*cos(j*.488)) for j in range(92)],.038,guipure,5)
        intervals['leaf_'+str(s)]=[begin,count()]
    append_trim(ob)
    (destination/'trim.json').write_text(json.dumps(intervals,indent=2))

def prepare(destination=work):
    destination.mkdir(parents=True,exist_ok=True)
    b.ops.wm.open_mainfile(filepath=str(source/'D-attachments.blend'))
    b.context.preferences.filepaths.save_version=0
    objects={n:b.data.objects[n] for n in spec['outfit']}
    binding.bind_weights=softened_weights(binding.bind_weights)
    outfit684.apply(objects,sculpt=sculpt)
    tuck_sleeves(objects["Arms"])
    tailoring(objects,destination)
    hands689.rebuild(objects)
    return objects

if __name__=='__main__':
    objects=prepare()
    b.context.view_layer.update()
    b.ops.wm.save_as_mainfile(filepath=str(work/'D-attachments.blend'))
    if 'export' in sys.argv:
        binding.out=work
        names=spec['outfit']
        parts=[binding.export(objects,n,names) for n in (body,body+'_NoHair')]
        for part,prior in zip(parts,spec['parts']):
            assert all(part[k]==prior[k] for k in ('name','path','skeleton','bones'))
            assert part['triangles'].keys()==prior['triangles'].keys()
            assert all(n=='Porcelain' or a>=prior['triangles'][n] for n,a in part['triangles'].items())
        (work/'exports.json').write_text(json.dumps(dict(body_study=True,fit='689',parts=parts,outfit=names),indent=2))
