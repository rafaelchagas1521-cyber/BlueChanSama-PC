"""D 6.8.4, a continuous control cage with articulated webbing and sculpted nails.
All coordinates are in artist space (cm), fitted over the game's joint pivots.
"""
import bmesh
from mathutils.bvhtree import BVHTree
from geometry import *
from functools import lru_cache
import binding


def enable():
    # Keep the garment's existing weight function. Ranges on Hands carry
    # subdivided control weights. Only nail ranges use the finger name.
    original=binding.bind_weights
    if getattr(original,'hand684',False):return
    def bind(key,p):
        if isinstance(key,dict):return key
        if key.startswith('Bip001-') and 'Finger' in key:
            return {key+'2':1.}
        return original(key,p)
    bind.hand684=True
    binding.bind_weights=bind


def mix(a,c,t):
    v=defaultdict(float)
    for d,k in ((a,1-t),(c,t)):
        for name,value in d.items():v[name]+=value*k
    return {n:w for n,w in v.items() if w>.0001}


def profile(i):
    k='Bip001-L-Finger'+str(i)
    a,bp,c=[pos[k+t].copy() for t in ('','1','2')]
    if not i:
        # The thumb exits on the palmar side. Keep room for opposition.
        a+=V((1.04,-.33,-.93))
        bp+=V((1.64,-.36,.05))
        c+=V((2.07,-.6,.04))
        end=c+V((.21,-.65,-2.14))
    else:
        # Fan the digits along the metacarpal arch; stagger the little finger.
        a+=V((.84,[-.05,.04,.0,.0,-.04][i],[0,.12,0,.04,.34][i]))
        bp+=V((.83,[-.05,.13,.06,.05,.08][i],.03))
        c+=V((.86,[-.05,.14,.11,.08,.13][i],.02))
        end=c+V(([-.5,-.44,-.94,-1.13,-.90][i],[0,.21,.17,.24,.35][i],
                 [0,-2.15,-2.38,-2.16,-1.94][i]))
    return a,bp,c,end


def frame(i,p,q):
    axis=(q-p).normalized()
    normal=V((.4,-1,0)) if not i else V((1,(0,-.21,-.045,.075,.31)[i],0))
    side=normal.cross(axis).normalized()
    return axis,axis.cross(side),side


def finger(i):
    a,p,c,tip=profile(i)
    # radius across, depth, shift toward dorsum. A shallow paired crease
    # is formed behind each proximal joint, with a fuller volar pad.
    r=(1.11,1.0,1.02,.966,.873)[i]
    sections=[
        (.44, .806,.84,-.025), (.57, .747,.785,-.04),
        (.74, .713,.724,-.038), (.854,.732,.713,-.011),
        (.907,.748,.735,.006), (.94,.753,.713,-.019),
        (.98,.758,.757,.016), (1.03,.757,.769,.031),
        (1.092,.75,.74,.015), (1.146,.722,.682,-.008),
        (1.26,.684,.667,-.025),(1.46,.643,.695,-.052),
        (1.67,.622,.646,-.032),(1.82,.617,.591,.0),
        (1.88,.621,.57,-.023),(1.956,.627,.599,-.003),
        (2.02,.631,.61,.011), (2.093,.629,.584,.007),
        (2.16,.618,.566,-.005),(2.235,.606,.577,-.038),
        (2.34,.594,.602,-.065), (2.48,.575,.618,-.074),
        (2.64,.548,.596,-.067),(2.76,.497,.524,-.045),
        (2.855,.406,.417,-.023),(2.93,.304,.31,-.021),
        (2.982,.167,.166,-.013),(3.,.061,.061,-.013)]
    n=16 if i else 24
    steps=[a,p,c,tip]
    # Smooth bend over two short neighborhoods, retaining bone lengths.
    def center(t):
        k=min(2,int(t))
        v=steps[k].lerp(steps[k+1],t-k)
        for pivot in (1,2):
            h=abs(t-pivot)
            if h<.22:
                v+=(steps[pivot-1]+steps[pivot+1]-2*steps[pivot])*(.22-h)**2/.88
        return v
    for t,w,d,u in sections:
        if t<.90 and not i:continue
        axis,normal,lateral=frame(i,center(t-.09),center(t+.09))
        ring=[]
        for j in range(n):
            ang=TAU*j/n
            x,y=cos(ang),sin(ang)
            pad=smooth((t-2.15)/.25)*smooth((2.95-t)/.21)
            volar=max(0,-x)**2
            indent=volar*(.086*bell(t-.983,.049)+.054*bell(t-1.958,.053))
            crest=.032*max(0,x)**4*bell(t-.69,.21)
            # Slightly flatter nail bed and a more convex fingertip pad.
            front=x*(1+.21*pad*y*y)
            ring.append(center(t)+r*((front*d+u+indent+crest)*normal+(y*w)*lateral))
        yield t,ring


