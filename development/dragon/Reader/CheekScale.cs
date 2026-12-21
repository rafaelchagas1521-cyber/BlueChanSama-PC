using static System.Math;

// Nineteen islands per cheek, shared between sides. Work in local coordinates
// for the rim and in head-space for the overall blue to pearl progression.
static class CheekScale
{
    static double Bell(double t) => Exp(-t*t);
    static double Mix(double a,double b,double t) => a+(b-a)*t;
    static double Ease(double t) { t=Clamp(t,0,1); return t*t*(3-2*t); }

    public static void Draw(string folder, double[][] contact)
    {
        Directory.CreateDirectory(folder);
        const int size=1024, pitch=11*13;
        if(contact.Length!=38*pitch)throw new InvalidDataException("Cheek layout");
        var micro=new double[size,size];
        var orm=new (double,double,double,double)[size,size];
        var rand=new Random(6319);
        string FileName(string suffix)=>Path.Combine(folder,"T_CheekScale_"+suffix+".tga");
        Surfaces.Tga(FileName("A"),size,size,(x,y)=>{
            double a=4*(x+.5)/size, b=5*(y+.5)/size;
            int col=(int)a,row=(int)b,i=Min(18,4*row+col);
            double s=Clamp((a-col-.5)/.419,-1,1), t=Clamp((b-row-.5)/.831+.5,0,1);
            double z=Mix(contact[i*pitch+pitch-6][2],contact[i*pitch+5][2],t);
            double grade=Ease((158.24-z)/3.02);
            double seed=2.4*i;
            double fan=s+.07*Sin(4*t+seed)-.07*(t-.5);
            double rib=Sin(32*fan+8*t+seed+2*Sin(12*fan-3*t));
            double arcs=Cos(58*t+7*s*s+1.8*Sin(6*t+seed));
            double pores=rand.NextDouble()-.5;
            double silk=.67*rib+.33*arcs;
            double rim=Max(Pow(Abs(s),5),Max(Pow(1-t,6),Pow(t,8)));
            double lip=Bell((Abs(s)-.84)/.10)*Sin(PI*t)+.45*Bell((t-.885)/.037);
            double root=Ease((.42-t)/.42);
            double axis=Bell((fan-.12*Sin(seed))/.45)*Bell((t-.56)/.40);
            double color=Clamp(grade*.82+t*.18+.032*Sin(seed)+.02*silk,0,1);
            double frost=Ease((color-.44)/.56);
            // Dusty indigo roots, cool blue centres, grey-blue outer tips.
            // Warm undertones in the border soften the cut against the skin.
            double r=80-8*Sin(PI*color)+75*frost+10*Cos(seed);
            double g=86+102*color+6*Sin(seed);
            double blue=164+23*Sin(PI*color)+29*color;
            double edge=.39*rim+.17*root+.035*frost;
            double light=.961+.057*t-.186*root-.131*rim+.016*silk+.036*pores;
            double pearl=(.77+.23*Sin(5*s+seed))*(33*lip+16*axis);
            micro[y,x]=.86*lip-.82*rim+.64*axis+.05*silk+.022*pores;
            orm[y,x]=(.985-.11*root-.044*rim,
                      .403+.088*rim+.06*root-.073*axis-.018*lip+.017*silk+.027*pores,
                      .028+.042*axis+.01*lip,1);
            return ((Mix(r,167,edge)*light+.96*pearl)/255,
                    (Mix(g,124,edge)*light+1.08*pearl)/255,
                    (Mix(blue,141,edge)*light+pearl)/255,1);
        });
        Surfaces.Tga(FileName("M"),size,size,(x,y)=>orm[y,x]);
        Surfaces.Tga(FileName("N"),size,size,(x,y)=>{
            double dx=.32*(micro[y,Max(0,x-1)]-micro[y,Min(size-1,x+1)]);
            double dy=.32*(micro[Max(0,y-1),x]-micro[Min(size-1,y+1),x]);
            double k=.5/Sqrt(1+dx*dx+dy*dy);
            return (.5+k*dx,.5+k*dy,.5+k,1);
        });
    }
}
