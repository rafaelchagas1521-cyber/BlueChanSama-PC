"""Ray-test D's cooked temple and nape on local contour measurements."""
from math import sin,cos,copysign,radians
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import json


def check(out,xyz,indices,ear):
    rig='EVE_HR_Nikke_02'
    slots=json.loads((out/f'export-{rig}.json').read_text())['materials']
    sections=json.loads((out/f'sections-{rig}.json').read_text())
    faces=[]
    for section in sections:
        material=slots[section['slot']].split('.')[-1].rstrip("'")[3:]
        if material not in ('Raven','DFringe','Ink','IrisSilk','DLayer0','DLayer1','DLayer2'):
            continue
        start=section['index']//3
        faces.extend(indices[start:start+section['triangles']].tolist())
    tree=BVHTree.FromPolygons(xyz.tolist(),faces,all_triangles=True)
    assert not tree.overlap(ear),'Hair crosses the ear'
    result={}
    for head in ('CH_P_EVE_Face_Jali3','CH_P_EVE_Face_003'):
        data=json.loads((out/(head+'-widths.json')).read_text())
        for area in ('nape','temple'):
            samples=[(x,y,z) for x,y,z in data if
                     (1<=y<=6.25 and 155<=z<=165 if area=='nape' else -4<=y<=-2.25 and 158<=z<=164)]
            assert len(samples)>(1500 if area=='nape' else 380)
            gaps={}
            for a in (60,90,105,120,140):
                m=radians(a)
                count=0
                for x,y,z in samples:
                    direction=Vector((copysign(sin(m),x),-cos(m),0))
                    pt=Vector((x,y,z))+direction*.01
                    if ear.ray_cast(pt,direction)[0] is not None:continue
                    if tree.ray_cast(pt,direction)[0] is None:count+=1
                gaps[a]=count
            result[head+'-'+area]=dict(n=len(samples),gaps=gaps)
            print('Coverage',head,area,len(samples),gaps,flush=True)
    (out/'covered.json').write_text(json.dumps(result,indent=2))
    assert all(not any(v['gaps'].values()) for v in result.values())


def check_roots(obj):
    # Check the edges and centre of the first row of each long lock.
    # Ignore the long layers themselves to avoid self-occlusion.
    import math
    m=obj.data
    av=[v.co.copy() for v in m.vertices]
    other=[]
    seen=set()
    roots=[]
    for p in m.polygons:
        mat=m.materials[p.material_index].name
        vi=list(p.vertices)
        if mat.startswith('DLayer'):
            if not seen.intersection(vi):
                left,right=av[vi[0]],av[vi[1]]
                roots.extend([left,(left+right)*.5,right])
            seen.update(vi)
        elif mat in ('DFringe','Ink','IrisSilk','Raven'):other.append(vi)
    assert len(roots)==224*3,len(roots)
    tree=BVHTree.FromPolygons(av,other)
    for yaw,pitch in [(0,12),(38,16),(68,3.7),(-68,3.7),(0,75)]:
        a,y=math.radians(yaw),math.radians(pitch)
        d=Vector((math.cos(y)*math.sin(a),math.cos(y)*math.cos(a),math.sin(y)))
        rays=[tree.ray_cast(pt+d*.001,d)[0] for pt in roots]
        print(yaw,pitch,'root points behind cap or shorter locks',sum(pt is not None for pt in rays),'/',len(rays))
        assert all(pt is not None for pt in rays)
