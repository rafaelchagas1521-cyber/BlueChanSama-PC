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
    static void Tga(string path, int w, int h, Func<int,int,(double,double,double,double)> sample)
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
        double a=Atan2(z,x),r=Sqrt(Sq(x/.959)+Sq(z/1.008));
        double fiber=.51*Cos(94*a-.98*r)+.32*Sin(187*a+5*r)+.24*Sin(271*a-6*r)+.24*Cos(37*a+r);
        double inner=Clamp01((r-.373)/.089),rim=1-Clamp01((r-.782)/.195);
        double light=Clamp01(.465-.508*z+.213*fiber);
        double spoke=inner*rim*light;
        double red=.058+.918*spoke,green=.014+.146*spoke,blue=.114+.527*spoke;
        // Cast a cool shadow from the upper eyelid and soften the outer corner.
        double corner=Clamp01(Abs(x)/2.08);
        double shadow=Clamp01(.552-.25*z+.071*x*x-.065*Sq(z));
        double white=Clamp01((r-.984)/.044),shade=Clamp01(shadow*(1-.41*corner));
        red+=(.97*shade-red)*white;
        green+=(.863*shade-green)*white;
        blue+=(.93*shade-blue)*white;
        double gleam=Exp(-Sq((x+.276)/.117)-Sq((z-.352)/.12))+.89*Exp(-Sq((x-.385)/.065)-Sq((z+.297)/.077));
        double film=.129*Exp(-Sq((x+.29)/.603)-Sq((z-.445)/.239));
        return (red+gleam+film*.72,green+gleam+film,blue+gleam+film*1.28,1);
    }
    public static void Eyes(string root)
    {
        string folder=Path.Combine(root,"build/dragon/surfaces");
        Directory.CreateDirectory(folder);
        Tga(Path.Combine(folder,"T_Magenta_A.tga"),512,512,(x,y)=>Lens((x+.5)/512,(y+.5)/512));
        Tga(Path.Combine(folder,"T_Magenta_M.tga"),64,64,(x,y)=>(1,.32,.035,1));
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
            if(key=="Portrait")continue;
            double[] color=data.GetProperty("color").EnumerateArray().Select(f=>f.GetDouble()).ToArray();
            double metal=data.GetProperty("metal").GetDouble(),rough=data.GetProperty("rough").GetDouble();
            bool hair=key is "Silk" or "Indigo" or "Midnight";
            bool brocade=key=="Brocade",lace=key is "Lace" or "Tulle",grain=key is "Onyx" or "Scutes";
            bool gem=key=="Prism";
            bool sheet=key is "Raven" or "Nightfall" or "Filament";
            bool embossed=key=="Damask",trim=key=="Guipure";
            int w=brocade?1024:gem?512:hair||grain||lace?256:32,h=brocade?512:hair?128:w;
            if(sheet) {w=512;h=256;}
            if(embossed) {w=1024;h=512;}
            if(trim) {w=h=256;}
            double[,] relief=new double[h,w];
            Write($"T_{key}_A",w,h,(x,y)=>{
                double u=(x+.5)/w,v=(y+.5)/h,r=rand.NextDouble()-.5;
                if(gem)
                {
                    // Offset crystal rows taper towards the apex. The fine edge
                    // is broken up to keep the facets readable in both lights.
                    double row=7*v+.12*Cos(Tau*(8*u+.31*v));
                    double cell=8*u+.5*(Floor(row)%2)+.072*Sin(Tau*v*7);
                    double a=Frac(cell),b=Frac(row);
                    double edge=Exp(-Sq(Min(Min(a,1-a),Min(b,1-b))/.031));
                    double glint=Pow(Clamp01(1-.52*a-.61*b),7);
                    double f=Sin(Floor(row)*4.2+Floor(cell)*6.75);
                    double caustic=Pow(Clamp01((v-.17)/.782),1.68);
                    double flare=Exp(-Sq((v-.835)/.129)-Sq((u-.513)/.183));
                    double shade=.78+.125*f+.104*a+.084*b;
                    double halo=.47*glint+.24*edge+.43*flare+.028*r;
                    relief[y,x]=.13*edge+.15*(a-.44*b)+.078*f;
                    return(.081+.083*caustic+halo,.063+shade*.87*caustic+.71*halo,.38+.59*shade+.27*caustic+halo,1);
                }
                if(key is "Opal" or "Lilac")
                {
                    double sheen=.48+.59*(1-v)+.255*Cos(Tau*.79*(u+.16*v-.56));
                    double glint=Exp(-Sq((u-.35)/.16)-Sq((v-.37)/.181));
                    return (ToSRgb(sheen*color[0]+glint*.14),ToSRgb(sheen*color[1]+glint*.26),ToSRgb(sheen*color[2]+glint*.32),1);
                }
                double thread=Sin(2*PI*(92*u+.24*Sin(2*PI*v)))*Cos(2*PI*61*v);
                double silk=Sin(2*PI*(u*29+.21*Sin(4*PI*v)))+.68*Sin(2*PI*(u*61+.4*Sin(2*PI*v)))+.52*Cos(2*PI*(u*9.0+.23*Cos(3*PI*v)));
                if(sheet)
                {
                    double fiber=u+.003*Sin(Tau*v+.35*Cos(Tau*u*3))+.0014*Cos(Tau*3*v);
                    double wisps=Sin(Tau*67*fiber)+.75*Cos(Tau*92*fiber)+.93*Sin(Tau*17*fiber+.4*Sin(Tau*v));
                    double shine=Pow(.5+.5*Cos(Tau*9*fiber),6);
                    double sheen=.85+.201*wisps+.66*shine+.087*r;
                    relief[y,x]=.033*wisps+.042*shine+.009*r;
                    return(ToSRgb(sheen*color[0]),ToSRgb(sheen*color[1]),ToSRgb(sheen*color[2]),1);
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
                Eyes(root);
                continue;
            }
            if(key is "Blush" or "Porcelain")continue;
            Write($"T_{key}_M",w,h,(x,y)=>(1,rough-.2*relief[y,x],metal,1));
            if(w<=32)continue;
            Write($"T_{key}_N",w,h,(x,y)=>{
                double nx=relief[y,(x+w-1)%w]-relief[y,(x+1)%w];
                double ny=relief[(y+h-1)%h,x]-relief[(y+1)%h,x];
                double z=1/Sqrt(1+nx*nx+ny*ny);
                return(.5+.5*nx*z,.5+.5*ny*z,.5+.5*z,1);
            });
        }
        foreach(var region in new[] {"Porcelain","Portrait"})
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
