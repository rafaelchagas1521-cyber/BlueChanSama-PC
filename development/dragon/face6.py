"""D facial attachments. The game supplies the entire face and eye meshes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import *

work=root/'build/face6'
work.mkdir(exist_ok=True)

cheek_scale=material('CheekScale',(.125,.226,.439),.445,.035)

# Center, half width, length and lean in cm. The bottom plates curve back
# toward the temple. Tiny offsets break the straight edges of the rows.
plates=[
    (4.312,155.32,.083,.476,.058),(4.674,155.566,.096,.54,.085),
    (4.325,155.738,.155,.818,.071),(4.74,156.021,.138,.819,.095),
    (4.131,156.31,.197,.887,.128),(4.495,156.475,.211,.948,.167),
    (4.896,156.736,.157,.84,.102),
    (3.956,156.892,.234,.803,.185),(4.352,157.093,.249,.86,.154),
    (4.757,157.219,.196,.808,.144),(5.087,157.439,.119,.631,.109),
    (3.573,157.224,.207,.516,.179),(3.985,157.461,.256,.689,.197),
    (4.447,157.612,.233,.743,.165),(4.832,157.734,.176,.618,.132),
    (5.108,157.911,.123,.512,.098),
    (4.167,157.892,.135,.407,.111),(4.505,158.001,.152,.436,.103),
    (4.827,158.121,.107,.374,.081)]

def scale_uv(i,t,f):
    # Nineteen separate islands. Pad all four edges for mip filtering.
    col,row=i%4,i//4
    return (col+.5+.419*f)/4,1-(row+.5+.831*(.5-t))/5

def face_scales(contact):
    group('Cheek','head')
    for s in (-1,1):
        for i,(cx,cz,w,h,lean) in enumerate(plates):
            rows=[];uv=[]
            for j in range(13):
                t=j/12
                width=.034+.98*max(0,sin(pi*t))**.687*(.53+.897*t)
                row=[];coords=[]
                for u in range(11):
                    f=u/5-1
                    x=cx+lean*(2*t-1)+w*f*width+.097*w*sin(pi*t)*cos(i*.8)
                    z=cz+h*(t-.5)+width*min(1.,w/.196)*(-.076*f+.034*f*f*(1-1.8*t))
                    # Coarse design surface. Only a signed clearance correction is
                    # requested at these original points. No native vertices or UVs.
                    d=x-4.36
                    y=-8.03+.793*d+.327*d*d+.175*(z-156.96)**2-.17*d*(z-156.96)
                    contact.append([s*x,y,z])
                    # Lift overlapping tips clear of the plate immediately below.
                    # Roll the rim back into the skin. The upper row is
                    # shallow and the lower tip overlaps the next root.
                    lip=.013+.030*(1-t)+.015*sin(pi*t)**.72*(1-.91*abs(f)**2.1)
                    lip+=.006*(i/18)+.004*sin(i*2.41)**2-.006*abs(f)**3*sin(pi*t)
                    row.append(V((s*x,y-lip,z)))
                    coords.append(scale_uv(i,t,f))
                rows.append(row);uv.append(coords)
            grid(rows,cheek_scale,loop=False,uv=uv,reverse=s<0)

def conform(contact):
    shifts=json.loads((work/'offsets.json').read_text())
    coords,polys=D['Cheek'][:2]
    assert len(coords)==len(contact)==len(shifts)
    assert contact==json.loads((work/'contact.json').read_text())
    for p,dy in zip(coords,shifts):p.y+=dy
    # Each tip lies over the row below. Keep even the smallest shared edges
    # apart, displacing only a small neighbourhood of each overlap.
    from mathutils.bvhtree import BVHTree
    groups=D['Cheek'][-1]
    level={idx:n for n,(a,b,_) in enumerate(groups) for idx in range(a,b)}
    for _ in range(24):
        tree=BVHTree.FromPolygons(coords,polys)
        cross=[(a,b) for a,b in tree.overlap(tree) if level[polys[a][0]]<level[polys[b][0]]]
        if not cross:break
        change={}
        for a,b0 in cross:
            for region,s in [(a,1),(b0,-1)]:
                first,last,_=groups[level[polys[region][0]]]
                center=sum((coords[k] for k in polys[region]),V((0,0,0)))*.25
                for k in range(first,last):
                    dist=(coords[k]-center).length
                    if dist<.22:
                        delta=s*.0038*bell(dist,.106)
                        if abs(delta)>abs(change.get(k,0)):change[k]=delta
        for k,dy in change.items():
            depth=contact[k][1]+shifts[k]
            coords[k].y=min(depth-.012,max(depth-.069,coords[k].y+dy))
    print('Scale intersections',len(cross))
    assert not cross,'Intersecting cheek plates'
    checks=[tuple(v) for v in coords]
    for face in polys:
        a,b0,c,d=(coords[j] for j in face)
        for p in ((a+b0+c)/3,(a+c+d)/3,(a+b0+d)/3,(b0+c+d)/3,(a+c)/2):
            checks.append(tuple(p))
    (work/'check.json').write_text(json.dumps(checks))

def attach_ear(s):
    # Extend the helix alone. Leave the natural lobe and the concha visible.
    section=[(0,6.16,-.69,159.39,156.21,.33),(.14,6.98,-.96,160.24,155.87,.57),
             (.265,7.71,-.6,160.41,156.27,.65),(.49,8.92,.18,160.53,157.22,.516),
             (.77,10.66,1.25,160.45,158.57,.323),(.93,11.76,1.93,160.31,159.67,.153),
             (1,12.24,2.26,160.226,160.185,.024)]
    def surface(t,f,front=True):
        x,y,hi,lo,w=interp(t,section)
        z=.5*(hi+lo+f*(hi-lo))
        rim=.56*bell(f-.77,.154)+.37*bell(f+.724,.232)
        bowl=.46*bell(f-.03,.45)*bell(t-.36,.159)
        off=w*sqrt(max(0,1-f*f))*(.69+rim-bowl if front else -.66)
        return V((s*(x+.38*off),y-off,z))
    rows=[[surface(i/40,cos(j*TAU/48),j<24) for j in range(48)] for i in range(41)]
    grid(rows,auricle,reverse=s<0,caps=True)
    trace=[(.148,.30),(.211,.657),(.345,.764),(.601,.797),(.828,.711),(.977,.153)]
    tube([surface(t,f) for t,f in trace],[.033,.111,.146,.108,.056,.009],skin,10,24,.77)

def frame():
    import head
    from hair import locks
    locks()
    # V5 eyes were centred at 162.2. The stock lids lie near 159.2.
    # Bring down the crown with them, preserving the length below the collar.
    for name in ['Hair','Crystal']:
        if name=='Crystal':head.horns()
        coords=D[name][0]
        # Pick the side of the ear once for each connected lock. Moving single
        # vertices to the nearest side can stretch a ribbon across the ear.
        rear=set()
        if name=='Hair':
            for first,last,_ in D[name][-1]:
                local_y=[p[1] for p in coords[first:last] if 156<p[2]<166]
                if local_y and sum(local_y)/len(local_y)>-2.9:
                    rear.update(range(first,last))
        for i,raw in enumerate(coords):
            x,y,z=raw
            a=abs(x);s=1 if x>0 else -1
            w=smooth((z-146)/15)
            top=smooth((z-163)/13)
            x*=1-w*.127
            z-=w*(3.05+1.47*top)
            # Set the fringe in front of the brow and tuck the inner cap inside
            # the forehead. Keep the hair behind the helix, not through it.
            toward=smooth((-y-1.8)/4.11)
            y=y*(1-.097*w)-w*(.89+toward*1.176)
            if name=='Hair':
                if i<36*19 and y<0:
                    y+=1.33*smooth((165-z)/6)
                frame=smooth((a-5.1)/.83)*smooth((-y-4.18)/1.38)*bell(z-156.7,3.427)
                x+=s*frame*max(0,5.83-abs(x))
                pocket=smooth((z-151.25)/3.3)*smooth((165.4-z)/3.72)
                if i<36*19:
                    x*=1-.27*pocket
                elif pocket>0:
                    pocket*=smooth((abs(x)-4.21)/1.11)
                    if i in rear:y+=pocket*max(0,1.94+.67*(abs(x)-7)-y)
                    else:y-=pocket*max(0,y+3.12)
            coords[i]=V((x,y,z))
    group('Points','head')
    for s in (-1,1):attach_ear(s)

def head_space():
    # The socket is unrotated on Bip001-Head. Remove the 4.5 degree rest
    # tilt, including the small head origin offset, before FBX export.
    info,mats,_=skeleton('CH_P_EVE_Face_Jali3')
    h=mats[next(i for i,m in enumerate(info) if m['name']=='Bip001-Head')]
    r=skeleton('EVE_HR_01')[1][0]
    flip=Matrix.Diagonal((1,-1,1,1))
    return flip@r@h.inverted()@flip@Matrix.Rotation(pi/2,4,'Z')

def assemble():
    import make, dress, binding
    frame()
    scene=b.context.scene
    # Only link the already approved non-facial parts from the V5 local file.
    body_names=['Torso','Arms','Hands','Legs','Boots','Tail','Corsetry','Skirt']
    with b.data.libraries.load(str(root/'models/D-sculpt.blend'),link=False) as (src,dst):
        assert set(body_names)<=set(src.objects)
        dst.objects=list(body_names)
    for ob in dst.objects:scene.collection.objects.link(ob)
    for key in {name for _,_,_,ms,_ in D.values() for name in ms}:
        if key not in b.data.materials:
            mat=b.data.materials.new(key)
            mat.diffuse_color=(*materials[key]['color'],1.)
    objects=make.create()
    objects.update({o.name:o for o in dst.objects})
    dress.create()  # regenerate the weight ranges for the unchanged V5 objects
    for name,bind in [('Torso','upper'),('Hands','palm')]:
        D[name][-1][:]=[(0,len(objects[name].data.vertices),bind)]
    for name in body_names:
        assert len(objects[name].data.vertices)==D[name][-1][-1][1],name
    # The stock jaw includes a neck. Recess only the old internal neck cap
    # behind the collar to stop it coming through the new jaw in profile.
    torso=objects['Torso'].data
    for v in torso.vertices:
        x,y,z=v.co
        if z>147.1:
            t=smooth((z-147.1)/2.83)
            v.co.x*=1-.51*t
            v.co.y=(y-.42)*(1-.52*t)+.42-.58*t
            v.co.z-=max(z-150,0)*.677
    torso.update()
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(work/'D-attachments.blend'))
    outfit=body_names+['Cheek']
    hair=['Hair','Crystal','Points']
    binding.out=work
    parts=[binding.export(objects,name,outfit) for name in [body,body+'_NoHair']]
    transform=head_space()
    parts.append(binding.export(objects,'EVE_HR_01',hair,hair_space=transform))
    spec=dict(parts=parts,outfit=outfit,hair=hair,hair_space=[list(row) for row in transform])
    (work/'exports.json').write_text(json.dumps(spec,indent=2))

if __name__=='__main__':
    contact=[]
    face_scales(contact)
    if sys.argv[-1]=='contact':
        (work/'contact.json').write_text(json.dumps(contact))
    elif sys.argv[-1]=='assemble':
        conform(contact)
        assemble()
    else:raise ValueError('Pass contact or assemble')
