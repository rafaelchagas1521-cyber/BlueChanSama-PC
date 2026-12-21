using CUE4Parse.UE4.IO.Objects;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;
using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Versions;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using CUE4Parse.UE4.Assets.Exports.Texture;
using CUE4Parse.MappingsProvider.Usmap;

if (args.Length != 3 || args[0] is not ("source" or "build" or "maps" or "fit-face" or "test-face" or "test-fit" or "native"))
    throw new ArgumentException("Expected source|build|maps|fit-face|test-fit|test-face|native, project directory and game path");
var native = args[0]=="native";
var build = args[0]=="build" || native;
var root = Path.GetFullPath(args[1]);
if (args[0]=="maps") { Surfaces.Build(root); return; }
if (args[0]=="source") Surfaces.PreviewMaps(root);
var local = Path.Combine(root, ".local");
var work = Path.Combine(root,"build/face6");
var paks = Path.Combine(build ? Path.Combine(root, native ? "build/FaceStage/WindowsNoEditor" : "build/DragonStage/WindowsNoEditor") : args[2],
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

if(args[0]=="fit-face"){Face.Fit(provider,work);return;}
if(args[0] is "test-face" or "test-fit"){Face.Test(provider,work,args[0]=="test-face");return;}
if(native)
{
    local=work;
    // 8241 lives in the shared build. The same named materials in the face
    // editor project are empty stand-ins and must never drive a colour test.
    using var shared = OpenPaks(Path.Combine(root,"build/DragonStage/WindowsNoEditor/SB/Content/Paks"));
    const string prefix="SB/Content/DragonD/";
    foreach(var id in new[]{"MI_Prism","T_Prism_A","T_Prism_M","T_Prism_N","T_Zero"})
    {
        if(shared.Files[prefix+id+".uasset"] is not FIoStoreEntry entry ||
           !entry.Vfs.Name.StartsWith("pakchunk8241-"))throw new InvalidDataException(id);
    }
    var material=shared.LoadPackage(prefix+"MI_Prism.uasset").GetExports()
        .Single(obj=>obj.GetType().Name=="UMaterialInstanceConstant");
    var info=JToken.Parse(JsonConvert.SerializeObject(material))["Properties"];
    File.WriteAllText(Path.Combine(work,"crystal-parent.json"),JsonConvert.SerializeObject(info));
    void ReadMap(DefaultFileProvider folder,string id)
    {
        var tex=folder.LoadPackage(prefix+id+".uasset").GetExports().OfType<UTexture2D>().Single();
        var mip=tex.GetFirstMip() ?? throw new InvalidDataException(id+" has no mip");
        var pixels=mip.BulkData?.Data ?? throw new InvalidDataException(id+" missing colour data");
        File.WriteAllBytes(Path.Combine(work,id+".bin"),pixels);
        File.WriteAllText(Path.Combine(work,id+".json"),JsonConvert.SerializeObject(new {
            format=tex.Format.ToString(), tex.SRGB, mip.SizeX, mip.SizeY
        }));
        Console.WriteLine($"{id} {tex.Format} {mip.SizeX}x{mip.SizeY}, sRGB={tex.SRGB}");
    }
    ReadMap(shared,"T_Zero");
    ReadMap(provider,"T_CheekScale_A");
    ReadMap(provider,"T_CheekScale_M");
}
if(build)
{
    var files = provider.Files.Values.OfType<FIoStoreEntry>()
        .Where(file => file.IsUePackage && file.Vfs.Name.StartsWith("pakchunk824"))
        .ToDictionary(file => file.Path, file => file.Vfs.Name.Split('-')[0], StringComparer.OrdinalIgnoreCase);
    var instances = new Dictionary<string,JToken>();
    foreach(var file in files.Where(x => x.Key.Contains("/DragonD/MI_") || (native && (x.Key.EndsWith("/MI_EyeRefractive1.uasset") || x.Key.EndsWith("/MI_EyeBrow1.uasset")))))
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
foreach (var target in targets)
{
    if(native && target.Contains("CH_P_EVE_Head/")) continue;
    var path = $"SB/Content/Art/Character/PC/{target}.uasset";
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
            bones = native ? section.BoneMap.Select(i=>mesh.ReferenceSkeleton.FinalRefBoneInfo[i].Name.ToString()).ToArray() : null
        });
        File.WriteAllText(Path.Combine(local,$"sections-{id}.json"),JsonConvert.SerializeObject(sections));
        var indices = mesh.LODModels![0].Indices?.Buffer ?? throw new InvalidDataException(id + " has no indices");
        using (var stream = File.Create(Path.Combine(local, $"indices-{id}.bin")))
            stream.Write(System.Runtime.InteropServices.MemoryMarshal.AsBytes(indices.AsSpan()));
        var lod = mesh.LODModels![0].VertexBufferGPUSkin;
        var vertices = lod.bUseFullPrecisionUVs
            ? lod.VertsFloat.Select(v => v.Pos)
            : lod.VertsHalf.Select(v => v.Pos);
        if(native)
        {
            var uvs = lod.bUseFullPrecisionUVs
                ? lod.VertsFloat.Select(v => v.UVs[0])
                : lod.VertsHalf.Select(v => v.UVs[0]);
            using var sw = new BinaryWriter(File.Create(Path.Combine(local, $"uv-{id}.bin")));
            foreach(var uv in uvs) { sw.Write(uv.U); sw.Write(uv.V); }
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
}
