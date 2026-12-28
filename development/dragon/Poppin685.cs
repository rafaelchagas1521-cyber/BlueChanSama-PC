// Measure the local salon slots without exporting game geometry, graphs or textures.
// Source poses are sampled in memory in D's centimetre frame (see Reader/A2.cs).
using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Versions;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using CUE4Parse.MappingsProvider.Usmap;
using Newtonsoft.Json.Linq;
using Newtonsoft.Json;

string map = Directory.GetFiles(Path.Combine(args[0], ".local/Stellar-Blade-Modding-Guide"),"*.usmap", SearchOption.AllDirectories).Single();
using var files = new DefaultFileProvider(Path.Combine(args[1],"SB/Content/Paks"), SearchOption.TopDirectoryOnly,new VersionContainer(EGame.GAME_UE4_26), StringComparer.OrdinalIgnoreCase);
files.Initialize();
files.Mount();
files.MappingsContainer = new FileUsmapTypeMappingsProvider(map);

var report = new List<object>();
foreach (var id in new[] { "EVE_HR_Nikke_06", "EVE_HR_Nier_03" })
{
    bool poppin = id == "EVE_HR_Nikke_06";
    string slot = $"SB/Content/DLC_{(poppin ? 2 : 1)}/Art/Character/PC/00_HR/{id}/{id}";
    var pkg = files.LoadPackage(slot + ".uasset");
    var mesh = pkg.GetExports().OfType<USkeletalMesh>().Single();
    var bones = mesh.ReferenceSkeleton.FinalRefBoneInfo;
    var names = bones.Select(b => b.Name.ToString()).ToArray();
    var cloth = pkg.GetExports().Count(o => o.ExportType == "ClothingAssetCommon");
    if (mesh.Name != id || names.Length != (poppin ? 289 : 144) || cloth != (poppin ? 0 : 3))
        throw new InvalidDataException("Unexpected salon rig or clothing asset count: " + id);
    if (poppin && !(names.Contains("Ab_PonyTail_R_A01") && names.Contains("Ab_PonyTail_L_A01") &&
            mesh.SkeletalMaterials[0].MaterialInterface?.ToString().Contains("MI_EVE_HR_Nikke_06") == true))
        throw new InvalidDataException("Missing paired ponytails or fibre material.");

    var bp = files.LoadPackage(slot + "_AnimBP.uasset").GetExports()
        .Single(o => o.Name == "Default__" + id + "_AnimBP_C");
    var props = JToken.Parse(JsonConvert.SerializeObject(bp))["Properties"]!;
    var front = poppin ? "Ab-HairVF" : "Ab-Front-";
    var side = poppin ? "Ab_Hair_ex" : "Ab-Side-";
    bool IsFrontOrSide(string name) => name.StartsWith(front) || name.StartsWith(side);
    var controls = props.Children<JProperty>()
        .Where(p => p.Name.StartsWith("AnimGraphNode_KawaiiPhysics"))
        .Select(p => p.Value)
        .Where(n => (bool?)n["bEnabled"] == true && (double?)n["Alpha"] > 0)
        .Where(n => IsFrontOrSide(n["RootBone"]!["BoneName"]!.ToString()))
        .ToDictionary(n => n["RootBone"]!["BoneName"]!.ToString(), n => (double)n["Alpha"]!);
    var fringeCount = controls.Keys.Count(k => k.StartsWith(front));
    var sideCount = controls.Count - fringeCount;
    if (fringeCount != (poppin ? 5 : 4) || sideCount != (poppin ? 2 : 10) ||
        controls.Keys.Any(n => !names.Contains(n)))
        throw new InvalidDataException("Unexpected front or side controls: " + id);

    // Resolve by ancestry so a fork of a side chain also counts as driven.
    var root = new string?[names.Length];
    for (int k = 0; k < names.Length; k++)
        for (int i = k; i >= 0; i = bones[i].ParentIndex)
            if (controls.ContainsKey(names[i])) { root[k] = names[i]; break; }

    var lod = mesh.LODModels![0];
    var buf = lod.VertexBufferGPUSkin;
    var samples = new List<(string region, int band, double weight)>();
    foreach (var sec in lod.Sections)
    {
        // Poppin's other material is the head-mounted accessory.
        if (poppin && sec.MaterialIndex != 0) continue;
        for (int i = (int)sec.BaseVertexIndex; i < sec.BaseVertexIndex + sec.NumVertices; i++)
        {
            var inf = (buf.bUseFullPrecisionUVs ? buf.VertsFloat[i].Infs : buf.VertsHalf[i].Infs)!;
            var pos = buf.bUseFullPrecisionUVs ? buf.VertsFloat[i].Pos : buf.VertsHalf[i].Pos;
            double x = Math.Abs(.00013198*pos.X + pos.Y - .00001112*pos.Z - .0116213);
            double y = .99691938*pos.X - .00013242*pos.Y - .07845647*pos.Z - .0517605;
            double z = 151.76550 + .078457*pos.X + .996914746*pos.Z;
            bool bang = y < -7.5 && x < 5.2 && z >= 156;
            if (!bang && !(y < -3 && x >= 5.2 && x <= 10 && z >= 140)) continue;
            double w = 0;
            for (int j = 0; j < inf.BoneWeight.Length; j++)
            {
                if (inf.BoneWeight[j] == 0) continue;
                int b = sec.BoneMap[inf.BoneIndex[j]];
                if (root[b] is not null) w += inf.BoneWeight[j]/255.0;
            }
            samples.Add((bang ? "fringe" : "side", 2*(int)Math.Floor(z/2), w));
        }
    }

    var bands = samples.GroupBy(s => (s.region, s.band)).OrderBy(g => g.Key.region)
        .ThenByDescending(g => g.Key.band).Select(g => new {
            g.Key.region, bottomCm = g.Key.band, samples = g.Count(),
            meanDrivenWeight = Math.Round(g.Average(s => s.weight), 4)
        }).ToArray();
    if (!bands.Any(b => b.region == "fringe" && b.bottomCm == 160 && b.samples > 150) ||
        !bands.Any(b => b.region == "side" && b.bottomCm == 152 && b.samples > 100))
        throw new InvalidDataException("Insufficient front samples: " + id);
    var missing = names.Where(n => IsFrontOrSide(n) && n.EndsWith("01"))
        .Where(n => root[Array.IndexOf(names,n)] == null).ToArray();
    report.Add(new { id, bones = bones.Length, clothAssets = cloth, frontControls = fringeCount,
        sideControls = sideCount, nominalKawaiiAlpha = controls, withoutDirectOrInheritedControl = missing, bands });
    Console.WriteLine($"{id} | {bones.Length} bones, {cloth} cloth assets, KawaiiPhysics {fringeCount} front and {sideCount} side roots.");
    foreach (var b in bands.Where(b => b.bottomCm is 160 or 152))
        Console.WriteLine($"  {b.region} [{b.bottomCm}, {b.bottomCm+2}) cm: {b.samples} samples, mean driven weight {b.meanDrivenWeight:F3}");
}
var summary = new {
    method = "Direct and inherited KawaiiPhysics controls. Front fibre samples |x| < 5.2, y < -7.5 cm. " +
        "Side samples 5.2 <= |x| <= 10, y < -3 cm. Mean skin weights are unscaled by Alpha. " +
        "Defaults and bind poses only, not measured runtime displacement.",
    styles = report
};
File.WriteAllText(Path.Combine(args[0],"build/Poppin685/controls.json"), JsonConvert.SerializeObject(summary, Formatting.Indented));
