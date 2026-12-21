using System.Numerics;
using static System.Math;

static partial class Skin
{
    static double Ease(double t){t=Clamp(t,0,1);return t*t*(3-2*t);}
    static double Bell(double a)=>Exp(-a*a);
    static double Mix(double a,double b,double t)=>a+(b-a)*t;
    // One sample per normal texel and four per colour texel. In UV space
    // the layers share the skin's depth, occlusion and expressive motion.
    const int X0=960,Y0=1520,W=2176,H=1280;
    struct Layer {public float Alpha,R,G,B,Height;}
    static Layer[] Relief(Vector2[] uv)
    {
        Layer[] field=new Layer[W*H];
        Vector2 At(int n)=>uv[n]*2-new Vector2(X0,Y0);
        Vector2 Local(int n)=>new((n%Pitch%11)/5f-1,(n%Pitch/11)/12f);
        void Triangle(int i,int j,int k)
        {
            var a=At(i);var b=At(j);var c=At(k);
            var d=b-a;var e=c-a;
            var lo=Vector2.Min(a,Vector2.Min(b,c));
            var hi=Vector2.Max(a,Vector2.Max(b,c));
            float det=d.X*e.Y-d.Y*e.X;
            if(Abs(det)<1e-7)throw new InvalidDataException("Degenerate UV");
            int plate=i/Pitch%19;
            double seed=plate*2.4;
            for(int y=(int)lo.Y;y<=hi.Y;y++)
            for(int x=(int)lo.X;x<=hi.X;x++)
            {
                var p=new Vector2(x+.5f,y+.5f)-a;
                float u=(p.X*e.Y-p.Y*e.X)/det,v=(p.Y*d.X-p.X*d.Y)/det;
                if(u<-.00001||v<-.00001||u+v>1.00001)continue;
                var st=Local(i)*(1-u-v)+Local(j)*u+Local(k)*v;
                double f=st.X,t=Clamp(st.Y,0,1);
                // Distance to the rim in millimetre-scale strips. The free
                // tip overlaps the root below. Fade the upper seam into skin.
                double rim=Min((1-Abs(f))*(.14+.86*Pow(Sin(PI*t),.65)),2.5*Min(t,1-t));
                double mask=Ease(rim/.136);
                double grade=Ease((y+Y0-1590)/641.0);
                double shade=Clamp(.85*grade+.15*(1-t)+.03*Sin(seed),0,1);
                double edge=Bell((rim-.138)/.099);
                double glint=Bell((rim-.265)/.078)*(.54+.46*Sin(4*t+seed+f));
                double center=Bell((f-.12*Sin(seed))/.46)*Bell((t-.47)/.36);
                double vein=.6*Sin(25*f+4*t+seed+Sin(13*f))+.4*Sin(47*t+8*f*f);
                double dusk=Ease((t-.63)/.37);
                double tip=Ease((shade-.47)/.53);
                double violet=Bell((shade-.32)/.20)*(.51+.49*Cos(seed));
                double r=56+39*tip+28*violet+6*Sin(seed);
                double g=97+75*shade+7*Cos(seed)-10*violet;
                double blue=168+26*Sin(PI*shade)+28*shade;
                double value=1-.37*edge-.19*dusk+.023*vein+.045*center;
                double pearl=40*glint+11*center+39*Bell((f+.11-.31*Sin(seed))/.29)*Bell((t-.34)/.068);
                double alpha=mask*(.956-.094*tip-.055*dusk);
                ref var pix=ref field[y*W+x];
                var old=pix;
                double total=alpha+(1-alpha)*old.Alpha;
                if(total<=0)continue;
                float Blend(float prev,double next)=>(float)Mix(prev,next,alpha/total);
                pix.R=Blend(old.R,r*value+pearl);
                pix.G=Blend(old.G,g*value+pearl);
                pix.B=Blend(old.B,blue*value+pearl);
                pix.Alpha=(float)total;
                double lift=(.46+.49*center+.138*glint-.15*dusk-.117*edge+.028*vein)*(.72+.28*Sin(t*PI));
                pix.Height=(float)Mix(old.Height,lift,mask);
            }
        }
        for(int n=0;n<38;n++)
        for(int row=0;row<12;row++)
        for(int col=0;col<10;col++){
            int i=n*Pitch+11*row+col;
            Triangle(i,i+1,i+12);Triangle(i,i+12,i+11);
        }
        return field;
    }
}
