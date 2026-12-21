using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using System.Numerics;
using Newtonsoft.Json;
using static System.Math;

// Sample the outer contour on a 2.5 mm grid for local ray tests only.
// No face geometry or maps are added to any attachment.
static class Scalp
{
    public static void Measure(DefaultFileProvider files, string work)
    {
        foreach (var id in new[] { "CH_P_EVE_Face_Jali3", "CH_P_EVE_Face_003" })
        {
            var mesh = files.LoadPackage($"SB/Content/Art/Character/PC/CH_P_EVE_Head/{id}.uasset")
                .GetExports().OfType<USkeletalMesh>().Single();
            var lod = mesh.LODModels![0];
            var xyz = lod.VertexBufferGPUSkin.VertsFloat.Select(v =>
                new Vector3(-v.Pos.Y, -v.Pos.X, v.Pos.Z)).ToArray();
            var sec = lod.Sections.Single(s => s.MaterialIndex == 3);
            var ii = lod.Indices!.Buffer!;
            var samples = new List<double[]>();
            foreach (int side in new[] {-1,1})
            for (float z = 155; z <= 165; z += .25f)
            for (float y = -4; y <= 6.25; y += .25f)
            {
                if (y < 1 && (y > -2.25 || z < 158 || z > 164)) continue;
                double best = 0;
                for (int k = (int)sec.BaseIndex; k < sec.BaseIndex + 3*sec.NumTriangles; k += 3)
                {
                    var a = xyz[ii[k]]; var b = xyz[ii[k+1]]; var c = xyz[ii[k+2]];
                    if (z < Min(a.Z,Min(b.Z,c.Z)) || z > Max(a.Z,Max(b.Z,c.Z)) ||
                        y < Min(a.Y,Min(b.Y,c.Y)) || y > Max(a.Y,Max(b.Y,c.Y))) continue;
                    var u = b-a; var v = c-a;
                    var det = u.Y*v.Z-u.Z*v.Y;
                    if (Abs(det) < 1e-7) continue;
                    var p = ((y-a.Y)*v.Z-(z-a.Z)*v.Y)/det;
                    var q = (u.Y*(z-a.Z)-u.Z*(y-a.Y))/det;
                    if (p >= 0 && q >= 0 && p+q <= 1)
                        best = Max(best, side*(a.X+p*u.X+q*v.X));
                }
                if (best > .5) samples.Add([side*Round(best,2), y, z]);
            }
            if (samples.Count < 1800) throw new InvalidDataException("Incomplete scalp samples " + id);
            File.WriteAllText(Path.Combine(work,id+"-widths.json"), JsonConvert.SerializeObject(samples));
        }
    }
}
