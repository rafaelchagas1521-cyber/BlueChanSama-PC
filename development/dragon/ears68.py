"""D ear shells in head space. Keep the EVE lobe and root in place."""
from geometry import V, TAU, cos, sin, grid, smooth, bell, auricle, skin

# Lateral extent, sweep, upper and lower margins, depth. The root is
# embedded at the temple. The lower margin rolls into the stock lobe.
sections=[
    (5.81,-1.13,159.16,156.41,.29),
    (6.23,-1.27,159.73,155.77,.45),
    (6.77,-1.13,160.21,155.48,.61),
    (7.29,-.69,160.46,155.77,.79),
    (7.84,-.20,160.58,156.18,.77),
    (8.76,.48,160.61,156.82,.72),
    (9.92,1.21,160.54,157.58,.62),
    (11.22,2.04,160.37,158.30,.51),
    (12.37,2.86,160.10,158.91,.399),
    (13.35,3.51,159.88,159.32,.24),
    (13.96,3.92,159.74,159.55,.113),
    (14.13,4.02,159.66,159.60,.038),
]

def section(t):
    k=t*(len(sections)-1)
    i=min(int(k),len(sections)-2)
    x=k-i
    a,b,c,d=(sections[max(0,min(len(sections)-1,j))] for j in range(i-1,i+3))
    return [q+.5*x*((r-p)+x*(2*p-5*q+4*r-u+x*(3*q-3*r+u-p))) for p,q,r,u in zip(a,b,c,d)]

def contour(t,f):
    # Keep the concha near the original tragus. Roll the helix over the
    # scapha in a continuous lip, tapering both into the pointed tip.
    rim=.86-.145*smooth((t-.47)/.48)
    roll=1.27*bell(f-rim,.128)
    groove=.32*bell(f-rim+.277,.113)
    lower=.631*bell(f+.818,.117)
    bowl=.60*bell(t-.342,.137)*bell(f+.061,.417)
    canal=.335*bell(t-.241,.046)*bell(f+.201,.112)
    # The outer arm arcs around the concha. Two smaller folds branch
    # below the helix, leaving an open triangular hollow between them.
    stem=.661*bell(t-(.425+.057*f-.123*f*f),.034)*bell(f+.102,.378)
    fork=.487*bell(f-(.189+.924*(t-.422)),.087)*bell(t-.499,.118)
    cross=.542*bell(f-(.188-1.05*(t-.263)),.089)*bell(t-.299,.072)
    tragus=.371*bell(t-.19,.026)*bell(f+.026,.154)
    lip=.402*bell(t-.313,.074)*bell(f+.531,.097)
    tip=.198*bell(t-.657,.135)*bell(f-.006,.49)
    return .735+roll+lower+stem+fork+cross+tragus+lip-bowl-canal-groove-tip


def attach_ear(s):
    n,m=90,92
    rows=[]
    uv=[]
    for i in range(n+1):
        t=i/n
        x,y,upper,lower,width=section(t)
        row=[]
        tex=[]
        for j in range(m):
            theta=TAU*j/m
            f=cos(theta)
            z=.5*(upper+lower+f*(upper-lower))
            q=contour(t,f) if j<m//2 else .78+.084*bell(t-.34,.18)
            offset=width*sin(theta)*q
            # Align the painted warm cup with the wider antihelix. Leave
            # the front ridge in the Auricle slot so it keeps its highlight.
            tex.append((j/m,t-.075*bell(t-.34,.14)*smooth(t/.20)))
            offset-=.09*bell(t-.271,.102)*bell(f-.798,.208)*max(0.,sin(theta))
            # Seat the back of the cup into EVE's upper helix. Feather
            # the anterior lower edge into the host lobe without adding
            # a separate cap or a second hanging lobe.
            seat=.90*bell(t-.31,.155)*max(0.,-sin(theta))**1.4
            lobe=.38*bell(t-.19,.095)*smooth((-f+.29)/1.10)
            row.append(V((s*(x+.53*offset-.17*seat),y-offset+seat+lobe,z)))
        rows.append(row)
        uv.append(tex)
    def tone(i,j):
        # Keep the underside and root neutral. Preserve Auricle shading
        # across the entire visible rim, clear of the back UV seam.
        return skin if j>=m//2 or (i<4 and j>1) else auricle
    grid(rows,tone,reverse=s<0,caps=True,uv=uv)
