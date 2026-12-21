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
        double radius=width*(.10+.90*Pow(Sin(PI*t),.84))*(.91+.40*t);
        double edge=Ease(.5+(radius-Abs(x-axis))/1.52);
        return gain*edge*Ease(t/.29)*Ease(u/.175);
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
            // Sweep the fine hairs along the two native UV strips.
            // The shorter fibres bridge gaps between adjacent cards.
            if(x<62){
                Add(Strand(x,y, 8,115,40.1,25.9,30.4,1.22,.875));
                Add(Strand(x,y,18,124,46.3,35.2,43.5,1.40,.915));
                Add(Strand(x,y,24,118,41.1,30.7,35.5, .83,.765));
                Add(Strand(x,y,39,116,42.6,36.0,39.9, .52,.680));
                Add(Strand(x,y,28, 99,34.8,25.1,27.9, .43,.645));
                Add(Strand(x,y,46,120,44.8,39.9,47.0, .41,.555));
            }else{
                Add(Strand(x,y,13,115,90.3,72.2,71.3,1.47,.930));
                Add(Strand(x,y,10,123,97.5,80.6,82.6,1.61,.940));
                Add(Strand(x,y,22,119,99.9,86.5,94.1,1.42,.885));
                Add(Strand(x,y,16,118,93.3,76.2,76.9,1.14,.815));
                Add(Strand(x,y,31,114,95.7,84.2,87.8, .92,.795));
                Add(Strand(x,y,24,104,87.1,70.9,69.3, .55,.730));
                Add(Strand(x,y,41,121,99.7,89.1,97.5, .64,.675));
                Add(Strand(x,y,35,111,91.8,80.4,80.0, .57,.720));
                Add(Strand(x,y,42,108,95.4,87.5,91.6, .48,.670));
            }
            // Feather both edges of the arch where diagonal cards overlap.
            double fibre=a*(.78+.18*Ease((y-18)/70));
            return (fibre,fibre,fibre,1.0);
        });
        Console.WriteLine("Brow coverage authored in the two native UV strips");
    }

    // Low-contrast powder under the roots. Individual hair silhouettes
    // stay on the actual eyebrow cards, including raised expressions.
    static double BrowShade(double x,double y)
    {
        if(x<=104||x>=450||y<=524||y>=670)return 0;
        ReadOnlySpan<double> xs=[104,117,158,197,236,277,320,371,432,450];
        ReadOnlySpan<double> ys=[632,628,615,597,585,576,573,580,598,606];
        int j=1;
        while(x>xs[j])j++;
        double center=Mix(ys[j-1],ys[j],(x-xs[j-1])/(xs[j]-xs[j-1]));
        double tail=Ease((x-311)/125);
        double start=Ease((x-106)/54);
        double arch=Ease((444-x)/83);
        double profile=(y-center-1)/(17.9-11.2*tail);
        double edge=Bell(profile*1.26);
        double fill=Ease((1.14-Abs(profile))/.62);
        return start*arch*(.46*edge+.54*fill);
    }
}
