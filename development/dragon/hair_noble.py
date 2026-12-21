"""Fit D's hair cards to the selected salon slot without replacing its driver."""
import sys,json
from pathlib import Path
from collections import Counter
from bisect import bisect_right
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import *
import binding

base=root/'build/face6'
a2='--a2' in sys.argv
out=root/('build/A268' if a2 else 'build/Noble67')
rig='EVE_HR_Nier_03' if a2 else 'EVE_HR_Nikke_02'
spec=json.loads((base/'exports.json').read_text())
driver=json.loads((out/'rig.json').read_text())
b.ops.wm.open_mainfile(filepath=str(base/'D-attachments.blend'))
objects={n:b.data.objects[n] for n in spec['hair']}
for name,ob in objects.items():
    D[name]=([],[],[],[],[(0,len(ob.data.vertices),'head')])
mesh=objects['Hair'].data
mobile={v for p in mesh.polygons if mesh.materials[p.material_index].name in ('Ink','IrisSilk') for v in p.vertices}
nodes,world,_=skeleton(rig,out)
flip=Matrix.Diagonal((1,-1,1,1))
space=flip@world[0]@skeleton('EVE_HR_01')[1][0].inverted()@flip@Matrix(spec['hair_space'])
pivots={bone['name']:space.inverted()@flip@m.translation for bone,m in zip(nodes,world)}
assert max(abs(pivots['Root'][j]-v) for j,v in enumerate([0,0,151.77]))<.06
chains={}
for start in driver['drivers']+driver.get('branches',[]):
    if not start.endswith(('_01','-01')):continue
    key=start[:-2]
    chain=[]
    while (joint:=key+f'{len(chain)+1:02}') in pivots:chain.append(joint)
    chains[key]=chain

# Assign the entire width of each ribbon to the same pair of long chains.
# A per-vertex nearest-joint assignment makes wide cards split when turning.
parent=list(range(len(mesh.vertices)))
def find(i):
    while i!=parent[i]:
        parent[i]=parent[parent[i]]
        i=parent[i]
    return i
for e in mesh.edges:
    i,j=e.vertices
    parent[find(j)]=find(i)
islands=defaultdict(list)
for v in sorted(mobile):islands[find(v)].append(v)
posterior={}
order=['Ab_LongHair_'+s+'_' for s in ('R_A','R_B','R_C','B','C','A','L_C','L_B','L_A')]+['Ab_LongHairEx_C_']
marks=[-29,-22,-14,-6,0,6,14,22,28,34]
if a2:
    # Each fork starts part way down its parent, not at the scalp.
    for branch in driver['branches']:
        stem=branch[:-2]
        parent_bone=nodes[next(i for i,n in enumerate(nodes) if n['name']==branch)]['parent']
        link=nodes[parent_bone]['name']
        chains[stem]=chains[link[:-2]][:int(link[-2:])]+chains[stem]
    order=[p['chain'][:-2] for p in driver['lanes']]
    marks=[1.78*p['x'] for p in driver['lanes']]
    assert len(order)==8 and all(len(chains[key])==10 for key in order)
assert set(k+'01' for k in order)==set(driver['chains']+driver.get('branches',[]))
def pair(x):
    j=min(len(marks)-2,max(0,bisect_right(marks,x)-1))
    u=smooth((x-marks[j])/(marks[j+1]-marks[j]))
    return j,u
def clearance(x,y,z):
    # Round the inner layer over the collar, shoulders and tail, retaining
    # some air between cards even where the envelope is tightest.
    collar=3.85*smooth((160-z)/7)*smooth((z-125)/20)
    collar*=1-.85*smooth((abs(x)-4)/4)
    shoulder=4.65*smooth((155-z)/14)*smooth((z-114)/17)
    shoulder*=smooth((abs(x)-4)/5)
    y+=collar+shoulder
    # The tail curls away from the body at hip height. Leave space for
    # its base in the centre and for the lateral swing below the skirt.
    u=smooth((116-z)/43)
    ridge=23+26*u+2.5*smooth((84-z)/13)-4*smooth((abs(x)-21)/15)
    layer=smooth((121-z)/17)
    if layer>0:
        d=ridge-y
        y+=layer*.38*(d+(d*d+12)**.5)
    return y

