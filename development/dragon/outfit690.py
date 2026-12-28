"""D 6.9.0. Refit the dress without changing the skeleton or the accepted hands."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import *
from body68 import coords
from outfit684 import fade,gauss,spec
from outfit_parts690 import raise_waist,append_geometry
from mathutils.bvhtree import BVHTree
import numpy as np
import binding,outfit689

work=root/'build/Outfit690'

def mesh_points(ob,p):
    assert np.isfinite(p).all()
    ob.data.vertices.foreach_set('co',np.ascontiguousarray(p,dtype='f').ravel())
    ob.data.update()
    assert not ob.data.validate()

def patch(p,i):
    a,c,_=D['Corsetry'][-1][i]
    return p[a:c]

def profile(ob):
    p=coords(ob.data.vertices)
    x,y,z=p.astype(float).T
    a=abs(x)
    # Bring the underwire forward into the cup rather than leaving a pointed
    # underside. A shallower outer edge follows the curve into the side band.
    front=fade(-y,2.45,6.45)*(1-fade(a,10.9,12.35))
    panel=front*fade(z,122.8,126.3)*(1-fade(z,138.3,142.7))
    flank=fade(a,6.7,10.75)*fade(-y,1.25,4.35)*(1-fade(a,11.55,13.1))
    under=gauss(z,126.2,2.45)*gauss(a,5.1,4.2)
    dz=.59*under*front+.35*gauss(z,125.16,1.41)*gauss(a,5.47,3.62)*front-.89*flank*gauss(z,137.64,2.78)
    dy=-.39*under*front-.29*panel*gauss(z,130.5,2.1)*gauss(a,5.45,4.8)
    dx=np.sign(x)*fade(a,0,2)*(.19*panel*gauss(a,7.6,3.2)*gauss(z,131.2,3.63)
                  -.33*flank*gauss(z,137.4,2.45))
    # Fair the two changes in slope under the harness. Shift some of the
    # steepest part up and smooth the hollow on either side of the sternum.
    ridge=gauss(a,5.73,3.30)*front
    dy+=ridge*(.62*gauss(z,138.62,1.17)-.85*gauss(z,141.01,.88))
    dy+=.135*gauss(z,144,.47)*gauss(a,6,2.95)*front
    dz-=.31*gauss(z,137.4,1.95)*ridge
    if ob.name=='Corsetry':
        # Ease the concavity just above the waist. The join at the skirt,
        # including its small outward flare, stays shared with the lining.
        ease=fade(z,111,116.9)*(1-fade(z,121.6,126.2))
        dx+=x*(.020*ease+.057*gauss(z,120,1.13)-.032*gauss(z,114.2,1.86))
        dy+=.31*ease*fade(y,-.4,3.7)-.18*gauss(z,118.8,2.56)*fade(-y,6,10)
    mesh_points(ob,np.stack((x+dx,y+dy,z+dz),axis=1))

def collar(p):
    # Fit to the lower neck, with a nearly vertical edge. Measure radii in
    # the actual fitted outfit rather than using the unscaled pattern.
    shell=patch(p,0).reshape(-1,64,3)
    h=shell[:,:,2].mean(1).copy()
    rx=np.ptp(shell[:,:,0],axis=1)*.5
    ry=np.ptp(shell[:,:,1],axis=1)*.5
    mid=shell[:,:,1].mean(1).copy()
    def transform(v):
        x,y,z=v.astype(float).T
        u=np.clip((z-h[0])/(h[-1]-h[0]),0,1)
        new_z=z+1.82*(1-u)
        cx=np.interp(z,h,rx)
        cy=np.interp(z,h,ry)
        ny=np.interp(z,h,mid)
        width=4.19+.86*(1-u)**1.47
        depth=4.31+.47*(1-u)**1.55
        v[:,0]=x*width/cx
        v[:,1]=(y-ny)*depth/cy-.13+.15*(1-u)
        v[:,2]=new_z
    transform(p[:D['Corsetry'][-1][16][1]])
    # Keep the pendant on the sternum. Taper the connecting gold chain.
    link=patch(p,17).reshape(4,-1,3)
    link[:,:,1]+=np.array([.67,.24,.04,0])[:,None]
    link[:,:,2]+=np.array([1.46,.84,.36,0])[:,None]
    # Bring the ends of both rear tapes under the new hem.
    a=D['Corsetry'][-1][337][1]
    rear=p[a:]
    t=fade(rear[:,2],143.92,147.14)*fade(rear[:,1],1,3)
    rear[:,2]+=1.59*t
    rear[:,1]-=.66*t
    # Preserve each strip's original thickness and side stitches.
    intervals=json.loads((work/'trim.json').read_text())
    for sign in (-1,1):
        start,end=intervals['back_tape_'+str(sign)]
        assert end-start==1482
        raw_y=p[start:end,1].copy()
        tape=p[start:start+912].reshape(-1,16,3)
        for row in range(10):
            h=tape[row,:,2].mean()
            d=np.interp(h,[144.,145.,146.,147.,148.,148.8],[6.38,6.03,5.77,5.48,5.08,4.72])
            x,y,_=tape[row].mean(0)
            delta=d-y-.08*x*x+.234*(sign==1)*bell(row-8.6,3.8)
            tape[row,:,1]+=delta
            for j in (0,285):
                k=start+912+j+row*5
                p[k:k+5,1]+=delta
        correction=.16*gauss(p[start:end,2],147.13,.89)
        p[start:end,1]=.58*p[start:end,1]+.42*(raw_y+correction)

def front_tapes(p,skin):
    # A fair centre line and a continuous skin-side offset for each ribbon.
    # Preserve both the cross-section and all four existing UV strips.
    for i,n in ((27,12),(28,10),(29,12),(30,10)):
        tape=patch(p,i).reshape(-1,n,3)
        centres=tape.mean(1).astype(float)
        z=centres[:,2]
        high=fade(z,144.57,147.65)
        tape[:,:,2]+=(1.06*high)[:,None]
        tape[:,:,0]*=(1-.098*high)[:,None]
        # Use all points along the fabric width, particularly at the turn
        # above the side seam. Smooth the clearance envelope from above.
        y=centres[:,1].copy()
        for k,row in enumerate(tape):
            base=[]
            for x,d,h in row:
                q=skin.ray_cast((x,-25,h),(0,1,0))[0]
                if q is not None:base.append(q.y-(d-y[k])-.136)
            if base:y[k]=min(base)
        y=np.minimum(y,centres[:,1]+.27)
        y=np.minimum(y,-3.66*high)
        if n==12:
            h=tape[:,:,2].mean(1)
            y=np.minimum(y,-np.interp(h,[140,141,142,143,144,145,146,147,148,149],
                                          [7.4,7.12,6.78,6.52,6.56,6.41,6.05,5.46,4.66,3.5]))
        y[-1]=min(y[-1],centres[-1,1]-.05)
        for _ in range(13):
            y[1:-1]=np.minimum(y[1:-1],.25*y[:-2]+.5*y[1:-1]+.25*y[2:])
        tape[:,:,1]+=(y-centres[:,1])[:,None]
        # Tuck the lateral section under the moving locks, leaving the
        # crossing at the pendant and the shoulder seam undisturbed.
        x,z=tape[:,:,0],tape[:,:,2]
        tape[:,:,1]+=.12*np.exp(-((np.abs(x)-5.75)/1.6)**2-((z-143.05)/1.22)**2)
        if n==12:tape[:,:,1]+=.183*gauss(z,146.94,.97)

def relace(p):
    # Evenly spaced eyelets on the shortened front, laid on the actual
    # curved surface. Sample the crossings separately from the eyelets.
    sheet=patch(p,199).reshape(-1,108,3)
    def point(x,h,depth):
        xgrid=[np.interp(h,row[:,2],row[:,0]) for row in sheet.transpose(1,0,2)[:9]]
        ygrid=[np.interp(h,row[:,2],row[:,1]) for row in sheet.transpose(1,0,2)[:9]]
        return np.array([x,np.interp(abs(x),xgrid,ygrid)-depth,h])
    for first,s in ((212,-1),(254,1)):
        for j in range(8):
            at=first+3*j
            if j==7:at-=1
            h=110.65+2.55*j
            x=s*(1.96+.85*bell(h-110,3.81))*(-1 if j==7 else 1)
            for i,d in ((at,.385),(at+1,.574)):
                beads=patch(p,i)
                beads+=point(x,h,d)-beads.mean(0)
            if j==7:continue
            cord=patch(p,at+(4 if j==6 else 2)).reshape(5,7,3)
            for k,row in enumerate(cord):
                t=k/4
                level=h+2.55*t
                a=s*(1.96+.85*bell(level-110,3.81))*(1-2*t)
                row+=point(a,level,.395+(.19+.097*s)*sin(pi*t))-row.mean(0)

def finish(ob):
    p=coords(ob.data.vertices)
    # A curved wing connects the cup to the underarm band. Carry piping
    # around the side instead of ending the binding at the cup corner.
    wing=patch(p,198).reshape(-1,64,3)
    x,y,z=wing.copy().transpose(2,0,1)
    blend=fade(z,126.7,133.01)*gauss(y,-4.25,2.66)*fade(abs(x),6,9)
    wing[:,:,2]+=2.56*blend
    wing[:,:,0]-=.22*blend*np.sign(x)
    mesh_points(ob,p)
    group('Details690','torso')
    for s in (-1,1):
        def edge(k):
            return V(wing[-1,k*s])+V((s*.053,.004,.014))
        wire([edge(k) for k in range(11,22)],.116,onyx,8)
        wire([edge(k)-V((0,0,.26)) for k in range(11,22)],.052,woven,6)
        # Gold fastenings and stylized leaf stitches follow the grain
        # between the two outer stays, like those on the sleeve.
        panel=patch(p,199).reshape(-1,108,3)
        def on_seam(u,h,lift=.084):
            j=int(u)
            k=int(h)
            def at(row):
                return V(panel[row,s*j]).lerp(V(panel[row,s*(j+1)]),u-j)
            pt=at(k).lerp(at(k+1),h-k)
            return pt+V((s*sin(u*TAU/108),-cos(u*TAU/108),.18*(h<14)))*lift
        for col in [7.3,14.42]:
            def stem(t):return col+.68*sin(t*TAU*1.65)
            wire([on_seam(stem(j/52),5.7+j*.48) for j in range(53)],.048,guipure,5)
            for j in range(7):
                t=(j+.44)/8.
                sign=(-1)**j
                a=stem(t)
                def leaf(w,d):
                    return on_seam(a+sign*(1.22*w+d*.325*sin(w*pi)),5.7+t*25+2.8*w+.32*sin(pi*w),.104)
                wire([leaf(i/8,1) for i in range(9)]+[leaf(i/8,-1) for i in range(7,-1,-1)],.042,woven,5)
                if not j%2:
                    ball(on_seam(a,5.7+t*25,.12),(.101,.087,.115),filament,8,5)
    append_geometry(ob,'Details690')

def upper(objects):
    for name in ('Torso','Corsetry'):profile(objects[name])
    b.context.view_layer.update()
    tree=BVHTree.FromObject(objects['Torso'],b.context.evaluated_depsgraph_get())
    ob=objects['Corsetry']
    p=coords(ob.data.vertices)
    relace(p)
    collar(p)
    front_tapes(p,tree)
    mesh_points(ob,p)
    finish(ob)
    # Turn the upper edge outward over the side seam, maintaining the
    # original contact weights beneath the added thickness of the binding.
    points=coords(ob.data.vertices)
    before=points.copy()
    x,y,z=points.astype(float).T
    dx=np.sign(x)*.156*np.exp(-.5*(((abs(x)-10.26)/1.12)**2+((y+4.24)/1.23)**2+((z-136.83)/1.35)**2))
    dx[np.abs(dx)<.00001]=0
    points[:,0]+=dx
    seam={tuple(points[j]):V(before[j]) for j in np.flatnonzero(dx)}
    mesh_points(ob,points)
    b.context.view_layer.update()
    # Stabilize the outside of the fitted panel when the upper arm is
    # raised. The armhole, sleeves and shoulders keep their existing weights.
    base=binding.bind_weights
    def attachment(key,q):
        if key=='fit684':q=seam.get(tuple(q),q)
        weights=base(key,q)
        if key in ('upper','fit684'):
            amount=.22*smooth((-q.y-2.55)/2.65)*smooth((12.93-abs(q.x))/2.2)*smooth((143-q.z)/3.)
            if amount:return binding.mix(weights,base('torso',q),amount)
        return weights
    binding.bind_weights=attachment

def skirt_stitches(ob):
    # Fit the paired leaves to the folds of both flounces. Reuse the
    # central satin beads and allow the hem to keep its existing movement.
    p=coords(ob.data.vertices)
    group('Braid690','skirt')
    for layer in (1,70):
        a,c,_=D['Skirt'][-1][layer]
        folds=p[a:c].reshape(11,242,3)
        for panel in range(22):
            centre=panel*11
            def at(offset,h):
                x=centre+offset
                k=int(np.floor(x))
                j=int(h)
                def point(row):
                    return V(folds[row,k]).lerp(V(folds[row,k+1]),x-k)
                v=point(j).lerp(point(j+1),h-j)
                return v+.105*V((v.x,v.y+.65,.085)).normalized()
            for side in (-1,1):
                # A small return scroll either side of each teardrop.
                def bud(t,d):
                    u=(1.95+.77*t+.51*d*sin(t*pi))
                    h=4.75-.94*t-.09*d*sin(pi*t)
                    return at(side*u,h)
                wire([bud(t/6,1) for t in range(7)]+[bud(t/6,-1) for t in reversed(range(6))],
                     .047,woven,5)
                wire([at(side*(1.95-1.54*t/8),4.75+.69*t/8+.1*sin(t*pi/8))
                      for t in range(9)],.047,filament,5)
    append_geometry(ob,'Braid690')

def assemble():
    objects=outfit689.prepare(work)
    raise_waist(objects)
    upper(objects)
    if 'draft' not in sys.argv:
        import coverage690,boots690
        skirt_stitches(objects['Skirt'])
        coverage690.apply(objects)
        boots690.apply(objects)
    b.context.view_layer.update()
    return objects

if __name__=='__main__':
    objects=assemble()
    b.ops.wm.save_as_mainfile(filepath=str(work/'D-attachments.blend'))
    if 'export' in sys.argv:
        assert 'draft' not in sys.argv
        binding.out=work
        names=spec['outfit']
        for name in names:
            ranges=D[name][-1]
            assert ranges[0][0]==0 and ranges[-1][1]==len(objects[name].data.vertices),name
            assert all(j[1]==k[0] for j,k in zip(ranges,ranges[1:]))
        parts=[binding.export(objects,n,names) for n in (body,body+'_NoHair')]
        for part,prior in zip(parts,spec['parts']):
            assert all(part[k]==prior[k] for k in ('name','path','skeleton','bones'))
            assert part['triangles'].keys()==prior['triangles'].keys()
        (work/'exports.json').write_text(json.dumps(dict(body_study=True,fit='690',parts=parts,outfit=names),indent=2))
