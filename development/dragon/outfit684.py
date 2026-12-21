"""D 6.8.4. Refit the upper silhouette and shoulder girdle from the fitted 683 dress."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from geometry import *
from body68 import coords
from mathutils.bvhtree import BVHTree
import binding, dress
source=root/'build/Outfit683'
work=root/'build/Outfit684'
spec=json.loads((source/'exports.json').read_text())
assert spec['body_study'] and spec['fit']=='683'

def fade(p,a,c):
    s=np.clip((p-a)/(c-a),0,1)
    return s*s*(3-2*s)

def gauss(p,center,r):
    return np.exp(-.5*((p-center)/r)**2)

def contour(name,points):
    # A single field fits skin, sleeves, corset, embroidery and stays.
    # The upper-arm and neck pivots keep their native rest locations.
    x,y,z=points.astype(float).T
    a=np.abs(x)
    arm=fade(a,9.3,16.3)*fade(y,-8,-1)
    if name=='Arms':
        arm[:]=1
    elif name=='Corsetry':
        arm[:]=0
    # 09 measures 20.6 / 22.7 at the lower band and bust. Keep ease
    # for the lined bodice, fading into the 683 skirt and the clasp.
    waist=fade(z,108,120)
    thorax=waist*(.079+.069*gauss(z,127,6.2))*(1-fade(z,136,146.3))
    upper=fade(z,119,135)*(1-fade(z,146,150))
    # Fit the deltoid around the shoulder joint, not around the midline.
    # This limits the reduction on the inside of each sleeve.
    pivot=pos['Bip001-L-UpperArm']
    elbow=pos['Bip001-L-Forearm']
    axis=pivot.x+(elbow.x-pivot.x)*np.clip((pivot.z-z)/(pivot.z-elbow.z),0,1)
    sleeve=fade(z,108,126)
    dx=((.14+.23*upper)+(.115+.034*upper)*(a-axis))*sleeve
    if name=='Arms':
        dx+=.102*np.maximum(a-axis,0)*gauss(z,134.9,2.8)
    dx=dx*arm+a*thorax*(1-arm)
    dx+=.37*gauss(z,143.5,3.4)*fade(a,6,12)
    # Incline the acromion toward the arm instead of a flat shoulder shelf.
    dz=-(.98*fade(a,5.6,12.7)+.39*fade(a,10.2,15.5))*fade(z,137.5,146.3)
    dz*=fade(y,-7.8,-2.6)
    # Concave lumbar contour and a raised scapular plane on each side.
    # The under-collar recess keeps the back of the neck inside the welt.
    rear=fade(y,-.5,5.4)*(1-arm)
    lumbar=1.91*gauss(z,121.4,5.4)*fade(z,108,115)
    nape=1.13*gauss(z,146.25,1.99)*gauss(a,0,7.6)
    dy=-(lumbar+nape)*rear
    ridge=6.35+.181*(z-137.5)
    blades=.69*gauss(a,ridge,2.23)*gauss(z,137,3.7)
    fold=.14*gauss(a,8.5,1.9)*gauss(z,140.7,1.7)
    spine=.36*gauss(a,0,1.11)*gauss(z,138.5,4.31)
    dy+=(blades+fold-spine)*fade(y,1.75,5.4)*fade(z,130.5,135.3)
    # Ease the outer shoulder and the bicep, keeping the elbow and wrist
    # motion centered. Carry the same profile through the sleeve folds.
    dy-=.087*(y-1.85)*arm*sleeve
    # Reduce side fullness where the outer panel meets the armhole.
    dy+=.39*gauss(z,134,4.25)*fade(-y,6,13)*fade(a,2.4,11)
    # Blend the upper edge of the clavicle into the natural notch.
    dy-=.18*gauss(z,143.35+.105*a,.54)*gauss(a,6.1,2.95)*fade(-y,2,5)
    dy+=.15*gauss(z,142.54+.105*a,.61)*gauss(a,6.4,2.85)*fade(-y,2,5)
    result=np.stack([x-np.sign(x)*dx,y+dy,z+dz],axis=1).astype('f')
    if name=='Corsetry':
        # Preserve the entire collar assembly exactly, including the jewel.
        result[:D['Corsetry'][-1][26][1]]=points[:D['Corsetry'][-1][26][1]]
    result[(z<=108)|(z>=149.9)]=points[(z<=108)|(z>=149.9)]
    return result

def back_panel(points):
    # Keep the edge continuous between shoulder blades. The old rear band
    # cut through the skin at the center, leaving a rectangular opening.
    a,c,_=D['Corsetry'][-1][198]
    ring=points[a:c].reshape(-1,64,3)
    x,y,z=ring.transpose(2,0,1)
    center=gauss(x,0,4.1)
    weight=fade(z,128.7,132.0)*fade(y,2.9,5.45)
    y+=weight*(.105+.46*center)
    z-=weight*(.24+1.04*center)
    return points

def apply(objects,sculpt=None):
    dress.create()
    for name,key in [('Torso','upper'),('Hands','palm')]:
        D[name][-1][:]=[(0,len(objects[name].data.vertices),key)]
    for name,obj in objects.items():
        assert len(obj.data.vertices)==D[name][-1][-1][1]
    for name in ('Torso','Arms','Corsetry'):
        mesh=objects[name].data
        original=coords(mesh.vertices)
        new=contour(name,original)
        if name=='Corsetry':back_panel(new)
        assert np.isfinite(new).all()
        mesh.vertices.foreach_set('co',new.ravel())
        mesh.update()
        assert not mesh.validate(verbose=True)
    if sculpt is not None:sculpt(objects)
    b.context.view_layer.update()
    tree=BVHTree.FromObject(objects['Torso'],b.context.evaluated_depsgraph_get())
    standard=binding.bind_weights
    def fit_weights(bind,p):
        if bind in ('Bip001-L-Arm','Bip001-R-Arm') and p.z>121 and abs(p.x)<16:
            # Blend only the tucked edge of the sleeve. Its skin attachment
            # shares some weight with the ribs when the shoulder swings.
            hit,_,_,_=tree.find_nearest(p)
            u=smooth((p.z-121.)/5.)*smooth((16.-abs(p.x))/2.75)
            return binding.mix(standard(bind,p),fit_weights('upper',hit),u)
        if bind not in ('upper','fit684'):
            return standard(bind,p)
        x,y,z=p
        a=abs(x)
        if bind=='upper':
            side='L' if x>0 else 'R'
            shoulder=smooth((a-8.27)/6.58)*smooth((y+8.93)/6.51)
            elbow=smooth((a-10.7)/5.6)*smooth((136.2-z)/6.7)
            return binding.mix(standard('torso',p),standard('Bip001-'+side+'-Arm',p),max(shoulder,elbow))
        t=smooth((z-128.3)/4.2)*smooth((a-5.5)/2.2)
        if t==0:return standard('torso',p)
        hit,n,f,d=tree.find_nearest(p)
        u=smooth((1.1-d)/.64)
        return binding.mix(standard('torso',p),fit_weights('upper',V(p).lerp(hit,u)),t)
    ranges=D['Corsetry'][-1]
    for i in range(27,197):
        a,c,k=ranges[i]
        assert k=='torso'
        ranges[i]=(a,c,'fit684')
    binding.bind_weights=fit_weights

if __name__=='__main__':
    b.ops.wm.open_mainfile(filepath=str(source/'D-attachments.blend'))
    b.context.preferences.filepaths.save_version=0
    objects={n:b.data.objects[n] for n in spec['outfit']}
    apply(objects)
    import hands684
    hands684.rebuild(objects)
    b.context.view_layer.update()
    work.mkdir(exist_ok=True)
    b.ops.wm.save_as_mainfile(filepath=str(work/'D-attachments.blend'))
    if 'export' in sys.argv:
        binding.out=work
        names=spec['outfit']
        parts=[binding.export(objects,n,names) for n in (body,body+'_NoHair')]
        for part,prior in zip(parts,spec['parts']):
            assert all(part[k]==prior[k] for k in ('name','path','skeleton','bones'))
            assert part['triangles'].keys()==prior['triangles'].keys()
            assert all(n=='Porcelain' or a==prior['triangles'][n] for n,a in part['triangles'].items())
        (work/'exports.json').write_text(json.dumps(dict(body_study=True,fit='684',parts=parts,outfit=names),indent=2))
