from pathlib import Path
import math,json
folder=Path(__file__).resolve().parents[1]/'.local'
def values(v,keys='XYZ'):
    return tuple(v[k] for k in keys)
manifest=json.loads((folder.parent/'build/dragon/exports.json').read_text())
assert len(manifest['parts'])==5
links=json.loads((folder.parent/'build/dragon/instances.json').read_text())
compiled=json.loads((folder/'cooked-materials.json').read_text())
files={k.lower():int(v[8:]) for k,v in compiled['files'].items()}
def chunk(path):
    return files[path.lower().replace('/game/','sb/content/')+'.uasset']
assert compiled['instances'].keys()==links.keys() and set(links)=={'MI_'+m for m in manifest['materials']}
shared=set()
for name,spec in links.items():
    asset=compiled['instances'][name]
    parent=asset['Parent']['ObjectPath'].split('.')[0]
    assert parent==spec['parent'] and chunk(parent)==8240, parent
    assert not asset.get('bHasStaticPermutationResource',False),name
    assert chunk('/Game/DragonD/'+name)==8241
    shared.add(name.lower())
    params={}
    for key in ('Texture','Scalar','Vector'):
        for p in asset.get(key+'ParameterValues',[]):
            params[p['ParameterInfo']['Name'].lower()]=p['ParameterValue']
    for param,expected in spec['values'].items():
        value=params[param.lower()]
        if isinstance(expected,str):
            ref=value['ObjectPath'].split('.')[0]
            assert ref=='/Game/DragonD/'+expected and chunk(ref)==8241,(name,param,ref)
            shared.add(expected.lower())
        elif isinstance(expected,list):
            assert math.dist(values(value,'RGBA'),expected)<.0001,(name,param,value)
        else:assert abs(value-expected)<.0001,(name,param,value)
assert {p for p,n in files.items() if n==8241}=={'sb/content/dragond/'+k+'.uasset' for k in shared}
for n,partlist in [(8242,manifest['parts'][:2]),(8243,manifest['parts'][2:4]),(8244,manifest['parts'][4:])]:
    assert {p for p,c in files.items() if c==n}=={part['path'].lower().replace('/game/','sb/content/')+'.uasset' for part in partlist},n
veil=links['MI_Veil']
assert veil['parent']=='/Game/Art/Character/PC/CH_P_EVE_08/Materials/MI_EVE_Cos_08_Vinyl'
assert veil['parent']!=links['MI_Tulle']['parent']
params=veil['values']
assert 0<params['Opacity Inner']<params['Opacity Out']<1 and params['Baked NormalMap']=='T_Veil_N'
print('Separate angular sleeve opacity and normal PASS')
print('Parent isolation, texture paths and material parameters PASS',len(links),'instances',len(shared)-len(links),'textures')
for part in manifest['parts']:
    item=folder/('export-'+part['name']+'.json')
    old=json.loads((folder/item.name[7:]).read_text())
    new=json.loads(item.read_text())
    print(item.stem,'Skeleton:',old['skeleton']==new['skeleton'], 'origin',values(new['bounds']['Origin']), 'morphs',len(new['morphs']))
    def hierarchy(data):return {b['name']:data['bones'][b['parent']]['name'] if b['parent']>=0 else None for b in data['bones']}
    print('Parent check',hierarchy(old)==hierarchy(new))
    assert hierarchy(old)==hierarchy(new)
    assert old['skeleton']==new['skeleton'] and new['skeleton'].startswith("Skeleton'")
    assert new['materials'] and all(m and m.startswith("MaterialInstanceConstant'/Game/DragonD/MI_") for m in new['materials'])
    # Check sections that actually draw, including both iris caps. An entry
    # in the shared chunk alone does not prove that a mesh uses the material.
    active={}
    for sec in json.loads((folder/('sections-'+part['name']+'.json')).read_text()):
        assert 0<=sec['slot']<len(new['materials'])
        slot=new['materials'][sec['slot']].split('.')[-1].rstrip("'")
        assert slot in links
        key=slot[3:]
        active[key]=active.get(key,0)+sec['triangles']
    expected=part['triangles']
    assert set(active)==set(expected),(part['name'],set(expected)-set(active),set(active)-set(expected))
    for key,n in expected.items():
        # UE can cull subpixel caps on tube ends. Bound the loss, check all
        # vertices per material in both directions in check_geometry.py and
        # require every triangle in the eyes, cheek patches and hair.
        tolerance=0 if part['name']=='EVE_HR_01' or key in ('Magenta','Opal','Lilac','Moonstone','Veil') else int(.01*n)
        assert 0<=n-active[key]<=tolerance,(part['name'],key,n,active[key])
    if 'Face' in item.name:
        assert active['Kohl']>0 and active['Moonstone']>0
        assert active['Magenta']>0 and links['MI_Magenta']['values']['Basecolor']=='T_Magenta_A'
    if part in manifest['parts'][:2]:assert active['Veil']>0 and active['Porcelain']>0
    print('Sections PASS',part['name'],len(active),'materials, iris triangles',active.get('Magenta',0))
    assert new['path']==old['path']
    assert set(new['morphs']).issubset(old['morphs'])
    if 'Face' in item.name:
        names={m.split(':')[-1].strip("'") for m in new['morphs']}
        expected={'eyeBlinkRight','eyeBlinkLeft'} if '003' in item.name else {'upLid_down_L','loLid_up_L','upLid_down_R','loLid_up_R'}
        assert expected <= names,expected-names
    orig={b['name']:b for b in old['bones']}
    diffs=[]
    for b in new['bones']:
        a=orig[b['name']]
        loc=math.dist(values(a['pos']),values(b['pos']))
        q1,q2=[values(t['rot'],'WXYZ') for t in (a,b)]
        dot=abs(sum(x*y for x,y in zip(q1,q2)))/(math.hypot(*q1)*math.hypot(*q2))
        angle=math.degrees(2*math.acos(min(1,dot)))
        scale=math.dist(values(a['scale']),values(b['scale']))
        if loc>.05 or angle>.15 or scale>.001:
            diffs.append((b['name'],round(loc,3),round(angle,2),round(scale,3)))
    print('Deviations',len(diffs),diffs[:5])
