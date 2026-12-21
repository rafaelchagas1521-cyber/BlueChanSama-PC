"""Test D's cooked cloth under a synthetic change of pitch and rear flex.
Run after elbow684.ps1 -Hip, using Blender's bundled Python and NumPy.
For V686 use elbow684.ps1 -Drape and pass --drape to this script.
For V687 use elbow684.ps1 -Arc and pass --arc.
Use --baseline separately to remeasure V685 without altering its own report.
The head pivot stays in place. Isolate strand flex from arm and tail tests.
"""
import os, hashlib, json, sys
import numpy as np
import sprint_profile as sp
import elbow684 as e

number='687' if '--arc' in sys.argv else '686' if '--drape' in sys.argv else '685'
work=sp.ROOT/('build/Flux'+number)
os.environ['PATH']=r'C:\GameDev\Unreal\UE_4.26\Engine\Binaries\ThirdParty\PhysX3\Win64\VS2015'+os.pathsep+os.environ['PATH']
e.OUT=sp.ROOT/('build/Collision'+number)
e.RUN=e.OUT/'elbow684.exe'
package=work/'Stage/WindowsNoEditor/SB/Content/Paks/pakchunk8245-WindowsNoEditor.ucas'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def trial(layer,a,b,turn,trace=None):
    data=layer['data']
    p=np.array(layer['coords'],dtype='<f',order='C')
    p[:,3]=data['InverseMasses']
    stop=e.separation(data,p,layer['inverse'])
    assert stop is not None
    # Move both sphere centres using the same weights as the physical mesh.
    # Rotation of offsets is a weighted rotation of the skinned normal.
    yz=sp.skin(layer,a,b)*turn[:,None]+layer['origin']
    delta=stop-p
    norm=dict(layer,yz=delta[:,1]+1j*delta[:,2])
    offset=sp.skin(norm,a,np.zeros_like(b))*turn[:,None]
    motion=np.repeat(p[None,:,:],len(turn),axis=0)
    motion[:,:,1],motion[:,:,2]=yz.real,yz.imag
    motion[:,:,3]=layer['cap']
    shield=np.repeat(stop[None,:,:],len(turn),axis=0)
    shield[:,:,1],shield[:,:,2]=(yz+offset).real,(yz+offset).imag
    assert np.allclose(shield[0],stop,atol=.0001)
    xyz=e.solver(data,layer['settings'],p,motion[1:],np.zeros((len(turn)-1,0,4),'<f'),shield[1:])
    if trace is not None:
        trace.append((np.concatenate((p[None,:,:3],xyz)),motion[:,:,:3]))
    h=xyz[:,:,2]-layer['origin'].imag
    tips=np.stack([r[-1] for r in layer['strips']])
    end=h[:,tips].mean(axis=2)
    low=np.column_stack([h[:,r].mean(axis=2).min(axis=1) for r in layer['strips']])
    departure=np.linalg.norm(xyz[:,tips]-motion[1:,tips,:3],axis=3)
    # Track the same lower section even when it lifts out of the hip band.
    mask=(p[:,2]>=80)&(p[:,2]<=96)
    span=np.ptp(np.percentile(xyz[:,mask,0],[5,95],axis=1),axis=0)
    last=span[-sp.RATE:]
    assert len(last)==sp.RATE and np.isfinite(span).all()
    drop=-np.median(end[-sp.RATE:])
    return dict(steady_width_cm=round(float(np.median(last)),2),
                steady_max_width_cm=round(float(last.max()),2),
                steady_tip_drop_cm=round(float(drop),2),
                name=layer['name'],ribbons=len(tips),min_drop_cm=round(float(-end.max()),2),
                tip_return_cm=round(float((end-low).max()),2),
                tip_median_max_displacement_cm=round(float(np.median(departure.max(axis=0))),2),
                above_pivot=int((end.max(axis=0)>=0).sum()),
                return_gt5cm=int(((end-low).max(axis=0)>5).sum()))

def main():
    h=digest(package)
    bones,pivots,depths,layers=sp.read_mesh('Flux'+number,include_physics=True)
    rows=[]
    for pitch,flex in ((25,0),(30,15),(35,30)):
        a,b,stride=sp.drivers(bones,pivots,depths,flex)
        turn=np.exp(1j*np.deg2rad(pitch*sp.ramp(np.arange(len(stride))/sp.RATE)+2*stride))
        for layer in layers:
            row=dict(pitch=pitch,flex=flex,**trial(layer,a,b,turn))
            rows.append(row)
            print(row,flush=True)
    assert digest(package)==h
    report=dict(hair=h,solver=digest(e.RUN),frames=len(turn)-1,fps=sp.RATE,
                scope='Synthetic joint flex and pivot pitch only, fixed origin, no arm or tail colliders',
                steady='Median width (P95-P05 of X for particles with bind Z 80..96 cm) and tip drop below pivot, last second',
                results=rows)
    assert all(r['above_pivot']==0 and r['tip_median_max_displacement_cm']>0 for r in rows)
    target=work
    if '--baseline' in sys.argv:
        assert number=='685'
        target=sp.ROOT/'build/Flux686/control685'
        target.mkdir(exist_ok=True,parents=True)
    (target/'running.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

if __name__=='__main__':
    main()
