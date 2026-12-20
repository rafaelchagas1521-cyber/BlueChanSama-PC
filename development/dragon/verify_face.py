"""Fail closed if a rebuilt face, old eye cap, proxy or wrong shader slips in."""
from pathlib import Path
from collections import Counter
import json, math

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
assert set(links)=={'MI_EyeRefractive1','MI_Nacre'}
assert links['MI_EyeRefractive1']['parent']==eye+'_Cin'
assert links['MI_Nacre']['parent']=='/Game/Art/Character/PC/CH_P_EVE_09/Materials/MI_CH_P_EVE_09_Suit'
assert set(links['MI_EyeRefractive1']['values'])=={
    'IrisHueTint','IrisHueShift','SpecularityIris','SpecularityScelera','ShadowRadius',
    'SecondaryEnvBalance','EyeGlowColor'}
expected={package(p['path']):'pakchunk8244' if p['name'].startswith('EVE_HR') else 'pakchunk8242'
          for p in manifest['parts']}
for name in ['MI_Nacre','T_Nacre_A','T_Nacre_M','T_Nacre_N','T_Clear_M']:
    expected[package('/Game/DragonD/'+name)]='pakchunk8243'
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
        if not path.endswith('/MI_Nacre'):
            assert shared['files'][package(path)]=='pakchunk8241'
        slots.append(path.rsplit('/MI_',1)[1])
    active=Counter()
    for s in read('sections-'+name):
        if slots[s['slot']]=='Nacre':assert s['bones']==['Bip001-Head']
        if name=='EVE_HR_01':assert s['bones']==['Root']
        active[slots[s['slot']]]+=s['triangles']
    assert active.keys()==p['triangles'].keys()
    assert not set(active).intersection(['Opal','Lilac','Moonstone','Portrait','Magenta','Kohl'])
    losses={}
    for mat,count in p['triangles'].items():
        loss=count-active[mat]
        limit=0 if name=='EVE_HR_01' or mat in ('Nacre','Veil') else int(.01*count)
        assert 0<=loss<=limit,(name,mat,loss)
        if loss:losses[mat]=loss
    if name!='EVE_HR_01':assert active['Nacre']==9120
    print(name,'skeleton and slots PASS. Triangle loss by material:',losses)
stage=root/'build/DragonStage/WindowsNoEditor/SB/Content/Paks'
# The unmodified materials from the complete V5 build must still be present.
for ext in ['pak','utoc','ucas']:
    assert (stage/('pakchunk8241-WindowsNoEditor.'+ext)).stat().st_size>100
print('Native face package PASS')
