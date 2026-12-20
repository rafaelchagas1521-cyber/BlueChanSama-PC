"""Shared mesh operations. Artist space is centimetres, Z up, facing -Y."""
from landmarks import *
from math import sin,cos,pi,sqrt,exp,atan2,acos
from collections import defaultdict
from random import Random
rand=Random(218)
TAU=2*pi
D={}
materials={}
def material(name,color,rough=.43,metal=0,glow=0,tex=None):
    materials[name]=dict(color=color,rough=rough,metal=metal,glow=glow,tex=tex)
    return name

skin=material('Porcelain',(.638,.342,.282),.51)
cheek=material('Blush',(.54,.212,.17),.51)
face=material('Portrait',(1,1,1),.52,tex='D-face.png')
fabric=material('Brocade',(.021,.021,.053),.525,.135)
woven=material('Embroidery',(.061,.059,.12),.455,.24)
onyx=material('Onyx',(.012,.011,.024),.375,.19)
satin=material('Satin',(.022,.052,.37),.28,.45)
lace=material('Lace',(.012,.01,.022),.5)
tulle=material('Tulle',(.117,.08,.103),.569)
gold=material('AntiqueGold',(.736,.423,.174),.362,.751)
prism=material('Prism',(.016,.174,.78),.172,.22,.22)
silk=material('Silk',(.013,.018,.064),.42,.14)
strand=material('Indigo',(.054,.062,.173),.39,.14)
navy=material('Midnight',(.005,.006,.024),.48,.17)
azure=material('Sapphire',(.012,.033,.37),.22,.42,.12)
cyan=material('Glacier',(.005,.39,1),.18,.3,.75)
ice=material('Iridescence',(.26,.73,1),.2,.44,.25)
scale=material('Scutes',(.027,.041,.14),.34,.45)
iris=material('Magenta',(.73,.009,.211),.32,.035,0)
white=material('Pearl',(.84,.82,.8),.25,.16)
# Hair-only materials keep the shared V3 tail channels isolated.
raven=material('Raven',(.006,.009,.032),.475,.065)
indigo=material('Nightfall',(.014,.021,.072),.451,.075)
filament=material('Filament',(.039,.049,.142),.43,.09)
opal=material('Opal',(.096,.363,.714),.265,.35)
lilac=material('Lilac',(.355,.134,.412),.285,.34)
damask=material('Damask',(.013,.012,.029),.498,.125)
guipure=material('Guipure',(.031,.026,.062),.54,.115)
# Keep this separate from the opaque stocking weave. Append new slots to
# preserve the deterministic order of V3 tail channels.
veil=material('Veil',(.027,.024,.059),.61,.025)
kohl=material('Kohl',(.008,.004,.014),.72,.015)
pearlgrey=material('Moonstone',(.243,.246,.331),.368,.23)
auricle=material('Auricle',(.646,.335,.27),.515)
def clamp(x):return min(1,max(0,x))
def smooth(x):
    t=clamp(x)
    return t*t*(3-2*t)
def bell(x,s):return exp(-.5*(x/s)**2)
def interp(x,points):
    if x<=points[0][0]:return list(points[0][1:])
    for i in range(1,len(points)):
        if x<=points[i][0]:
            a=points[i-1];b=points[i]
            t=(x-a[0])/(b[0]-a[0])
            return [p+(q-p)*t for p,q in zip(a[1:],b[1:])]
    return list(points[-1][1:])
def path(points,steps):
    ps=[V(p) for p in points]
    n=len(ps)-1
    res=[]
    for k in range(steps+1):
        t=k*n/steps
        i=min(int(t),n-1)
        t-=i
        a,b,c,d=[ps[min(n,max(0,q))] for q in (i-1,i,i+1,i+2)]
        res.append(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*b-3*c+d-a))))
    return res

def group(key,bind):
    global active
    active=(key,bind)
