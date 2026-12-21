using System.Numerics;
using static System.Math;

static partial class Skin
{
    // Distances in the 2K colour UV layout, sampled again at 4K for normals.
    // Keep the central Cupid bow and the philtrum from V6.6. Taper the
    // vermilion at the sides without moving the animated lip corners.
    static double Bow(double x)=>1176+67*Pow(x/158,1.51)-13*Bell((x-32)/28)+3.3*Bell(x/16);
    static (double a,double bottom,double light) Lip(double x,double y)
    {
        double arch=Bow(x);
        double baseLine=1364-65*Pow(x/150,2)-2*Bell(x/15);
        double fade=16+12*Ease((x-40)/100);
        double taper=Ease((x-76)/78);
        double mask=Ease((y-arch-4*taper)/fade+.43)*Ease((baseLine-y+11-5*taper)/26)*Ease((168-x)/46);
        double light=Bell(x/86)*Bell((y-1329-3*Bell(x/22))/16);
        return (mask,Ease((y-1263)/35),light);
    }

    // The heights are slopes for the tangent map. Tint is a broad, low
    // contrast ambient term. Specular highlights follow the lighting.
    static (double height,double tint) Form(double x,double y)
    {
        double h=0,t=0;
        if(x<151 && y>812 && y<1110){
            double fade=Ease((y-812)/52)*Ease((1110-y)/26)*Ease((151-x)/28);
            double ridge=Bell(x/26)*Bell((y-925)/76);
            double tip=Bell(x/35)*Bell((y-985)/27);
            double breakLine=Bell(x/43)*Bell((y-955)/19);
            double underside=Bell(x/35)*Bell((y-1044)/33);
            double plane=Bell((x-56)/21)*Bell((y-936)/74);
            double wing=Bell((x-92)/24)*Bell((y-1027)/39);
            double hollow=Bell((x-66)/17)*Bell((y-1022)/32);
            double edge=Bell((x-119+.006*Pow(y-1036,2))/13)*Bell((y-1036)/47);
            h+=fade*(.72*ridge+3.22*tip-.75*breakLine-.92*underside-1.12*plane+
                     1.36*wing-1.42*hollow-.86*edge);
            t+=fade*(1.1*ridge+7.6*tip-3.1*breakLine-7.2*underside-4.9*plane+
                     3.2*wing-5.6*hollow-5.3*edge);
        }
        if(x<125 && y>1078 && y<1215){
            // Columella to vermilion. The two ridges widen as they descend,
            // then join the lip border instead of crossing into the pigment.
            double arch=Bow(x);
            double s=Ease((y-1092)/78);
            double path=15+13*s;
            double window=Ease((y-1078)/35)*Ease((arch+8-y)/19);
            double ridge=Bell((x-path)/(10+2*s))*window;
            double groove=Bell(x/(13+3*s))*window;
            double rim=Bell((y-arch+4)/6.4)*Ease((100-x)/72);
            h+=1.77*ridge-1.42*groove+.45*rim;
            t+=5.6*ridge-8.6*groove+6*rim;
        }
        if(x<190 && y>1140 && y<1392){
            var (a,_,light)=Lip(x,y);
            double top=Bell((x-39)/42)*Bell((y-1191)/25);
            double bead=Bell(x/32)*Bell((y-1219)/25);
            double pad=Bell((x-33)/55)*Bell((y-1334)/26);
            double border=Bell((y-1358+40*Pow(x/135,2))/12)*Bell(x/118);
            h+=a*(1.35*top+1.06*bead+1.65*pad+.51*light-.32*border);
            t+=a*(-2*top+2*bead+3*pad-10*Bell((y-Bow(x)-9)/11)*Bell(x/77)-6*border-5*Ease((x-70)/78)-
                  5*Bell((y-1240)/18)*Bell(x/99));
        }
        if(x<253 && y>1050 && y<1300){
            double s=Clamp((y-1060)/217,0,1);
            double crease=132+75*s+13*Sin(s*PI);
            double fold=Bell((x-crease)/19)*Ease((y-1050)/46)*Ease((1300-y)/146)*Ease((253-x)/29);
            h-=.55*fold;t-=2.4*fold;
        }
        if(y>1152 && y<1632 && x<516){
            // Soft volume beside the chin, a shallow hollow under the lip
            // and a gradual turn under the jaw. Keep clear of cheek UVs.
            double fade=Ease((y-1152)/95)*Ease((1632-y)/85)*Ease((516-x)/90);
            double chin=Bell(x/126)*Bell((y-1455)/49);
            double pad=Bell((x-132)/98)*Bell((y-1464)/59);
            double groove=Bell(x/99)*Bell((y-1395)/27);
            double roll=Bell((y-1530+.115*x)/54);
            double cheek=Bell((x-264)/97)*Bell((y-1253)/101);
            double jaw=Bell((x-378)/107)*Bell((y-1380)/115);
            h+=fade*(3.5*chin+3.9*pad-1.75*groove-2.6*roll+2.6*cheek-2.7*jaw);
            t+=fade*(4.2*chin+4.3*pad-5.1*groove-8.4*roll+2.9*cheek-6.4*jaw);
        }
        return (h,t);
    }

