"""Stress the cooked D hair with synthetic poses. No game simulation here."""
from pathlib import Path
from math import radians, sin, tau
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
import sys, json
import bpy as b
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from landmarks import root, skeleton
locks='--flux688' in sys.argv
arc=locks or '--flux687' in sys.argv
drape=arc or '--flux686' in sys.argv
hip=drape or '--flux685' in sys.argv
sides=hip or '--flux684' in sys.argv
waist=sides or '--flux683' in sys.argv
flux='--flux682' in sys.argv or waist
a2='--a2' in sys.argv or flux
out=root/('build/A268' if a2 else 'build/Noble67')
rig='EVE_HR_Nier_03' if a2 else 'EVE_HR_Nikke_02'
if flux:
    out=root/('build/Flux688' if locks else 'build/Flux687' if arc else 'build/Flux686' if drape else 'build/Flux685' if hip else 'build/Flux684' if sides else 'build/Flux683' if waist else 'build/Flux682')
    rig='EVE_HR_Nikke_02'
source='EVE_HR_Nier_03' if flux else rig
def read(name):return json.loads((out/(name+'.json')).read_text())
spec=read('exports')
meta=read('export-'+rig)
driver=read('rig')
bones,rest,_=skeleton(source,out)
cooked,pose,_=skeleton('export-'+rig,out)
assert len(bones)==len(cooked)==(144 if a2 else 225)
assert all((a['name'],a['parent'])==(c['name'],c['parent']) for a,c in zip(bones,cooked))
err=float(np.abs(np.array(rest)-np.array(pose)).max())
print('Bind error',err)
assert err<.002
assert meta['skeleton']==read(source)['skeleton']
part=spec['parts'][0]
files=read('cooked-materials')['files']
flow=spec.get('motion_reference')=='A2'
expected={part['path'].replace('/Game/','SB/Content/')+'.uasset'}
if flow or flux:
    assert (flux or not a2) and rig=='EVE_HR_Nikke_02' and 'DLC_2/' in part['path']
    expected.update('SB/Content/DragonD/'+n+'.uasset' for n in ('MI_NobleAuricle','T_NobleAuricle_A','T_NobleAuricle_N'))
    ear=read('cooked-materials')['instances']['MI_NobleAuricle']
    assert ear['Parent']['ObjectName'].startswith("MaterialInstanceConstant'")
    assert ear['Parent']['ObjectPath'].split('.')[0]=='/Game/Art/Character/PC/CH_P_EVE_09/Materials/MI_P_EVE_09_Skin'
    maps={p['ParameterInfo']['Name']:p['ParameterValue']['ObjectPath'].split('.')[0] for p in ear['TextureParameterValues']}
    assert maps=={k:'/Game/DragonD/'+v for k,v in {'BaseColor':'T_NobleAuricle_A','BaseNormal':'T_NobleAuricle_N','ORSS Mask':'T_Skin_M','NC_E Mask':'T_Zero'}.items()}
    for suffix,fmt,srgb in [('A','PF_BC7',True),('N','PF_BC5',False)]:
        name='T_NobleAuricle_'+suffix
        m=read(name)
        assert (m['SizeX'],m['SizeY'],m['format'],m['SRGB'])==(1024,1024,fmt,srgb),m
        assert (out/(name+'.bin')).stat().st_size==1024*1024
cloth_slots=('DLayer0','DLayer1','DLayer2','DFringe')
if flux:
    assert read('layers')['ok']
    for mat in cloth_slots:
        expected.add('SB/Content/DragonD/MI_'+mat+'.uasset')
        mi=read('cooked-materials')['instances']['MI_'+mat]
        assert mi['Parent']['ObjectName']=="MaterialInstanceConstant'MI_CH_EVE_HR_A2'"
        assert not mi.get('TextureParameterValues')
        colors={v['ParameterInfo']['Name']:v['ParameterValue'] for v in mi['VectorParameterValues']}
        for key in ('RootColor','TipColor','DyeColor'):
            c=colors[key]
            assert c['B']>c['R']>c['G']>0 and c['B']<.21
        if waist:
            scalars={v['ParameterInfo']['Name']:v['ParameterValue'] for v in mi['ScalarParameterValues']}
            wanted=dict(Scatter=.094,DyeScatter=.094,Roughness=.45,DyeRoughness=.45,
                        Specular=.395,RandomValueVariation=.24,Brightness=.235,MipBias=-.72)
            if hip:
                wanted.update(Roughness=.46,DyeRoughness=.46,Specular=.366,RandomValueVariation=.14)
                if mat==cloth_slots[0]:palette=colors
                assert palette==colors,mat
            for k,v in wanted.items():
                assert abs(scalars[k]-v)<1e-5,(mat,k,scalars.get(k))
            assert colors['RootColor']['B']<.03 and colors['DyeColor']['B']<.04
    for suffix in ('A','N'):
        assert (out/f'T_NobleAuricle_{suffix}.bin').read_bytes()==(root/'build/Motion65/face6'/f'T_BaseAuricle_{suffix}.bin').read_bytes()
