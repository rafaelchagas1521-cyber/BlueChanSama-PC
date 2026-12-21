using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;
using static System.Math;

// Measure clearance at our own accessory points in the two neutral poses.
// Never serialize game geometry, morphs, textures or materials.
static class Face
{
    const string Head = "SB/Content/Art/Character/PC/CH_P_EVE_Head/";
    static readonly string[] Names = ["CH_P_EVE_Face_Jali3","CH_P_EVE_Face_003"];

    static Func<double,double,double> Front(DefaultFileProvider game, string name)
    {
        var mesh=game.LoadPackage(Head+name+".uasset").GetExports().OfType<USkeletalMesh>().Single();
        if (!mesh.SkeletalMaterials[3].MaterialInterface!.ToString().Contains("MI_EVE_Head_V02") ||
            !mesh.SkeletalMaterials[4].MaterialInterface!.ToString().Contains("MI_EyeRefractive1."))
            throw new InvalidDataException("Unexpected facial materials: "+name);
        Console.WriteLine($"{name} uses native eye material and has {mesh.MorphTargets!.Length} morph targets");
        var m=mesh.LODModels![0];
        var vb=m.VertexBufferGPUSkin;
        var vs=(vb.bUseFullPrecisionUVs ? vb.VertsFloat.Select(v=>v.Pos) : vb.VertsHalf.Select(v=>v.Pos))
           .Select(v=>(x:(double)-v.Y,y:(double)-v.X,z:(double)v.Z)).ToArray();
        var s=m.Sections.Single(s=>s.MaterialIndex==3);
        var ii=m.Indices!.Buffer!;
        var ids=new List<int>();
        for(int i=(int)s.BaseIndex;i<s.BaseIndex+s.NumTriangles*3;i+=3)
        {
            var a=vs[ii[i]];var b=vs[ii[i+1]];var c=vs[ii[i+2]];
            if(Min(a.z,Min(b.z,c.z))>159 || Max(a.z,Max(b.z,c.z))<154 ||
               Min(a.y,Min(b.y,c.y))>-4 || Max(Abs(a.x),Max(Abs(b.x),Abs(c.x)))<2.8) continue;
            ids.Add(i);
        }
        return (x,z)=>{
            double depth=double.PositiveInfinity;
            foreach(int i in ids)
            {
                var a=vs[ii[i]];var b=vs[ii[i+1]];var c=vs[ii[i+2]];
                if(x<Min(a.x,Min(b.x,c.x))||x>Max(a.x,Max(b.x,c.x))||
                   z<Min(a.z,Min(b.z,c.z))||z>Max(a.z,Max(b.z,c.z))) continue;
                var d=(c.z-a.z)*(b.x-a.x)-(c.x-a.x)*(b.z-a.z);
                if(Abs(d)<1e-9) continue;
                var u=((c.z-a.z)*(x-a.x)-(c.x-a.x)*(z-a.z))/d;
                var v=((b.x-a.x)*(z-a.z)-(b.z-a.z)*(x-a.x))/d;
                if(u>=-1e-6 && v>=-1e-6 && u+v<=1.000001)
                    depth=Min(depth,a.y+u*(b.y-a.y)+v*(c.y-a.y));
            }
            if(!double.IsFinite(depth))throw new InvalidDataException($"Outside cheek at {x}, {z}");
            return depth;
        };
    }
    public static void Fit(DefaultFileProvider game,string work)
    {
        var brow=game.LoadPackage(Head+"Materials/MI_EyeBrow1.uasset").GetExports()
            .Single(o=>o.GetType().Name=="UMaterialInstanceConstant");
        var props=JToken.Parse(JsonConvert.SerializeObject(brow))["Properties"]!;
        const string head="/Game/Art/Character/PC/CH_P_EVE_Head/";
        if(props["Parent"]!["ObjectPath"]!.ToString()!=head+"Materials/testmaterial_eyebrow.0" ||
           props["TextureParameterValues"]!.Single()!["ParameterValue"]!["ObjectPath"]!.ToString()!=head+"Textures/Tex_P_EVE_eyebrow_O.0" ||
           props["bHasStaticPermutationResource"]?.Value<bool>()==true)
            throw new InvalidDataException("Unexpected eyebrow shader or mask");
        Console.WriteLine("Original eyebrow mask and parent PASS");
        var eyes=new[]{"MI_EyeRefractive1","MI_EyeRefractive1_Cin"}.Select(id=>{
            var mi=game.LoadPackage(Head+"Materials/"+id+".uasset").GetExports()
                .Single(o=>o.GetType().Name=="UMaterialInstanceConstant");
            var p=JToken.Parse(JsonConvert.SerializeObject(mi))["Properties"]!;
            if(p["Parent"]!["ObjectName"]!.ToString()!="Material'M_EyeRefractive'" ||
               p["BasePropertyOverrides"]!["ShadingModel"]!.ToString()!="EMaterialShadingModel::MSM_Eye")
                throw new InvalidDataException(id+" has changed");
            return new[]{"Texture","Vector","Scalar"}.SelectMany(k=>p[k+"ParameterValues"]!)
                 .ToDictionary(t=>t["ParameterInfo"]!["Name"]!.ToString(),t=>t["ParameterValue"]!);
        }).ToArray();
        foreach(var name in new[]{"IrisColor","ScleraColor","NormalMap","Iris UV Radius","PupilScale",
                                  "Refraction On/Off","DepthScale","IrisRoughness","IrisBrightness","IrisHueShift","IrisHueTint"})
            if(!JToken.DeepEquals(eyes[0][name],eyes[1][name]))throw new InvalidDataException(name);
        Console.WriteLine("Same native iris, sclera, normals, pupil, refraction and radius in eye parent PASS");
        var fronts=Names.Select(id=>Front(game,id)).ToArray();
        var points=JsonConvert.DeserializeObject<double[][]>(File.ReadAllText(Path.Combine(work,"contact.json")))!;
        double[] adjust=new double[points.Length];
        double spread=0;
        for(int i=0;i<points.Length;i++)
        {
            var p=points[i];
            double a=fronts[0](p[0],p[2]),b=fronts[1](p[0],p[2]);
            spread=Max(spread,Abs(a-b));
            adjust[i]=Min(a,b)-p[1];
        }
        if(spread>.08 || adjust.Max(x=>Abs(x))>1.5)throw new InvalidDataException($"Unexpected fit {spread}, {adjust.Min()}..{adjust.Max()}");
        Console.WriteLine($"Fitting {points.Length} D points. Difference between neutral variants {spread:F5} cm");
        File.WriteAllText(Path.Combine(work,"offsets.json"),JsonConvert.SerializeObject(adjust));
        CheekScale.Draw(Path.Combine(work,"surfaces"),points);
        Console.WriteLine($"Stock IrisBrightness {eyes[0]["IrisBrightness"]}");
    }
    public static void Test(DefaultFileProvider game,string work, bool packaged)
    {
        string[] files=packaged?["check-CH_P_EVE_09.json","check-CH_P_EVE_09_NoHair.json"]:["check.json"];
        var samples=files.SelectMany(file=>JsonConvert.DeserializeObject<double[][]>(File.ReadAllText(Path.Combine(work,file)))!).ToArray();
        if(packaged && samples.Length!=2*(5434+9120*4))throw new InvalidDataException("Missing cooked scale samples");
        foreach(var id in Names)
        {
            var depth=Front(game,id);
            var gap=samples.Select(p=>depth(p[0],p[2])-p[1]).Order().ToArray();
            Console.WriteLine($"{id} cheek gap cm: n={gap.Length} min={gap[0]:F5} mid={gap[gap.Length/2]:F5} max={gap[^1]:F5}");
            if(gap[0]<=0 || gap[^1]>.128 || gap.Length<4000)throw new InvalidDataException("Check cheek relief");
        }
        Console.WriteLine("Cheek contact in both neutral poses PASS");
    }
}
