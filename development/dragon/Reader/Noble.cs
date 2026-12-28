using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;

// Read rig compatibility and aggregate measurements only. The shipped
// addon references the installed driver. It never includes that driver.
static class Noble
{
    public const string Id="EVE_HR_Nikke_02";
    const string Folder="SB/Content/DLC_2/Art/Character/PC/00_HR/"+Id+"/";
    public const string PathName=Folder+Id+".uasset";
    public static void CheckDriver(DefaultFileProvider game,string work)
    {
        var mesh=game.LoadPackage(PathName).GetExports().OfType<USkeletalMesh>().Single();
        var bones=mesh.ReferenceSkeleton.FinalRefBoneInfo;
        if(bones.Length!=225 || bones[0].Name.ToString()!="Root")throw new InvalidDataException("Noble rig");
        var graph=game.LoadPackage(Folder+Id+"_AnimBP.uasset").GetExports().Single(o=>o.Name.StartsWith("Default__"));
        var props=JToken.Parse(JsonConvert.SerializeObject(graph))["Properties"]!;
        var drivers=props.Children<JProperty>().Where(p=>p.Name.StartsWith("AnimGraphNode_KawaiiPhysics"))
            .Select(p=>p.Value["RootBone"]!["BoneName"]!.ToString()).ToArray();
        var chains=drivers.Where(n=>n.StartsWith("Ab_LongHair")&&n.EndsWith("_01")).Order().ToArray();
        if(chains.Length!=10 || chains.Any(name=>!drivers.Contains(name[..^1]+"2")))
            throw new InvalidDataException("Long hair controls changed");
        var lod=mesh.LODModels![0];
        var buf=lod.VertexBufferGPUSkin;
        var sec=lod.Sections.First(s=>s.MaterialIndex==0);
        var samples=new Dictionary<int,List<(float x,float y,double w)>>();
        // Bin only the rear in 2 cm intervals in D's standing pose.
        // 151.77 cm is the head socket, tipped back 4.5 degrees.
        var nape=new Dictionary<int,List<(double weight,double depth)>>();
        double tilt=Math.PI/40;
        for(int i=(int)sec.BaseVertexIndex;i<sec.BaseVertexIndex+sec.NumVertices;i++){
            var inf=(buf.bUseFullPrecisionUVs?buf.VertsFloat[i].Infs:buf.VertsHalf[i].Infs)!;
            var pos=buf.bUseFullPrecisionUVs?buf.VertsFloat[i].Pos:buf.VertsHalf[i].Pos;
            int band=(int)Math.Floor(pos.Z/10)*10;
            double weight=0, depth=0;
            for(int j=0;j<inf.BoneWeight.Length;j++){
                if(inf.BoneWeight[j]==0)continue;
                var name=bones[sec.BoneMap[inf.BoneIndex[j]]].Name.ToString();
                if(!name.StartsWith("Ab_LongHair"))continue;
                var w=inf.BoneWeight[j]/255.0;
                weight+=w;
                depth+=w*int.Parse(name[^2..]);
            }
            if(pos.X>=2){
                int height=2*(int)Math.Round((151.77+Math.Sin(tilt)*pos.X+Math.Cos(tilt)*pos.Z)/2);
                if(!nape.TryGetValue(height,out var row))nape[height]=row=new();
                row.Add((weight,depth));
            }
            if(!samples.ContainsKey(band))samples[band]=new();
            samples[band].Add((Math.Abs(pos.Y),pos.X,weight));
        }
        var profile=samples.OrderByDescending(p=>p.Key).Select(p=>new{
            z=p.Key, influence=p.Value.Average(v=>v.w), lateral=p.Value.Average(v=>v.x), back=p.Value.Average(v=>v.y)
        }).ToArray();
        var fall=nape.OrderByDescending(p=>p.Key).Select(p=>new{
            z=p.Key, count=p.Value.Count, mobile=p.Value.Average(v=>v.weight),
            joint=p.Value.Sum(v=>v.depth)/Math.Max(1e-6,p.Value.Sum(v=>v.weight))
        }).ToArray();
        Console.WriteLine($"Noble controllers {drivers.Length}, posterior chains {chains.Length}");
        File.WriteAllText(Path.Combine(work,"rig.json"),JsonConvert.SerializeObject(new{drivers,chains,profile,fall}));
    }
}
