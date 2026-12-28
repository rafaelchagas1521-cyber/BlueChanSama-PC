"""D ear shells in head space. Keep the EVE lobe and root in place."""
from geometry import V, TAU, cos, sin, grid, smooth, bell, auricle, skin

# Lateral extent, sweep, upper and lower margins, depth. The root is
# embedded at the temple. The lower margin rolls into the stock lobe.
sections=[
    (5.81,-1.13,159.16,156.41,.29),
    (6.23,-1.27,159.73,155.77,.45),
    (6.77,-1.13,160.21,155.48,.61),
    (7.29,-.69,160.46,155.77,.79),
    (7.84,-.20,160.58,156.29,.75),
    (8.54,.29,160.65,157.01,.61),
    (9.33,.83,160.65,157.73,.50),
    (10.2,1.39,160.56,158.42,.41),
    (11.01,1.94,160.41,158.99,.321),
    (11.73,2.41,160.26,159.51,.20),
    (12.19,2.72,160.14,159.86,.103),
    (12.39,2.84,160.068,160.02,.028),
]

def section(t):
    k=t*(len(sections)-1)
    i=min(int(k),len(sections)-2)
    x=k-i
    a,b,c,d=(sections[max(0,min(len(sections)-1,j))] for j in range(i-1,i+3))
    return [q+.5*x*((r-p)+x*(2*p-5*q+4*r-u+x*(3*q-3*r+u-p))) for p,q,r,u in zip(a,b,c,d)]

def contour(t,f):
    # All folds are relief of one continuous surface. A secondary ridge
    # starts out behind the tragus and forks inside the upper helix.
    rim=.72*bell(f-(.807-.08*smooth((t-.62)/.36)),.133)
    lower=.38*bell(f+.768,.179)
    hollow=.49*bell(t-.336,.167)*bell(f-.05,.43)
    canal=.213*bell(t-.207,.049)*bell(f+.082,.165)
    anti=.42*bell(t-(.368+.066*f-.102*f*f),.041)*bell(f+.14,.402)
    fork=.274*bell(f-(.327+.64*(t-.405)),.096)*bell(t-.464,.146)
    lip=.27*bell(f-(.297-.68*(t-.219)),.111)*bell(t-.24,.066)
    tragus=.26*bell(t-.135,.038)*bell(f+.035,.16)
    antitragus=.215*bell(t-.265,.044)*bell(f+.524,.136)
    return .782+rim+lower-hollow-canal+anti+fork+lip+tragus+antitragus

def attach_ear(s):
    n,m=68,72
    rows=[]
    for i in range(n+1):
        t=i/n
        x,y,upper,lower,width=section(t)
        row=[]
        for j in range(m):
            theta=TAU*j/m
            f=cos(theta)
            z=.5*(upper+lower+f*(upper-lower))
            q=contour(t,f) if j<m//2 else .78+.084*bell(t-.34,.18)
            offset=width*sin(theta)*q
            # Seat the back of the cup into EVE's upper helix. Feather
            # the anterior lower edge into the host lobe without adding
            # a separate cap or a second hanging lobe.
            seat=.90*bell(t-.31,.155)*max(0.,-sin(theta))**1.4
            lobe=.38*bell(t-.19,.095)*smooth((-f+.29)/1.10)
            row.append(V((s*(x+.53*offset-.17*seat),y-offset+seat+lobe,z)))
        rows.append(row)
    def tone(i,j):
        # Warm concha and underside, lighter helix with the existing two
        # skin materials. Keep both materials on a common welded boundary.
        return skin if 2<=j<=10 and 7<i<n-4 else auricle
    grid(rows,tone,reverse=s<0,caps=True)
