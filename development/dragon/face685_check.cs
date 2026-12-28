using CUE4Parse.UE4.IO.Objects;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;
using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Versions;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using CUE4Parse.UE4.Assets.Exports.Animation;
using CUE4Parse.UE4.Assets.Exports.Texture;
using CUE4Parse.MappingsProvider.Usmap;
using System.Numerics;
using static System.Math;

if(args.Length!=3 || args[0] is not ("check" or "paint"))throw new ArgumentException();
var root=Path.GetFullPath(args[1]);
var work=Path.Combine(root,"build/Face685");
var source=Path.Combine(root,"build/face6");
var map=Directory.GetFiles(Path.Combine(root,".local/Stellar-Blade-Modding-Guide"),
                           "*.usmap",SearchOption.AllDirectories).Single();
DefaultFileProvider Open(string dir){
    var fs=new DefaultFileProvider(Path.Combine(dir,"SB/Content/Paks"),SearchOption.TopDirectoryOnly,
        new VersionContainer(EGame.GAME_UE4_26),StringComparer.OrdinalIgnoreCase);
    fs.Initialize();
    fs.Mount();
    fs.MappingsContainer=new FileUsmapTypeMappingsProvider(map);
    return fs;
}
if(args[0]=="paint"){
    Skin.Paint(source,work);
    using var refs=Open(args[2]);
    Skin.Diagnose(refs,source,work);
    return;
}
using var cooked=Open(Path.Combine(work,"Stage/WindowsNoEditor"));
var files=cooked.Files.Values.OfType<FIoStoreEntry>()
    .Where(file=>file.IsUePackage && file.Vfs.Name.StartsWith("pakchunk824"))
    .ToDictionary(file=>file.Path,file=>file.Vfs.Name.Split('-')[0],StringComparer.OrdinalIgnoreCase);
var instances=new Dictionary<string,JToken>();
foreach(var (path,chunk) in files.Where(x=>x.Value=="pakchunk8243")){
    var item=cooked.LoadPackage(path);
    if(path.Contains("/MI_")){
        var inst=item.GetExports().Single(x=>x.GetType().Name=="UMaterialInstanceConstant");
        instances.Add(inst.Name,JToken.Parse(JsonConvert.SerializeObject(inst))["Properties"]!);
    }else{
        var tex=item.GetExports().OfType<UTexture2D>().Single();
        var m=tex.GetFirstMip()!;
        var never=JToken.Parse(JsonConvert.SerializeObject(tex))["Properties"]?["NeverStream"]?.ToObject<bool>() ?? false;
        File.WriteAllBytes(Path.Combine(work,tex.Name+".bin"),m.BulkData!.Data!);
        File.WriteAllText(Path.Combine(work,tex.Name+".json"),JsonConvert.SerializeObject(new {
            format=tex.Format.ToString(),tex.SRGB,m.SizeX,m.SizeY,never}));
        Console.WriteLine($"{tex.Name} {tex.Format} {m.SizeX}x{m.SizeY} never_stream={never}");
    }
}
File.WriteAllText(Path.Combine(work,"compiled.json"),JsonConvert.SerializeObject(new {files,instances},Formatting.Indented));

