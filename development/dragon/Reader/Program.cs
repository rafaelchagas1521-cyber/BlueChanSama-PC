using CUE4Parse.UE4.IO.Objects;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;
using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Versions;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using CUE4Parse.UE4.Assets.Exports.Texture;
using CUE4Parse.MappingsProvider.Usmap;

if (args.Length != 3 || args[0] is not ("source" or "build" or "maps" or "fit-face" or "native" or "motion" or "noble-rig" or "noble" or "flux682" or "flux683" or "flux684" or "flux685" or "flux686" or "flux687" or "flux688" or "a2-rig" or "a2"))
    throw new ArgumentException("Expected source|build|maps|fit-face|native|motion|noble-rig|noble|flux682|flux683|flux684|flux685|flux686|flux687|flux688|a2-rig|a2, project directory and game path");
var motion=args[0]=="motion";
var native = args[0]=="native" || motion;
var flux=args[0] is "flux682" or "flux683" or "flux684" or "flux685" or "flux686" or "flux687" or "flux688";
var fluxDir=args[0]=="flux688" ? "build/Flux688" : args[0]=="flux687" ? "build/Flux687" : args[0]=="flux686" ? "build/Flux686" : args[0]=="flux685" ? "build/Flux685" : args[0]=="flux684" ? "build/Flux684" : args[0]=="flux683" ? "build/Flux683" : "build/Flux682";
var noble=flux || args[0] is "noble-rig" or "noble";
var a2=args[0] is "a2-rig" or "a2";
var hairAddon=noble || a2;
var build = flux || args[0]=="build" || native || args[0]=="noble" || args[0]=="a2";
var root = Path.GetFullPath(args[1]);
if (args[0]=="maps") { Surfaces.Build(root); return; }
if (args[0]=="source") Surfaces.PreviewMaps(root);
var local = Path.Combine(root, ".local");
var work = Path.Combine(root,flux?fluxDir:a2?"build/A268":noble?"build/Noble67":motion?"build/Motion65/face6":"build/face6");
var paks = Path.Combine(build ? Path.Combine(root, flux ? fluxDir+"/Stage/WindowsNoEditor" : a2 ? "build/A268/Stage/WindowsNoEditor" : noble ? "build/Noble67/Stage/WindowsNoEditor" : motion ? "build/Motion65/Stage/WindowsNoEditor" : native ? "build/FaceStage/WindowsNoEditor" : "build/DragonStage/WindowsNoEditor") : args[2],
                        "SB/Content/Paks");
var map = Directory.GetFiles(Path.Combine(local, "Stellar-Blade-Modding-Guide"),
                             "*.usmap", SearchOption.AllDirectories).Single();
DefaultFileProvider OpenPaks(string folder)
{
    var files = new DefaultFileProvider(folder, SearchOption.TopDirectoryOnly,
        new VersionContainer(EGame.GAME_UE4_26), StringComparer.OrdinalIgnoreCase);
    files.Initialize();
    files.Mount();
    files.MappingsContainer = new FileUsmapTypeMappingsProvider(map);
    return files;
}
using var provider = OpenPaks(paks);

