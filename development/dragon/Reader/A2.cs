using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;

// Inspect the installed YoRHa Type A No.2 hairstyle. The separate _Cloth
// mesh is in body space and must never be selected as the hair attachment.
static class A2
{
    public const string Id = "EVE_HR_Nier_03";
    const string Slot = "DLC_1/Art/Character/PC/00_HR/" + Id + "/";
    public const string PathName = "SB/Content/" + Slot + Id + ".uasset";
    const string Skeleton = "Skeleton'/Game/" + Slot + Id + "_Skeleton." + Id + "_Skeleton'";
    const string Material = "MaterialInstanceConstant'/Game/" + Slot + "Materials/MI_CH_EVE_HR_A2.MI_CH_EVE_HR_A2'";

    public static void CheckDriver(DefaultFileProvider game, string work)
    {
        var mesh = game.LoadPackage(PathName).GetExports().OfType<USkeletalMesh>().Single();
        var bones = mesh.ReferenceSkeleton.FinalRefBoneInfo;
        if (mesh.Name != Id || mesh.Skeleton?.ToString() != Skeleton ||
            bones.Length != 144 || bones[0].Name.ToString() != "Root" ||
            !mesh.SkeletalMaterials.Any(m => m.MaterialInterface?.ToString() == Material))
            throw new InvalidDataException("Expected the original DLC_1 A2 hair slot and its 144-bone skeleton.");

        var graph = game.LoadPackage("SB/Content/" + Slot + Id + "_AnimBP.uasset")
            .GetExports().Single(o => o.Name == "Default__" + Id + "_AnimBP_C");
        var props = JToken.Parse(JsonConvert.SerializeObject(graph))["Properties"]!;
        var drivers = props.Children<JProperty>()
            .Where(p => p.Name.StartsWith("AnimGraphNode_KawaiiPhysics"))
            .Select(p => p.Value["RootBone"]!["BoneName"]!.ToString()).ToArray();
        var chains = drivers.Where(n => n.StartsWith("Ab-Long-")).Order().ToArray();
        string[] expected = ["Bk-A", "Bk-B", "L-A", "L-B", "R-A", "R-B"];
        var names = bones.Select(b => b.Name.ToString()).ToArray();
        if (drivers.Distinct().Count() != 20 || drivers.Length != 20 ||
            drivers.Any(n => !names.Contains(n) || !n.EndsWith("-01")) ||
            !chains.ToHashSet().SetEquals(expected.Select(k => "Ab-Long-" + k + "-01")) ||
            chains.Any(n => !names.Contains(n[..^2] + "10")))
            throw new InvalidDataException("Unexpected A2 hair controls.");

        // These forks inherit motion from an existing chain, not a new
        // controller. Their local numbering restarts at 01 after the fork.
        string[] branches = ["Ab-Long-Bk-BB-01", "Ab-Long-R-BB-01"];
        var offsets = new Dictionary<string, int>();
        foreach (var branch in branches)
        {
            int index = Array.IndexOf(names, branch);
            int depth = branch == branches[0] ? 6 : 5;
            if (index < 0 || names[bones[index].ParentIndex] != branch[..^4] + $"-{depth:00}" ||
                !names.Contains(branch[..^2] + $"{10 - depth:00}"))
                throw new InvalidDataException("Unexpected A2 branch parent or length.");
            offsets[branch] = depth;
        }

        var lod = mesh.LODModels![0];
        var buf = lod.VertexBufferGPUSkin;
        var samples = new List<(int band, double lateral, double back, double w)>();
        var rear = new List<(int z, double x, double y, double mobile, double depth)>();
        var weighted = new List<(string chain, double x, double y, double w)>();
        foreach (var sec in lod.Sections)
        for (int i = (int)sec.BaseVertexIndex; i < sec.BaseVertexIndex + sec.NumVertices; i++)
        {
            var inf = (buf.bUseFullPrecisionUVs ? buf.VertsFloat[i].Infs : buf.VertsHalf[i].Infs)!;
            var pos = buf.bUseFullPrecisionUVs ? buf.VertsFloat[i].Pos : buf.VertsHalf[i].Pos;
            // Inverse of the project's hair socket, including the UE Y flip.
            double x = .00013198 * pos.X + pos.Y - .00001112 * pos.Z - .0116213;
            double y = .99691938 * pos.X - .00013242 * pos.Y - .07845647 * pos.Z - .0517605;
            int z = 2 * (int)Math.Round((151.76550 + .078457 * pos.X + .996914746 * pos.Z) / 2);
            double mobile = 0, depth = 0;
            for (int j = 0; j < inf.BoneWeight.Length; j++)
            {
                if (inf.BoneWeight[j] == 0) continue;
                var name = names[sec.BoneMap[inf.BoneIndex[j]]];
                if (!name.StartsWith("Ab-Long-")) continue;
                double w = inf.BoneWeight[j] / 255.0;
                var chain = name[..^2] + "01";
                mobile += w;
                depth += w * (int.Parse(name[^2..]) + offsets.GetValueOrDefault(chain));
                if (y >= 2 && z is >= 110 and <= 125) weighted.Add((chain, x, y, w));
            }
            samples.Add(((int)Math.Floor(pos.Z / 10) * 10, Math.Abs(pos.Y), pos.X, mobile));
            if (y >= 2) rear.Add((z, Math.Abs(x), y, mobile, depth));
        }
        static double Quantile(IEnumerable<double> values, double q)
        {
            var sorted = values.Order().ToArray();
            return sorted[(int)Math.Round(q * (sorted.Length - 1))];
        }
        var profile = samples.GroupBy(v => v.band).OrderByDescending(g => g.Key).Select(g => new {
            z = g.Key, influence = g.Average(v => v.w), lateral = g.Average(v => v.lateral), back = g.Average(v => v.back)
        }).ToArray();
        var fall = rear.GroupBy(v => v.z).OrderByDescending(g => g.Key).Select(g => new {
            z = g.Key, count = g.Count(), mobile = g.Average(v => v.mobile),
            joint = g.Sum(v => v.depth) / Math.Max(1e-6, g.Sum(v => v.mobile)),
            backMedian = Quantile(g.Select(v => v.y), .5),
            back = Quantile(g.Select(v => v.y), .9), lateral = Quantile(g.Select(v => v.x), .9)
        }).ToArray();
        var lanes = weighted.GroupBy(v => v.chain).Select(g => new {
            chain = g.Key, x = g.Sum(v => v.w * v.x) / g.Sum(v => v.w),
            y = g.Sum(v => v.w * v.y) / g.Sum(v => v.w)
        }).OrderBy(v => v.x).ToArray();
        if (lanes.Length != 8 || !fall.Any(row => row.z <= 110 && row.mobile > .98))
            throw new InvalidDataException("Missing A2 rear lengths or branch weights.");
        Console.WriteLine($"DLC_1 {Id}: {drivers.Length} controls, {chains.Length} long chains, {branches.Length} forks, rear ends near z={fall.Last().z} cm.");
        File.WriteAllText(Path.Combine(work, "rig.json"),
            JsonConvert.SerializeObject(new { drivers, chains, branches, profile, fall, lanes }));
    }
}
