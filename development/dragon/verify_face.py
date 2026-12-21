"""Fail closed if a rebuilt face, old eye cap, proxy or wrong shader slips in."""
from pathlib import Path
from collections import Counter
import json, math, struct
from PIL import Image

root=Path(__file__).resolve().parents[1]
data=root/'build/face6'
compat=root/'.local'
def read(name,folder=data):
    return json.loads((folder/(name+'.json')).read_text())
def package(name):
    return name.replace('/Game/','SB/Content/')+'.uasset'

manifest=read('exports')
links=read('instances')
compiled=read('cooked-materials')
shared=read('cooked-materials',compat)
files=compiled['files']
eye='/Game/Art/Character/PC/CH_P_EVE_Head/Materials/MI_EyeRefractive1'
names=[p['name'] for p in manifest['parts']]
assert names==['CH_P_EVE_09','CH_P_EVE_09_NoHair','EVE_HR_01']
assert set(links)=={'MI_EyeRefractive1'}
assert links['MI_EyeRefractive1']['parent']==eye+'_Cin'
assert set(links['MI_EyeRefractive1']['values'])=={
    'IrisHueTint','IrisHueShift','IrisBrightness','SpecularityIris','SpecularityScelera','ShadowRadius',
    'SecondaryEnvBalance','EyeGlowColor'}
eye_values=links['MI_EyeRefractive1']['values']
assert eye_values['IrisHueShift']==.84 and 5<eye_values['IrisBrightness']<=6.5
assert eye_values['EyeGlowColor']==[0,0,0,1]
expected={package(p['path']):'pakchunk8244' if p['name'].startswith('EVE_HR') else 'pakchunk8242'
          for p in manifest['parts']}
expected[package(eye)]='pakchunk8243'
assert {k:v for k,v in files.items() if v!='pakchunk8240'}==expected
assert all('/CH_P_EVE_Head/' not in k for k,v in shared['files'].items() if v=='pakchunk8241')
print('No head, skin, lid, eye mesh or iris texture override PASS')
for name,info in links.items():
    inst=compiled['instances'][name]
    parent=inst['Parent']
    assert parent['ObjectPath'].split('.')[0]==info['parent']
    assert parent['ObjectName'].startswith("MaterialInstanceConstant'"),parent
    assert files[package(info['parent'])]=='pakchunk8240'
    assert not inst.get('bHasStaticPermutationResource',False)
    params={p['ParameterInfo']['Name']:p['ParameterValue'] for kind in ('Scalar','Texture','Vector')
            for p in inst.get(kind+'ParameterValues',[])}
    assert params.keys()==info['values'].keys(),(name,params)
    for param,wanted in info['values'].items():
        got=params[param]
        if isinstance(wanted,str):
            assert got['ObjectPath'].split('.')[0]=='/Game/DragonD/'+wanted
        elif isinstance(wanted,list):
            assert math.dist([got[k] for k in 'RGBA'],wanted)<.0001
        else:assert abs(got-wanted)<.0001
    print(name,'parent, parameters and references PASS')

# Check the actual BC1 colour and the UVs read back from the cooked outfit.
# A successful studio render alone would not catch a bad runtime material.
prism=read('prism')
assert prism['format']=='PF_DXT1' and prism['SRGB']
assert (prism['SizeX'],prism['SizeY'])==(512,512)
maps={p['ParameterInfo']['Name']:p['ParameterValue']['ObjectPath'].split('.')[0]
      for p in prism['material']['TextureParameterValues']}
assert maps=={'Basecolor':'/Game/DragonD/T_Prism_A','Baked NormalMap':'/Game/DragonD/T_Prism_N',
              'ORM':'/Game/DragonD/T_Prism_M','Mask':'/Game/DragonD/T_Zero'}
albedo=Image.frombytes('RGBA',(512,512),(data/'prism.bin').read_bytes(),'bcn',1)
print('Shared horn material and crystal maps PASS')

def check_crystal(name,slots):
    uv=(data/('uv-'+name+'.bin')).read_bytes()
    pos=(data/('positions-'+name+'.bin')).read_bytes()
    assert len(uv)*3==len(pos)*2
    sides={-1:[[],[],[],[]],1:[[],[],[],[]]}
    coordinates={-1:Counter(),1:Counter()}
    for sec in read('sections-'+name):
        if slots[sec['slot']]!='Prism':continue
        for n in range(sec['first'],sec['first']+sec['vertices']):
            _,y,z=struct.unpack_from('<fff',pos,n*12)
            u,v=struct.unpack_from('<ff',uv,n*8)
            assert 0<u<1 and 0<v<1
            r,g,b,a=albedo.getpixel((int(512*u),int(512*v)))
            assert a==255 and b>=195 and b>=g and b>r,(name,n,r,g,b)
            band=sum(z<cut for cut in (157.65,156.95,156.05))
            side=1 if y<0 else -1
            sides[side][band].append((r,g,b))
            coordinates[side][u,v]+=1
    # The inverse bind transform tilts the raw Z axis slightly. Check mirror
    # symmetry on UVs before comparing colour progression by height.
    assert coordinates[-1]==coordinates[1]
    for side,bands in sides.items():
        assert sum(map(len,bands))==19*143
        colors=[tuple(round(sum(c)/len(c)) for c in zip(*band)) for band in bands]
        green=[g for r,g,b in colors]
        # Blue stays strong while green rises progressively towards icy cyan.
        assert green[0]<100 and green[-1]>200 and all(
            b-a>12 for a,b in zip(green,green[1:])),(name,side,colors)
        print(name,'cheek',side,'cooked sRGB from top to bottom PASS',colors)

def hierarchy(m):
    return {b['name']:m['bones'][b['parent']]['name'] if b['parent']>=0 else None for b in m['bones']}
for p in manifest['parts']:
    name=p['name']
    old=read(name,compat)
    new=read('export-'+name)
    assert old['path']==new['path'] and old['skeleton']==new['skeleton']
    assert old['skeleton'].split("'")[1].split('.')[0]==p['skeleton']
    assert hierarchy(old)==hierarchy(new)
    slots=[]
    for m in new['materials']:
        assert m.startswith("MaterialInstanceConstant'/Game/DragonD/MI_"),m
        path=m.split("'")[1].split('.')[0]
        assert shared['files'][package(path)]=='pakchunk8241'
        slots.append(path.rsplit('/MI_',1)[1])
    active=Counter()
    for s in read('sections-'+name):
        if name!='EVE_HR_01' and slots[s['slot']]=='Prism':assert s['bones']==['Bip001-Head']
        if name=='EVE_HR_01':assert s['bones']==['Root']
        active[slots[s['slot']]]+=s['triangles']
    assert active.keys()==p['triangles'].keys()
    assert not set(active).intersection(['Opal','Lilac','Moonstone','Portrait','Magenta','Kohl'])
    losses={}
    for mat,count in p['triangles'].items():
        loss=count-active[mat]
        limit=0 if name=='EVE_HR_01' or mat in ('Prism','Veil') else int(.01*count)
        assert 0<=loss<=limit,(name,mat,loss)
        if loss:losses[mat]=loss
    if name=='EVE_HR_01':assert active['Prism']==2880
    else:
        assert active['Prism']==9120
        check_crystal(name,slots)
    print(name,'skeleton and slots PASS. Triangle loss by material:',losses)
stage=root/'build/DragonStage/WindowsNoEditor/SB/Content/Paks'
# The unmodified materials from the complete V5 build must still be present.
for ext in ['pak','utoc','ucas']:
    assert (stage/('pakchunk8241-WindowsNoEditor.'+ext)).stat().st_size>100
print('Native face package PASS')