assert {f for f,c in files.items() if c==('pakchunk8246' if a2 and not flux else 'pakchunk8245')}==expected,files
shared=json.loads((root/'.local/cooked-materials.json').read_text())['files']
hair=json.loads((root/'build/face6/cooked-materials.json').read_text())['files']
for material in part['triangles']:
    asset=f'SB/Content/DragonD/MI_{material}.uasset'
    if flux and material in cloth_slots:continue
    if (flow or flux) and material=='Auricle':continue
    if material in ('Ink','IrisSilk'):assert hair[asset]=='pakchunk8244'
    else:assert shared[asset]=='pakchunk8241'
space=Matrix(spec['hair_space']).inverted()
flip=Matrix.Diagonal((1,-1,1,1))
pivots=[space@flip@m.translation for m in pose]
pos=np.fromfile(out/('positions-'+rig+'.bin'),'<f4').reshape(-1,3)
xyz=(pos*[1,-1,1])@np.array(space.to_3x3()).T+np.array(space.translation)
indices=np.fromfile(out/('indices-'+rig+'.bin'),'<u4').reshape(-1,3)
uv=np.fromfile(out/('uv-'+rig+'.bin'),'<f4').reshape(-1,2)
skin=np.fromfile(out/'weights.bin','u1').reshape(-1,4,2)
assert len(xyz)==len(skin)==len(uv) and np.isfinite(uv).all() and 0<=uv.min()<=uv.max()<=1
joint=skin[:,:,0]
weights=skin[:,:,1]/255
assert np.allclose(weights.sum(axis=1),1.) and joint.max()<len(bones)
names=[n['name'] for n in bones]
assert names[0]=='Root'
prefix="Ab-Long-" if a2 else "Ab_LongHair"
long=np.array([n.startswith(prefix) for n in names])
rear=(weights*long[joint]).sum(axis=1)
fixed=(weights*(joint==0)).sum(axis=1)
z=xyz[:,2]
used={names[i] for i in np.unique(joint) if i}
assert {n[:-2]+'01' for n in used if n.startswith(prefix)}==set(driver['chains']+driver.get('branches',[]))
assert all(n[:-2]+'01' in driver['drivers']+driver.get('branches',[]) for n in used)
print('Range',xyz.min(axis=0),xyz.max(axis=0),'rear',np.count_nonzero(rear),'rigid below shoulders',np.count_nonzero((z<130)&(rear==0)))
front=(fixed<1)&(rear==0)
print('Front',np.count_nonzero(front),xyz[front].min(axis=0),xyz[front].max(axis=0))
if hip:
    # Only the long simulated ribbons extend this low. The native chains
    # contribute throughout, the second driver is the cooked cloth.
    low=z<130
    t=np.clip((150-z[low])/49,0,1)
    expected=1-.79*t*t*(3-2*t)
    # The three moving entries and Root use 8-bit weights. UE can
    # drop 1/255 or 2/255 influences when importing the FBX. Bound
    # the loss by the actual number of absent entries on each vertex.
    missing=3-((joint[low]>0)&(weights[low]>0)).sum(axis=1)
    error=(rear[low]-expected)*255
    assert (missing>=0).all() and (error<=.501).all()
    assert (error>=-.501-2*missing).all()
    assert np.allclose(rear[low]+fixed[low],1.)
else:
    assert np.all(rear[z<130]>.999)
