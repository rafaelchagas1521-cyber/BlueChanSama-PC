"""Profile a synthetic sprint on the cooked D hair. No Unreal solver or game assets are exported.

Run from the project using Blender's bundled Python (NumPy) with pwsh 7 available:
    python -B dragon/sprint_profile.py Flux682 Flux683

Root pitch and cumulative flex are author-defined test inputs. Circular per-particle
limits are read from the final cooked MaxDistance maps. The upper envelope reports
a geometric possibility only, not collisions, motion prediction or a success score.
"""
import argparse, json, math, os, re, subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build' / 'Sprint683'
RATE = 60
STEPS = 3.2
PITCH = (25, 30, 35)
FLEX = (0, 15, 30)
# Read the new mod's physical data, not the installed game. No source geometry is saved.
PROBE = r"""
$ErrorActionPreference = 'Stop'
$assembly = (Resolve-Path 'dragon/Reader/bin/Debug/net10.0/CUE4Parse.dll').Path
[void][Reflection.Assembly]::LoadFrom($assembly)
$v = [CUE4Parse.UE4.Versions.VersionContainer]::new([CUE4Parse.UE4.Versions.EGame]::GAME_UE4_26)
$p = [CUE4Parse.FileProvider.DefaultFileProvider]::new($env:DFLOW_STAGE,[IO.SearchOption]::TopDirectoryOnly,$v,[StringComparer]::OrdinalIgnoreCase)
try {
    $p.Initialize()
    [void]$p.Mount()
    $map=(Get-ChildItem -Recurse -LiteralPath .local/Stellar-Blade-Modding-Guide -Filter *.usmap).FullName
    $p.MappingsContainer=[CUE4Parse.MappingsProvider.Usmap.FileUsmapTypeMappingsProvider]::new($map)
    $all=$p.LoadPackage('SB/Content/DLC_2/Art/Character/PC/00_HR/EVE_HR_Nikke_02/EVE_HR_Nikke_02.uasset').ExportsLazy.Value
    foreach ($obj in $all) {
        if ($obj.ExportType -eq 'ClothingAssetCommon') {
            [Newtonsoft.Json.JsonConvert]::SerializeObject($obj)
        }
    }
} finally { $p.Dispose() }
"""

