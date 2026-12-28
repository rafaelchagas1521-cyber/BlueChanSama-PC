"""Fail closed if a rebuilt face, old eye cap, proxy or wrong shader slips in."""
from pathlib import Path
from collections import Counter
import json, math, sys
from PIL import Image, ImageChops, ImageStat

root=Path(__file__).resolve().parents[1]
motion='--motion' in sys.argv
data=root/('build/Motion65/face6' if motion else 'build/face6')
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
brow_mask='/Game/DragonD/T_Brow_O'
hr='/Game/Art/Character/PC/00_HR/EVE_HR_01/Materials/MI_EVE_HR_01_'
tail='MI_EVE_HR_01_Tail_TypeA'
ear_hd='MI_BaseAuricle' in links
ear_slot='MI_BaseAuricle' if ear_hd else 'MI_Auricle'
required={'MI_EyeRefractive1','MI_EyeBrow1','MI_Ink','MI_IrisSilk',tail}
if ear_hd:
    required.add(ear_slot)
    ear_info=links[ear_slot]
    ear_parent='/Game/Art/Character/PC/CH_P_EVE_09/Materials/MI_P_EVE_09_Skin'
    assert ear_info['parent']==shared['instances']['MI_Auricle']['Parent']['ObjectPath'].split('.')[0]==ear_parent
    # The two skin masks still come from the unchanged materials module.
    for param,tex in {'BaseColor':'T_BaseAuricle_A','BaseNormal':'T_BaseAuricle_N',
                      'ORSS Mask':'T_Skin_M','NC_E Mask':'T_Zero'}.items():
        assert ear_info['values'][param] in (tex,'/Game/DragonD/'+tex),(param,tex)
        if tex in ('T_Skin_M','T_Zero'):
            assert shared['files'][package('/Game/DragonD/'+tex)]=='pakchunk8241'
assert set(links)==required
for name in ['MI_Ink','MI_IrisSilk',tail]:
    assert links[name]['parent']==hr+'TypeA'
    vals=links[name]['values']
    assert vals['Alpha']==('T_ClearTail_M' if name==tail else 'T_Coverage_M')
    assert vals['HairTexture']==('T_ClearTail_M' if name==tail else 'T_Fibre_M')
    if name!=tail:
        assert .4<vals['Roughness']<.5 and vals['TipColor'][2]>vals['RootColor'][2]
        assert vals['Tangent']==[0.,2.,0.,1.]
assert links['MI_EyeBrow1']['parent']==head+'Materials/testmaterial_eyebrow'
assert links['MI_EyeBrow1']['values']['Mask']=='T_Brow_O'
assert links['MI_EyeRefractive1']['parent']==eye+'_Cin'
assert set(links['MI_EyeRefractive1']['values'])=={
    'IrisHueTint','IrisHueShift','IrisBrightness','SpecularityIris','SpecularityScelera','ShadowRadius',
    'SecondaryEnvBalance','EyeGlowColor','PupilScale'}
eye_values=links['MI_EyeRefractive1']['values']
assert eye_values['IrisHueShift']==.84 and 7.5<eye_values['IrisBrightness']<=7.75
assert .81<eye_values['PupilScale']<.84
assert eye_values['EyeGlowColor']==[0,0,0,1]
expected={package(p['path']):'pakchunk8244' if p['name'].startswith('EVE_HR') else 'pakchunk8242'
          for p in manifest['parts']}
for asset in [eye,brow]+[head+'Textures/Tex_P_EVE_Head_'+k for k in 'AN']:
    expected[package(asset)]='pakchunk8243'
expected[package(hr+'Tail_TypeA')]='pakchunk8244'
for asset in ['MI_Ink','MI_IrisSilk','T_Coverage_M','T_Fibre_M','T_ClearTail_M']:
    expected[package('/Game/DragonD/'+asset)]='pakchunk8244'
if ear_hd:
    for asset in (ear_slot,'T_BaseAuricle_A','T_BaseAuricle_N'):
        expected[package('/Game/DragonD/'+asset)]='pakchunk8244'
