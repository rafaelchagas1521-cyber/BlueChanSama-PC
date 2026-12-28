"""Check the five entries of the cooked face module and render diagnostic pairs."""
import json
import math
import hashlib
from pathlib import Path
from PIL import Image, ImageChops, ImageStat

base=Path(__file__).resolve().parents[1]/'build'
work=base/'Face685'
prior=base/'face6'
def data(name):
    return json.loads((work/(name+'.json')).read_text())
p='SB/Content/Art/Character/PC/CH_P_EVE_Head/'
compiled=data('compiled')
files=compiled['files']
expected={p+'Materials/MI_EyeRefractive1.uasset', p+'Materials/MI_EyeBrow1.uasset',
          p+'Textures/Tex_P_EVE_Head_A.uasset', p+'Textures/Tex_P_EVE_Head_N.uasset',
          'SB/Content/DragonD/T_Brow_O.uasset'}
assert {k for k,v in files.items() if v=='pakchunk8243'}==expected,files
assert not any(v not in ('pakchunk8240','pakchunk8243') for v in files.values())
assert set(compiled['instances'])=={'MI_EyeRefractive1','MI_EyeBrow1'}
links=data('instances')
for key,entry in compiled['instances'].items():
    ref=links[key]
    parent=entry['Parent']
    assert parent['ObjectPath'].split('.')[0]==ref['parent']
    assert parent['ObjectName'].startswith("Material'" if key=='MI_EyeBrow1' else "MaterialInstanceConstant'")
    assert not entry.get('bHasStaticPermutationResource',False)
    assert files[ref['parent'].replace('/Game/','SB/Content/')+'.uasset']=='pakchunk8240'
    params={q['ParameterInfo']['Name']:q['ParameterValue'] for kind in ('Scalar','Vector','Texture')
            for q in entry.get(kind+'ParameterValues',[])}
    assert params.keys()==ref['values'].keys()
    for name,value in ref['values'].items():
        got=params[name]
        if isinstance(value,str):assert got['ObjectPath'].split('.')[0]=='/Game/DragonD/'+value
        elif isinstance(value,list):assert math.dist([got[k] for k in 'RGBA'],value)<.0001
        else:assert abs(got-value)<.0001
    print(key,'parent and material parameters PASS')
eyes=links['MI_EyeRefractive1']['values']
assert eyes['EyeGlowColor']==[0,0,0,1] and eyes['PupilScale']==.835 and eyes['IrisHueShift']==.84
stats={}
def decode(key,n,normal=False):
    desc=data(key)
    assert desc['SRGB']!=normal and desc['SizeX']==desc['SizeY']==n,desc
    assert desc['format']==('PF_BC5' if normal else 'PF_BC7')
    assert n==512 or desc['never'],desc
    raw=(work/(key+'.bin')).read_bytes()
    texture=Image.frombytes('RGB' if normal else 'RGBA',(n,n),raw,'bcn',5 if normal else 7)
    checks={}
    with Image.open(work/'surfaces'/(key+'.tga')) as source:
        assert source.size==texture.size
        for c in ('RG' if normal else 'RGB'):
            diff=ImageChops.difference(texture.getchannel(c),source.getchannel(c))
            rms=ImageStat.Stat(diff).rms[0]
            assert rms<3,(key,c,rms)
            checks[c]=round(rms,4)
        if not normal:assert texture.getchannel('A').getextrema()[0]>=254
    stats[key]=dict(desc,rms=checks)
    print(key,n,checks)
    return texture
mask=decode('T_Brow_O',512)
assert (prior/'surfaces/T_Brow_O.tga').read_bytes()==(work/'surfaces/T_Brow_O.tga').read_bytes()
for a,b in [(0,60),(226,264),(424,512)]:
    assert mask.getchannel('R').crop((a,0,b,512)).getextrema()[1]<=2
color=decode('Tex_P_EVE_Head_A',4096)
normal=decode('Tex_P_EVE_Head_N',4096,True)
uv=json.loads((prior/'uv-fit.json').read_text())
assert len(uv)==5434
for i in (0,1):
    bands=[]
    for j in range(19):
        c=uv[(19*i+j)*143+71]
        x,y=(int(c[k]*2) for k in ('u','v'))
        r,g,b,_=color.getpixel((x,y))
        assert b>r+12 and b>g+4 and min(r,g,b)>35,(i,j,r,g,b)
        bands.append((r,g,b))
        assert math.dist(c['rest'],c['smile'])>.05
    assert sum(c[1] for c in bands[:4])>sum(c[1] for c in bands[-4:])+95,bands
    print('19 blue-violet centres and pearl gradient PASS, cheek',i)
def average(texture,x,y,d=4):
    return ImageStat.Stat(texture.crop((2*(1024+x-d),2*(y-d),2*(1024+x+d),2*(y+d)))).mean
for sign in (-1,1):
    def pigment(x,y):
        r,g,b,_=average(color,sign*x,y)
        return b-g
    assert pigment(27,1175)>max(pigment(0,1175),pigment(64,1175))+7
    assert pigment(60,1320)>pigment(128,1320)+20
    assert pigment(45,1198)>14 and pigment(45,1327)>20
    assert sign*(average(normal,35*sign,1138)[0]-average(normal,15*sign,1138)[0])>38
    r,g,b,_=average(color,sign*10,1001)
    assert 177<r<240 and r>g>b and 120<b<177,(r,g,b)
    assert average(color,0,1268)[1]+35<average(color,0,1332)[1]
    area=normal.crop((2048+sign*824-70,1730,2048+sign*824+70,1950))
    for ch in 'RG':
        lo,hi=area.getchannel(ch).getextrema()
        assert lo<118 and hi>137 and lo>25 and hi<232,(ch,lo,hi)
print('Pigment taper, Cupid bow, philtrum, cheek relief and nose PASS')
stats['expressions']=data('expressions')
assert [row['controls'] for row in stats['expressions']]==[169,53]
assert stats['expressions'][0]['cheek_checks']==21*9120
assert all(row['bound']==5434 for row in stats['expressions'])
stats['sha256']=hashlib.sha256((work/'Stage/WindowsNoEditor/SB/Content/Paks/pakchunk8243-WindowsNoEditor.ucas').read_bytes()).hexdigest()
(work/'validation.json').write_text(json.dumps(stats,indent=2))
# Pair the material swatches rendered in Study.cs. Same UV, pose, light
# and camera, side by side. Never substitute for live gameplay.
for title,shots in [('Escamas',('angulo','sorriso-angulo')),('Labios',('batom','batom-sorriso')),
                    ('Sobrancelhas',('sobrancelha','sobrancelha-sorriso'))]:
    crop=(0,122,480,292) if title=='Sobrancelhas' else (0,0,480,480)
    height=crop[3]-crop[1]
    panel=Image.new('RGB',(966,height*2+6),(27,27,33))
    for j,shot in enumerate(shots):
        for i,folder in enumerate([work/'Before',work]):
            with Image.open(folder/('study-'+shot+'.bmp')) as sample:
                assert sample.size==(480,480)
                panel.paste(sample.crop(crop),(486*i,(height+6)*j))
    panel.save(work/(title+'-684-685.png'))
