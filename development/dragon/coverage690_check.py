"""Blender audit for D 690. Probe the actual cooked garment in both variants."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import *
from body68 import coords
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
import numpy as np
import dress

src=root/'build/Outfit690'
outdir=root/'build/Coverage690'


def read(base,name):
    return json.loads((base/(name+'.json')).read_text(encoding='utf-8-sig'))


def select(positions,triangles,w,mat,targets):
    # Use authored points to identify the component, but retain the real
    # triangle splits, culling direction, materials and quantized weights.
    kd=KDTree(len(targets))
    for i,p in enumerate(targets):kd.insert(p,i)
    kd.balance()
    near=np.flatnonzero(((positions>=targets.min(0)-.002)&
                          (positions<=targets.max(0)+.002)).all(1))
    accepted=np.zeros(len(positions),bool)
    accepted[near]=[kd.find(positions[i])[2]<.002 for i in near]
    hit=accepted[triangles].all(1)
    ids,idx=np.unique(triangles[hit].ravel(),return_inverse=True)
    return positions[ids],idx.reshape(-1,3),w[ids],mat[hit]


def tree(p,t):
    return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)


def check_seams(q):
    p,t,w,_=q
    # Merge material/UV duplicates only at the same physical position and
    # with identical influences. The only free rims are inside the bodice
    # and behind the stocking bands, far from the visible waist and skirt.
    _,ids,inv=np.unique(np.column_stack([np.round(p,4),w]),axis=0,
                         return_index=True,return_inverse=True)
    t=inv[t]
    e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
    edges,counts=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
    boundary=p[ids[edges[counts==1]],2]
    assert np.all(counts<=2)
    assert len(boundary)==112 and np.all((boundary<66.1)|(boundary>123.6)),(
        len(boundary),boundary.min(),boundary.max())
    # The bridge, openings, waist and body must have consistent winding.
    directed,frequency=np.unique(e,axis=0,return_counts=True)
    assert len(directed)==len(e) and max(frequency)==1
    return len(edges)-len(boundary)


def panels(name,refs):
    raw=read(src,'export-'+name)
    names=[n['name'] for n in raw['bones']]
    def load(key,dtype,n):return np.fromfile(src/f'{key}-{name}.bin',dtype).reshape(-1,n)
    p=load('positions','<f4',3)
    tr=load('indices','<u4',3)
    skinning=load('weights','u1',16).reshape(-1,8,2)
    assert np.all(skinning[:,:,1].sum(axis=1)==255)
    # Resolve all influences by ancestry, independent of the variant's bone indices.
    weight=[]
    for prefix in ('L-Thigh','R-Thigh','Spine'):
        moving=np.zeros(len(names),bool)
        for i,node in enumerate(raw['bones']):
            parent=node['parent']
            moving[i]=node['name']=='Bip001-'+prefix or (parent>=0 and moving[parent])
        weight.append((moving[skinning[:,:,0]]*skinning[:,:,1]).sum(axis=1))
    weights=np.stack(weight,axis=1)
    tags=np.full(len(tr),'',dtype='U20')
    for rec in read(src,'sections-'+name):
        a=rec['index']//3
        tags[a:a+rec['triangles']]=raw['materials'][rec['slot']].split('.')[-1].rstrip("'")[3:]
    # Thigh is parented to Spine on this rig. Global leg angles are
    # measured relative to the pelvis. Do not double the parent transform.
    assert all(raw['bones'][names.index(f'Bip001-{s}-Thigh')]['parent']==names.index('Bip001-Spine') for s in 'LR')
    assert np.all(weights[:,2]>=weights[:,0]+weights[:,1])
    weights[:,2]-=weights[:,0]+weights[:,1]
    return {k:select(p,tr,weights,tags,q) for k,q in refs.items()}


def normals(p,t):
    a,c,d=p[t].transpose(1,0,2)
    u=np.cross(c-a,d-a)
    return u/np.linalg.norm(u,axis=1)[:,None]


def interiors(regions):
    result={}
    for num,n in ((0,3456),(1,4840),(70,4840)):
        outer,t,_,_=regions['original'+str(num)]
        inner,u,_,materials=regions['lining'+str(num)]
        assert len(t)==len(u)==n,(num,len(t),len(u),n)
        assert set(materials)<={satin,woven,fabric,lace}
        surface=tree(outer,t)
        # Compare each individual lining triangle with its outer fold.
        faces=[surface.find_nearest(q) for q in inner[u].mean(1)]
        separation=np.array([r[3] for r in faces])
        opposed=np.array([r[1] for r in faces])
        dots=(opposed*normals(inner,u)).sum(1)
        assert np.all(dots<0),(num,dots.max(),sum(dots>=0))
        assert np.all(separation<.14),(num,separation.max())
        result[num]=int((dots<0).sum())
    return result


def pose(data,moves):
    p,t,w,_=data
    v=p.astype(float)
    for i,(pivot,rotation) in enumerate(moves):
        v+=((p-pivot)@(rotation.T-np.eye(3)))*(w[:,i:i+1]/255.)
    return tree(v,t)


def test(name,refs):
    regs=panels(name,refs)
    p,t,w,m=regs['body']
    # Ignore the original horizontal thigh caps below the audit window.
    keep=p[t,2].max(1)>66.1
    body=(p,t[keep],w,m[keep])
    assert len(body[1])==7680,len(body[1])
    seams=check_seams(body)
    lining=interiors(regs)
    pivot=skeleton('export-'+name,src)[2]
    def move(key,a,c):
        return (np.array(pivot['Bip001-'+key]),
                np.array(Matrix.Rotation(math.radians(a),3,'X')@
                         Matrix.Rotation(math.radians(c),3,'Y')))
    full=(p,t,w,m)
    report=[]
    for left,right,spread,flex in [
            (0,0,0,0),(-20,20,0,8),(20,-20,0,-8),(-45,30,0,17),(30,-45,0,-17),
            (0,0,-15,12),(-45,0,-18,16),(0,-45,-18,16),
            (-60,20,0,-17),(20,-60,0,17),(-70,12,0,20),(12,-70,0,-20),(-75,-75,-12,20)]:
        moves=[move('L-Thigh',left,spread),move('R-Thigh',right,-spread),move('Spine',flex,0)]
        model=pose(full,moves)
        # Backface orientation is relative to the outward-facing original
        # shell. Undo the common axis reflection from the game reader.
        sign=1 if model.ray_cast((28,-1,106),(-1,0,0))[1].x>0 else -1
        side=under=opaque=0
        for z in (104.8,106.9,108.2,109.74,111.42,114.5,117.9):
            for k in range(96):
                a=TAU*(k+.32)/96
                axis=V((cos(a),sin(a),0))
                q,n,i,d=model.ray_cast(V((0,-1.67,z))+25*axis,-axis)
                assert q and d<25 and n.dot(axis)*sign>0 and full[3][i]==skin,(z,k,d)
                side+=1
        for x in np.linspace(-5.17,5.21,21):
            for y in np.linspace(-5.11,5.13,21):
                q,n,i,d=model.ray_cast((x,y,45),(0,0,1))
                # A compressed fold can put an opposing face ahead of
                # the visible one. Cull it, just as the game does.
                for _ in range(6):
                    if not q or n.z*sign<0:break
                    q,n,i,d=model.ray_cast((x,y,q.z+.0001),(0,0,1))
                assert q and n.z*sign<0,(left,right,x,y,q,n)
                under+=1
                opaque+=int(full[3][i] in (fabric,onyx,lace,woven))
                if not (left or right or spread) and abs(x)<.7:
                    assert full[3][i] in (fabric,onyx,lace,woven)
        assert opaque>0
        touches={i:len(model.overlap(pose(regs['lining'+str(i)],moves))) for i in lining}
        assert not touches[1] and not touches[70],(left,right,spread,touches)
        assert not touches[0],touches
        report.append(dict(degrees=[left,right,spread,flex],waist_rays=side,
                           bottom_rays=under,cloth_hits=opaque,liner_contacts=touches))
    print(name,'panels',lining,'seams',seams,'poses',len(report),
          'rays',sum(r['waist_rays']+r['bottom_rays'] for r in report))
    return dict(continuous_edges=seams,opposite_triangles=lining,poses=report)


def main():
    b.ops.wm.open_mainfile(filepath=str(src/'D-attachments.blend'))
    dress.create()
    panels=read(outdir,'panels')
    sk=coords(b.data.objects['Skirt'].data.vertices)
    legs=coords(b.data.objects['Legs'].data.vertices)
    assert len(sk)==panels['abdomen'][1]
    targets={}
    for i in (0,1,70):
        a,c,_=D['Skirt'][-1][i]
        targets['original'+str(i)]=sk[a:c]
        start=panels['lining_'+str(i)][0]
        targets['lining'+str(i)]=sk[start:start+c-a]
    core=[sk[panels['briefs'][0]:]]
    for i,s in ((0,-1),(111,1)):
        a=panels['opening_'+str(s)][0]
        core.append(sk[a:a+12*32])
        a=D['Legs'][-1][i][0]
        core.append(legs[a:a+14*32])
    targets['body']=np.vstack(core)
    results={k:test(k,targets) for k in (body,body+'_NoHair')}
    (outdir/'check690.json').write_text(json.dumps(results,indent=2))
    print('Coverage690 PASS')

if __name__=='__main__':main()