expected[package(brow_mask)]='pakchunk8243'
assert package(head+'Textures/Tex_P_EVE_eyebrow_O') not in files
assert {k:v for k,v in files.items() if v!='pakchunk8240'}==expected
assert all('/CH_P_EVE_Head/' not in k for k,v in shared['files'].items() if v=='pakchunk8241')
print('Only native skin colour, normals, iris, brow mask and parameters in Face PASS')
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
    source=data/'surfaces'/(key+'.tga')
    if key.startswith('T_BaseAuricle_'):
        fitted=json.loads((data/'exports.json').read_text()).get('ear_fit')=='682'
        source=root/('build/Ears682/surfaces' if fitted else 'build/Noble67/surfaces')/(key.replace('BaseAuricle','NobleAuricle')+'.tga')
    with Image.open(source) as src:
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
            assert 85<g<159 and 13<b-g<37 and -9<r-b<33,(x,y,r,g,b)
    for x in [1015,1024,1033]:
        r,g,b,_=albedo.getpixel((x,1001))
        assert 182<r<233 and r>g>b and 130<b<170,(x,r,g,b)
        assert albedo.getpixel((x,1268))[1]<albedo.getpixel((x,1332))[1]-35
    for u in [610,1438]:
        for k in 'RG':
            low,high=normal.getchannel(k).crop((2*u-70,1730,2*u+70,1950)).getextrema()
            assert low<118 and high>137 and low>25 and high<232,(u,k,low,high)
    print('Mauve lips, nose tones and cheek normal variation PASS')
    # Average over several compressed blocks, independently on each side.
    # The ridges must turn in opposite directions in the tangent map.
    def patch(img,x,y,r=6):
        d=img.width//2048
        return ImageStat.Stat(img.crop(((1024+x-r)*d,(y-r)*d,(1024+x+r)*d,(y+r)*d))).mean
    def mauve(x):
        _,g,b,_=patch(albedo,x,1175,4)
        return b-g
    for side in (-1,1):
        inner=patch(normal,side*15,1138)[0]
        outer=patch(normal,side*35,1138)[0]
        contrast=patch(albedo,side*24,1138,7)[0]-patch(albedo,0,1138,7)[0]
        assert 48<side*(outer-inner)<84,('philtrum slope',side,inner,outer)
        assert 4<contrast<15,('philtrum tint',side,contrast)
        assert mauve(side*27)>max(mauve(0),mauve(side*64))+9,('bow',side)
    chin=patch(albedo,35,1460,10)[0]-patch(albedo,35,1532,10)[0]
    assert 14<chin<27,('chin transition',chin)
    print('Twin philtrum ridges, Cupid bow and chin transition PASS')

def check_brow():
    mask=decode('T_Brow_O',512,True).getchannel('R')
    for start,end in ((0,60),(226,264),(424,512)):
        assert mask.crop((start,0,end,512)).getextrema()[1]<=2
    for start,end in ((60,226),(264,424)):
        strip=mask.crop((start,0,end,512))
        hist=strip.histogram()
        assert sum(hist[180:])>2400 and sum(hist[30:160])>600
        assert strip.getbbox()[1]>5 and strip.getbbox()[3]<510
    print('Two isolated eyebrow strips and feathered tips PASS')

if ear_hd and motion:
    for suffix,srgb in [('A',True),('N',False)]:
        key='T_BaseAuricle_'+suffix
        assert (data/(key+'.bin')).stat().st_size==1024*1024,key
        tex=decode(key,1024,srgb)
        for channel in ('RGB' if srgb else 'RG'):
            lo,hi=tex.getchannel(channel).getextrema()
            assert hi>lo,(key,channel,'flat map')
    print('Base ear colour and tangent maps at 1024 x 1024 PASS')

check_brow()
skin_checks(decode('Tex_P_EVE_Head_A',2048,True),decode('Tex_P_EVE_Head_N',4096,False),read('uv-fit'))

def fibre_check(key,size,bc):
    info=read(key)
    assert info['SRGB']==False and info['SizeX']==info['SizeY']==size
    assert info['format']==('PF_DXT5' if bc==3 else 'PF_DXT1')
    return Image.frombytes('RGBA',(size,size),(data/(key+'.bin')).read_bytes(),'bcn',bc)

def hair_checks(atlas,cover,clear):
    assert all(maximum==0 for _,maximum in clear.getextrema())
    mask=cover.getchannel('R')
    diff=ImageChops.difference(mask,atlas.getchannel('R'))
    assert ImageStat.Stat(diff).mean[0]<12
    density=[]
    for i in range(8):
        x=i*256
        region=(x,0,x+256,2048)
        m=mask.crop(region)
        density.append(round(ImageStat.Stat(m).mean[0]/255,3))
        if i<2:continue
        assert m.getextrema()==(0,255)
        assert m.crop((0,0,4,2048)).getextrema()==(0,0)
        assert m.crop((252,0,256,2048)).getextrema()==(0,0)
        a=atlas.crop(region)
        for channel in 'GB':
            assert ImageStat.Stat(a.getchannel(channel),m).stddev[0]>18
        def root(y):
            rect=(0,y,256,y+200)
            return ImageStat.Stat(a.getchannel('A').crop(rect),m.crop(rect)).mean[0]
        assert root(380)>root(1500)+90
    assert min(density[:2])>.9 and min(density[2:4])>.45
    assert density[2]>density[4]>density[6]>density[7]>.015
    print('Fibre densities',density)
    print('Eight hair bundles and clear ponytail mask PASS')
