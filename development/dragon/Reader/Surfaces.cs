using System.Text.Json;
using static System.Math;

// Tileable raw material channels for our own meshes. A = sRGB, M = linear, N = tangent.
static class Surfaces
{
    static double Frac(double x) => x-Floor(x);
    static double Sq(double x) => x*x;
    static double Clamp01(double x) => Clamp(x,0,1);
    static byte Pack(double x) => (byte)Round(Clamp01(x)*255);
    static double ToSRgb(double x) => x<=.0031308 ? 12.92*x : 1.055*Pow(x,1.0/2.4)-.055;
    internal static void Tga(string path, int w, int h, Func<int,int,(double,double,double,double)> sample)
    {
        using var stream=new BinaryWriter(File.Create(path));
        stream.Write(new byte[]{0,0,2,0,0,0,0,0,0,0,0,0});
        stream.Write((ushort)w);
        stream.Write((ushort)h);
        stream.Write((byte)32);
        stream.Write((byte)40);
        for(int y=0;y<h;y++) for(int x=0;x<w;x++)
        {
            var (r,g,b,a)=sample(x,y);
            stream.Write(Pack(b));stream.Write(Pack(g));stream.Write(Pack(r));stream.Write(Pack(a));
        }
    }
    // A symmetrical embroidered sprig per pleat. The leaves, arch, seed
    // beads and edging drive albedo and the height-derived normals together.
    static double Damask(double u,double v,int repeats)
    {
        var x=Abs(Frac(u*repeats+.5)-.5)*2;
        var t=Frac(v);
        var stem=.08+.054*Sin(15*t);
        var outer=.04+.837*Pow(Sin(PI*t),1.28);
        var arch=Exp(-Sq((x-outer)/.045))+.56*Exp(-Sq((x-outer+.118)/.028));
        var sprig=.82*Exp(-Sq((x-stem)/.046))*Clamp01(17*(t-.19))*Clamp01(16*(.83-t));
        for(int i=0;i<3;i++)
        {
            var a=(t-.17-i*.138)*4.83;
            if(a<=0||a>=1)continue;
            double b=(.51+.08*i)*Pow(1-a,.82)+.09-.185*Sin(Tau*a);
            double d=(x-b)/(.035+.106*Sin(PI*a));
            sprig+=Exp(-Sq(d))*(.85-.36*Cos(d*4));
        }
        var pearl=Exp(-Sq(x/.108)-Sq((t-.127)/.029));
        var border=.6*Exp(-Sq((t-.91+.063*Cos(Tau*u*repeats))/.015));
        return Clamp01(.59*arch+sprig+pearl+border);
    }
    // Front-facing lens in centimetres, with a shaded sclera, limbal ring and two catchlights.
    static (double,double,double,double) Lens(double u,double v)
    {
        double x=4.75*(u-.5),z=4.75*(.5-v);
        double a=Atan2(z,x),r=Sqrt(Sq(x/.927)+Sq(z/.971));
        // Two overlapping radial fans, a scalloped collarette and a dark limb.
        double ray=78*a+1.74*Sin(a*13)+2.1*r+.82*Cos(28*a+5*r);
        double fiber=.37*Cos(ray)+.39*Sin(171*a+7*r)+.18*Sin(283*a-14*r)+.24*Cos(27*a+r);
        double pupil=.363+.011*Sin(9*a);
        double inner=Clamp01((r-pupil)/.054),rim=1-Clamp01((r-.786)/.188);
        double lace=Exp(-Sq((r-.577-.032*Sin(16*a)-.031*Cos(ray))/.042));
        double light=Clamp01(.489-.454*z+.167*fiber+.096*lace);
        double spoke=inner*rim*light;
        double red=.073+.787*spoke,green=.017+.182*spoke,blue=.113+.456*spoke+.086*lace;
        double corner=Clamp01(Abs(x)/2.08);
        double shadow=Clamp01(.554-.258*z+.042*x*x-.083*Sq(z));
        double white=Clamp01((r-.965)/.044),shade=Clamp01(shadow*(1-.28*corner));
        red+=(.943*shade-red)*white;
        green+=(.834*shade-green)*white;
        blue+=(.897*shade-blue)*white;
        double gleam=.96*Exp(-Sq((x+.276)/.093)-Sq((z-.352)/.10))
                    +.53*Exp(-Sq((x-.389)/.055)-Sq((z+.387)/.066));
        double film=.081*Exp(-Sq((x+.29)/.603)-Sq((z-.445)/.196));
        return (red+gleam+film*.72,green+gleam+film,blue+gleam+film*1.28,1);
    }
    // Crossing warp and weft. The in-game material uses the normal and
    // angular opacity. The studio uses a matching cloth alpha approximation.
    static void VeilMaps(string folder)
    {
        const int w=768,h=1536;
        double[,] thread=new double[h,w];
        Tga(Path.Combine(folder,"T_Veil_A.tga"),w,h,(x,y)=>{
            double u=Tau*(x+.5)/w,v=Tau*(y+.5)/h;
            double bias=.5*Sin(8*u+3*v)+.25*Sin(11*v-2*u);
            double p=Pow(.5+.5*Cos(87*u+149*v+bias),5);
            double q=Pow(.5+.5*Cos(87*u-149*v+.6*Sin(4*u+5*v)),5);
            double knot=p+q-.44*p*q,fold=Cos(9*u+1.4*Sin(v));
            thread[y,x]=.149*knot+.012*fold;
            double f=.84+.21*knot+.056*fold;
            return (.16*f,.145*f,.239*f,.401+.255*knot+.019*fold);
        });
        Tga(Path.Combine(folder,"T_Veil_N.tga"),w,h,(x,y)=>{
            double nx=thread[y,(x+w-1)%w]-thread[y,(x+1)%w];
            double ny=thread[(y+h-1)%h,x]-thread[(y+1)%h,x];
            double z=1/Sqrt(1+nx*nx+ny*ny);
            return(.5+.5*nx*z,.5+.5*ny*z,.5+.5*z,1);
        });
    }
    public static void PreviewMaps(string root)
    {
        string folder=Path.Combine(root,"build/dragon/surfaces");
        Directory.CreateDirectory(folder);
        VeilMaps(folder);
        Tga(Path.Combine(folder,"T_Magenta_A.tga"),512,512,(x,y)=>Lens((x+.5)/512,(y+.5)/512));
        Tga(Path.Combine(folder,"T_Magenta_M.tga"),64,64,(x,y)=>(1,.355,.014,1));
    }
    public static void Build(string root)
    {
        var output=Path.Combine(root,"build/dragon/surfaces");
        Directory.CreateDirectory(output);
        using var json=JsonDocument.Parse(File.ReadAllBytes(Path.Combine(root,"build/dragon/exports.json")));
        void Write(string name,int w,int h,Func<int,int,(double,double,double,double)> f) => Tga(Path.Combine(output,name+".tga"),w,h,f);
        Write("T_Zero",16,16,(x,y)=>(0,0,0,0));
        Write("T_Flat_N",16,16,(x,y)=>(.5,.5,1,1));
        Write("T_Skin_M",16,16,(x,y)=>(1,.56,.49,.61));
        var rand=new Random(7127);
        foreach(var mat in json.RootElement.GetProperty("materials").EnumerateObject())
        {
            string key=mat.Name;
            var data=mat.Value;
            if(key is "Portrait" or "Veil")continue;
            double[] color=data.GetProperty("color").EnumerateArray().Select(f=>f.GetDouble()).ToArray();
            double metal=data.GetProperty("metal").GetDouble(),rough=data.GetProperty("rough").GetDouble();
            bool hair=key is "Silk" or "Indigo" or "Midnight";
            bool brocade=key=="Brocade",lace=key is "Lace" or "Tulle",grain=key is "Onyx" or "Scutes";
            bool gem=key=="Prism";
            bool sheet=key is "Raven" or "Nightfall" or "Filament";
            bool embossed=key=="Damask",trim=key=="Guipure";
            int w=brocade?1024:gem?512:hair||grain||lace?256:32,h=brocade?512:hair?128:w;
            if(sheet) {w=512;h=256;}
            if(key=="Auricle"){w=h=256;}
            if(embossed) {w=1024;h=512;}
            if(trim) {w=h=256;}
            double[,] relief=new double[h,w];
            Write($"T_{key}_A",w,h,(x,y)=>{
                double u=(x+.5)/w,v=(y+.5)/h,r=rand.NextDouble()-.5;
                if(key=="Auricle")
                {
                    // A continuous, warm gradient inside the folds of the ear.
                    double t=1-v, l=Cos(Tau*u);
                    double front=Clamp01(Sin(Tau*u)*2);
                    double rose=front*Exp(-Sq((l-.026)/.676)-Sq((t-.446)/.474));
                    double depth=front*Exp(-Sq((l+.087)/.344)-Sq((t-.261)/.146));
                    double edge=front*Exp(-Sq((l-.816)/.142)-Sq((t-.391)/.526));
                    double light=1-.39*depth+.14*edge+.021*r;
                    return (ToSRgb(.638*light),ToSRgb((.342-.146*rose)*light),ToSRgb((.282-.093*rose)*light),1);
                }
                if(gem)
                {
                    // Offset crystal rows taper towards the apex. The fine edge
                    // is broken up to keep the facets readable in both lights.
                    double row=7.38*v;
                    double rowId=Floor(row),cell=8*u+.5*(rowId%2);
                    double dx=Frac(cell)-.5,dy=Frac(row)-.5;
                    // Interleaved hexagon rows meet on the same diagonal.
                    if(Abs(dy)+.75*Abs(dx)>.6875)
                    {
                        rowId+=Sign(dy);
                        dy-=Sign(dy);
                        cell=8*u+.5*(rowId%2);
                        dx=Frac(cell)-.5;
                    }
                    double a=dx+.5,b=dy*.72+.5;
                    double edge=Exp(-Sq(Min(.5-Abs(dx),.6875-Abs(dy)-.75*Abs(dx))/.023));
                    double glint=Pow(Clamp01(1-.32*a-.62*b),7);
                    double f=Sin(rowId*4.2+Floor(cell)*7.75);
                    double caustic=Pow(Clamp01((v-.17)/.782),1.68);
                    double flare=Exp(-Sq((v-.835)/.129)-Sq((u-.513)/.183));
                    double shade=.81+.123*f+.116*a+.073*b;
                    double halo=.26*glint+.214*edge+.51*flare+.019*r;
                    relief[y,x]=.13*edge+.15*(a-.44*b)+.078*f;
                    return(.081+.083*caustic+halo,.063+shade*.87*caustic+.71*halo,.38+.59*shade+.27*caustic+halo,1);
                }
                if(key is "Opal" or "Lilac" or "Moonstone")
                {
                    double facets=Abs(u-.5)*2;
                    double sheen=.54+.39*(1-v)+.204*(1-facets)+.18*Cos(Tau*(u+.38*v));
                    double glint=Exp(-Sq((u-.329)/.137)-Sq((v-.427)/.19));
                    double frost=Exp(-Sq((u+.4*v-.466)/.045));
                    return (ToSRgb(sheen*color[0]+glint*.175+.07*frost),
                        ToSRgb(sheen*color[1]+glint*.34+.124*frost),
                        ToSRgb(sheen*color[2]+glint*.42+.19*frost),1);
                }
                double thread=Sin(2*PI*(92*u+.24*Sin(2*PI*v)))*Cos(2*PI*61*v);
                double silk=Sin(2*PI*(u*29+.21*Sin(4*PI*v)))+.68*Sin(2*PI*(u*61+.4*Sin(2*PI*v)))+.52*Cos(2*PI*(u*9.0+.23*Cos(3*PI*v)));
                if(sheet)
                {
                    // Curved fine fibers with staggered, discontinuous reflections.
                    double fiber=u+.0023*Sin(Tau*v+.55*Cos(Tau*u*3))+.0011*Cos(Tau*3*v);
                    double ridge=Tau*53*fiber+1.61*Sin(Tau*8*fiber+v);
                    double tone=Cos(Tau*7*fiber-.39*Sin(Tau*v))+.67*Sin(Tau*21*fiber);
                    double wisps=Sin(ridge)+.71*Cos(Tau*121*fiber-.4*Cos(ridge))+.68*Sin(Tau*83*fiber);
                    double shine=Pow(.5+.5*Cos(ridge),6)*(.52+.44*Cos(Tau*(v*2+fiber*7)));
                    double sheen=.94+.127*wisps+.104*tone+.52*shine+.073*r;
                    relief[y,x]=.021*wisps+.041*shine+.005*r;
                    return(ToSRgb(sheen*color[0]*(1.19+.093*tone)),ToSRgb(sheen*color[1]*.95),
                           ToSRgb(sheen*color[2]*(.945+.096*Sin(Tau*v))),1);
                }
                if(embossed||brocade||trim)
                {
                    double motif=Damask(u,trim?v:embossed?2*v:v,trim?1:embossed?12:22);
                    double stitch=.88+.084*thread+.128*r;
                    double broider=motif*(.95+.18*Cos(74*Tau*v));
                    double pigment=stitch+broider*(brocade?2.19:trim?1.82:1.05);
                    relief[y,x]=(trim?.34:.225)*broider+.024*thread+.016*r;
                    return(ToSRgb(pigment*color[0]),ToSRgb(pigment*color[1]),ToSRgb(pigment*color[2]),1);
                }
                double mesh=lace?Cos(2*PI*32*u)*Cos(2*PI*95*v):0;
                double height=hair?.052*silk+.017*r:grain?.053*r:lace?.073*mesh:0;
                relief[y,x]=height;
                double mul=hair?.94+.32*silk+.068*r:grain?1+.095*r:lace?.92+.26*mesh:1;
                return(ToSRgb(mul*color[0]),ToSRgb(mul*color[1]),ToSRgb(mul*color[2]),1);
            });
            if(key=="Magenta")
            {
                PreviewMaps(root);
                continue;
            }
            if(key is "Blush" or "Porcelain" or "Auricle")continue;
            Write($"T_{key}_M",w,h,(x,y)=>(1,rough-.2*relief[y,x],metal,1));
            if(w<=32)continue;
            Write($"T_{key}_N",w,h,(x,y)=>{
                double nx=relief[y,(x+w-1)%w]-relief[y,(x+1)%w];
                double ny=relief[(y+h-1)%h,x]-relief[(y+1)%h,x];
                double z=1/Sqrt(1+nx*nx+ny*ny);
                return(.5+.5*nx*z,.5+.5*ny*z,.5+.5*z,1);
            });
        }
        foreach(var region in new[] {"Porcelain","Portrait","Auricle"})
        {
            double slope=region=="Portrait"?.041:.052;
            Write("T_"+region+"_N",1024,1024,(x,y)=>{
                double nx=(rand.NextDouble()-.5)*slope,ny=(rand.NextDouble()-.5)*slope;
                return (.5+nx,.5+ny,.5+.5*Sqrt(1-4*(nx*nx+ny*ny)),1);
            });
        }
        Console.WriteLine("Generated D surface maps");
    }
}