def grid(rows,m,loop=True,caps=False,uv=None,reverse=False):
    # Rows advance along the surface axis. A vertex can have independent UVs at the seam.
    n=len(rows[0]);count=len(rows)
    v,f,u,ms,bindings=D.setdefault(active[0],([],[],[],[],[]))
    start=len(v)
    for row in rows:
        v.extend(row)
    bindings.append((start,len(v),active[1]))
    for i in range(count-1):
        k=start+i*n
        for j in range(n if loop else n-1):
            a=(j+1)%n
            faceidx=(k+j,k+a,k+a+n,k+n+j)
            if uv is None:
                l=j/(n if loop else n-1);r=(j+1)/(n if loop else n-1)
                top=i/(count-1);bt=(i+1)/(count-1)
                coords=[(l,top),(r,top),(r,bt),(l,bt)]
            else:coords=[uv[i][j],uv[i][a],uv[i+1][a],uv[i+1][j]]
            f.append(faceidx[::-1] if reverse else faceidx)
            u.extend(coords[::-1] if reverse else coords)
            ms.append(m(i,j) if callable(m) else m)
    if caps and loop:
        for i,rev in [(0,True),(count-1,False)]:
            ids=tuple(start+i*n+j for j in range(n))
            coords=[(.5+.45*cos(j*TAU/n),.5+.45*sin(j*TAU/n)) for j in range(n)]
            f.append(ids[::-1] if rev!=reverse else ids)
            u.extend(coords[::-1] if rev!=reverse else coords)
            ms.append(m(0,0) if callable(m) else m)
def tube(points,r,m,n=8,steps=0,aspect=1,up=(0,1,0),caps=True):
    ps=path(points,steps) if steps else [V(p) for p in points]
    rows=[]
    u=V(up)
    for i,p in enumerate(ps):
        t=(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]).normalized()
        if abs(u.dot(t))>.995:u=t.orthogonal().normalized()
        v=t.cross(u).normalized()
        u=v.cross(t).normalized()
        a=i/(len(ps)-1)
        radius=r(a) if callable(r) else interp(a*(len(r)-1),list(enumerate(r)))[0] if isinstance(r,list) else r
        rows.append([p+radius*(u*(cos(TAU*j/n)*aspect)+v*sin(TAU*j/n)) for j in range(n)])
    grid(rows,m,caps=caps)
def ball(center,rad,m,n=12,h=8,tilt=0):
    x,y,z=center
    rx,ry,rz=rad
    rows=[]
    for i in range(h+1):
        lat=(i/h-.5)*(pi-.04)
        row=[]
        for j in range(n):
            dx=rx*cos(lat)*cos(TAU*j/n);dz=rz*sin(lat)
            row.append((x+dx*cos(tilt)-dz*sin(tilt),y+ry*cos(lat)*sin(TAU*j/n),z+dz*cos(tilt)+dx*sin(tilt)))
        rows.append(row)
    grid(rows,m,caps=True)
def rings(profile,m,n=32,detail=None,loops=0,caps=False):
    # z, horizontal radius, depth, center x, center y
    rows=[]
    for z,w,d,x,y in (path(profile,loops) if loops else profile):
        row=[]
        for j in range(n):
            a=TAU*j/n
            p=(x+w*sin(a),y-d*cos(a),z)
            row.append(detail(p,a) if detail else p)
        rows.append(row)
    grid(rows,m,caps=caps)
def wire(points,r=.12,m=gold,n=6):
    tube(points,r,m,n,caps=False)
def cross(x,y,z,size=1):
    wire([(x,y,z-1.45*size),(x,y,z+1.22*size)],.16*size)
    wire([(x-size,y,z+.3*size),(x+size,y,z+.3*size)],.16*size)
    for dx,dz in [(0,-1.45),(0,1.22),(1,.3),(-1,.3)]:
        ball((x+size*dx,y,z+size*dz),(.24*size,.21*size,.22*size),gold,7,4)

def tail_curve():
    return path([(0,10,99),(9,26,85),(27,33,61),(38,39,36),(30,45,19),(5,51,15),(-26,54,19),(-43,56,35),(-45,59,52)],112)