def cuff_point(j,h,flat):
    # Follow the actual oblique axis of the flounced cuff. Sink the end
    # beneath the forearm and blend into the palm below the satin band.
    wrist=pos['Bip001-L-Hand']+V((.83,0,0))
    axis=(wrist-pos['Bip001-L-Forearm']).normalized()
    dorsal=V((0,-1,0)).cross(axis).normalized()
    front=axis.cross(dorsal)
    angle=TAU*j/40
    t,r,shift=((-1.55,1.974,.43),(-.91,2.32,.13),(-.28,2.42,.035),
               (.36,2.36,.0),(1.06,2.25,0),(1.80,2.14,0))[h]
    p=wrist+axis*t+dorsal*(r*sin(angle)-shift)+front*(r*cos(angle))
    return p.lerp(flat,smooth((h-2)/4))


def palm_point(j,z):
    # Elliptical wrist -> flattened, bowed metacarpal arc.
    x0,y0,depth,width=interp(99-z,[
        (-.4,35.81,-1.74,1.88,2.14),(.46,36.19,-1.93,2.16,2.45),
        (1.85,36.90,-2.0,1.93,2.64),(3.15,37.59,-2.02,1.75,2.87),
        (4.85,38.32,-2.07,1.55,3.33),(6.50,38.92,-2.09,1.39,3.59),
        (7.89,39.31,-2.09,1.19,3.66),(8.80,39.39,-2.09,1.08,3.59)])
    a=TAU*j/40
    f=smooth((98.65-z)/6.29)
    u=min(j,40-j)
    y=y0-width*((1-f)*cos(a)+f*interp(u,[(0,1),(1,.987),(2,.94),(3,.868),(4,.752),(8,.202),(12,-.301),(16,-.761),(18,-.936),(19,-.986),(20,-1)])[0])
    x=x0+depth*sin(a)*(1+.58*f*cos(a)**2)
    x-=f*(.38*bell(u-3.5,2.56)+.62*bell(u-17,2.9))
    if j<=20:
        # Four knuckles, extensor ridges, shallow interosseous valleys.
        for m in (4,8,12,16):
            z0={4:90.99,8:91.04,12:91.08,16:91.7}[m]
            x+=.325*bell(z-z0,.446)*bell(u-m,.803)
            x+=.18*bell(z-93.63,2.48)*bell(u-m,.584)
        x+=.087*bell(u-17,1.58)*bell(z-96.2,.79)
    else:
        # Thenar and hypothenar pads around the palm hollow.
        x+=.43*bell(u-9,3.02)*bell(z-94.68,1.39)
        x-=.65*bell(u-3,2.6)*bell(z-95.5,1.7)
        x+=.09*bell(z-93.2-.095*(u-11),.26)*bell(u-8,4.2)
        x-=.37*bell(u-15.5,2.75)*bell(z-94.6,1.63)
        x+=.077*bell(z-92.02-.09*(u-10),.24)*bell(u-12,5.0)
    return V((x,y,z+.64*f*bell(u-16.8,2.48)))


@lru_cache(maxsize=4)
def first(i):return next(finger(i))[1]