hair_checks(fibre_check('T_Fibre_M',2048,3),fibre_check('T_Coverage_M',2048,1),fibre_check('T_ClearTail_M',32,3))

def check_strands(slots):
    import struct
    from array import array
    uv=list(struct.iter_unpack('<ff',(data/'uv-EVE_HR_01.bin').read_bytes()))
    ix=array('I',(data/'indices-EVE_HR_01.bin').read_bytes())
    bands=Counter()
    for sec in read('sections-EVE_HR_01'):
        if slots[sec['slot']] not in ('Ink','IrisSilk'):continue
        base=sec['index']
        for i in range(base,base+3*sec['triangles'],3):
            a,b,c=(uv[ix[k]] for k in (i,i+1,i+2))
            band=int(8*a[0])
            assert band==int(8*b[0])==int(8*c[0])
            for u,v in (a,b,c):
                assert .005<8*u-band<.995 and 0<v<1
            assert (b[0]-a[0])*(c[1]-a[1])!=(c[0]-a[0])*(b[1]-a[1])
            bands[band]+=1
    assert sorted(bands)==list(range(8)) and min(bands.values())>100
    print(sum(bands.values()),'hair triangles with valid UVs and no atlas crossings PASS')

def check_smile(points):
    # Sweep the native smile from rest to full weight. Track signed area
    # on the frontal plane at the centre of each individual cheek scale.
    for start in range(0,38*143,143):
        area=[]
        for i in range(21):
            f=i/20
            def pt(n):
                anchor=points[start+n]
                return [anchor['rest'][k]*(1-f)+anchor['smile'][k]*f for k in (0,2)]
            x,z=pt(66)
            r,h=pt(76)
            u,v=pt(5)
            p,q=pt(137)
            area.append((r-x)*(q-v)-(h-z)*(p-u))
        assert abs(area[0])>.01 and all(.35<a/area[0]<2 for a in area), (start,min(area),max(area))
    print('All 38 scale centres in 21 smile poses PASS')
check_smile(read('uv-fit'))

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
        if path in ('/Game/DragonD/MI_Auricle','/Game/DragonD/MI_BaseAuricle'):
            assert name=='EVE_HR_01' and path=='/Game/DragonD/'+ear_slot,m
            assert m.endswith('.'+ear_slot+"'"),m
            if ear_hd:assert files[package(path)]=='pakchunk8244'
            else:assert shared['files'][package(path)]=='pakchunk8241'
            slots.append('Auricle')
            continue
        if path in ('/Game/DragonD/MI_Ink','/Game/DragonD/MI_IrisSilk'):
            assert name=='EVE_HR_01' and files[package(path)]=='pakchunk8244'
        else:assert shared['files'][package(path)]=='pakchunk8241'
        slots.append(path.rsplit('/MI_',1)[1])
    active=Counter()
    for s in read('sections-'+name):
        if name=='EVE_HR_01':
            if motion and slots[s['slot']] in ('Ink','IrisSilk'):
                assert 'Root' in s['bones'] and len(s['bones'])>=10
            else:assert s['bones']==['Root']
        active[slots[s['slot']]]+=s['triangles']
    assert active.keys()==p['triangles'].keys()
    assert not set(active).intersection(['Opal','Lilac','Moonstone','Portrait','Magenta','Kohl'])
    losses={}
    for mat,count in p['triangles'].items():
        loss=count-active[mat]
        limit=0 if name=='EVE_HR_01' or mat=='Veil' else int(.01*count)
        assert 0<=loss<=limit,(name,mat,loss)
        if loss:losses[mat]=loss
    if name=='EVE_HR_01':
        assert active['Auricle']>0 and active['Prism']==2880
        check_strands(slots)
    else:
        assert 'CheekScale' not in active and 'Prism' not in active
    print(name,'skeleton and slots PASS. Triangle loss by material:',losses)
stage=root/'build/DragonStage/WindowsNoEditor/SB/Content/Paks'
# The unmodified materials from the complete V5 build must still be present.
for ext in ['pak','utoc','ucas']:
    assert (stage/('pakchunk8241-WindowsNoEditor.'+ext)).stat().st_size>100
print('Native face package PASS')
