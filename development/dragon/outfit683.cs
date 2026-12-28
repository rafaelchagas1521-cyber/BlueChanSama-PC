// Read just the shipped D outfits, including cooked GPU skinning weights.
using CUE4Parse.UE4.IO.Objects;
using Newtonsoft.Json;
using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Versions;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using CUE4Parse.MappingsProvider.Usmap;

string root=Path.GetFullPath(args[0]);
string version=args.Length==1?"Outfit683":args[1];
if (version is not ("Outfit683" or "Outfit684" or "Outfit689" or "Outfit690")) throw new ArgumentException(nameof(version));
string output=Path.Combine(root,"build",version);
string folder=Path.Combine(output,"Stage/WindowsNoEditor/SB/Content/Paks");
string mapping=Directory.GetFiles(Path.Combine(root,".local/Stellar-Blade-Modding-Guide"),
    "*.usmap",SearchOption.AllDirectories).Single();
using var provider=new DefaultFileProvider(folder,SearchOption.TopDirectoryOnly,
    new VersionContainer(EGame.GAME_UE4_26),StringComparer.OrdinalIgnoreCase);
provider.Initialize();
provider.Mount();
provider.MappingsContainer=new FileUsmapTypeMappingsProvider(mapping);
string[] paths=provider.Files.Values.OfType<FIoStoreEntry>()
    .Where(file=>file.IsUePackage && file.Vfs.Name.StartsWith("pakchunk8242-"))
    .Select(file=>file.Path).ToArray();
const string prefix="SB/Content/Art/Character/PC/CH_P_EVE_09/";
if(!paths.ToHashSet().SetEquals([prefix+"CH_P_EVE_09.uasset",prefix+"CH_P_EVE_09_NoHair.uasset"]))
    throw new InvalidDataException("Unexpected content in outfit archive: "+string.Join(", ",paths));
foreach(var path in paths) {
    var mesh=provider.LoadPackage(path).GetExports().OfType<USkeletalMesh>().Single();
    string id=mesh.Name;
    var lod=mesh.LODModels![0];
    var indices=lod.Indices!.Buffer!;
    var gpu=lod.VertexBufferGPUSkin;
    var s=mesh.ReferenceSkeleton;
    var physics=mesh.PhysicsAsset?.ToString();
    if(version is "Outfit684" or "Outfit689" or "Outfit690"){
        string expected=id.EndsWith("_NoHair")?"CH_P_EVE_09_NoHair_PhysicsAsset":"CH_P_EVE_09_Physics";
        if(physics==null||!physics.Contains("/"+expected+"."+expected))
            throw new InvalidDataException($"Physics mismatch: {id} --> {physics}");
        Console.WriteLine($"Physics: {id} --> {physics}");
    }
    var data=new {
        physics,
        path,
        skeleton=mesh.Skeleton?.ToString(),
        materials=mesh.SkeletalMaterials.Select(m=>m.MaterialInterface?.ToString()),
        bones=s.FinalRefBoneInfo.Select((b,i)=>new {
            name=b.Name.ToString(), parent=b.ParentIndex,
            pos=s.FinalRefBonePose[i].Translation, rot=s.FinalRefBonePose[i].Rotation,
            scale=s.FinalRefBonePose[i].Scale3D
        })
    };
    File.WriteAllText(Path.Combine(output,$"export-{id}.json"),JsonConvert.SerializeObject(data));
    var sections=lod.Sections.Select(q=>new {
        slot=q.MaterialIndex, triangles=q.NumTriangles, index=q.BaseIndex,
        first=q.BaseVertexIndex, vertices=q.NumVertices
    });
    File.WriteAllText(Path.Combine(output,$"sections-{id}.json"),JsonConvert.SerializeObject(sections));
    using(var stream=File.Create(Path.Combine(output,$"indices-{id}.bin")))
        stream.Write(System.Runtime.InteropServices.MemoryMarshal.AsBytes(indices.AsSpan()));
    using var coords=new BinaryWriter(File.Create(Path.Combine(output,$"positions-{id}.bin")));
    using var skin=new BinaryWriter(File.Create(Path.Combine(output,$"weights-{id}.bin")));
    int max=0,count=0;
    foreach(var q in lod.Sections.OrderBy(q=>q.BaseVertexIndex)){
        if(count!=q.BaseVertexIndex)throw new InvalidDataException("Section gap");
        for(int j=(int)q.BaseVertexIndex;j<q.BaseVertexIndex+q.NumVertices;j++){
            var pos=gpu.bUseFullPrecisionUVs?gpu.VertsFloat[j].Pos:gpu.VertsHalf[j].Pos;
            coords.Write(-pos.Y); coords.Write(-pos.X); coords.Write(pos.Z);
            var inf=(gpu.bUseFullPrecisionUVs?gpu.VertsFloat[j].Infs:gpu.VertsHalf[j].Infs)!;
            int total=0,n=0;
            for(int k=0;k<inf.BoneWeight.Length;k++){
                int w=inf.BoneWeight[k];
                if(w==0)continue;
                int bone=q.BoneMap[inf.BoneIndex[k]];
                if(bone>=s.FinalRefBoneInfo.Length)throw new InvalidDataException("Bone range");
                skin.Write(checked((byte)bone));skin.Write((byte)w);
                total+=w; n++;
            }
            if(total!=255||n>8)throw new InvalidDataException($"Unnormalized weights {total}, influences {n}");
            max=Math.Max(max,n);
            for(int k=n;k<8;k++)skin.Write((ushort)0);
            count++;
        }
    }
    Console.WriteLine($"{id} verified {count} cooked vertices, max {max} influences, sum 255");
}
