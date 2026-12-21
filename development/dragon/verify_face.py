"""Fail closed if a rebuilt face, old eye cap, proxy or wrong shader slips in."""
from pathlib import Path
from collections import Counter
import json, math
from PIL import Image, ImageChops, ImageStat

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
head='/Game/Art/Character/PC/CH_P_EVE_Head/'
brow=head+'Materials/MI_EyeBrow1'
brow_mask=head+'Textures/Tex_P_EVE_eyebrow_O'
assert set(links)=={'MI_EyeRefractive1','MI_EyeBrow1'}
assert links['MI_EyeBrow1']['parent']==head+'Materials/testmaterial_eyebrow'
assert links['MI_EyeBrow1']['values']['Mask']==brow_mask
assert links['MI_EyeRefractive1']['parent']==eye+'_Cin'
assert set(links['MI_EyeRefractive1']['values'])=={
    'IrisHueTint','IrisHueShift','IrisBrightness','SpecularityIris','SpecularityScelera','ShadowRadius',
    'SecondaryEnvBalance','EyeGlowColor','PupilScale'}
eye_values=links['MI_EyeRefractive1']['values']
assert eye_values['IrisHueShift']==.84 and 7<eye_values['IrisBrightness']<=7.3
assert .81<eye_values['PupilScale']<.84
assert eye_values['EyeGlowColor']==[0,0,0,1]
expected={package(p['path']):'pakchunk8244' if p['name'].startswith('EVE_HR') else 'pakchunk8242'
          for p in manifest['parts']}
for asset in [eye,brow]+[head+'Textures/Tex_P_EVE_Head_'+k for k in 'AN']:
    expected[package(asset)]='pakchunk8243'
assert files[package(brow_mask)]=='pakchunk8240'
assert {k:v for k,v in files.items() if v!='pakchunk8240'}==expected
assert all('/CH_P_EVE_Head/' not in k for k,v in shared['files'].items() if v=='pakchunk8241')
print('Only native skin colour, normals, iris and brow parameters in Face PASS')
for name,info in links.items():
    inst=compiled['instances'][name]
    parent=inst['Parent']
    assert parent['ObjectPath'].split('.')[0]==info['parent']
    cls="Material'" if name=='MI_EyeBrow1' else "MaterialInstanceConstant'"
    assert parent['ObjectName'].startswith(cls),parent
    assert files[package(info['parent'])]=='pakchunk8240'
    assert not inst.get('bHasStaticPermutationResource',False)
    params={p['ParameterInfo']['Name']:p['ParameterValue'] for kind in ('Scalar','Texture','Vector')
            for p in inst.get(kind+'ParameterValues',[])}
    assert params.keys()==info['values'].keys(),(name,params)
    for param,wanted in info['values'].items():
        got=params[param]
        if isinstance(wanted,str):
            assert got['ObjectPath'].split('.')[0]==(wanted if wanted.startswith('/Game/') else '/Game/DragonD/'+wanted)
        elif isinstance(wanted,list):
            assert math.dist([got[k] for k in 'RGBA'],wanted)<.0001
        else:assert abs(got-wanted)<.0001
    print(name,'parent, parameters and references PASS')

# Inspect actual cooked mips. Keep native texture sizes, verify BC decoding,
# then compare the colour and both tangent directions to the authoring maps.
def decode(key,size,srgb):
    info=read(key)
    assert info['SRGB']==srgb and (info['SizeX'],info['SizeY'])==(size,size),info
    assert info['format']==('PF_BC7' if srgb else 'PF_BC5'),info
    mode='RGBA' if srgb else 'RGB'
    cooked=Image.frombytes(mode,(size,size),(data/(key+'.bin')).read_bytes(),'bcn',7 if srgb else 5)
    with Image.open(data/'surfaces'/(key+'.tga')) as src:
        assert src.size==cooked.size
        for k in ('RGB' if srgb else 'RG'):
            diff=ImageChops.difference(src.getchannel(k),cooked.getchannel(k))
            rms=ImageStat.Stat(diff).rms[0]
            assert rms<3.0,(key,k,rms)
            print(key,k,'RMS error',round(rms,3))
        if srgb:
            # BC7 may share the endpoint low bit among RGBA components.
            assert src.getchannel('A').getextrema()==(255,255)
            assert cooked.getchannel('A').getextrema()[0]>=254
    return cooked

def skin_checks(albedo,normal,anchors):
    assert len(anchors)==5434
    for side in range(2):
        bands=[]
        for plate in range(19):
            start=(19*side+plate)*143
            samples=anchors[start:start+143]
            mid=samples[71]
            assert (mid['u']<1024)==(side==0)
            rgb=albedo.getpixel((int(mid['u']),int(mid['v'])))[:3]
            assert rgb[2]>rgb[0]+12 and rgb[2]>rgb[1]+4 and min(rgb)>40,(side,plate,rgb)
            bands.append(rgb)
            for pose in ('rest','smile'):
                points=[a[pose] for a in samples]
                assert all(math.isfinite(v) for p in points for v in p)
                assert math.dist(points[5],points[-6])>.22
                assert math.dist(points[66],points[76])>.10
            assert math.dist(mid['rest'],mid['smile'])>.05
        assert sum(c[1] for c in bands[:4])>sum(c[1] for c in bands[-4:])+120,bands
        print('Side',side,'19 blue scale centres, pearl gradient, neutral and smile anchors PASS')
    for x in [-75,-35,0,35,75]:
        for y in [1209,1332]:
            r,g,b,_=albedo.getpixel((1024+x,y))
            assert 85<g<159 and b>g+23 and abs(r-b)<28,(x,y,r,g,b)
    for x in [1015,1024,1033]:
        r,g,b,_=albedo.getpixel((x,1001))
        assert 182<r<233 and r>g>b and 130<b<170,(x,r,g,b)
        assert albedo.getpixel((x,1268))[1]<albedo.getpixel((x,1332))[1]-35
    for u in [610,1438]:
        for k in 'RG':
            low,high=normal.getchannel(k).crop((2*u-70,1730,2*u+70,1950)).getextrema()
            assert low<118 and high>137 and low>25 and high<232,(u,k,low,high)
    print('Mauve lips, nose tones and cheek normal variation PASS')

skin_checks(decode('Tex_P_EVE_Head_A',2048,True),decode('Tex_P_EVE_Head_N',4096,False),read('uv-fit'))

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
        if name=='EVE_HR_01':assert s['bones']==['Root']
        active[slots[s['slot']]]+=s['triangles']
    assert active.keys()==p['triangles'].keys()
    assert not set(active).intersection(['Opal','Lilac','Moonstone','Portrait','Magenta','Kohl'])
    losses={}
    for mat,count in p['triangles'].items():
        loss=count-active[mat]
        limit=0 if name=='EVE_HR_01' or mat=='Veil' else int(.01*count)
        assert 0<=loss<=limit,(name,mat,loss)
        if loss:losses[mat]=loss
    if name=='EVE_HR_01':assert active['Prism']==2880
    else:
        assert 'CheekScale' not in active and 'Prism' not in active
    print(name,'skeleton and slots PASS. Triangle loss by material:',losses)
stage=root/'build/DragonStage/WindowsNoEditor/SB/Content/Paks'
# The unmodified materials from the complete V5 build must still be present.
for ext in ['pak','utoc','ucas']:
    assert (stage/('pakchunk8241-WindowsNoEditor.'+ext)).stat().st_size>100
print('Native face package PASS')