if(hairAddon){
    local=work;
    Directory.CreateDirectory(work);
    if(!build && noble)Noble.CheckDriver(provider,work);
    if(!build && a2)A2.CheckDriver(provider,work);
}
if(args[0]=="fit-face"){Face.Fit(provider,work);return;}
const string prefix="SB/Content/Art/Character/PC/CH_P_EVE_Head/Textures/";
void ReadMap(DefaultFileProvider folder,string id,string location=prefix)
{
    var tex=folder.LoadPackage(location+id+".uasset").GetExports().OfType<UTexture2D>().Single();
    var mip=tex.GetFirstMip() ?? throw new InvalidDataException(id+" has no mip");
    var pixels=mip.BulkData?.Data ?? throw new InvalidDataException(id+" missing colour data");
    File.WriteAllBytes(Path.Combine(work,id+".bin"),pixels);
    File.WriteAllText(Path.Combine(work,id+".json"),JsonConvert.SerializeObject(new {
        format=tex.Format.ToString(), tex.SRGB, mip.SizeX, mip.SizeY
    }));
    Console.WriteLine($"{id} {tex.Format} {mip.SizeX}x{mip.SizeY}, sRGB={tex.SRGB}");
}
if(noble && !build)NobleEar.Build(work);
if(noble && build && provider.Files.ContainsKey("SB/Content/DragonD/T_NobleAuricle_A.uasset")){
    foreach(var suffix in new[]{"A","N"})ReadMap(provider,"T_NobleAuricle_"+suffix,"SB/Content/DragonD/");
}
if(motion && provider.Files.ContainsKey("SB/Content/DragonD/T_BaseAuricle_A.uasset")){
    foreach(var suffix in new[]{"A","N"})ReadMap(provider,"T_BaseAuricle_"+suffix,"SB/Content/DragonD/");
}
if(native)
{
    local=work;
    using var source=OpenPaks(Path.Combine(args[2],"SB/Content/Paks"));
    Face.Fit(source,work);
    ReadMap(provider,"Tex_P_EVE_Head_A");
    ReadMap(provider,"Tex_P_EVE_Head_N");
    ReadMap(provider,"T_Brow_O","SB/Content/DragonD/");
    foreach(var id in new[]{"Fibre","Coverage","ClearTail"})ReadMap(provider,"T_"+id+"_M","SB/Content/DragonD/");
}
if(build)
{
    var files = provider.Files.Values.OfType<FIoStoreEntry>()
        .Where(file => file.IsUePackage && file.Vfs.Name.StartsWith("pakchunk824"))
        .ToDictionary(file => file.Path, file => file.Vfs.Name.Split('-')[0], StringComparer.OrdinalIgnoreCase);
    var instances = new Dictionary<string,JToken>();
    foreach(var file in files.Where(x => x.Key.Contains("/DragonD/MI_") || (native && (x.Key.EndsWith("/MI_EyeRefractive1.uasset") || x.Key.EndsWith("/MI_EyeBrow1.uasset") || x.Key.EndsWith("/MI_EVE_HR_01_Tail_TypeA.uasset")))))
    {
        var obj = provider.LoadPackage(file.Key).GetExports().Single(x => x.GetType().Name=="UMaterialInstanceConstant");
        instances.Add(obj.Name, JToken.Parse(JsonConvert.SerializeObject(obj))["Properties"]!);
    }
    File.WriteAllText(Path.Combine(local,"cooked-materials.json"),JsonConvert.SerializeObject(new{files,instances}));
    Console.WriteLine($"Read {instances.Count} material instances, {files.Count} cooked assets including authoring proxies");
}