static partial class Skin
{
    public record struct Anchor(int A,int B,int C,float U,float V)
    {
        public Vector3 At(Vector3[] p)=>p[A]*(1-U-V)+p[B]*U+p[C]*V;
    }
    // Study material fit against expression controls in memory. No game
    // mesh, animation, or source texture is saved in the workspace or mod.
    public static void Diagnose(DefaultFileProvider refs,string source,string work)
    {
        var marks=Marks(source);
        var summary=new List<object>();
        foreach(var id in new[]{"CH_P_EVE_Face_Jali3","CH_P_EVE_Face_003"}){
            var mesh=refs.LoadPackage("SB/Content/Art/Character/PC/CH_P_EVE_Head/"+id+".uasset")
                .GetExports().OfType<USkeletalMesh>().Single();
            var lod=mesh.LODModels![0];
            var vb=lod.VertexBufferGPUSkin.VertsFloat;
            var pos=vb.Select(v=>new Vector3(-v.Pos.Y,-v.Pos.X,v.Pos.Z)).ToArray();
            var uv=vb.Select(v=>new Vector2(v.UVs[0].U,v.UVs[0].V)*2048).ToArray();
            int[] Faces(int mat){
                var section=lod.Sections.Single(s=>s.MaterialIndex==mat);
                return lod.Indices!.Buffer!.Skip((int)section.BaseIndex).Take(3*(int)section.NumTriangles)
                          .Select(j=>(int)j).ToArray();
            }
            var skin=Faces(3);
            var smile=(Vector3[])pos.Clone();
            var controls=mesh.MorphTargets!.Select(p=>p.Load<UMorphTarget>()!).ToArray();
            if(controls.Length!=(id.EndsWith("Jali3")?169:53))throw new InvalidDataException(id);
            foreach(var control in controls){
                float weight=control.Name switch {"lipCorner_pull"=>.43f,"lipCorner_up"=>.38f,
                    "squint"=>.26f,"dimple"=>.18f,"jaw_open"=>.036f,_=>0};
                if(weight>0)foreach(var d in control.MorphLODModels![0].Vertices)
                    smile[d.SourceIdx]+=weight*new Vector3(-d.PositionDelta.Y,-d.PositionDelta.X,d.PositionDelta.Z);
            }
            var anchors=new List<Anchor>();
            foreach(var p in marks){
                for(int i=0;i<skin.Length;i+=3){
                    int a=skin[i],b=skin[i+1],c=skin[i+2];
                    var r=new Vector2((float)p.u,(float)p.v)-uv[a];
                    var e=uv[b]-uv[a];var f=uv[c]-uv[a];
                    float det=e.X*f.Y-e.Y*f.X;
                    if(Abs(det)<1e-6f)continue;
                    float u=(r.X*f.Y-r.Y*f.X)/det,v=(e.X*r.Y-e.Y*r.X)/det;
                    if(u<-.00001f || v<-.00001f || u+v>1.00001f)continue;
                    anchors.Add(new Anchor(a,b,c,u,v));
                    break;
                }
            }
            if(anchors.Count!=marks.Length)throw new InvalidDataException("Unbound cheek");
            double error=anchors.Zip(marks,(a,m)=>10*Vector3.Distance(a.At(pos),new Vector3((float)m.rest[0],(float)m.rest[1],(float)m.rest[2]))).Max();
            if(error>(id.EndsWith("Jali3")?.01:2.0))throw new InvalidDataException($"UV drift {error}");
            Console.WriteLine($"{id}: {controls.Length} controls, {anchors.Count} anchors, max deviation {error:F4} mm");
            int samples=0;
            if(id.EndsWith("Jali3")){
                CheckExpression(pos,smile,uv,skin);
                var neutral=anchors.Select(a=>a.At(pos)).ToArray();
                for(int s=0;s<=20;s++){
                    var q=anchors.Select((a,k)=>Vector3.Lerp(neutral[k],a.At(smile),s/20f)).ToArray();
                    for(int n=0;n<38;n++)for(int j=0;j<12;j++)for(int i=0;i<10;i++){
                        int k=n*Pitch+11*j+i;
                        foreach(var (l,r) in new[]{(k+1,k+12),(k+12,k+11)}){
                            Vector3 N(Vector3[] p)=>Vector3.Cross(p[l]-p[k],p[r]-p[k]);
                            if(Vector3.Dot(N(q),N(neutral))<=0)throw new InvalidDataException("Folded scale");
                            samples++;
                        }
                    }
                }
                int brow=lod.Sections.Single(s=>mesh.SkeletalMaterials[s.MaterialIndex]
                    .MaterialInterface!.ToString()!.Contains("MI_EyeBrow1.")).MaterialIndex;
                // The V6.8.4 selector kept module 03 from V6.7. Do not
                // mistake the later brow authoring studies for that baseline.
                var prior=Path.GetFullPath(Path.Combine(work,"../history/v6.7-preserved/face"));
                var left=Path.Combine(work,"Before");
                Directory.CreateDirectory(left);
                if(!File.ReadAllBytes(Path.Combine(source,"uv-fit.json")).SequenceEqual(
                       File.ReadAllBytes(Path.Combine(prior,"uv-fit.json"))))throw new InvalidDataException("Changed baseline");
                Study.Compare(prior,pos,smile,uv,skin,Faces(brow),left);
                Study.Compare(work,pos,smile,uv,skin,Faces(brow));
                Console.WriteLine($"{samples} cheek triangles across 21 expressions PASS");
            }
            summary.Add(new {id,controls=controls.Length,bound=anchors.Count,max_mm=error,cheek_checks=samples});
        }
        File.WriteAllText(Path.Combine(work,"expressions.json"),JsonConvert.SerializeObject(summary,Formatting.Indented));
    }
}
