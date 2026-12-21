"""D V6.8.3 - garment-only refit from the approved V6.8 proportions. Blender 5.2."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from geometry import *
from body68 import coords
from mathutils.bvhtree import BVHTree
import binding, dress
source=root/'build/face6'
work=root/'build/Outfit683'
work.mkdir(exist_ok=True)
b.ops.wm.open_mainfile(filepath=str(source/'D-attachments.blend'))
b.context.preferences.filepaths.save_version=0
spec=json.loads((source/'exports.json').read_text())
assert spec['body_study']
objects={n:b.data.objects[n] for n in spec['outfit']}
dress.create()
for name,bind in [('Torso','upper'),('Hands','palm')]:
    D[name][-1][:]=[(0,len(objects[name].data.vertices),bind)]
for name,obj in objects.items():
    assert len(obj.data.vertices)==D[name][-1][-1][1]
cloth=objects['Corsetry'].data
v=coords(cloth.vertices)
ranges=D['Corsetry'][-1]
tree=BVHTree.FromObject(objects['Torso'],b.context.evaluated_depsgraph_get())
def part(n):
    st,en,_=ranges[n]
    return v[st:en]

def collar(p):
    x,y,z=p
    t=smooth((z-146.4)/4.7)
    # Top clearance follows the Jali3 neck envelope + 4-5 mm. Keep
    # the base broad over the clavicles. Reduce height by 8 mm.
    x*=1-.20*t
    y=(y-.1)*(1-.20*t)+.1-.29*t
    z-=.80*smooth((z-146.4)/5.8)
    return (x,y,z)
for p in v[:ranges[17][1]]:p[:]=collar(p)
# Seat both welt cords on the actual front/back centerline of the collar.
part(1)[:,1]+=.245
part(2)[:,1]-=.025
def straps(i,cols,width):
    rings=part(i).reshape(-1,cols,3)
    original=rings.mean(1)
    normals=[]
    center=[]
    for j,p in enumerate(original):
        hit,n,f,d=tree.find_nearest(p)
        normals.append(n)
        h=smooth(j/5.0)
        # Preserve the crosspiece under the jewel, then let the tape
        # follow the roundness of the shoulder and of the cup.
        a=.33 if cols==12 else .26
        if cols==12:
            a+=.28*bell(j-8,3.1)
        if j>=len(original)-5:a+=.018*(j-len(original)+5)
        first=V((math.copysign(3.92,original[0][0]),-3.63,147.77))
        anchor=first+V(p)-V(original[0])
        center.append(V(collar(anchor)).lerp(hit+n*a,h))
    for _ in range(2):
        for data in (normals,center):
            data[1:-1]=[(a+2*c+d)*.25 for a,c,d in zip(data,data[1:],data[2:])]
    for j,(p,n) in enumerate(zip(center,normals)):
        along=(center[min(j+1,len(center)-1)]-center[max(j-1,0)]).normalized()
        broad=along.cross(n).normalized()
        up=broad.cross(along)
        for k,q in enumerate(rings[j]):
            a=TAU*k/cols
            q[:]=p+up*.105*cos(a)+broad*width*sin(a)
for i in (27,29):straps(i,12,.525)
for i in (28,30):straps(i,10,.43)
def lift_panel(p):
    x,y,z=map(float,p)
    s=1 if x>=0 else -1
    a=abs(x)
    # Ease the fabric around the seam and turn past the side of
    # the upper panel, including every row of embroidery and piping.
    h=smooth((z-129.9)/3.3)*smooth((a-.02)/1.25)
    d=V((s*(a-6.32),y+7.63,z-131.6)).normalized()
    edge=smooth((a-8.6)/2.9)*smooth((y+10.25)/3.35)
    return V(p)+d*(.128*h)+V((s*.152,0,.065))*(edge*h)
for p in v[ranges[31][0]:ranges[196][1]]:p[:]=lift_panel(p)
# Carry the same skin weight field onto the fitted upper dress and
# ease out before reaching the independent underbust band.
standard=binding.bind_weights
def fit_weights(bind,p):
    if bind!='fit683':return standard(bind,p)
    x,y,z=p
    t=smooth((z-128.3)/4.2)*smooth((abs(x)-6.5)/2.2)
    if t==0:return standard('torso',p)
    hit,n,f,d=tree.find_nearest(p)
    # Vertex weights are computed at the location on the skin, not on
    # the offset hem. Preserve the original transition for hidden seams.
    u=smooth((1.1-d)/.64)
    return binding.mix(standard('torso',p),standard('upper',V(p).lerp(hit,u)),t)
for i in range(27,197):
    a,c,k=ranges[i]
    assert k=='torso'
    ranges[i]=(a,c,'fit683')
binding.bind_weights=fit_weights
assert np.isfinite(v).all()
cloth.vertices.foreach_set('co',v.ravel())
cloth.update()
b.context.view_layer.update()
assert not cloth.validate(verbose=True)
b.ops.wm.save_as_mainfile(filepath=str(work/'D-attachments.blend'))
print("Saved outfit",work,flush=True)


if 'export' in sys.argv:
    binding.out=work
    names=spec['outfit']
    parts=[binding.export(objects,n,names) for n in (body,body+'_NoHair')]
    assert spec['parts'][:2]==parts
    (work/'exports.json').write_text(json.dumps(dict(body_study=True,fit='683',parts=parts,outfit=names),indent=2))


if 'preview' in sys.argv:
    sc=b.context.scene
    for ob in list(sc.objects):
        ob.hide_render=ob.name not in spec['outfit']
    sc.render.engine='CYCLES'
    sc.cycles.samples=5
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=3
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.world=b.data.worlds.new('Preview')
    sc.world.color=(.092,.106,.158)
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    for loc,power,color,size in [
        ((-116,-152,225),460000,(1,.81,.74),100),
        ((118,-90,146),255000,(.72,.78,1),110),
        ((-90,58,170),400000,(.64,.73,1),75),
        ((54,70,202),490000,(1,.57,.38),65)]:
        b.ops.object.light_add(type='AREA',location=loc)
        lamp=b.context.object
        lamp.data.energy=power
        lamp.data.color=color
        lamp.data.size=size
        lamp.rotation_euler=(V((0,0,138))-lamp.location).to_track_quat('-Z','Y').to_euler()
    b.ops.object.camera_add()
    camera=b.context.object
    sc.camera=camera
    camera.data.type='ORTHO'
    camera.data.clip_end=750
    camera.data.ortho_scale=45
    sc.render.resolution_x,sc.render.resolution_y=810,666
    for azimuth in (55,0):
        angle=math.radians(azimuth)
        focus=V((0,-3,135))
        offset=V((200*sin(angle),-200*cos(angle),42))
        camera.location=focus+offset
        camera.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(work/f'Roupa-{azimuth}.png')
        b.ops.render.render(write_still=True)
