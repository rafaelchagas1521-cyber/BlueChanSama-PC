"""Tie passing reports to the local D outfit and hair before making the switcher."""
from pathlib import Path
from hashlib import sha256
import json

build=Path(__file__).resolve().parent.parent/'build'
outfit=build/'Outfit689'
package=outfit/'DragonD_Experimental/DragonD_02_Outfit_P.ucas'
scene=outfit/'D-attachments.blend'
hair=build/'Flux688/DragonD_Noble_Experimental/DragonD_05_Noble_P.ucas'

def digest(path):
    with path.open('rb') as stream:
        sha=sha256()
        for chunk in iter(lambda:stream.read(1<<20),b''):
            sha.update(chunk)
        return sha.hexdigest()

def check(test,message):
    if not test:raise ValueError(message)

def read(file):
    path=build/file
    check(path.stat().st_mtime_ns>=package.stat().st_mtime_ns,f'Rerun {file} on the new package')
    return json.loads(path.read_text(encoding='utf-8-sig'))

def approve():
    suit_hash=digest(package)
    fit=read('Outfit689/fit.json')
    poses=fit['current']
    check(len(poses)==15 and poses.keys()==fit['sleeves'].keys(),'Shoulder sweep')
    for pose,row in poses.items():
        check({'back','collar','straps','back_tape_1','back_tape_-1','leaf_1','leaf_-1','cup_side',
               'cup_front','rim','scallops'}<=row.keys(),pose)
        check(all(r['count'] and not r['below'] for r in row.values()),pose)
        check(not fit['sleeves'][pose]['refit'],pose)
    hands=read('Hands689/validation.json')
    lateral=read('Hands689/lateral.json')
    joints=read('Joints689/joints-689.json')
    contacts=read('Compatibility689/check689.json')
    names={'CH_P_EVE_09','CH_P_EVE_09_NoHair'}
    check(joints['scene_sha256']==digest(scene) and joints['version']=='689','Joint scene mismatch')
    check(names==hands.keys()==lateral.keys()==joints['variants'].keys()==set(contacts['variants']),'Variants')
    for name in names:
        j=joints['variants'][name]
        check(not any(j[k] for k in ('failed','missing_weights','additional_weighted_bones')),name)
        check(sum(r['samples'] for r in j['segments'].values())==990 and
              not any(r['outside'] for r in j['segments'].values()),name)
        check(len(j['synthetic_flexion'])==6 and not any(r['fold_pairs'] or r.get('sleeve_outside_seam',0)
              for t in j['synthetic_flexion'].values() for r in t['poses']),name)
        h=hands[name]
        check(len(h['pivots_mm'])==30 and not h['outside'] and len(h['poses'])==27,name)
        check(all(h[k]==lateral[name][k] for k in ('hand_sha256','wrist_sha256')),name)
        extra=lateral[name]['poses']
        check(len(extra)==24 and not extra.keys()&h['poses'].keys(),name)
        for key,r in {**h['poses'],**extra}.items():
            check(r['max_pivot_mm']<0 and not r['fabric'] and not r['self_hits'] and r['nails']==10
                  and not r['nail_hits'] and r['wrists']==2 and not r['forearm_cuff']
                  and max(r['wrists_mm'].values())<=-1,(name,key))
        check(h['poses']['1.0']['stretched']<120 and h['poses']['1.0']['p99']<1.32,name)
    check(contacts['outfit_sha256']==suit_hash and contacts['hair_sha256']==digest(hair),'Hair or body changed')
    check(contacts['same_geometry'] and contacts['same_head_transform'] and not contacts['total_overlap_pairs']
          and contacts['samples']==dict(fixed=1,front=40,rear=69),'Hair contact')
    approval=dict(outfit_sha256=suit_hash,variants=len(names),joint_check=True,hand_poses=len(h['poses'])+len(extra),
                  clothing_check=True,hair_preserved=True)
    (outfit/'approved.json').write_text(json.dumps(approval,indent=2)+'\n',encoding='utf-8')
    print(approval)

if __name__=='__main__':
    approve()
