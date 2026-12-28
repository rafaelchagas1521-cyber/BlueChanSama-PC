using System.Numerics;
using static System.Math;
using Newtonsoft.Json;
using System.Security.Cryptography;

// Refine D's V6.8 painted skin in the existing facial UV layout. No game
// texture reads or mesh writes. Both new layers travel with the smile.
static partial class Skin
{
    const int Pitch=143;
    public record struct Mark(double u,double v,double[] rest,double[] smile);
    public static Mark[] Marks(string source)
    {
        var marks=JsonConvert.DeserializeObject<Mark[]>(File.ReadAllText(Path.Combine(source,"uv-fit.json")))!;
        if(marks.Length!=38*Pitch)throw new InvalidDataException("D's UV anchors");
        return marks;
    }

    // Use D's individual 11x13 grids as local coordinates. The fan is
    // ordered from the free bottom ends upward. Tips overlap the next row.
    static Layer[] Pearl(Vector2[] uv)
    {
        var field=new Layer[W*H];
        Vector2 At(int i)=>uv[i]*2-new Vector2(X0,Y0);
        Vector2 Local(int i)=>new(i%Pitch%11/5f-1,i%Pitch/11/12f);
        void Raster(int i,int j,int k)
        {
            var a=At(i);var b=At(j);var c=At(k);
            var d=b-a;var e=c-a;
            var lo=Vector2.Min(a,Vector2.Min(b,c));
            var hi=Vector2.Max(a,Vector2.Max(b,c));
            float det=d.X*e.Y-d.Y*e.X;
            if(Abs(det)<1e-6 || lo.X<6 || hi.X>=W-6 || lo.Y<6 || hi.Y>=H-6)
                throw new InvalidDataException("Plate bounds");
            int n=i/Pitch%19;
            double seed=n*2.39996;
            for(int y=(int)lo.Y;y<=hi.Y;y++)
            for(int x=(int)lo.X;x<=hi.X;x++)
            {
                var p=new Vector2(x+.5f,y+.5f)-a;
                float u=(p.X*e.Y-p.Y*e.X)/det,v=(p.Y*d.X-p.X*d.Y)/det;
                if(u<0||v<0||u+v>1)continue;
                var st=Local(i)*(1-u-v)+Local(j)*u+Local(k)*v;
                double f=st.X,t=Clamp(st.Y,0,1);
                double rim=Min((1-Abs(f))*(.14+.86*Pow(Sin(PI*t),.65)),2.5*Min(t,1-t));
                double coverage=Ease(rim/.078);
                double grad=Ease((y+Y0-1570)/655.0);
                double lilac=.5+.5*Cos(seed+1.7*t);
                double feather=Ease((grad-.47)/.53);
                double upper=Bell((grad-.27)/.28);
                double inlay=Bell((rim-.126)/.050);
                double outline=Bell((rim-.053)/.052);
                double band=Bell((rim-.195)/.058)*(1-Ease((t-.63)/.37));
                double mid=Bell((f-.16*Sin(seed))/.55)*Bell((t-.48)/.34);
                double slope=f-.21*Sin(seed+2*t)-.29*(t-.47);
                double cut=1-Clamp(Abs(slope)*.70+Abs(t-.39)*1.29,0,1);
                double ray=Bell((slope+.16)/.22)*Bell((t-.36)/.165);
                double highlight=Bell((slope+.23)/.113)*Bell((t-.29+.056*f)/.041);
                double filament=Sin(42*f+8*Sin(5*t+seed))+Sin(79*f+11*t+3*seed);
                double violet=upper*lilac;
                double azure=upper*(1-lilac);
                double root=Ease((.22-t)/.22);
                double tip=Ease((t-.69)/.31);
                double baseValue=.86+.21*cut+.056*mid-.18*root-.16*tip-.35*outline+.013*filament;
                double pearl=(.61+.42*upper)*(54*inlay+18*mid+48*ray+84*highlight);
                double ridge=Bell((slope+.15)/.145)*Bell((t-.73-.13*f)/.183);
                double jewel=Bell((f-.48)/.13)*Bell((t-.43+.16*f)/.096);
                pearl+=(15*ridge+52*jewel+8*band)*(.41+.72*upper);
                double r=(59+56*violet+68*feather+7*Sin(seed))*baseValue+pearl;
                double g=(89+78*grad+36*azure+8*Cos(seed)-10*violet)*baseValue+pearl+20*ray;
                double blue=(180+32*upper+31*grad+14*azure)*baseValue+.75*pearl;
                double opacity=coverage*(.965-.23*feather-.07*tip);
                ref var dest=ref field[y*W+x];
                double alpha=opacity+(1-opacity)*dest.Alpha;
                if(alpha<=0)continue;
                float Blend(float old,double value)=>(float)Mix(old,value,opacity/alpha);
                dest.R=Blend(dest.R,r);dest.G=Blend(dest.G,g);dest.B=Blend(dest.B,blue);
                dest.Alpha=(float)alpha;
                double h=.39+.30*mid+.71*cut+.145*inlay+.05*ridge+.05*jewel-.13*outline-.19*root-.13*tip+.008*filament;
                dest.Height=(float)Mix(dest.Height,h,coverage);
            }
        }
        for(int m=0;m<38;m++)for(int row=0;row<12;row++)for(int col=0;col<10;col++){
            int a=m*Pitch+11*row+col;
            Raster(a,a+1,a+12);Raster(a,a+12,a+11);
        }
        return field;
    }