if hip:
    if locks:
        # Check the cheek release separately. Only the long side locks
        # can be completely free of Root, below the upper jaw.
        jaw=(weights*np.array([n.startswith('Ab-Side-') for n in names])[joint]).sum(axis=1)
        assert np.all(fixed[front&(jaw==0)]>.07)
        assert np.all(fixed[front&(z>157)]>.07)
        assert np.all(jaw[(jaw>0)&(z<153.8)]>.99) and np.count_nonzero(jaw>.99)>500
    else:
        assert np.min(fixed[front])>.07
    assert np.quantile(fixed[front],.1)<.32
    print('Front moving weight range',np.quantile(1-fixed[front],[.1,.5,.9,1]))
else:assert np.all(fixed[front]>.6)
back_tri=[]
front_tri=[]
ears=[]
slots={}
sheets=np.zeros(len(z),dtype=bool)
for sec in read('sections-'+rig):
    path=meta['materials'][sec['slot']]
    key=path.split('.')[-1].rstrip("'")[3:]
    assert path==f"MaterialInstanceConstant'/Game/DragonD/MI_{key}.MI_{key}'"
    if flow or flux:
        assert key!='Auricle'
        if key=='NobleAuricle':key='Auricle'
    start=sec['index']//3
    tri=indices[start:start+sec['triangles']]
    slots[key]=slots.get(key,0)+len(tri)
    if key in ('Auricle','Porcelain'):ears.extend(tri.tolist())
    if flux and key.startswith('DLayer'):
        sheets[tri]=True
        assert uv[tri,0].min()>=.42 and uv[tri,0].max()<=.8
    if key not in ('Ink','IrisSilk')+cloth_slots:
        assert np.all(fixed[tri]==1),key
    else:
        back_tri.extend(tri[(rear[tri]>0).any(axis=1)].tolist())
        front_tri.extend(tri[front[tri].any(axis=1)].tolist())
assert slots==part['triangles'] and len(slots)==(11 if hip else 13 if flux else 9)
assert ears and front_tri and back_tri
ear=BVHTree.FromPolygons(xyz.tolist(),ears,all_triangles=True)
if sides and '--oldbody' not in sys.argv:
    import check_coverage684
    check_coverage684.check(out,xyz,indices,ear)
# Compare the long layers using the same reference samples even when
# additional short side locks move with the back. Collision, run impulse,
# edge stretch and clearance tests still cover both sets of ribbons.
falling=(rear>0)
if waist:
    short=falling&~sheets
    # These original shoulder locks begin above 132 cm. Their tips
    # receive a controlled offset of at most 9 mm at the transition.
    assert short.sum()>5000 and z[short].min()>=132-.9
    assert np.median(rear[short&(z<145)])>.9
    print('Short moving side vertices',short.sum())
    falling=falling&sheets
scene=root/'build/history/v6.7-preserved/face' if '--oldbody' in sys.argv else out
if waist:
    if sides:scene=root/('build/Outfit683' if '--oldbody' in sys.argv else 'build/Outfit684')
    else:scene=root/('build/face6' if '--oldbody' in sys.argv else 'build/Outfit683')
    # A2's lower pivots are close to the waistband. No vertex should
    # have to sweep through empty space far beyond the final joint.
    if hip:
        edge=np.quantile(abs(xyz[sheets&(abs(z-88)<3),0]),.9)
        waist_span=np.quantile(abs(xyz[sheets&(abs(z-120)<3),0]),.9)
        print('Hem / waist half span (P90)',edge,waist_span)
        assert 65<z.min()<76
        if arc:
            # The tail turns toward +X. Check the curtain itself separately
            # from its offset, which used to inflate abs(X) as a width.
            band=xyz[sheets&(abs(z-95)<3),0]
            span=np.ptp(np.percentile(band,[5,95]))
            assert 9<span<16 and -18<np.median(band)<-12 and band.max()<-6
            assert 18<edge<24
        elif drape:
            assert .98*waist_span<edge<1.12*waist_span and edge<19
        else:
            assert edge>1.18*waist_span and edge<26
        assert (sheets&(z<83)).sum()>320
    else:assert 100<z.min()<107
    assert 15<np.quantile(abs(xyz[(z>115)&(z<126),0]),.9)<19.5
    for h in (150,140,130,120,110):
        row=falling&(abs(z-h)<1.25)
        median=float(np.median(xyz[row,1]))
        native=next(s['backMedian'] for s in driver['fall'] if s['z']==h)
        if hip and h==110:assert 16<median<21,(h,median,native)  # begins wrapping over the tail
        else:assert abs(median-native)<4,(h,median,native)
        print('Back at',h,'cm',round(median,2),'reference',round(native,2))
