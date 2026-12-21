"""Tie passing reports to the local D outfit and hair before making the switcher."""
from pathlib import Path
from hashlib import sha256
import json

build=Path(__file__).resolve().parent.parent/'build'
outfit=build/'Outfit690'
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
    fit=read('Outfit690/fit.json')
    poses=fit['current']
    check(len(poses)==15 and poses.keys()==fit['sleeves'].keys(),'Shoulder sweep')
    for pose,row in poses.items():
        check({'back','collar','straps','back_tape_1','back_tape_-1','leaf_1','leaf_-1','cup_side',
               'cup_front','rim','scallops'}<=row.keys(),pose)
        check(all(r['count'] and not r['below'] for r in row.values()),pose)
        check(not fit['sleeves'][pose]['refit'],pose)
    hands=read('Hands690/validation.json')
    lateral=read('Hands690/lateral.json')
    joints=read('Joints690/joints-690.json')
    contacts=read('Compatibility690/check690.json')
    boots=read('Boots690/check690.json')
    lining=read('Coverage690/check690.json')
    previous=build/'Outfit689/DragonD_Experimental/DragonD_02_Outfit_P.ucas'
    prior_hands=json.loads((build/'Hands689/validation.json').read_text())
    check(contacts['baseline_sha256']==digest(previous),'Baseline package')
    check(boots['version']=='690' and boots['scene_sha256']==digest(scene),'Shoe scene mismatch')
    check(boots['ankle_tests']==20 and boots['cords_per_boot']==14,'Shoe samples')
    dimensions=fit['measurements_cm']['proportions']
    for key in ('flare_cm','collar_cm','bodice_cm','eyelet_pitch_std'):
        check(dimensions['after'][key]<dimensions['before'][key],key)
    names={'CH_P_EVE_09','CH_P_EVE_09_NoHair'}
    check(joints['scene_sha256']==digest(scene) and joints['version']=='690','Joint scene mismatch')
    check(names==hands.keys()==lateral.keys()==joints['variants'].keys()==set(contacts['variants']),'Variants')
    check(names==lining.keys()==boots['variants'].keys(),'Garment variants')
    for name in names:
        check(hands[name]['hand_sha256']==prior_hands[name]['hand_sha256'],'Hand shape or grip changed')
        c=lining[name]
        check(c['continuous_edges']==11464 and c['opposite_triangles']=={'0':3456,'1':4840,'70':4840},
              'Missing lining or waist seam')
        check(len(c['poses'])==13 and len({tuple(r['degrees']) for r in c['poses']})==13,'Stride tests')
        for r in c['poses']:
            check(r['waist_rays']==672 and r['bottom_rays']==441 and r['cloth_hits']>0 and
                  set(r['liner_contacts'])=={'0','1','70'} and not any(r['liner_contacts'].values()),
                  (name,r['degrees']))
        for side in 'LR':
            rows=boots['variants'][name][side]
            check(sorted(r['angle'] for r in rows)==[-32,-25,0,25,32],(name,side))
            check(all(not r['wall_contacts'] and r['min_stocking_sample_mm']>2.5 and
                      r['min_lace_axis_mm']>.35 for r in rows),(name,side))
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
                  clothing_check=True,hair_preserved=True,coverage_check=True,boots_check=True)
    (outfit/'approved.json').write_text(json.dumps(approval,indent=2)+'\n',encoding='utf-8')
    print(approval)

if __name__=='__main__':
    approve()