    // Landmarks stay on the old projected smile. Shape changes here affect
    // apparent widths and light response, never the edge of the facial mesh.
    static (double height,double r,double g,double b) Accents(double x,double y)
    {
        double h=0,v=0,pink=0,wash=0,silver=0;
        if(x<146 && y>817 && y<1116){
            double tip=Bell(x/23.5)*Bell((y-986)/22);
            double wing=Bell((x-82)/18)*Bell((y-1032)/25);
            double side=Bell((x-38)/18)*Bell((y-931)/66);
            double curl=Bell((x-66+.13*(y-1035))/12)*Bell((y-1042)/17);
            double fade=Ease((y-817)/39)*Ease((1116-y)/35)*Ease((146-x)/37);
            h+=fade*(.93*tip+.38*wing-.72*side-.54*curl);
            v+=fade*(5.5*tip+1.5*wing-3*side-4.1*curl);
            pink+=2.8*fade*Bell(x/96)*Bell((y-1012)/42);
        }
        if(x>94 && x<312 && y>794 && y<1046){
            double window=Ease((x-94)/55)*Ease((312-x)/37)*Ease((y-794)/46)*Ease((1046-y)/45);
            double high=window*Bell((x-239)/73)*Bell((y-890+.22*(x-210))/48);
            double lower=window*Bell((x-248)/70)*Bell((y-969)/44);
            h+=1.87*high-.7*lower;
            pink+=6.4*high+1.6*lower;
            v+=2*high-.8*lower;
        }
        if(x<192 && y>1127 && y<1393){
            double up=Bow(x)+3*Ease((x-89)/35);
            double low=1364-65*Pow(x/150,2)-2*Bell(x/15);
            double window=Ease((y-1127)/26)*Ease((1393-y)/26);
            double peak=Bell((x-31)/23)*Bell((y-up-1)/6.6);
            double upper=Bell((y-up-7)/10)*Ease((128-x)/41);
            double centre=Bell((y-1213)/17)*Bell(x/21);
            double fold=Bell((y-1260+3*Cos(x/13))/13)*Ease((150-x)/34);
            double trough=Bell((y-low+1)/10)*Ease((120-x)/40);
            double shine=Bell((y-1326+2*Sin(x/8))/7)*Bell(x/56)*(.64+.36*Cos(.38*x+.2*Sin(.5*x)));
            double border=Bell((x-102)/29)*Bell((y-up+1)/11);
            double corner=Ease((x-90)/51)*Ease((187-x)/31)*Bell((y-1254)/43);
            double ridge=Bell((x-12)/12)*Bell((y-1171+.23*x)/3.4);
            double gloss=Bell((y-1332+.12*x-.63*Cos(.61*x))/5.5)*Bell((x-32)/35)*(.6+.4*Cos(.67*x));
            double pad=Bell((x-23)/42)*Bell((y-1332)/20);
            double baseLip=Ease((y-up+6)/16)*Ease((low-y+11)/26)*Ease((142-x)/39);
            h+=window*(1.4*peak+1.1*upper+1.05*centre-.61*fold-.69*trough+1.27*pad-1.23*corner+.10*shine+.28*ridge+.11*gloss);
            v+=window*(12*peak-5.5*upper+4*centre-8*fold-5.6*trough+4*pad+18.6*shine+7*corner+19*ridge+20*gloss-4.2*border);
            wash+=window*(corner*1.33+border*.4);
            silver+=window*(baseLip+.42*shine);
        }
        if(x<501 && y>1208 && y<1616){
            double window=Ease((1616-y)/39)*Ease((501-x)/38)*Ease((y-1208)/54);
            double cheek=Bell((x-265)/114)*Bell((y-1359+.24*x)/78);
            double chin=Bell(x/102)*Bell((y-1433)/36);
            double dim=Bell(x/76)*Bell((y-1386)/19);
            h+=window*(2.31*cheek+1.51*chin-.96*dim);
            v+=window*(5.7*cheek+4.75*chin-3.3*dim);
        }
        return (h,v+.73*pink+12*wash-4.7*silver,v-.58*pink+7.9*wash+2.3*silver,
                v-.06*pink-9*wash+6*silver);
    }

