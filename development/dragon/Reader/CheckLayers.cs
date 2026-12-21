using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Assets.Exports;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using CUE4Parse.UE4.IO.Objects;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;

// Read back the cooked data, including the real simulation topology.
// No game packages or stand-ins for the native dependencies belong in 8245.
static class CheckLayers
{
    const string A2Path = "/Game/DLC_1/Art/Character/PC/00_HR/" + A2.Id + "/";
    const string Driver = A2Path + A2.Id + "_AnimBP";
    const string Skeleton = A2Path + A2.Id + "_Skeleton";
    const string Material = A2Path + "Materials/MI_CH_EVE_HR_A2";
    const string Chunk = "pakchunk8245";

    static void Require(bool valid, string reason)
    {
        if (!valid) throw new InvalidDataException(reason);
    }

    static JToken Read(UObject obj, string property)
    {
        var tag = obj.Properties.SingleOrDefault(p => p.Name.ToString().Equals(property, StringComparison.OrdinalIgnoreCase))?.Tag
            ?? throw new InvalidDataException($"{obj.Name} missing {property}");
        return JToken.Parse(JsonConvert.SerializeObject(tag));
    }

    static void Reference(JToken? token, string type, string path, string suffix = "")
    {
        var key = $"{type}'{Path.GetFileName(path)}{suffix}'";
        Require((string?)token?["ObjectName"] == key &&
                ((string?)token?["ObjectPath"])?.StartsWith(path + ".", StringComparison.Ordinal) == true,
                $"Expected reference to {path} ({key}), found {token}");
    }

    static object Settings(JToken config, int layer, bool arms, bool hip, bool arc)
    {
        double Scalar(string name, double expected, double fallback = double.NaN)
        {
            var value = (double?)config.SelectToken(name) ?? fallback;
            Require(Math.Abs(value - expected) < .0001, $"{name}: expected {expected}, got {value}");
            return value;
        }
        double[] Vector(string name, double xy, double z) =>
            [Scalar(name + ".X", xy), Scalar(name + ".Y", xy), Scalar(name + ".Z", z)];
        var k = layer == 0 ? .5 : .4;
        var dz = .2 - .05 * layer;
        var d = .5 + .05 * layer;
        return new {
            damping = Vector("Damping", d, d),
            gravity = Scalar("GravityScale", .6 + .2 * layer, 1), // default is omitted on layer 2
            thickness = Scalar("CollisionThickness", arc && layer == 2 ? 1.43 : hip || layer == 0 || (arms && layer == 1) ? 1.2 : layer == 1 ? .8 : .5),
            solverHz = Scalar("SolverFrequency", arms && layer == 1 ? 90 : 60),
            stiffnessHz = Scalar("StiffnessFrequency", 150),
            shear = new[] { Scalar("ShearConstraint.Stiffness", .1),
                Scalar("ShearConstraint.StiffnessMultiplier", .1), Scalar("ShearConstraint.StretchLimit", .1) },
            linearDrag = Vector("LinearDrag", .1, .1), angularDrag = Vector("AngularDrag", .2, .1),
            linearInertia = Vector("LinearInertiaScale", k, dz), angularInertia = Vector("AngularInertiaScale", k + .2, dz)
        };
    }

    static void CheckWeights(UObject cloth, JToken physical, USkeletalMesh mesh)
    {
        var names = Read(cloth, "UsedBoneNames").Values<string>().ToArray();
        var indices = Read(cloth, "UsedBoneIndices").Values<int>().ToArray();
        var reference = mesh.ReferenceSkeleton.FinalRefBoneInfo;
        Require(names.Length > 1 && indices.Length == names.Length &&
            indices.Select((b, i) => b >= 0 && b < reference.Length && reference[b].Name.ToString() == names[i]).All(ok => ok),
            "Invalid clothing bone table");
        foreach (var row in physical["BoneData"]!)
        {
            int count = (int)row["NumInfluences"]!;
            Require(count is > 0 and <= 8, $"Invalid count of cloth weights {count}");
            double sum = 0;
            for (int j = 0; j < count; j++)
            {
                string suffix = j == 0 ? "" : $"[{j}]";
                int index = (int)row["BoneIndices" + suffix]!;
                double weight = (double)row["BoneWeights" + suffix]!;
                Require(index >= 0 && index < names.Length && weight > 0, "Invalid cloth weight or bone");
                sum += weight;
            }
            Require(Math.Abs(sum - 1) < .0001, $"Unnormalized cloth weights ({sum})");
        }
    }