string[] targets = [
    "CH_P_EVE_09/CH_P_EVE_09", "CH_P_EVE_09/CH_P_EVE_09_NoHair",
    "CH_P_EVE_Head/CH_P_EVE_Face_Jali3", "CH_P_EVE_Head/CH_P_EVE_Face_003",
    "00_HR/EVE_HR_01/EVE_HR_01"
];
if(noble)targets=[Noble.Id];
if(a2)targets=[A2.Id];
foreach (var target in targets)
{
    if(native && target.Contains("CH_P_EVE_Head/")) continue;
    var path = a2 ? A2.PathName : noble ? Noble.PathName : $"SB/Content/Art/Character/PC/{target}.uasset";
    var mesh = provider.LoadPackage(path).GetExports().OfType<USkeletalMesh>().Single();
    string id = Path.GetFileName(target);
    if (mesh.Name != id) throw new InvalidDataException(path);

    // Only test the vertices in our own newly cooked D files.
    if (build)
    {
        // Count only rendered sections. Old FBX slots can remain in the table without any faces.
        var sections = mesh.LODModels![0].Sections.Select(section => new {
            slot = section.MaterialIndex,
            triangles = section.NumTriangles,
            index = section.BaseIndex,
            first = section.BaseVertexIndex,
            vertices = section.NumVertices,
            bones = native || hairAddon ? section.BoneMap.Select(i=>mesh.ReferenceSkeleton.FinalRefBoneInfo[i].Name.ToString()).ToArray() : null
        });
        File.WriteAllText(Path.Combine(local,$"sections-{id}.json"),JsonConvert.SerializeObject(sections));
        var indices = mesh.LODModels![0].Indices?.Buffer ?? throw new InvalidDataException(id + " has no indices");
        using (var stream = File.Create(Path.Combine(local, $"indices-{id}.bin")))
            stream.Write(System.Runtime.InteropServices.MemoryMarshal.AsBytes(indices.AsSpan()));
        var lod = mesh.LODModels![0].VertexBufferGPUSkin;
        var vertices = lod.bUseFullPrecisionUVs
            ? lod.VertsFloat.Select(v => v.Pos)
            : lod.VertsHalf.Select(v => v.Pos);
        if(native || hairAddon)
        {
            var uvs = lod.bUseFullPrecisionUVs
                ? lod.VertsFloat.Select(v => v.UVs[0])
                : lod.VertsHalf.Select(v => v.UVs[0]);
            using var sw = new BinaryWriter(File.Create(Path.Combine(local, $"uv-{id}.bin")));
            foreach(var uv in uvs) { sw.Write(uv.U); sw.Write(uv.V); }
        }
        if(hairAddon || (motion && id=="EVE_HR_01"))
        {
            using var sw = new BinaryWriter(File.Create(Path.Combine(local,"weights.bin")));
            int mobile=0;
            foreach(var section in mesh.LODModels[0].Sections)
            for(int j=(int)section.BaseVertexIndex;j<section.BaseVertexIndex+section.NumVertices;j++)
            {
                var inf=(lod.bUseFullPrecisionUVs?lod.VertsFloat[j].Infs:lod.VertsHalf[j].Infs)!;
                int total=0, count=0;
                for(int k=0;k<inf.BoneWeight.Length;k++){
                    int w=inf.BoneWeight[k];
                    if(w==0)continue;
                    var bone=section.BoneMap[inf.BoneIndex[k]];
                    if(bone>(a2||flux?143:noble?224:20))throw new InvalidDataException("Invalid hair bone");
                    sw.Write((byte)bone);sw.Write((byte)w);
                    total+=w;count++;
                }
                if(total!=255 || count>4)throw new InvalidDataException($"Invalid hair weights {total}/{count}");
                for(int k=count;k<4;k++)sw.Write((ushort)0);
                if(count>1 || (hairAddon && section.BoneMap[inf.BoneIndex[0]]!=0))mobile++;
            }
            Console.WriteLine($"{mobile} mobile vertices in the optional hair");
        }
        using var writer = new BinaryWriter(File.Create(Path.Combine(local, $"positions-{id}.bin")));
        foreach (var v in vertices) { writer.Write(v.X); writer.Write(v.Y); writer.Write(v.Z); }
    }

    var s = mesh.ReferenceSkeleton;
    var data = new {
        path,
        bounds = mesh.ImportedBounds,
        skeleton = mesh.Skeleton?.ToString(),
        materials = mesh.SkeletalMaterials.Select(m => m.MaterialInterface?.ToString()),
        morphs = mesh.MorphTargets?.Select(p => p.ToString()) ?? [],
        bones = s.FinalRefBoneInfo.Select((b,i) => new {
            name = b.Name.ToString(), parent = b.ParentIndex,
            pos = s.FinalRefBonePose[i].Translation,
            rot = s.FinalRefBonePose[i].Rotation,
            scale = s.FinalRefBonePose[i].Scale3D
        })
    };
    var dest = (build ? "export-" : "") + id + ".json";
    File.WriteAllText(Path.Combine(local, dest), Newtonsoft.Json.JsonConvert.SerializeObject(data));
    Console.WriteLine($"{id}: {s.FinalRefBoneInfo.Length} bones, {mesh.SkeletalMaterials.Length} slots");
    if(flux)CheckLayers.Check(provider,work);
    if(args[0] is "flux684" or "flux685" or "flux686" or "flux687" or "flux688")
    {
        using var installed=OpenPaks(Path.Combine(args[2],"SB/Content/Paks"));
        Scalp.Measure(installed,work);
    }
}