    public static void Paint(string source,string work)
    {
        string Map(string space,string suffix)=>Path.Combine(space,"surfaces","Tex_P_EVE_Head_"+suffix+".tga");
        var prev=File.ReadAllBytes(Map(source,"A"));
        var normals=File.ReadAllBytes(Map(source,"N"));
        if(Convert.ToHexString(SHA256.HashData(prev))!="D771C37AFF04FCB3C7E8308DBD95ABCFC8533CDAB2C67AAFDAA5FD801FC4F129" ||
           Convert.ToHexString(SHA256.HashData(normals))!="7FD03F6424A5AA4263D201700447C7CCF406293DDA20027713B70C4BE6DCC9EA")
            throw new InvalidDataException("Expected D V6.8 authoring maps");
        var anchors=Marks(source);
        var uv=anchors.Select(m=>new Vector2((float)m.u,(float)m.v)).ToArray();
        var old=Relief(uv);
        var fresh=Pearl(uv);
        var delta=new float[W*H];
        var folder=Path.Combine(work,"surfaces");
        Directory.CreateDirectory(folder);
        File.WriteAllText(Path.Combine(work,"exports.json"),"{\"face\":685}");
        File.Copy(Path.Combine(source,"surfaces/T_Brow_O.tga"),Path.Combine(folder,"T_Brow_O.tga"),true);
        // Interpolate existing D pigmentation at texel centres. The new
        // plate raster replaces the previous colour contribution in place.
        int count=0;
        Surfaces.Tga(Map(work,"A"),4096,4096,(x,y)=>{
            int a=Clamp((x-1)/2,0,2046),b=Clamp((y-1)/2,0,2046);
            double u=Clamp((x-.5)/2-a,0,1),v=Clamp((y-.5)/2-b,0,1);
            int off=18+4*(2048*b+a);
            double Channel(int k)=>Mix(Mix(prev[off+k],prev[off+k+4],u),
                Mix(prev[off+k+8192],prev[off+k+8196],u),v);
            double r=Channel(2),g=Channel(1),blue=Channel(0);
            if(x>=X0&&x<X0+W&&y>=Y0&&y<Y0+H){
                int n=(y-Y0)*W+x-X0;
                var l=fresh[n];
                if(l.Alpha>0){
                    count++;
                    r=Mix(r,l.R,l.Alpha);g=Mix(g,l.G,l.Alpha);blue=Mix(blue,l.B,l.Alpha);
                }
                double w=Abs((x+.5)/2-1024);
                var f=Accents(w,(y+.5)/2);
                r+=f.r;g+=f.g;blue+=f.b;
                delta[n]=(float)(l.Height-.35*old[n].Height+f.height);
            }
            return(r/255,g/255,blue/255,1);
        });
        if(count<120000 || count>420000)throw new InvalidDataException("Mask area");
        // Smooth the height difference before adding its derivatives.
        // Keep D's existing fine skin relief beneath the new definition.
        var tmp=new float[W*H];
        foreach(int step in new[]{1,W,1,W}){
            for(int n=2*W;n<delta.Length-2*W;n++)
                tmp[n]=(delta[n-2*step]+4*delta[n-step]+6*delta[n]+4*delta[n+step]+delta[n+2*step])/16;
            (delta,tmp)=(tmp,delta);
        }
        Surfaces.Tga(Map(work,"N"),4096,4096,(x,y)=>{
            int off=18+4*(4096*y+x);
            double dx=normals[off+2]/127.5-1,dy=normals[off+1]/127.5-1;
            if(x>X0&&x<X0+W-1&&y>Y0&&y<Y0+H-1){
                int n=(y-Y0)*W+x-X0;
                double skin=1-.65*Ease(fresh[n].Alpha/.65);
                dx=dx*skin+.79*(delta[n-1]-delta[n+1]);
                dy=dy*skin+.79*(delta[n-W]-delta[n+W]);
            }
            double z=Sqrt(Max(0,1-dx*dx-dy*dy));
            return(.5+.5*dx,.5+.5*dy,.5+.5*z,1);
        });
        Console.WriteLine($"Face map pair 4096; 38 plates, {count} painted texels.");
    }
}