def read_mesh(name, include_physics=False):
    out = ROOT / 'build' / name
    def read(k):
        return json.loads((out/(k+'.json')).read_text(encoding='utf-8-sig'))
    report = read('layers')
    assert report['ok'] and len(report['layers']) == 3
    env = dict(os.environ, DFLOW_STAGE=str(out/'Stage/WindowsNoEditor/SB/Content/Paks'))
    stdout = subprocess.check_output(['pwsh','-NoProfile','-NonInteractive','-Command',PROBE],
                                     cwd=ROOT, env=env, text=True, encoding='utf-8')
    cloth = {o['Name']:o['Properties'] for o in map(json.loads, stdout.splitlines())}
    bones = read('export-EVE_HR_Nikke_02')['bones']
    roots = read('pivots')
    origin = complex(*roots['Root'][1:])
    pivots = np.array([complex(*roots[b['name']][1:])-origin for b in bones])
    depths = np.zeros(len(bones))
    for i,b in enumerate(bones):
        if b['name'].startswith('Ab-Long-'):
            depths[i]=1+depths[b['parent']]
    assert depths.max()==10 and len(bones)==144
    inverse = np.linalg.inv(read('exports')['hair_space'])
    layers=[]
    for section in report['layers']:
        props = cloth[section['asset']]
        data = props['LodData'][0]['PhysicalMeshData']
        coords = np.array([[v['X'],-v['Y'],v['Z'],1.] for v in data['Vertices']]) @ inverse.T
        yz = coords[:,1] + 1j*coords[:,2] - origin
        cap = np.array(next(m['Value']['Values'] for m in data['WeightMaps'] if int(m['Key'])==1))
        assert len(cap)==len(yz)==section['topology']['particles']
        assert abs(cap.max()-section['topology']['maxDistanceCm'])<.001
        # Lookup the physical mesh's own skin indices, not the display vertex order.
        bones_used = props['UsedBoneIndices']
        indices = np.zeros((len(yz),8),int)
        weights = np.zeros_like(indices, float)
        for v,row in enumerate(data['BoneData']):
            for j in range(row['NumInfluences']):
                suffix = f'[{j}]' if j else ''
                indices[v,j]=bones_used[row['BoneIndices'+suffix]]
                weights[v,j]=row['BoneWeights'+suffix]
        assert np.allclose(weights.sum(axis=1),1.)
        # D's separated ribbons have paired vertices per row. Reconstruct the
        # rows from the cooked connectivity, then order them crown to tip.
        roots_idx = list(range(len(yz)))
        def find(i):
            while i!=roots_idx[i]:
                roots_idx[i]=roots_idx[roots_idx[i]]
                i=roots_idx[i]
            return i
        for i,j,k in np.array(data['Indices']).reshape(-1,3):
            roots_idx[find(j)]=roots_idx[find(k)]=find(i)
        groups={}
        for v in range(len(yz)):
            groups.setdefault(find(v),[]).append(v)
        strips=[]
        # Tucked crown corners in the long variant are vertically offset.
        # Check the actual cross edges instead of assuming a flat root.
        if name in ('Flux685','Flux686','Flux687','Flux688'):
            edges={tuple(sorted((i,j))) for a,b,c in np.array(data['Indices']).reshape(-1,3)
                   for i,j in ((a,b),(b,c),(c,a))}
        for group in groups.values():
            rows=np.array(sorted(group,key=lambda i:-yz[i].imag)).reshape(-1,2)
            if name in ('Flux685','Flux686','Flux687','Flux688'):
                assert all(tuple(sorted((i,j))) in edges for i,j in rows)
                assert np.max(abs(np.diff(yz[rows[:2]].imag,axis=1)))<.50
                assert np.max(abs(np.diff(yz[rows[2:]].imag,axis=1)))<.30
            else:
                assert np.max(abs(np.diff(yz[rows].imag,axis=1)))<.30
            assert cap[rows[0]].max()==0 and cap[rows[-1]].min()>0
            strips.append(rows)
        assert len(strips)==section['topology']['islands']
        layers.append(dict(index=int(section['name'][-1]),name=section['name'], n=len(yz), yz=yz, cap=cap, strips=strips,
                           indices=indices, weights=weights, settings=section['settings']))
        if include_physics:
            layers[-1].update(data=data, coords=coords, origin=origin, inverse=inverse)
    return bones,pivots,depths,layers

def ramp(t):
    x=np.clip(t/.5,0.,1.)
    return x*x*(3-2*x)

def drivers(bones,pivots,depths,flex):
    # Two seconds from rest. 0.5 s acceleration, 1.5 s at repeated steps.
    t=np.arange(2*RATE+1)/RATE
    phase=t*math.tau*STEPS
    stride=ramp(t)*np.sin(phase)
    # The forward speed is immaterial to the geometric bound. The flex varies
    # through a stride, with a trailing delay of up to 70 ms at the last joints.
    a=np.ones((len(t),len(bones)),complex)
    b=np.zeros_like(a)
    for i in np.flatnonzero(depths):
        d=depths[i]
        parent=bones[i]['parent']
        lag=.007*d
        angle=flex*(.54+.046*d)*ramp(t-lag)*(1+.14*np.sin(phase-lag*math.tau*STEPS))
        a[:,i]=np.exp(1j*np.deg2rad(angle))
        b[:,i]=b[:,parent]+(a[:,parent]-a[:,i])*pivots[i]
    return a,b,stride

def skin(layer,a,b):
    result=np.zeros((len(a),layer['n']),complex)
    for idx,w in zip(layer['indices'].T,layer['weights'].T):
        if np.any(w):
            result+=(a[:,idx]*layer['yz']+b[:,idx])*w
    assert np.allclose(result[0],layer['yz'])
    return result