b.ops.wm.open_mainfile(filepath=str(scene/'D-attachments.blend'))
graph=b.context.evaluated_depsgraph_get()
targets={n:BVHTree.FromObject(b.data.objects[n],graph) for n in spec['outfit']}
targets['ears']=ear
edges=np.array(back_tri,dtype=np.int32)
i=edges.reshape(-1)
j=edges[:,[1,2,0]].reshape(-1)
def lengths(v):return np.linalg.norm(v[i]-v[j],axis=1)
valid=lengths(xyz)>.05
i,j=i[valid],j[valid]
length=lengths(xyz)
bands=[(rear>0)&(z>=140)&(z<150),(rear>0)&(z>=104)&(z<119),(rear>0)&(z<89)]
if waist:bands[1:]=[(rear>0)&(z>=117)&(z<130),(rear>0)&(z<111)]
if hip:bands[-1]=(rear>0)&(z<91)
src=np.column_stack([xyz,np.ones(len(z))])
def test(axis,degrees,frame=None,run=False):
    mats=[]
    for k,node in enumerate(bones):
        parent=node['parent']
        if parent<0:
            mats.append(Matrix.Identity(4))
            continue
        p=pivots[k]
        angle=0
        if long[k]:
            # Stagger the bends across the width and down the chains.
            depth=int(names[k][-2:])
            if names[k].startswith('Ab-Long-R-BB-'):depth+=5
            if names[k].startswith('Ab-Long-Bk-BB-'):depth+=6
            offset=pivots[names.index(names[k][:-2]+'01')].x
            angle=degrees*(.89+.21*sin(offset*.29+depth*.38))
            if run:
                # An impulse on the first pivot, with successive joints
                # counter-rotating as the distal hair catches up.
                angle*=(1,-.40,-.19,-.10,-.09,-.08,-.04,.01,.08,.11,.03,0,0,0)[depth-1]
            if frame is not None:
                # Preview a traveling turn. These are author-defined angles,
                # not the integration parameters of the in-game solver.
                angle*=sin(frame*tau/60-depth*.125+offset*.037)
        elif names[k] in used:
            angle=0 if degrees==0 else (3 if degrees>0 else -3)
            if frame is not None:angle=1.4*sin(frame*tau/60)
        turn=Matrix.Rotation(radians(angle),4,axis)
        mats.append(mats[parent]@Matrix.Translation(p)@turn@Matrix.Translation(-p))
    m=np.asarray(mats)[:,:3,:]
    bent=np.zeros_like(xyz)
    for k in range(4):
        bent+=np.einsum('ijk,ik->ij',m[joint[:,k]],src)*weights[:,k,None]
    delta=np.linalg.norm(bent-xyz,axis=1)
    assert np.isfinite(bent).all() and delta[fixed==1].max()<1e-6
    mm=[round(float(np.median(delta[band]))*10,2) for band in bands]
    stretch=np.percentile(lengths(bent)/length,[.1,99.9,100]).round(4).tolist()
    verts=bent.tolist()
    back=BVHTree.FromPolygons(verts,back_tri,all_triangles=True)
    hits={n:len(h) for n,t in targets.items() if (h:=back.overlap(t))}
    fringe=BVHTree.FromPolygons(verts,front_tri,all_triangles=True)
    if fringe.overlap(ear):hits['front-ear']=len(fringe.overlap(ear))
    for sign in (-1,1):
        for x in (1.81,2.1,2.65,3.18,3.45,3.87,4.12):
            for h in (158.97,159.24,159.63):
                if fringe.ray_cast((sign*x,-8.12,h),(0,-1,0))[0] is not None:hits['eyes']=1
    print(axis,degrees,'mm',mm,'stretch',stretch,'contact',hits,flush=True)
    if frame is not None:
        assert not hits and stretch[0]>.85 and stretch[1]<1.15
        if '--record' in sys.argv:np.save(out/'sequence'/f'{frame:03}.npy',bent.astype('<f4'))
        return dict(frame=frame,median_mm=mm,edge_ratio=stretch,contacts=hits)
    if run:
        # Check for a shelf across the nape where Root used to end abruptly.
        lift=[]
        for h in range(134,157,2):
            row=(np.abs(z-h)<1.25)&(rear>0)
            assert row.sum()>50
            lift.append(round(float(np.median((bent[row,2]-z[row])))*10,2))
        peak=max(abs(a-b) for a,b in zip(lift,lift[1:]))
        print('Sprint impulse',degrees,'nape lift (mm)',lift,'max step',peak,flush=True)
        assert not hits and peak<.37*degrees and stretch[1]<1.20
        np.save(out/f'sprint-{degrees}.npy',bent.astype('<f4'))
        return dict(angle=degrees,nape_mm=lift,peak_step_mm=peak,edge_ratio=stretch,contacts=hits)
    if axis=='Y':np.save(out/('pose-'+str(degrees)+'.npy'),bent.astype('<f4'))
    if not degrees:assert delta.max()<.0001
    elif axis in 'XY':assert 0<mm[0]<mm[1]<mm[2]
    return dict(axis=axis,angle=degrees,median_mm=mm,edge_ratio=stretch,contacts=hits)