def cage():
    v=[]; faces=[]; groups=[]
    def point(p,w):
        v.append(V(p));groups.append(w)
        return len(v)-1
    def bridge(a,c):
        assert len(a)==len(c)
        for j in range(len(a)):faces.append((a[j-1],a[j],c[j],c[j-1]))
    def hand(prefix,s):
        start=len(v)
        palm={prefix+'Hand':1}
        def weight(i,t):
            key=prefix+'Finger'+str(i)
            w=mix(palm,{key:1},smooth((t+.30)/.67))
            w=mix(w,{key+'1':1},smooth((t-.72)/.62))
            return mix(w,{key+'2':1},smooth((t-1.61)/.74))
        # 40 points per loop. Leave a 7 x 5 opening for the thumb saddle.
        rows=[]
        for h,z in enumerate([99.36,98.98,98.22,97.42,96.59,95.72,94.64,93.78,92.95,92.46,91.99,91.54,91.14,90.79,90.36]):
            row=[]
            for j in range(40):
                if 3<h<8 and -5<(j+10)%40-10<2:
                    row.append(None)
                    continue
                p=palm_point(j,z)
                if h<6:p=cuff_point(j,h,p)
                if h>3:
                    p.z+=.68*bell(h-8,2.16)*bell(min(j,40-j),3.77)
                digit=min(4,max(1,round(min(j,40-j)/4)))
                w=weight(digit,(pos[prefix+'Finger'+str(digit)].z-p.z)/3.5)
                w=mix(w,{prefix+'Forearm':1},smooth((p.z-94)/8))
                row.append(point(p,w))
            if rows:
                for j in range(40):
                    if 3<h<=8 and -5<(j+10)%40-10<=2:continue
                    faces.append((rows[-1][j-1],rows[-1][j],row[j],row[j-1]))
            else:faces.append(tuple(row))
            rows.append(row)
        port=rows[3][-5:]+rows[3][:3]+[r[2] for r in rows[4:8]]+list(reversed(rows[8][-5:]+rows[8][:3]))+[r[-5] for r in reversed(rows[4:8])]
        assert len(port)==24
        # Five shared points along each interdigital web. All fingers
        # and the palm form a single watertight surface from this row on.
        roots={}
        rim=[None]*40
        for i in range(1,5):
            q=first(i)
            ring=[]
            for j,p in enumerate(q):
                p=p.copy()
                if i>1 and 10<=j<=14:
                    ring.append(roots[i-1][16-j])
                    continue
                w=weight(i,.306)
                if i<4 and 2<=j<=6:
                    other=first(i+1)[16-j]
                    p=p.lerp(other,.5)
                    u=(j-4)/2
                    p.z+=(.39-.43*u*u+.107*u)
                    p.x-=u*.21
                    w=mix(weight(i,.17),weight(i+1,.17),.5)
                else:
                    p.z+=.29-.16*cos(TAU*j/16)
                idx=point(p,w)
                ring.append(idx)
                k=(4*i+j)%40 if j<=2 or j>=14 else 40-4*i+(j-8) if 6<=j<=10 else ((4+j-16)%40 if i==1 and j>10 else 16+j if i==4 and j<6 else None)
                if j>=14:k=4*i+j-16
                if k is not None:rim[k%40]=idx
            roots[i]=ring
        assert all(k is not None for k in rim),rim
        bridge(rows[-1],rim)
        for i in range(5):
            prev=roots.get(i)
            for t,points in finger(i):
                cur=[point(p,weight(i,t)) for p in points]
                if prev is None:
                    options=[r[j:]+r[:j] for j in range(24) for r in (port,port[::-1])]
                    prev=min(options,key=lambda ids:sum((v[k]-p).length_squared for k,p in zip(ids,points)))
                    for frac in (.36,.73):
                        inter=[]
                        for j,(k,p) in enumerate(zip(prev,points)):
                            f=frac if frac<.5 else .58
                            offset=V((.05,-.17,-.026))
                            inter.append(point(v[k].lerp(p,f)+offset,mix(groups[k],weight(i,.49),f*smooth((38.12-v[k].x)/2.55))))
                        bridge(prev,inter)
                        prev=inter
                bridge(prev,cur)
                prev=cur
            faces.append(tuple(prev))
        for j in range(start,len(v)):
            p=v[j]
            p.x*=s
            # Blend opposition by distance from the thenar mound; the
            # index side of the saddle follows the hand, never the thumb.
            if p.y<-3.0 and p.z>90.6 and abs(p.x)<38.65:
                degree=smooth((38.65-abs(p.x))/3.38)*smooth((-3-p.y)/3.01)
                blend=smooth((p.z-90.6)/1.05)*smooth((97.62-p.z)/1.77)
                t=.98+(93.21-p.z)/2.67
                groups[j]=mix(groups[j],mix(palm,weight(0,t),degree),blend)
    hand('Bip001-L-',1)
    hand('Bip001-R-',-1)
    return v,faces,groups


