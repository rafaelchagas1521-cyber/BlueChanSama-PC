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
    static double Damask(double u,double v)
    {
        var a=Abs(Frac(u*22+.5)-.5)*2;
        var t=Frac(2*v);
        var curve=.18+.57*Pow(Sin(PI*t),2);
        var frame=Exp(-Sq((a-curve)/.043))+.5*Exp(-Sq((a-curve-.095)/.027));
        var petals=0.0;
        for(int i=0;i<3;i++)
        {
            var z=(t-.24-.18*i)*6;
            var q=a-.205-.055*i-.16*z;
            petals+=Exp(-Sq(q/.121)-Sq(z*1.85));
        }
        var leaves=Exp(-Sq((a-.2*Sin(PI*t))/.035))*Pow(Sin(PI*t),2);
        var trim=Exp(-Sq((v-.83-.032*Cos(u*44*PI))/.012));
        return Clamp01(.5*frame+.92*petals+leaves+.72*trim);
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
            int w=brocade?1024:gem?512:hair||grain||lace?256:32,h=brocade?512:hair?128:w;
            double[,] relief=new double[h,w];
            Write($"T_{key}_A",w,h,(x,y)=>{
                double u=(x+.5)/w,v=(y+.5)/h,r=rand.NextDouble()-.5;
                if(gem)
                {
                    double band=.5+.5*Cos(Tau*(17*u+v*.39));
                    double ridge=Pow(band,11);
                    double facet=Sin(Tau*Floor(17*u+v*.39)*.38+Floor(9*v+u*3)*2.32);
                    double caustic=Pow(Clamp01((v-.12)/.84),2);
                    double edge=Pow(.5+.5*Cos(Tau*(11*v+.38*Cos(Tau*7*u))),44);
                    double power=.82+.145*facet+.12*band+.19*edge+.04*r;
                    relief[y,x]=.08*ridge+.015*edge+.035*facet;
                    return(.103*power+.152*caustic+.156*ridge*caustic,.11+.85*caustic+.14*ridge*power+.04*edge,.87+.18*power,1);
                }
                double thread=Sin(2*PI*(92*u+.24*Sin(2*PI*v)))*Cos(2*PI*61*v);
                double silk=Sin(2*PI*(u*29+.21*Sin(4*PI*v)))+.68*Sin(2*PI*(u*61+.4*Sin(2*PI*v)))+.52*Cos(2*PI*(u*9.0+.23*Cos(3*PI*v)));
                double pat=brocade?Damask(u,v):0;
                double mesh=lace?Cos(2*PI*32*u)*Cos(2*PI*95*v):0;
                double height=brocade?.53*pat+.034*thread+.03*r:hair?.052*silk+.017*r:grain?.053*r:lace?.073*mesh:0;
                relief[y,x]=height;
                double mul=brocade?.83+1.14*pat+.072*thread+.11*r:hair?.94+.32*silk+.068*r:grain?1+.095*r:lace?.92+.26*mesh:1;
                return(ToSRgb(mul*color[0]),ToSRgb(mul*color[1]),ToSRgb(mul*color[2]),1);
            });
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
        Console.WriteLine("Generated D surface maps");
    }
}