poses=[test('Y',0)]
for axis,angle in [('Y',1.5),('X',.68),('Z',1.05)]:
    for direction in (-1,1):poses.append(test(axis,direction*angle))
sprint=[test('X',angle,run=True) for angle in (30,42)]
nape=[round(float(np.mean(fixed[falling&(np.abs(z-h)<1)])),4) for h in (156,150,144,138,130)]
print('Head influence at 156,150,144,138,130 cm',nape)
if flow:
    assert .55<nape[0]<.8 and .23<nape[1]<.45 and .05<nape[2]<.18 and nape[4]<.01
    assert all(a>b for a,b in zip(nape,nape[1:]))
elif hip:
    # The scalp releases into the A2 chains at the same heights. Below
    # that point compensate for rotation progressively on the NvCloth
    # guides only. Verify this extra term even where the two ramps meet.
    assert .14<nape[0]<.4 and .02<nape[1]<.17 and nape[0]>nape[1]>nape[2]
    for h in (144,138,130):
        section=falling&(np.abs(z-h)<1)
        t=np.clip((150-z[section])/49,0.,1.)
        expected=.79*t*t*(3-2*t)
        extra=fixed[section]-expected
        assert extra.min()>-.003 and extra.max()<(.04 if h==144 else .021)
elif flux:
    assert .14<nape[0]<.4 and .02<nape[1]<.17 and nape[2]<.05 and max(nape[3:])<.01
    assert nape[0]>nape[1]>nape[2]>=nape[3]>=nape[4]
elif a2:
    assert .29<nape[0]<.58 and .09<nape[1]<.36 and nape[2]<.12 and max(nape[3:])<.01
    assert nape[0]>nape[1]>nape[2]>=nape[3]>=nape[4]
else:
    assert .76<nape[0]<.98 and .42<nape[1]<.78 and .15<nape[2]<.44 and nape[4]<.01
    assert all(a>b for a,b in zip(nape,nape[1:]))
report_path=out/('check-original.json' if '--oldbody' in sys.argv else 'check.json')
report=dict(flux=flux,flow=flow,sprint=sprint,nape=nape,vertices=len(z),triangles=len(indices),bind_error=err,chains=len(driver['chains']),branches=len(driver.get('branches',[])),
            rear_vertices=int(np.count_nonzero(rear)),front_vertices=int(front.sum()),
            cards=sum(spec['rear_cards'].values()),poses=poses)
report_path.write_text(json.dumps(report,indent=2))
assert all(not p['contacts'] and .85<p['edge_ratio'][0] and p['edge_ratio'][1]<1.15 for p in poses)
print(rig,'hair, rest and six artificial stress poses PASS')

if '--sequence' in sys.argv:
    (out/'sequence').mkdir(exist_ok=True)
    report['cycle']=[test('Y',1.5,frame) for frame in range(60)]
    report_path.write_text(json.dumps(report,indent=2))
    print('60 controlled bends PASS')
