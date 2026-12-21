"""Temple sweeps fitted in final D head space, after the ear clearance pass."""
from geometry import V, grid, group, path, sin, pi, smooth


def cover_temples(report):
    group('Hair','head')

    def card(rows,band,side,shade):
        # Same root orientation and UV gutters as groom.comb.
        length=[0.]
        for a,b in zip(rows,rows[1:]):
            length.append(length[-1]+sum((q-p).length for p,q in zip(a,b))/len(a))
        n=len(rows[0])
        pad=.028 if band<2 else .011
        uv=[[((band+pad+(1-2*pad)*j/(n-1))/8,1-(.004+.992*d/length[-1]))
             for j in range(n)] for d in length]
        grid(rows,shade,loop=False,uv=uv,reverse=side<0)
        key='bundle_'+str(band)
        report[key]=report.get(key,0)+1

    for s in (-1,1):
        # Sweep the dense, overlapping roots back under the braid. End
        # the lower edge above the helix and lift the finer layers away.
        for layer,count in enumerate((6,6,7)):
            for i in range(count):
                u=i/(count-1)
                a=sin(i*4.15+layer*2.52+s*.37)
                h=(.69,.49,.21)[layer]
                lift=.123*layer+.04*a
                guide=path([(6.89,-3.53,159.33+3.97*u),
                            (7.15,-2.35,160.37+3.82*u),
                            (7.29,-1.16,161.15+3.58*u),
                            (7.38,.16,161.49+3.58*u),
                            (7.53,1.69,161.72+3.73*u),
                            (7.61,3.47+.31*a,162.53+3.65*u)],20)
                rows=[]
                for k,(x,y,z) in enumerate(guide):
                    t=k/20
                    bow=sin(pi*t)
                    w=h*(1-.59*smooth((t-.68)/.32))
                    z+=a*(.044+.084*layer)*bow
                    rows.append([V((s*(x+lift+.063*(1-r*r)-.18*u*u),y,z-r*w))
                                 for r in (-1.,0.,1.)])
                band=(i%2,2+i%3,5+i%3)[layer]
                card(rows,band,s,'IrisSilk' if layer==2 and i%2 else 'Ink')

        # Short tapered locks feather the transition into the existing
        # cheek locks. Their tips stop in front of the tragus. Keep the
        # entire fan behind the mobile fringe boundary at y = -3.57.
        for i in range(13):
            u=(i%5)/4
            layer=i//5
            a=sin(3.42*i+s*.4)
            lift=.129*layer+.03*a
            guide=path([(7.24,-2.66+1.93*u,164.22+.24*a),
                        (7.31,-2.88+1.36*u,162.12),
                        (7.17,-3.08+.91*u,160.27),
                        (7.07,-3.13+.865*u,158.43+.32*a+.45*u),
                        (6.85,-3.24+.82*u,155.87+1.98*u+.56*a)],16)
            rows=[]
            for k,(x,y,z) in enumerate(guide):
                t=k/16
                w=(.435,.34,.167)[layer]*(1-.966*smooth((t-.42)/.58))
                rows.append([V((s*(x+lift+.058*(1-r*r)),y-r*w,z))
                             for r in (-1.,0.,1.)])
            band=(i%2,2+i%3,5+i%3)[layer]
            card(rows,band,s,'IrisSilk' if layer==2 else 'Ink')