    static object Topology(JToken mesh, FMeshToMeshVertData[] binding)
    {
        var points = (JArray)mesh["Vertices"]!;
        int n = points.Count;
        var indices = mesh["Indices"]!.Values<int>().ToArray();
        var map = mesh["WeightMaps"]!.Single(m => (int?)m["Key"] == 1);
        var reach = map["Value"]!["Values"]!.Values<double>().ToArray();
        var masses = mesh["InverseMasses"]!.Values<double>().ToArray();
        Require(n >= 3 && reach.Length == n && masses.Length == n && mesh["BoneData"]!.Count() == n,
            $"Particle count mismatch: {n} particles, {reach.Length} MaxDistance, {masses.Length} inverse masses");
        Require(indices.Length > 0 && indices.Length % 3 == 0 && indices.All(i => i >= 0 && i < n), "Invalid cloth triangle indices");
        Require(reach.All(d => double.IsFinite(d) && d >= 0), "Invalid MaxDistance");
        Require(binding.All(b => b.SourceMeshVertIndices.Take(3).All(i => i >= 0 && i < n)), "Invalid cloth remapping");
        var root = Enumerable.Range(0, n).ToArray();
        int Find(int i)
        {
            while (root[i] != i) { root[i] = root[root[i]]; i = root[i]; }
            return i;
        }
        for (int j = 0; j < indices.Length; j += 3)
        {
            int a = Find(indices[j]);
            root[Find(indices[j + 1])] = a;
            root[Find(indices[j + 2])] = a;
        }
        // Check the actual particle indices, not proximity or material order.
        var groups = Enumerable.Range(0, n).GroupBy(Find).Select(g => new {
            first = g.First(), count = g.Count(), pinned = g.Count(i => reach[i] == 0)
        }).ToArray();
        var bad = groups.Where(g => g.pinned < 2 || g.pinned == g.count).ToArray();
        Require(bad.Length == 0, $"{bad.Length}/{groups.Length} loose or fully pinned islands, examples {JsonConvert.SerializeObject(bad.Take(6))}");
        int pinned = reach.Count(d => d == 0);
        Require((int?)mesh["NumFixedVerts"] == pinned, $"Bad NumFixedVerts (expected {pinned}, found {mesh["NumFixedVerts"]})");
        Require(Enumerable.Range(0, n).All(i => double.IsFinite(masses[i]) &&
            (reach[i] == 0 ? masses[i] == 0 : masses[i] > 0)), "Inverse masses disagree with MaxDistance");
        return new {
            particles = n, triangles = indices.Length / 3, islands = groups.Length, pinned, moving = n - pinned,
            minPinnedPerIsland = groups.Min(g => g.pinned), minMovingPerIsland = groups.Min(g => g.count - g.pinned),
            maxDistanceCm = reach.Max(), avgDistanceCm = reach.Average()
        };
    }

