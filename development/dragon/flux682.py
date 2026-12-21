"""D's longer three-layer cut. All ribbons authored in D's head space."""
from geometry import *
import bmesh
from mathutils.bvhtree import BVHTree

WAIST_COUNTS=(106,78,40)

def rebuild(ob, discard, pair, waist=False, profile=None, hip=False, soft=False, arc=False):
    if profile:from coverage684 import tuck,drape
    # Retain the swept temples, plaits, hairline and cap. Replace the whole
    # old tubular fall, including its wisps, so there is no stiff under-layer.
    mesh=ob.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in discard],context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    old=len(mesh.vertices)
    vs=[tuple(v.co) for v in mesh.vertices]
    fs=[tuple(f.vertices) for f in mesh.polygons]
    idx=[f.material_index for f in mesh.polygons]
    uv=[tuple(q.uv) for q in mesh.uv_layers.active.data]
    mats=list(mesh.materials)
    front={i for f in mesh.polygons if mats[f.material_index].name in ('Ink','IrisSilk') for i in f.vertices}
    # D's fringe now uses the native fibre atlas too. Leave the cap and
    # closed braid loops in the existing dark, tightly woven finish.
    fringe=b.data.materials.new('DFringe')
    fringe.diffuse_color=(.041,.027,.085,1)
    # Work on complete ribbon islands. A change halfway down a lock
    # produces a visible step in density and breaks the grain at the join.
    roots=list(range(old))
    def root_id(i):
        while roots[i]!=i:
            roots[i]=roots[roots[i]]
            i=roots[i]
        return i
    for edge in mesh.edges:
        i,j=edge.vertices
        roots[root_id(j)]=root_id(i)
    bang={root_id(i) for i in front if mesh.vertices[i].co.y< -3.25 and mesh.vertices[i].co.z<169.4}
    for f in mesh.polygons:
        if hip:
            if mats[f.material_index].name not in ('Ink','IrisSilk'):continue
        elif root_id(f.vertices[0]) not in bang:continue
        band=int(8*sum(uv[j][0] for j in f.loop_indices)/len(f.loop_indices))
        if hip and band<2:
            # Buns have closed loops. Keep both joins inside the dense
            # body of the same fibre shader used by the bangs and fall.
            idx[f.index]=len(mats)
            for j in f.loop_indices:
                u,v=uv[j]
                uv[j]=(.681+.108*clamp(8*u-band),.18+.60*v)
            continue
        if not 2<=band<8:continue
        left,right=[(.678,.792),(.678,.792),(.678,.792),(.426,.478),(.483,.522),(.818,.981)][band-2]
        idx[f.index]=len(mats)
        for j in f.loop_indices:
            u,v=uv[j]
            uv[j]=(left+(right-left)*clamp(8*u-band),.045+.92*v)
    mats.append(fringe)
    if hip:
        slots=sorted(set(idx))
        mats=[mats[i] for i in slots]
        idx=[slots.index(k) for k in idx]
        assert all(m.name not in ('Ink','IrisSilk') for m in mats)
    rng=Random(902151)
    rear={}
    if waist:
        # The shorter locks just behind the ears share the side drivers.
        # They used to hang down as a rigid second fringe at the shoulder.
        tips=defaultdict(list)
        for i in sorted(front):
            if root_id(i) not in bang:tips[root_id(i)].append(i)
        pieces=0
        for group in tips.values():
            x0,y0,z0=min((vs[i] for i in group),key=lambda p:p[2])
            if y0<.1 or z0>=152:continue
            pieces+=1
            phase=sin(x0*1.13+y0*1.75+z0*.85)
            j,f=pair(x0*1.22+.5*phase)
            for i in group:
                x,y,z=vs[i]
                t=smooth((154.5-z)/11.)
                x,y,z=x*(1+.035*t),y+t*(2.4+.34*phase)*smooth((13-y)/6),z+t*(.36*phase-.54)
                if soft and z0<138 and y0>11:
                    # The short crown locks end together at the shoulder blades.
                    # Ease their tips under the long cloth without changing the
                    # release height, texture coordinates or guide chains.
                    y-=(2.54+.16*phase)*smooth((162-z)/23)*smooth((y-6)/3)
                vs[i]=(x,y,z)
                rear[i]=(j,f,phase,1)
        print('Blended shoulder locks',pieces,len(rear),flush=True)
    # Height, half-span and centre depth. The tail needs extra room at
    # hip level. The outer edges roll forward over the shoulder blades.
    stations=[(62,17,49),(76,21,49),(89,24.7,43.5),(100,26.6,35),
              (116,25,25),(132,19.8,18.9),(143,14.9,15.9),(151,10.5,13.3),
              (157,8.1,10.9),(164,7.4,9.1),(169,6.1,7.7),(174,2.9,4.6)]
    if waist:
        # Rear centre line in cm. Only the last stations turn out over
        # the top of the skirt. The neck and arm openings stay clear.
        stations=[(99,12,16.5),(104,13.2,15.2),(109,16.3,13.8),
                  (118,18.7,12.9),(127,18.1,13.1),(134,16.65,13.35),
                  (140,15,11.95),(146,12.6,10.7),(152,10.5,9.85),
                  (158,8.6,9.55),(164,8.2,8.9),(169,6.1,6.62),(174,2.9,3.4)]
    if hip:
        # The tail rises through the centre of the skirt at 105 cm.
        # Curve *over* that crest, then drop vertically past the hem.
        # Follow arc length for vertex spacing across the bend.
        stations=[(62,22.4,44.7),(76,23.7,44.5),(83,24.4,43.9),(89,24.2,42.4),
                  (95,23.3,38.3),(100,22.2,32.7),(105,21.0,25.5),
                  (110,20.2,18.9),(114,19.7,15.1)]+stations[3:]
    def section(z):
        i=next((k for k in range(len(stations)-1) if z<stations[k+1][0]),len(stations)-2)
        a,c=stations[i:i+2]
        t=clamp((z-a[0])/(c[0]-a[0]))
        l=stations[max(0,i-1)]
        r=stations[min(len(stations)-1,i+2)]
        def coord(j):
            h=c[0]-a[0]
            m=(c[j]-l[j])*h/(c[0]-l[0]); n=(r[j]-a[j])*h/(r[0]-a[0])
            return a[j]+m*t+(3*(c[j]-a[j])-2*m-n)*t*t+(2*(a[j]-c[j])+m+n)*t**3
        return coord(1),coord(2)
    for layer,count in enumerate(WAIST_COUNTS if waist else (85,68,21)):
        mat=b.data.materials.new('DLayer'+str(layer))
        mat.diffuse_color=(.04-.008*layer,.029-.005*layer,.085-.013*layer,1)
        mats.append(mat)
        for k in range(count):
            u=2*(k+rng.uniform(.15,.85))/count-1
            a=abs(u)
            seed=rng.random()*TAU
            base=rng.uniform(166.1,171.4)-layer*1.8
            end=(rng.uniform(65,80)+7*a**2 if layer==0 else rng.uniform(70,87)+5*a if layer==1 else rng.uniform(81,99))
            fly=layer==0 and (k%4==1 or k in (0,count-1))
            if fly:end+=rng.uniform(-3,6)
            n=round((base-end)/2.95)+1
            width=rng.uniform(1.89,2.94) if not fly else rng.uniform(.78,1.82)
            curl=rng.uniform(-.31,.31)
            offset=(2.7,0.,-2.4)[layer]+rng.uniform(-1.13,1.13)
            left,right=(.428,.479) if fly else (.678,.792)
            top=rng.uniform(.055,.183)+layer*.041
            tail=rng.uniform(.914,.986)
            if waist:
                # Separate outer flyaways, regular locks and the soft inner
                # fill. Avoid one heavy common edge at the last controller.
                fly=(k%4==1 or k in (0,count-1)) if layer==0 else (k%6==3)
                base=rng.uniform(167.2,171.85)-layer*1.25
                end=(rng.uniform(103.1,111.4) if layer==0 else
                     rng.uniform(105.7,116.3) if layer==1 else rng.uniform(110.1,121.7))
                end+=6.9*a**4+1.65*sin(9*u+layer)
                if fly:end+=rng.uniform(-1.4,5.6)
                # The scales at the tail base crest near z=106.
                end=max(end,106.55+layer*1.37-2.2*smooth((a-.47)/.31)+rng.uniform(0,2.15))
                n=round((base-end)/2.22)+1
                width=rng.uniform(1.19,2.07) if not fly else rng.uniform(.48,1.13)
                offset=(1.98,.08,-1.49)[layer]+rng.uniform(-.81,.81)
                left,right=(.428,.479) if fly else (.678,.792)
                # Keep the feathered region of each lock on the tips.
                top=rng.uniform(.04,.124)+layer*.026
                tail=rng.uniform(.967,.996)
                if hip:
                    # Stagger all three hems. Use the same random sequence as the
                    # shorter cut so root density and layer order are invariant.
                    end=(72.3,78.1,86.5)[layer]+.95*(end-(107,109,114)[layer])
                    end+=4.05*a**3+2.14*sin(3.41*u+seed)+1.62*sin(seed*3)
                    end=max(69.75+3.98*layer,end)
                    width*=1.10
                    n=round((base-end+10)/2.10)+1
                j,f=pair(16.65*u+1.14*sin(seed))
            else:
                j,f=pair(27.2*u+1.43*sin(seed))
            for row in range(n):
                t=row/(n-1)
                z=base+(end-base)*t
                if hip:
                    # Invert a smooth approximation to the arc length along
                    # the steepest part. Both edges see the identical map.
                    d=t*(base-end+11*smooth((117-end)/31))
                    for _ in range(6):
                        u0=clamp((117-z)/31)
                        z+=(base-z+11*smooth(u0)-d)/(1+66*u0*(1-u0)/31)
                w,y=section(z)
                fan=smooth((154-z)/19)
                wave=sin(8.3*t+seed)
                sway=sin(6.7*t+u*4.7)+.46*sin(12.31*t+seed)
                x=w*u+fan*(1.42*sway+.62*wave+2.8*curl*t**3)
                x+=fan*(1 if u>0 else -1)*(2.3*wave+1.7)*fly
                side=2.52*smooth((z-142)/14)+2.04*fan
                y+=offset*(.17+.83*smooth((168-z)/26))-(side*a*a)
                y+=fan*(.86*wave+.7*sin(6*t+seed)+.74*fly)
                half=width*.5*(.53+.47*smooth(t/.23))*(1-.69*smooth((t-.78)/.22))
                turn=-.47*u+curl+.21*wave
                if waist:
                    # Root follows the skull. A broad bend is shared locally,
                    # while each ribbon drifts on its own toward the hem.
                    w,y=section(z)
                    wave=sin(8.8*t+seed)
                    lock=sin(5.2*t+u*7.3+layer*.33)
                    x=w*u+fan*(.86*lock+.52*wave+2*curl*t*t)
                    x+=fan*(1 if u>0 else -1)*(.82*wave+1.07)*fly
                    side=3.05*smooth((z-140)/17)+.72*fan
                    y+=offset*(.17+.83*smooth((168-z)/27))-side*a*a
                    y+=fan*(.48*wave+.43*lock+fly*.48)
                    # Let the inner edge ride over the corset and scales,
                    # keeping the outer and middle locks free to fall.
                    if layer==2:
                        y+=1.26*smooth((126-z)/16)*smooth((12-abs(x))/6)
                    # Curve the uppermost edge locks over the sides of
                    # the back. Give just the central lower hem a small
                    # extra allowance where it meets the skirt piping.
                    if layer==0:
                        y-=1.3*smooth((abs(x)-11)/5)*smooth((130-z)/13)*smooth((z-105)/8)
                    if hip:
                        # Curl the lower hem forward at its edges. Keep room
                        # for the tail and the lateral motion of the chains.
                        y-=(2.3+2.5*smooth((111-z)/18))*smooth((a-.43)/.57)*smooth((122-z)/17)
                        y+=.46*wave*smooth((114-z)/17)
                        # The tail turns towards positive X as it drops.
                        # Avoid adding that clearance to the opposite side.
                        y+=5.3*smooth((x-3)/12)*smooth((105-z)/16)
                    margin=16.4-y
                    if not hip:y+=.5*(margin+sqrt(margin*margin+.09))*smooth((112-z)/4)*smooth((10-abs(x))/6)
                    half=.5*width*(.65+.35*smooth(t/.21))*(1-.79*smooth((t-.75)/.25))
                    turn=-.52*u+curl+.25*wave
                tilt=1.
                if soft:
                    # Narrow each ribbon trajectory gradually. Flattening
                    # the cross-section near the hip stops the backstop
                    # normal from pushing the free hem out to the sides.
                    bend=smooth((125-z)/39)
                    y-=2*smooth((111-z)/23)+1.4*smooth((x-3)/12)*smooth((105-z)/16)
                    x=x*(1-.17*bend)-.6*bend
                    tilt=1-.925*smooth((134-z)/22)
                    if arc:
                        # Tail root peaks at z=105 and bends toward positive X.
                        # Ease the whole sheet past its other flank. Keep the
                        # width, strand order and a rounded return at the hem.
                        width_t=(1-u)*.5
                        drift=sin(2*x/13+z/6)
                        target_x=-9.65-11.9*width_t+4.2*smooth((94-z)/23)-.48*drift
                        target_y=(20.6+3.7*smooth((108-z)/15)+2.7*smooth((95-z)/17)
                                  +1.16*(1-layer)+.56*drift-2*width_t+.24*wave)
                        x+=smooth((128-z)/22)*(target_x-x)
                        y+=smooth((119-z)/16)*(target_y-y)
                        if layer==2:y+=1.15*smooth((116-z)/12)
                start=len(vs)
                for sign in (-1,1):
                    co=(x+sign*half*cos(turn),y+sign*half*sin(turn)*tilt,z+sign*curl*.13*tilt)
                    if profile and row<2:co=tuck(*co,1. if row==0 else .36)
                    vs.append(co)
                    rear[len(vs)-1]=(j,f,sin(seed),layer,hip)
                if row:
                    # Outward normal on the rear. UE texture V starts at the root.
                    fs.append((start-2,start-1,start+1,start))
                    idx.append(len(mats)-1)
                    v0=1-(top+(tail-top)*(row-1)/(n-1))
                    v1=1-(top+(tail-top)*t)
                    uv.extend([(left,v0),(right,v0),(right,v1),(left,v1)])
    added=0
    if profile:
        added=drape(vs,fs,idx,uv,mats,rear,pair,profile,blend_nape=soft)
    new=b.data.meshes.new('D-Noble-Fall')
    new.from_pydata(vs,[],fs)
    for mat in mats:new.materials.append(mat)
    new.polygons.foreach_set('material_index',idx)
    new.polygons.foreach_set('use_smooth',[True]*len(fs))
    layer=new.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',[a for pair_uv in uv for a in pair_uv])
    new.update()
    assert not new.validate() and len(new.vertices)==old+added+sum(i>=old for i in rear)
    ob.data=new
    print('Flow layers',old,len(rear),len(fs),flush=True)
    return front|set(rear),rear

def root_fraction(z,layer):
    return interp(z,[(135,0,0,0),(140,0,.01,0),(145,0,.02,.10),(150,.03,.07,.50),
                     (155,.15,.2,.93),(160,.46,.53,1),(165,.85,.89,1),(170,1,1,1)])[layer]

def check_rest(ob,targets):
    b.context.view_layer.update()
    graph=b.context.evaluated_depsgraph_get()
    m=ob.data
    tri=[tuple(p.vertices) for p in m.polygons if m.materials[p.material_index].name.startswith('DLayer')]
    hair=BVHTree.FromPolygons([v.co for v in m.vertices],tri)
    for name in targets+['Points']:
        hull=BVHTree.FromObject(b.data.objects[name],graph)
        hits=hair.overlap(hull)
        if hits:print('CONTACT',name,len(hits),[tuple(round(c,2) for c in m.vertices[tri[i][0]].co) for i,_ in hits[:4]],flush=True)
        assert not hits,name