    // Bind the new landmarks independently of the cheeks. Both sides of
    // each strip must stay ordered all the way through the native smile.
    static void CheckExpression(Vector3[] rest,Vector3[] smile,Vector2[] uv,int[] indices)
    {
        Anchor Bind(float x,float y)
        {
            var point=new Vector2(1024+x,y);
            for(int k=0;k<indices.Length;k+=3){
                int a=indices[k],b=indices[k+1],c=indices[k+2];
                var p=point-uv[a];var e=uv[b]-uv[a];var f=uv[c]-uv[a];
                float det=e.X*f.Y-e.Y*f.X;
                if(Abs(det)<1e-6)continue;
                float u=(p.X*f.Y-p.Y*f.X)/det,v=(e.X*p.Y-e.Y*p.X)/det;
                if(u>=-1e-5 && v>=-1e-5 && u+v<=1.00001)
                    return new Anchor(a,b,c,u,v);
            }
            throw new InvalidDataException($"Missing landmark {x}/{y}");
        }
        // Half widths at the nostrils, philtrum, upper and lower lip.
        var rows=new (int x,int y)[]{(67,1048),(16,1104),(20,1124),(25,1144),
            (28,1165),(42,1190),(55,1215),(50,1331),(60,1355),(80,1455)};
        var pairs=rows.Select(r=>(left:Bind(-r.x,r.y),right:Bind(r.x,r.y))).ToArray();
        var corners=(left:Bind(-155,1255),right:Bind(155,1255));
        var minWidth=float.PositiveInfinity;
        var minHeight=float.PositiveInfinity;
        for(int step=0;step<=20;step++){
            Vector3 At(Anchor a)=>Vector3.Lerp(a.At(rest),a.At(smile),step/20f);
            var left=At(corners.left);var right=At(corners.right);
            if(right.X-left.X<2.8 || !float.IsFinite(left.Z+right.Z))
                throw new InvalidDataException("Mouth corner separation");
            var previous=(l:At(pairs[0].left),r:At(pairs[0].right));
            for(int j=0;j<pairs.Length;j++){
                var l=At(pairs[j].left);var r=At(pairs[j].right);
                float width=r.X-l.X;
                if(!float.IsFinite(width+l.Z+r.Z+l.Y+r.Y) || width<.18f || l.X>=0 || r.X<=0)
                    throw new InvalidDataException($"Landmark order {j}/{step}");
                if(j is >=1 and <=4)minWidth=Min(minWidth,width);
                if(j>0){
                    float gap=Min(previous.l.Z-l.Z,previous.r.Z-r.Z);
                    if(gap<=0)throw new InvalidDataException($"Folded feature strip {j}/{step}");
                    if(j is >=2 and <=4)minHeight=Min(minHeight,gap);
                }
                previous=(l,r);
            }
        }
        foreach(var corner in new[]{corners.left,corners.right})
            if(Vector3.Distance(corner.At(rest),corner.At(smile))<.08f)
                throw new InvalidDataException("Stationary smile corner");
        Console.WriteLine($"22 lower-face landmarks in 21 poses PASS, minimum philtrum width {10*minWidth:F2} mm, row gap {10*minHeight:F2} mm");
    }
}