counts=Counter()
for group in islands.values():
    points=[mesh.vertices[i].co.copy() for i in group]
    low=min(p.z for p in points)
    if low>=132:continue
    band=[p for p in points if 104<p.z<126]
    if not band:band=sorted(points,key=lambda p:p.z)[:max(2,len(points)//5)]
    if sum(p.y for p in band)/len(band)<0:continue
    x=sum(p.x for p in band)/len(band)
    # Keep the layers of a lock coherent, but avoid coupling adjacent
    # locks to the same lateral pair in exactly the same proportion.
    depth=sum(p.y for p in band)/len(band)
    flow=sin(x*.52+depth*.27+low*.081)
    j,u=pair(x+1.42*flow)
    counts[order[j+(u>.5)]]+=1
    for i,p in zip(group,points):
        posterior[i]=(j,u,flow)
        # Let the shoulders clear the first bend, then match the greater
        # backward sweep of this rig. Only the ends gather toward the centre.
        t=smooth((152-p.z)/72)
        s=smooth((112-p.z)/53)
        p.y+=2.8*smooth((155-p.z)/20)+14.6*t+1.4*s
        p.x*=1-.047*t-.32*s
        p.y=clearance(*p)
        if a2:
            # The shorter rig swings the inner layer toward the tail.
            p.y+=2.4*smooth((112-p.z)/17)*smooth((p.z-63)/17)*smooth((23-abs(p.x))/10)*smooth((56-p.y)/12)
        # Compress the rear outline gently, leaving the underlayer clear.
        p.y-=(1.15+1.12*smooth((151-p.z)/10))*smooth((158-p.z)/10)*smooth((p.z-122)/13)*smooth((p.y-11)/9)
        p.y+=flow*.74*smooth((121-p.z)/30)*smooth((p.z-75)/16)
        mesh.vertices[i].co=p
# On a quarter turn the two outer wisps can graze the upper lid even if
# the extreme poses are clear. Feather their tips away from the eye.
for i in mobile:
    if i in posterior:continue
    p=mesh.vertices[i].co
    eye=smooth((-p.y-8.1)/.73)*smooth((abs(p.x)-3.25)/.82)*smooth((5.48-abs(p.x))/.9)
    tip=eye*smooth((163-p.z)/3)*smooth((p.z-157.1)/1.75)
    p.z+=.49*tip
    p.x+=(.19 if p.x>=0 else -.19)*tip
mesh.update()
print('Rear cards',len(posterior),dict(counts),flush=True)
assert len(posterior)>100000 and len(counts)==len(order)

def follow(result,key,z,factor):
    if factor<=.002:return
    chain=chains[key]
    k=0
    while k+1<len(chain) and z<pivots[chain[k+1]].z:k+=1
    lo=chain[k]
    if k==len(chain)-1 or z>=pivots[lo].z:
        result[lo]+=factor
    else:
        hi=chain[k+1]
        f=(pivots[lo].z-z)/(pivots[lo].z-pivots[hi].z)
        result[lo]+=factor*(1-f)
        result[hi]+=factor*f

# Sample the long-hair motion profile in centimetres. The native fringe
# uses other drivers and is excluded from the rear measurement.
fall={int(row['z']):row for row in driver['fall']}
assert all(fall[z]['count']>80 for z in range(102 if a2 else 70,163,2))
def depth_sample(z):
    z=max(min(fall),min(z,max(fall)-.001))
    k=int(z//2)*2
    a,b=fall[k],fall[k+2]
    f=(z-k)*.5
    return ((1-f)*a['mobile']+f*b['mobile'],(1-f)*a['joint']+f*b['joint'])

def cascade(result,j,u,x,z,flow):
    # At a given height the side locks leave the scalp slightly earlier
    # than those in the middle. Stagger the handoff between whole ribbons.
    lift=1.55-3.12*smooth((abs(x)-2.6)/8.5)
    if a2:
        # Use the A2 root release in world units but extend the ten-joint
        # fall from its shorter locks down to the ends of D's long cards.
        h=z+.62*(lift+flow)
        # Smooth the samples where short layers leave the average.
        w=sum(depth_sample(h+shift)[0] for shift in (-4,-2,0,2,4))/5
        w+=(1-w)*smooth((155-h)/16)
        # Pin the crown above the first pivots. Very small influences
        # near the parting disappear on import, creating tiny ridges.
        w*=smooth((165-z)/6.5)
        level=depth_sample(100+(z-60)*66/106)[1]
    else:
        w,level=depth_sample(z+(lift+.52*flow)*smooth((z-126)/15))
        w+=(1-w)*smooth((136-z)/6)
    if w<.003:
        result['Root']=1.
        return
    result['Root']=1-w
    # Let outer layers pick up the next bend at slightly different lengths.
    # Follow the actual chain spacing near the tips rather than driving all
    # ends from one height and one central joint.
    level+=.20*flow*smooth((149-z)/43)
    level=max(1.,min(len(chains[order[j]])-.001,level))
    k=int(level)-1
    v=level-1-k
    # Split the (lateral, vertical) cell along its diagonal while a head
    # weight is present. Preserve both means with only three moving bones.
    # Once clear of the neck, ease into ordinary bilinear interpolation.
    diag=min(u,v)
    t=diag+(u*v-diag)*smooth((130-z)/12)
    left,right=chains[order[j]],chains[order[j+1]]
    for ids,baseW,tipW in ((left,1-u-v+t,v-t),(right,u-t,t)):
        result[ids[k]]+=w*baseW
        result[ids[k+1]]+=w*tipW

def bind(i,p):
    if i not in mobile:return {'Root':1.}
    x,y,z=p
    a=abs(x)
    result=defaultdict(float)
    if i in posterior:
        j,u,flow=posterior[i]
        cascade(result,j,u,x,z,flow)
    elif y< -3.57 and z<168.2:
        side='L' if x>=0 else 'R'
        bangs=.255*smooth((168.2-z)/5)*smooth((z-156.8)/2.6)*smooth((-y-5.6)/2.6)
        bangs*=smooth((6.45-a)/1.58)
        temple=.31*smooth((161.2-z)/5.38)*smooth((-y-3.57)/1.83)
        temple*=smooth((a-4.41)/1.64)*smooth((9.4-a)/2)*smooth((z-138.1)/6.4)
        if a2:
            brow='D' if x<-.75 else 'A' if x<1.4 else 'B' if x<2.65 else 'C'
            follow(result,'Ab-Front-'+brow+'-',z,.60*bangs)
            follow(result,'Ab-Side-'+side+'-A-',z,.78*temple)
        else:
            inner=smooth((a-.65)/1.02)
            outer=smooth((a-1.9)/1.58)
            follow(result,'Ab_Fr_Hair_',z,bangs*(1-inner))
            follow(result,'Ab_Fr_Hair_'+side+'_Ex_',z,bangs*inner*(1-outer))
            follow(result,'Ab_Fr_Hair_'+side+'_',z,bangs*outer)
            follow(result,'Ab_Hair_Side_'+side+'_B_',z,temple)
        # Keep a fixed root contribution even at the fringe/temple border.
        result=dict(sorted(result.items(),key=lambda kv:-kv[1])[:3])
        result['Root']=1-sum(result.values())
    else:return {'Root':1.}
    if a2 and i in posterior:
        # Make the packed sum exact, including the pinned scalp. Give
        # the rounding residual to the largest moving influence.
        result={key:round(255*value) for key,value in result.items()}
        moving=[key for key in result if key!='Root']
        if moving:result[max(moving,key=result.get)]+=255-sum(result.values())
        result={key:value/255 for key,value in result.items()}
    keep={k:v for k,v in result.items() if v>.002}
    assert 0<len(keep)<=4 and abs(sum(keep.values())-1)<.01,(i,p,keep)
    return keep

b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'D-attachments.blend'))
binding.out=out
part=binding.export(objects,rig,spec['hair'],hair_space=space,hair_weights=bind,rig_dir=out)
assert part['triangles']==spec['parts'][2]['triangles']
spec.update(parts=[part],hair_space=[list(row) for row in space],rear_cards=dict(counts))
(out/'exports.json').write_text(json.dumps(spec,indent=2))
(out/'pivots.json').write_text(json.dumps({k:list(v) for k,v in pivots.items()}))