def polish(ob):
    me=ob.data
    bm=bmesh.new()
    try:
        bm.from_mesh(me)
        assert all(e.is_manifold for e in bm.edges)
        assert all(v.is_manifold for v in bm.verts)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if len(bm.verts)>12000:
            patch=[v for v in bm.verts if 92.66<v.co.z<96.32 and v.co.y<-4.19]
            for k in range(8):
                bmesh.ops.smooth_vert(bm,verts=patch,factor=.61,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        bm.normal_update()
        assert bm.calc_volume(signed=True)>0
        bm.to_mesh(me)
    finally:bm.free()
    me.update()


def nails(arms,mesh):
    # Seat a convex, tapered nail on each distal phalanx using the actual
    # subdivided fingertip as a receptor. Keep the existing Blush slot.
    tree=BVHTree.FromPolygons([p.co for p in mesh.vertices],[tuple(f.vertices) for f in mesh.polygons])
    for start,end,k in D['Arms'][-1]:
        if 'Finger' not in k:continue
        assert end-start==72
        i=int(k[-1])
        sign=-1 if '-R-' in k else 1
        _,_,c,d=profile(i)
        axis,n,y=frame(i,c,d)
        for j,(t,width) in enumerate([(.294,.096),(.325,.252),(.392,.361),(.53,.391),
                                      (.692,.382),(.818,.343),(.904,.245),(.936,.084)]):
            for a in range(9):
                q,h=((-1,.014),(-.80,.036),(-.45,.046),(0,.051),(.45,.046),(.8,.036),(1,.014),(.75,-.078),(-.75,-.078))[a]
                spread=-sign*width*q*(1.19 if i==0 else .94 if i==4 else 1.068)
                center=c.lerp(d,t)+y*spread
                hit,normal,_,_=tree.ray_cast(center+n*1.05,-n,1.34)
                assert hit is not None and normal.dot(n)>.12,(k,j,a,normal)
                height=h+(.01*bell(t-.72,.27)+.017*smooth((t-.76)/.16))*(1-.8*q*q)
                hit+=n*height
                hit.x*=sign
                arms.data.vertices[start+9*j+a].co=hit
    arms.data.update()


def rebuild(objects):
    ob=objects['Hands']
    assert len(ob.vertex_groups)==0
    vertices,faces,weights=cage()
    me=b.data.meshes.new('D_Hands684')
    me.from_pydata(vertices,[],faces)
    me.materials.append(b.data.materials[skin])
    assert not me.validate(verbose=True)
    ob.data=me
    polish(ob)
    groups={k:ob.vertex_groups.new(name=k) for k in sorted({k for w in weights for k in w})}
    for i,w in enumerate(weights):
        for key,value in w.items():groups[key].add([i],value,'REPLACE')
    mod=ob.modifiers.new('Sculpt','SUBSURF')
    mod.levels=mod.render_levels=1
    graph=b.context.evaluated_depsgraph_get()
    mesh=b.data.meshes.new_from_object(ob.evaluated_get(graph),preserve_all_data_layers=True,depsgraph=graph)
    ob.modifiers.remove(mod)
    ob.data=mesh
    polish(ob)
    ranges=D['Hands'][-1]
    ranges.clear()
    uv=mesh.uv_layers.new(name='UVMap')
    coords=[]
    for v in mesh.vertices:
        w=sorted(((g.weight,ob.vertex_groups[g.group].name) for g in v.groups),reverse=True)[:4]
        total=sum(value for value,_ in w)
        assert total>.98
        ranges.append((v.index,v.index+1,{k:value/total for value,k in w}))
        x,y,z=v.co
        coords.append((.5+atan2(x-math.copysign(38,x),-y-2)/TAU,(z-78)/84))
    for f in mesh.polygons:
        f.use_smooth=True
        values=[coords[i] for i in f.vertices]
        seam=max(v[0] for v in values)-min(v[0] for v in values)>.5
        for k,(u,v) in zip(f.loop_indices,values):
            uv.data[k].uv=(u+int(seam and u<.5),v)
    ob.vertex_groups.clear()
    mesh.update()
    assert not mesh.validate(verbose=True)
    nails(objects['Arms'],mesh)
    enable()
    b.context.view_layer.update()
    print('Hands684',len(mesh.vertices),'vertices, ten articulated fingers and fitted nails')