def analyze(layer,skin_pose,turn):
    # Profile in the moving socket frame (+Y behind the character, +Z up).
    # A vertical bob affects the head and hair together, so never add it to
    # the *relative* distance. The pulse contributes through the angular inputs.
    pose=turn[:,None]*skin_pose
    strips=layer['strips']
    tips=np.stack([r[-1] for r in strips])
    end=pose[:,tips].mean(axis=2)
    cap=layer['cap'][tips].mean(axis=1)
    # Terminal-rise metric catches a returning U even when it stays below the nape.
    low=np.column_stack([pose[:,r].imag.mean(axis=2).min(axis=1) for r in strips])
    rise=end.imag-low
    # Each individual particle stays in a MaxDistance sphere centred on its
    # animated skin point, ignoring inter-particle coupling and collisions.
    # A tip midpoint's upward travel cannot exceed the mean of its two radii.
    upper=end.imag+cap
    worst=np.argmax(upper.max(axis=1))
    rounded=lambda x:round(float(x),2)
    record=dict(layer=layer['name'],ribbons=len(strips),particles=layer['n'],
        median_tip_reach_cm=rounded(np.median(cap)),
        rest_tip_median_below_socket_cm=rounded(-np.median(end[0].imag)),
        min_skin_drop_cm=rounded(-end.imag.max()),
        min_bound_drop_cm=rounded(-upper.max()),
        peak_skin_rise_cm=rounded(rise.max()),
        above_socket_skin=int((end.imag.max(axis=0)>=0).sum()),
        above_socket_possible=int((upper.max(axis=0)>=0).sum()),
        u_shape_skin_gt5cm=int((rise.max(axis=0)>5).sum()),
        worst_frame=int(worst))
    return record,pose

def run(name):
    bones,pivots,depths,layers=read_mesh(name)
    records=[]
    charts={}
    frame=int(round((3+.36)*RATE/STEPS))
    for flex in FLEX:
        a,b,stride=drivers(bones,pivots,depths,flex)
        skins=[skin(layer,a,b) for layer in layers]
        for pitch in PITCH:
            theta=pitch*ramp(np.arange(len(stride))/RATE)+2.0*stride
            turn=np.exp(1j*np.deg2rad(theta))
            rows=[]
            for layer,pose in zip(layers,skins):
                result,path=analyze(layer,pose,turn)
                rows.append(result)
                if (pitch,flex) in [(30,15),(35,30)]:
                    charts.setdefault((pitch,flex),[]).append((layer,path[frame]))
            # Normalise by island count. Builds intentionally differ in ribbon count.
            ribbons=sum(r['ribbons'] for r in rows)
            rates={k:round(100*sum(r[k] for r in rows)/ribbons,2)
                   for k in ('above_socket_skin','above_socket_possible','u_shape_skin_gt5cm')}
            records.append(dict(pitch_deg=pitch,flex_deg=flex,ribbons=ribbons,percent=rates,layers=rows))
            print(name,pitch,flex,'skin / upper margin (cm)',[(r['min_skin_drop_cm'],r['min_bound_drop_cm']) for r in rows],
                  'possible',sum(r['above_socket_possible'] for r in rows),flush=True)
    return dict(build=name,scenarios=records),charts

