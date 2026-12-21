"""Optional front strands, driven only by the six native fringe chains."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import *
import binding
base=root/'build/face6'
out=root/'build/Motion65/face6'
spec=json.loads((base/'exports.json').read_text())
b.ops.wm.open_mainfile(filepath=str(base/'D-attachments.blend'))
objects={n:b.data.objects[n] for n in spec['hair']}
if '--fit682' in sys.argv:
    import ears682
    ears682.update_points(objects['Points'])
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(out/'D-attachments.blend'))
for name,ob in objects.items():
    D[name]=([],[],[],[],[(0,len(ob.data.vertices),'head')])
mesh=objects['Hair'].data
mobile={v for p in mesh.polygons if mesh.materials[p.material_index].name in ('Ink','IrisSilk') for v in p.vertices}
# The Blender scene uses centimetres. Project bone pivots into that space.
space=Matrix(spec['hair_space'])
info,world,_=skeleton('EVE_HR_01')
pivots={bone['name']:space.inverted()@Matrix.Diagonal((1,-1,1,1))@m.translation for bone,m in zip(info,world)}
def bind(i,p):
    if i not in mobile:return {'Root':1.}
    x,y,z=p
    a=abs(x)
    right='L' if x>=0 else 'R'
    # Use a continuous field across overlapping cards, keeping the rear
    # curtain, crown, braid loops and the pieces near the ear motionless.
    if y>=-3.57 or z>168.2:return {'Root':1.}
    fringe=.297*smooth((168.2-z)/5)*smooth((z-156.8)/2.6)*smooth((-y-5.6)/2.6)
    fringe*=smooth((6.45-a)/1.58)*smooth(a/.97)
    side=.39*smooth((161.2-z)/5.38)*smooth((-y-3.57)/1.83)
    side*=smooth((a-4.41)/1.64)*smooth((9.4-a)/2.0)*smooth((z-138.1)/6.4)
    if max(fringe,side)<.003:return {'Root':1.}
    result={'Root':1.}
    def add(prefix,count,factor):
        if factor<.003:return
        chain=[prefix+str(j+1).zfill(2) for j in range(count)]
        # Smoothly transfer influence between neighbouring joint pivots.
        h=[v for v in (pivots[b].z for b in chain)]
        blend=[smooth((lo-z)/(lo-hi)) for lo,hi in zip(h,h[1:])]
        for k,j in enumerate(chain):
            w=factor*((blend[k-1] if k else 1.)-(blend[k] if k<count-1 else 0.))
            if w>.002:
                result[j]=w
                result['Root']-=w
    outer=smooth((a-1.97)/2.08)
    add('Ab-HairVF'+right,3,fringe*(1-outer))
    add('Ab-HairVF'+right*2,3,fringe*outer)
    add('Ab_Hair_ex'+right,4,side)
    if len(result)>4:
        for k in sorted(result,key=result.get)[:-4]:result['Root']+=result.pop(k)
    assert result['Root']>=.5
    return result

binding.out=out
part=binding.export(objects,'EVE_HR_01',spec['hair'],hair_space=space,hair_weights=bind)
assert part==spec['parts'][2]
if '--fit682' in sys.argv:spec['ear_fit']='682'
(out/'exports.json').write_text(json.dumps(spec,indent=2))
(out/'pivots.json').write_text(json.dumps({k:list(v) for k,v in pivots.items()}))