    public static void Check(DefaultFileProvider provider, string work)
    {
        var layers = new List<object>();
        string stage = "packages";
        var output = Path.Combine(work, "layers.json");
        void Report(object data) => File.WriteAllText(output, JsonConvert.SerializeObject(data, Formatting.Indented));
        try
        {
            var files = provider.Files.Values.OfType<FIoStoreEntry>()
                .Where(f => f.IsUePackage && f.Vfs.Name.Split('-')[0] == Chunk)
                .Select(f => f.Path).Order().ToArray();
            Require(files.Contains(Noble.PathName), $"Missing {Noble.PathName} in {Chunk}");
            foreach (var path in files)
                Require(path == Noble.PathName || path.StartsWith("SB/Content/DragonD/"),
                    $"Unexpected package in {Chunk}: {path}");
            stage = "Noble mesh";
            var package = provider.LoadPackage(Noble.PathName);
            var exports = package.ExportsLazy;
            UObject Resolve(JToken token)
            {
                var path = (string?)token["ObjectPath"] ?? "";
                int index = -1;
                Require(path.StartsWith(package.Name + ".") && int.TryParse(path[(package.Name.Length + 1)..], out index)
                    && index >= 0 && index < exports.Length, $"Missing embedded object {path}");
                return exports[index].Value;
            }
            var mesh = exports.Select(e => e.Value).OfType<USkeletalMesh>().Single();
            Require(mesh.Name == Noble.Id && mesh.ReferenceSkeleton.FinalRefBoneInfo.Length == 144, "Not a 144-bone Noble mesh");
            Reference(Read(mesh, "Skeleton"), "Skeleton", Skeleton);
            Reference(Read(mesh, "PostProcessAnimBlueprint"), "AnimBlueprintGeneratedClass", Driver, "_C");
            var refs = Read(mesh, "MeshClothingAssets");
            var sections = mesh.LODModels![0].Sections;
            Require(refs.Count() == 3 && sections.Count(s => s.HasClothData) == 3,
                $"Expected three NvCloth assets/sections, got {refs.Count()}/{sections.Count(s => s.HasClothData)}");
            var seen = new HashSet<int>();
            for (int layer = 0; layer < 3; layer++)
            {
                string name = $"DLayer{layer}";
                stage = name + " material";
                string materialPath = $"SB/Content/DragonD/MI_{name}.uasset";
                Require(files.Contains(materialPath), $"Missing {materialPath} in {Chunk}");
                var material = provider.LoadPackage(materialPath).GetExports().Single(m => m.Name == $"MI_{name}");
                Reference(Read(material, "Parent"), "MaterialInstanceConstant", Material);
                var section = sections.Single(s => mesh.SkeletalMaterials[s.MaterialIndex].MaterialSlotName.ToString() == name);
                string expected = $"MaterialInstanceConstant'/Game/DragonD/MI_{name}.MI_{name}'";
                Require(mesh.SkeletalMaterials[section.MaterialIndex].MaterialInterface?.ToString() == expected, $"Incorrect material for {name}");
                stage = name + " binding";
                int index = section.CorrespondClothAssetIndex;
                Require(section.HasClothData && index is >= 0 and < 3 && seen.Add(index), $"Invalid cloth section index {index}");
                var binding = section.ClothMappingDataLODs![0];
                Require(binding.Length == section.NumVertices, $"Missing simulation mapping ({binding.Length}/{section.NumVertices})");
                var cloth = Resolve(refs[index]!);
                Require(cloth.ExportType == "ClothingAssetCommon", $"Unexpected asset {cloth.Name}");
                var guid = ((string?)Read(cloth, "AssetGuid"))?.Replace("-", "");
                Require(section.ClothingData.AssetGuid.ToString() == guid && section.ClothingData.AssetLodIndex == 0, "Cloth GUID or LOD mismatch");
                var config = Resolve(Read(cloth, "ClothConfigs").Single(c => (string?)c["Key"] == "ClothConfigNv")["Value"]!);
                Require(config.ExportType == "ClothConfigNv" && config.Outer?.Name == cloth.Name, $"Invalid config for {cloth.Name}");
                stage = name + " parameters";
                var settings = Settings(JToken.Parse(JsonConvert.SerializeObject(config))["Properties"]!, layer, Path.GetFileName(work) is "Flux684" or "Flux685" or "Flux686" or "Flux687" or "Flux688", Path.GetFileName(work) is "Flux685" or "Flux686" or "Flux687" or "Flux688", Path.GetFileName(work) is "Flux687" or "Flux688");
                stage = name + " topology";
                var lod = Read(cloth, "LodData").Single();
                var physical = lod["PhysicalMeshData"]!;
                var topology = Topology(physical, binding);
                CheckWeights(cloth, physical, mesh);
                bool? useParent = null;
                int? localBones = null;
                if (Path.GetFileName(work) is "Flux684" or "Flux685" or "Flux686" or "Flux687" or "Flux688")
                {
                    stage = name + " parent collisions";
                    useParent = (bool)Read(cloth, "bUseAttachParentCollisions");
                    var master = Read(cloth, "UsedMasterBoneIndices").Values<bool>().ToArray();
                    localBones = master.Length;
                    Require(useParent == true && master.Length == Read(cloth, "UsedBoneIndices").Count()
                        && master.All(x => !x), "Expected body collisions and hair-local bones");
                }
                layers.Add(new { name, materialPath, asset = cloth.Name, index, section.NumVertices,
                    settings, topology, useParent, localBones });
                Console.WriteLine($"{name} {JsonConvert.SerializeObject(topology)}");
            }
            Report(new { ok = true, slot = Noble.PathName, driver = Driver + "." + A2.Id + "_AnimBP_C", skeleton = Skeleton, parent = Material, files, layers });
        }
        catch (Exception error)
        {
            string reason = $"{stage}: {error.Message}";
            Report(new { ok = false, reason, layers });
            throw new InvalidDataException($"Noble NvCloth check failed at {reason}", error);
        }
    }
}