def chart(results):
    from html import escape
    # Shared frame near peak distal swing after acceleration. The same frame
    # is used for every version and both panels. Y+ right, Z+ up, same scale.
    frame=int(round((3+.36)*RATE/STEPS))
    width=max(1140,46+698*len(results))
    height=1228
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           '<title>Teste cinemático de perfil de corrida</title>',
           '<style>text{font-family:Segoe UI,Arial,sans-serif;font-variant-numeric:tabular-nums}</style>',
           '<rect width="100%" height="100%" fill="#10141e"/>']
    def label(x,y,t,size=15,color='#d6ddeb',weight=400):
        parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{escape(t)}</text>')
    def line(x,y,x2,y2,c,dash=''):
        parts.append(f'<path d="M{x:g} {y:g} L{x2:g} {y2:g}" fill="none" stroke="{c}" stroke-width="1.2" stroke-dasharray="{dash or "none"}"/>')
    colors=['#96dbfd','#ad90fa','#f89c9a']
    label(36,42,'Perfil de corrida',28,'#f6f7fa',650)
    label(36,73,'Ensaio cinemático com a malha de cada pacote. Mesmo instante e escala em todos os gráficos.',15)
    for k,title in enumerate(('Externa','Intermediária','Interna')):
        x=37+155*k
        line(x,104,x+22,104,colors[k])
        label(x+30,109,title,14,colors[k],600)
    label(508,109,'•  Limite superior',14,'#e3bd70',600)
    for col,(report,charts) in enumerate(results):
        start=32+col*698
        v=report['build'][4:]
        version='V'+'.'.join(v)
        for row,(pitch,flex) in enumerate(((30,15),(35,30))):
            y=130+row*487
            parts.append(f'<rect x="{start}" y="{y}" width="677" height="469" rx="15" fill="#191f2e"/>')
            label(start+20,y+33,version,19,'#f3f5f9',650)
            label(start+135,y+33,f'Inclinação de {pitch}°  ·  flexão de {flex}°',16,'#bfcee7',550)
            origin=complex(start+153,y+238)
            scale=3.73
            def xy(p):
                c=origin+scale*p.conjugate()
                return c.real,c.imag
            for h in [-30,-15,0,15,30,45]:
                x1,y1=xy(complex(-22,h))
                x2,y2=xy(complex(127,h))
                line(x1,y1,x2,y2,'#72859e' if h==0 else '#283448','5 4' if h==0 else '')
                label(start+22,y1+5,str(h),13,'#9eb1ca')
            x1,y1=xy(complex(0,-30))
            x2,y2=xy(complex(0,45))
            line(x1,y1,x2,y2,'#324157')
            for layer,data in charts[(pitch,flex)]:
                color=colors[layer['index']]
                tips=[]
                for strip in layer['strips']:
                    profile=data[strip].mean(axis=1)
                    coords=' '.join('%.1f,%.1f'%xy(p) for p in profile)
                    parts.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="1.3" opacity=".23"/>')
                    tips.append(profile[-1]+1j*layer['cap'][strip[-1]].mean())
                for p in tips:
                    x,z=xy(p)
                    parts.append(f'<circle cx="{x:.1f}" cy="{z:.1f}" r="1.5" fill="#e3bd70" opacity=".63"/>')
            parts.append(f'<circle cx="{origin.real}" cy="{origin.imag}" r="4" fill="#f5f7fc"/>')
            label(start+79,y+229,'Nuca',13,'#ffffff',550)
            label(start+22,y+369,'cm',12,'#9eb1ca')
            result=next(s for s in report['scenarios'] if s['pitch_deg']==pitch and s['flex_deg']==flex)
            count=sum(r['ribbons'] for r in result['layers'])
            crossed=sum(r['above_socket_skin'] for r in result['layers'])
            hooks=sum(r['u_shape_skin_gt5cm'] for r in result['layers'])
            potential=sum(r['above_socket_possible'] for r in result['layers'])
            label(start+22,y+396,'Máximos no ciclo inteiro',14,'#f6f7fa',600)
            label(start+22,y+423,f'{crossed}/{count} ({crossed/count:.0%}) atingem a linha da nuca só com os ossos. {hooks} ({hooks/count:.0%}) sobem mais de 5 cm após a curva.',13.5)
            label(start+22,y+447,f'Com a folga máxima, até {potential} pontas ({potential/count:.0%}) podem alcançar a linha da nuca.',14,'#e3bd70')
    label(36,1127,f'Quadro {frame} de 120 intervalos a 60 Hz. A raiz oscila ±2° a 3,2 passos/s. O eixo vertical acompanha o encaixe na nuca.',14)
    label(36,1153,'Os traços mostram a flexão imposta aos ossos. Cada ponto dourado indica a altura máxima permitida pelo mapa físico daquela ponta.',14)
    label(36,1179,'Os limites isolados desconsideram tração entre partículas, gravidade e colisões. O ensaio não reproduz o simulador do jogo.',14,'#adc0df')
    parts.append('</svg>')
    (OUT/'perfil.svg').write_text('\n'.join(parts),encoding='utf-8')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('builds',nargs='+')
    names=parser.parse_args().builds
    if not all(re.fullmatch('Flux[0-9]+',n) for n in names):
        parser.error('Expected e.g. Flux682 Flux683')
    OUT.mkdir(parents=True,exist_ok=True)
    results=[run(n) for n in names]
    report=dict(method='Kinematic pitch and delayed joint flex with a conservative cooked per-particle MaxDistance upper bound. No cloth integration or game collisions.',
                units='cm relative to hair socket. Positive drop is below socket, negative above.',
                seconds=2,frames=121,sample_rate=RATE,step_rate=STEPS,results=[r[0] for r in results])
    (OUT/'sprint.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    chart(results)

if __name__=='__main__':
    main()
