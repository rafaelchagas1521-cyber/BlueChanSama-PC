using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Assets.Exports.Material;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;
using static System.Math;

static class Fibres
{
    const string Pc="SB/Content/Art/Character/PC/";
    const string Hr=Pc+"00_HR/EVE_HR_01/";
    const string Master="Art/Character/Generic/GlobalMasterMaterials/MA_CH_Hair";
    const int W=2048,H=2048,Band=W/8;
    static double Fade(double t){ t=Clamp(t,0,1); return t*t*(3-2*t); }

    static void Check(DefaultFileProvider game)
    {
        var m=game.LoadPackage("SB/Content/"+Master+".uasset").GetExports().OfType<UMaterial>().Single();
        if(!m.TwoSided||m.ShadingModel.ToString()!="MSM_Hair"||m.BlendMode.ToString()!="BLEND_Masked")
            throw new InvalidDataException("Hair shader has changed");
        foreach(var suffix in new[]{"TypeA","Tail_TypeA"}){
            var obj=game.LoadPackage(Hr+"Materials/MI_EVE_HR_01_"+suffix+".uasset")
                .GetExports().Single(o=>o.GetType().Name=="UMaterialInstanceConstant");
            var p=JToken.Parse(JsonConvert.SerializeObject(obj))["Properties"]!;
            if(p["Parent"]!["ObjectPath"]!.ToString()!="/Game/"+Master+".0"||
               p["bHasStaticPermutationResource"]?.Value<bool>()!=true)
                throw new InvalidDataException(suffix);
        }
        foreach(var id in new[]{"PonyTail_2","PonyTail_Short","PonyTail_Clothdata2","PonyTail_Short_Clothdata1"}){
            string path=Pc+"CH_P_EVE_Hair/CH_P_EVE_Hair_"+id+".uasset";
            var mesh=game.LoadPackage(path).GetExports().OfType<USkeletalMesh>().Single();
            if(!mesh.SkeletalMaterials.Single().MaterialInterface!.ToString()!.Contains("/EVE_HR_01/Materials/MI_EVE_HR_01_Tail_TypeA."))
                throw new InvalidDataException(id);
        }
        Console.WriteLine("Native masked hair and four independent tail bindings PASS");
    }

    // Each column is a different bundle, from continuous braid to a loose wisp.
    // The engine uses coverage, height, fibre ID and root weight in linear RGBA.
    public static void Build(DefaultFileProvider game,string work)
    {
        Check(game);
        string Out(string key)=>Path.Combine(work,"surfaces","T_"+key+"_M.tga");
        var map=new (float a,float h,float id,float root)[W*H];
        int[] count={164,141,129,116,78,59,32,13};
        Parallel.For(0,8,b=>{
            var rng=new Random(6517+b*1709);
            double R()=>rng.NextDouble();
            bool braid=b<2;
            int left=b*Band;
            for(int k=0;k<count[b];k++){
                double seed=R()*Tau,phase=R()*Tau,shift=R()*2-1;
                double axis=braid ? R()*Band : 128+(R()+R()-1)*114;
                double width=(braid?2.65:b<4?2.37:b<6?1.92:1.52)*(.63+.73*R());
                double height=.18+.69*R(),id=.09+.68*R();
                double start=(b<4?.04:.16)*R(),end=1-(b<4?.13:b<6?.28:.42)*Pow(R(),2.35);
                for(int y=0;y<H;y++){
                    double t=(y+.5)/H;
                    double f=braid?1:Fade((t-start)/.106)*Fade((end-t)/.22);
                    if(f<=0)continue;
                    double x0=axis+Sin(Tau*t+seed)*2.2+Sin(Tau*3*t+phase)*.86;
                    if(!braid)x0+=shift*(11*t+19*t*t)+6*Sin(Tau*t+phase)+8*Sin(4*t+b);
                    double r=width*(.35+.65*Sqrt(f)), depth=height+.076*Sin(phase+Tau*t);
                    for(int j=(int)(x0-r-1);j<=x0+r+1;j++){
                        if(!braid&&(j<8||j>=Band-8))continue;
                        double off=Abs(j+.5-x0);
                        double coverage=Fade(r+.75-off)*Min(1,3*f);
                        if(coverage==0)continue;
                        ref var p=ref map[y*W+left+(j+Band)%Band];
                        double z=depth-.14*Pow(Min(1,off/r),2);
                        if(p.h<z||p.a<.25){
                            p.h=(float)z; p.id=(float)id;
                            p.root=(float)(braid?.54:1-Fade(t+.055*shift));
                        }
                        p.a=(float)(1-(1-p.a)*(1-coverage));
                    }
                }
            }
            // A braid has no exposed tips. Cover tiny gaps on closed loops.
            if(braid)for(int y=0;y<H;y++)for(int x=left;x<left+Band;x++){
                ref var p=ref map[y*W+x];
                if(p.a<.6)p=(.83f,.19f,.22f,.52f);
            }
        });
        Surfaces.Tga(Out("Fibre"),W,H,(x,y)=>map[y*W+x]);
        Surfaces.Tga(Out("Coverage"),W,H,(x,y)=>{double a=map[y*W+x].a;return(a,a,a,1);});
        Surfaces.Tga(Out("ClearTail"),32,32,(x,y)=>(0,0,0,0));
        Console.WriteLine($"Generated {count.Sum()} individual paths in eight hair bundles");
    }
}
