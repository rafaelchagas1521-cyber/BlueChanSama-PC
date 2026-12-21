using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Assets.Exports.Texture;
using System.Numerics;
using static System.Math;

static partial class Skin
{
    // Two UV strips per eyebrow, reused along the animated arch. The
    // narrow pair dominates the outer tail, the fuller set the inner arch.
    const int BrowSize=512;
    static double Strand(double x,double y,double start,double end,double top,
                         double mid,double baseX,double width,double gain)
    {
        double t=(y-start)/(end-start);
        if(t<=0||t>=1)return 0;
        double u=1-t;
        double axis=u*u*top+2*u*t*mid+t*t*baseX;
        double radius=width*(.42+.58*Pow(Sin(PI*t),.57))*(.89+.16*t);
        double edge=Ease(.5+(radius-Abs(x-axis))/.94);
        return gain*edge*Ease(t/.129)*Ease(u/.096);
    }

    static void BrowMap(DefaultFileProvider game,string work,Vector2[] uv,int[] indices)
    {
        var original=game.LoadPackage(Head+"Textures/Tex_P_EVE_eyebrow_O.uasset")
            .GetExports().OfType<UTexture2D>().Single();
        if(original.GetFirstMip() is not {SizeX:128,SizeY:128} || !original.SRGB ||
            original.Format.ToString()!="PF_DXT1")throw new InvalidDataException("Brow UV layout changed");
        if(indices.Distinct().Count()<680 ||
           indices.Any(i=>uv[i].X<200 || uv[i].X>1750 || uv[i].Y<50 || uv[i].Y>2030))
            throw new InvalidDataException("Unexpected eyebrow cards");
        var path=Path.Combine(work,"surfaces/T_Brow_O.tga");
        Surfaces.Tga(path,BrowSize,BrowSize,(i,j)=>{
            double x=(i+.5)/4,y=(j+.5)/4;
            double a=0;
            void Add(double v)=>a=1-(1-a)*(1-v);
            if(x<62){
                Add(Strand(x,y,12,119,40.2,24.1,31.3,1.39,.936));
                Add(Strand(x,y,17,121,47.2,37.5,45.4,1.28,.955));
                Add(Strand(x,y,35,112,38.4,31.7,35.6,.47,.59));
            }else{
                Add(Strand(x,y,11,120,91.6,71.4,71.6,1.57,.969));
                Add(Strand(x,y,8,121,97.9,83.7,82.2,1.66,.98));
                Add(Strand(x,y,19,118,100.2,84.9,94.6,1.51,.955));
                Add(Strand(x,y,26,114,91.8,78.4,76.3,.86,.82));
                Add(Strand(x,y,42,120,95.7,85.1,88.4,.58,.69));
            }
            return (a,a,a,1.0);
        });
        Console.WriteLine("Brow coverage authored in the two native UV strips");
    }

    // Low-contrast powder under the roots. Individual hair silhouettes
    // stay on the actual eyebrow cards, including raised expressions.
    static double BrowShade(double x,double y)
    {
        if(x<=104||x>=450||y<=524||y>=670)return 0;
        ReadOnlySpan<double> xs=[104,117,158,197,236,277,320,371,432,450];
        ReadOnlySpan<double> ys=[632,628,614,596,586,582,577,581,599,606];
        int j=1;
        while(x>xs[j])j++;
        double center=Mix(ys[j-1],ys[j],(x-xs[j-1])/(xs[j]-xs[j-1]));
        double tail=Ease((x-311)/125);
        return Ease((x-106)/44)*Ease((444-x)/69)*Bell((y-center-3)/(13.8-6.3*tail));
    }
}
