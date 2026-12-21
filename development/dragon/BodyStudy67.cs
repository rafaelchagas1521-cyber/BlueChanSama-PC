// Measure cross-sections of the equipped EVE suit in memory. Only aggregate
// widths and depths leave the reader. Use the project's existing CUE4Parse.
using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Versions;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using CUE4Parse.MappingsProvider.Usmap;
using Newtonsoft.Json;
using System.Numerics;

var root=args[0];
var maps=Directory.GetFiles(Path.Combine(root,".local/Stellar-Blade-Modding-Guide"),"*.usmap",SearchOption.AllDirectories);
using var assets=new DefaultFileProvider(Path.Combine(args[1],"SB/Content/Paks"),SearchOption.TopDirectoryOnly,
    new VersionContainer(EGame.GAME_UE4_26), StringComparer.OrdinalIgnoreCase);
assets.Initialize();
assets.Mount();
assets.MappingsContainer=new FileUsmapTypeMappingsProvider(maps.Single());
const string id="CH_P_EVE_09";
var model=assets.LoadPackage($"SB/Content/Art/Character/PC/{id}/{id}.uasset").GetExports().OfType<USkeletalMesh>().Single();
var lod=model.LODModels![0];
var skin=lod.VertexBufferGPUSkin;
var index=lod.Indices!.Buffer!;
var coords=new Dictionary<int,Vector3>();
var excluded=new HashSet<int>();
var lines=Enumerable.Range(34,112).ToDictionary(z=>z,z=>new List<Vector2>());
var names=model.ReferenceSkeleton.FinalRefBoneInfo.Select(b=>b.Name.ToString()).ToArray();
foreach(var section in lod.Sections){
    string material=model.SkeletalMaterials[section.MaterialIndex].MaterialInterface!.ToString()!;
    if(!material.Contains("09_Suit.")&&!material.Contains("09_Skin."))continue;
    for(int i=(int)section.BaseVertexIndex;i<section.BaseVertexIndex+section.NumVertices;i++){
        var pt=skin.bUseFullPrecisionUVs?skin.VertsFloat[i].Pos:skin.VertsHalf[i].Pos;
        coords[i]=new Vector3(-pt.Y,-pt.X,pt.Z);
        var w=(skin.bUseFullPrecisionUVs?skin.VertsFloat[i].Infs:skin.VertsHalf[i].Infs)!;
        var key=names[section.BoneMap[w.BoneIndex[Array.IndexOf(w.BoneWeight,w.BoneWeight.Max())]]];
        string[] ignore=["Arm","arm","Hand","Finger","Cape","Elbow","Becep","Tricep","Brochi","Deltoid","Gear","NeckAcc","Prop"];
        if(ignore.Any(key.Contains))excluded.Add(i);
    }
    for(int k=(int)section.BaseIndex;k<section.BaseIndex+3*section.NumTriangles;k+=3){
        for(int e=0;e<3;e++){
            int i=(int)index[k+e],j=(int)index[k+(e+1)%3];
            if(excluded.Contains(i)||excluded.Contains(j))continue;
            var a=coords[i];
            var b=coords[j];
            if(a.Z>=b.Z)continue;
            for(int z=(int)Math.Ceiling(a.Z);z<b.Z;z++){
                if(!lines.TryGetValue(z,out var points))continue;
                var p=Vector3.Lerp(a,b,(z-a.Z)/(b.Z-a.Z));
                points.Add(new Vector2(p.X,p.Y));
            }
        }
    }
}
var summary=lines.Where(row=>row.Value.Count>=10).Select(row=>{
    var a=row.Value;
    return new{z=row.Key,width=a.Max(v=>v.X)-a.Min(v=>v.X),front=-a.Min(v=>v.Y),back=a.Max(v=>v.Y),n=a.Count};
}).ToArray();
var folder=Path.Combine(root,"build/BodyStudy67");
Directory.CreateDirectory(folder);
File.WriteAllText(Path.Combine(folder,"eve.json"),JsonConvert.SerializeObject(summary,Formatting.Indented));
Console.WriteLine($"Measured {summary.Length} contours, {id}");
foreach(var row in summary.Where(r=>r.z%4==0||r.z>120))Console.WriteLine(row);
