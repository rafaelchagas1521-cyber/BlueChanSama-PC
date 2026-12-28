"""V6.8.8. Bring D's temple locks around the horn roots and in toward the jaw."""
from math import sin, cos, pi
from random import Random
from geometry import V, smooth, clamp, path
from front685 import remove
import front687


def bind_locks(stem,z,amount,chains,pivots):
    """Two shared drivers per side on one virtual grid, four packed influences."""
    a,b=chains[stem+'A-'],chains[stem+'B-']
    assert len(a)==len(b)==4
    share,motion=amount
    knots=(160.,154.,149.,144.)
    k=0 if z>=knots[1] else 1 if z>=knots[2] else 2
    t=clamp((knots[k]-z)/(knots[k]-knots[k+1]))
    # Keep a root influence while the fan leaves the scalp. Transfer
    # A then B onto joint 02 to stay within the four slots including Root.
    # At the shared knot both approaches reduce to the same two weights.
    if not k:
        at=min(t,share)
        bt=t-at
    else:
        assert motion==1
        at=t*share
        bt=t*(1-share)
    parts={a[k]:share-at,a[k+1]:at,b[k]:1-share-bt,b[k+1]:bt}
    packed={key:round(w*motion*255) for key,w in parts.items()}
    packed['Root']=round(255*(1-motion))
    packed[max(packed,key=packed.get)]+=255-sum(packed.values())
    result={key:w/255 for key,w in packed.items() if w}
    assert 1<=len(result)<=4 and min(result.values())>0
    return result


# Along the forehead-to-ear arc. At the temple the horn rises inside
# the fan. Staggered lengths and small offsets give the tips a soft edge.
#          x      y   jaw x    y   end z   width
LOCKS=[(5.39,-8.52,  4.45,-8.03,151.15,.63),
       (6.01,-7.91,  4.49,-8.36,148.47,.77),
       (6.62,-7.17,  4.87,-8.92,144.87,.89),
       (7.13,-6.33,  5.72,-8.24,144.02,.86),
       (7.52,-5.38,  6.32,-7.15,146.07,.81),
       (7.72,-4.46,  6.62,-6.33,148.83,.73),
       (7.78,-3.61,  6.40,-5.18,150.09,.63)]


def cheek_locks(emit,strands):
    for side in (-1,1):
        stem='Ab-Side-'+('L' if side>0 else 'R')+'-'
        for g,(base_x,base_y,tip_x,tip_y,end,width) in enumerate(LOCKS):
            q=g/(len(LOCKS)-1)
            for layer,p,f,phase in strands():
                finish=end+.41*p*p-.32*p+.36*cos(phase)+.23*side*sin(g)+.4*(layer-1)
                tx=tip_x+.16*p+.084*sin(phase)
                ty=tip_y+.16*p+.081*cos(phase)
                # Both halves meet with a vertical tangent. From this seam
                # down, there is one unbroken turn instead of a reversal
                # at each change in bone influence.
                hairline=[(1.9+1.72*q,-2.13+.15*p,169.56-.78*q),
                          (3.43+1.95*q,-5.79+2.23*q,169.17-.99*q),
                          (4.58+2.16*q,-7.47+3.74*q,167.27-.83*q),
                          (base_x-.19,base_y+.245,164.45),
                          (base_x,base_y,161.55)]
                top=path(hairline,21)
                guide=list(top)
                for i in range(1,30):
                    t=i/29
                    turn=t*t*(.67+.33*t)
                    inward=t*t*(1.49-.49*t)
                    roll=sin(t*pi)**2
                    guide.append((base_x+(tx-base_x)*turn+(.11+.11*q)*roll,
                                  base_y+(ty-base_y)*inward-.055*roll,
                                  161.55+t*(finish-161.55)))
                rows=[]
                for k,(x,y,z) in enumerate(guide):
                    t=k/(len(guide)-1)
                    # Clear the collar on backward swings. Ease the lowest
                    # centimetres forward before tapering, keeping the roots fixed.
                    clearance=smooth((158.-z)/11.)
                    y-=.95*clearance
                    z+=1.16*clearance
                    fade=smooth((161.55-z)/(161.55-finish-1.16))
                    grow=smooth(k/17.)
                    taper=1-.958*smooth((t-.699)/.301)**1.29
                    theta=(.67+.865*q)*grow-.72*fade+.095*sin(pi*t+g*1.9)*fade
                    w=width*f*(.24+.76*grow)*taper
                    flow=.042*sin(6*t+phase)
                    row=[]
                    for j in range(5 if layer==0 else 3):
                        r=(j/(2 if layer==0 else 1)-1)*side
                        cross=w*r+(.90*width*p+flow)*taper*grow
                        lift=(.112*(layer-1)+.068*(1-r*r)+.04*cos(phase)+.115*sin(g*2.29+t*3.3))*grow
                        dx=cross*cos(theta)+lift*sin(theta)
                        dy=cross*sin(theta)-lift*cos(theta)
                        row.append(V((side*(x+dx),y+dy,z+.065*flow)))
                    rows.append(row)
                def amount(z):
                    return (.652-.084*q+.01*sin(phase),smooth((166.-z)/12.))
                emit(rows,stem,amount,layer,phase,bind_locks)


