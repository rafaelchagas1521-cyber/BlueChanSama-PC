using CUE4Parse.FileProvider;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;

static class Face
{
    const string Head = "SB/Content/Art/Character/PC/CH_P_EVE_Head/";
    public static void Fit(DefaultFileProvider game,string work)
    {
        var brow=game.LoadPackage(Head+"Materials/MI_EyeBrow1.uasset").GetExports()
            .Single(o=>o.GetType().Name=="UMaterialInstanceConstant");
        var props=JToken.Parse(JsonConvert.SerializeObject(brow))["Properties"]!;
        const string head="/Game/Art/Character/PC/CH_P_EVE_Head/";
        if(props["Parent"]!["ObjectPath"]!.ToString()!=head+"Materials/testmaterial_eyebrow.0" ||
           props["TextureParameterValues"]!.Single()!["ParameterValue"]!["ObjectPath"]!.ToString()!=head+"Textures/Tex_P_EVE_eyebrow_O.0" ||
           props["bHasStaticPermutationResource"]?.Value<bool>()==true)
            throw new InvalidDataException("Unexpected eyebrow shader or mask");
        Console.WriteLine("Original eyebrow mask and parent PASS");
        var eyes=new[]{"MI_EyeRefractive1","MI_EyeRefractive1_Cin"}.Select(id=>{
            var mi=game.LoadPackage(Head+"Materials/"+id+".uasset").GetExports()
                .Single(o=>o.GetType().Name=="UMaterialInstanceConstant");
            var p=JToken.Parse(JsonConvert.SerializeObject(mi))["Properties"]!;
            if(p["Parent"]!["ObjectName"]!.ToString()!="Material'M_EyeRefractive'" ||
               p["BasePropertyOverrides"]!["ShadingModel"]!.ToString()!="EMaterialShadingModel::MSM_Eye")
                throw new InvalidDataException(id+" has changed");
            return new[]{"Texture","Vector","Scalar"}.SelectMany(k=>p[k+"ParameterValues"]!)
                 .ToDictionary(t=>t["ParameterInfo"]!["Name"]!.ToString(),t=>t["ParameterValue"]!);
        }).ToArray();
        foreach(var name in new[]{"IrisColor","ScleraColor","NormalMap","Iris UV Radius","PupilScale",
                                  "Refraction On/Off","DepthScale","IrisRoughness","IrisBrightness","IrisHueShift","IrisHueTint"})
            if(!JToken.DeepEquals(eyes[0][name],eyes[1][name]))throw new InvalidDataException(name);
        Console.WriteLine("Same native iris, sclera, normals, pupil, refraction and radius in eye parent PASS");
        Skin.Build(game,work);
        Fibres.Build(game,work);
        Console.WriteLine($"Stock IrisBrightness {eyes[0]["IrisBrightness"]}");
    }
}