def wrap_buns(emit):
    """Follow the existing dome under the plait between its outer loops."""
    rng=Random(5678)
    for side in (-1,1):
        for layer,n,half in ((0,20,.36),(1,19,.24),(2,15,.12)):
            for i in range(n):
                phase=rng.uniform(0,2*pi)
                u=(i+rng.uniform(.31,.69))/n
                rows=[]
                for k in range(19):
                    t=k/18.
                    row=[]
                    for j in (-1,0,1):
                        r=j*side
                        # Front to back across the plait. Reverse the ribbon
                        # order on the far side for upward normals.
                        x=5.90+5.6*u-.48*sin(pi*1.62*t)-r*half
                        y=-1.14+5.57*t+.60*(u-.5)+.04*cos(phase)
                        z=171.18-.149*(x-8.79)**2-.112*(y-1.1)**2
                        z+=.042*layer+.056*(1-r*r)+.09*cos(6*pi*u+2.1*t)+.044*sin(phase+6*t)
                        z-=.59*(1-smooth(t/.27))+.53*smooth((t-.62)/.38)
                        row.append(V((side*x,y,z)))
                    rows.append(row)
                emit(rows,None,None,layer,phase)


def whorl(emit,rng):
    """A single clockwise crown. All lanes spiral out from a short curved whorl."""
    wrap_buns(emit)
    for layer,n,w in ((0,96,.092),(1,95,.062),(2,86,.044)):
        for i in range(n):
            theta=2*pi*(i+rng.uniform(.35,.65))/n
            phase=rng.uniform(0,2*pi)
            end=rng.uniform(.96,1.03)
            tuck=.67-.037*max(0,-sin(theta))**5+.117*sin(2*theta)**2*max(0,sin(theta))
            rows=[]
            for j in range(27):
                t=j/26.
                rho=.008+end*t
                turn=.86*(1-t)**3+.17*(1-t)
                blend=smooth((t-tuck)/(1-tuck))
                width=w*(1-.96*blend)
                row=[]
                for r in (-1,0,1):
                    a=theta+turn+r*width+.017*sin(6*t+phase)
                    sy=sin(a)
                    x=-.55*(1-t)**2+8.4*rho*cos(a)
                    y=.95*(1-t)**2+(9.1-.21*sy)*rho*sy
                    h=172.44-(.055+.00043*x*x)*x*x
                    v=max(-y,0.)
                    u=max(y-.82,0.)
                    h-=.0234*v*v+.000165*v**4+.019*u*u+.00077*u**4
                    h+=.057*layer+.035*(1-r*r)+.032*sin(5*t+phase)+.036*sin(13*a+2*t)
                    h-=.19*(1-smooth(t/.165))+(1.93+.22*cos(phase))*blend
                    row.append(V((x,y,h)))
                rows.append(row)
            emit(rows,None,None,layer,phase)


def apply(obj,chains,pivots):
    return front687.apply(obj,chains,pivots,cheek_locks=cheek_locks,crown_layer=whorl)
