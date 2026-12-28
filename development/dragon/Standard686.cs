// Compare local salon hair behavior without exporting game geometry, graphs or textures.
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

// The installed v4 English catalogue adds a four-byte metadata field per
// text key. Check both boundaries and count before using the salon labels.
static Dictionary<string,string> SalonLabels(DefaultFileProvider files){
    using var r=files.CreateReader("SB/Content/Localization/Game/en/Game.locres");
    r.Position=16;
    if(r.Read<byte>()!=4)throw new InvalidDataException("Expected the installed locres v4 layout");
    long offset=r.Read<long>();
    int expected=r.Read<int>(), namespaces=r.Read<int>(), visited=0;
    var ids=new Dictionary<int,string>();
    for(int i=0;i<namespaces;i++){
        r.Position+=4;
        var ns=r.ReadFString();
        int n=r.Read<int>();
        for(int j=0;j<n;j++){
            r.Position+=4;
            var key=r.ReadFString();
            r.Position+=4;
            int index=r.Read<int>();
            r.Position+=4;
            visited++;
            if(ns=="ItemStringTable" && (key is "Item_Hair_Nikke_03_Name" or "Item_Hair_Nier_003_Name" or "Item_Hair_Nikke_02_Name"))
                ids.Add(index,key);
        }
    }
    if(r.Position!=offset||visited!=expected||ids.Count!=3)throw new InvalidDataException("Salon labels not resolved");
    var labels=new Dictionary<string,string>();
    int strings=r.Read<int>();
    for(int i=0;i<strings;i++){
        string value=r.ReadFString();
        r.Position+=4;
        if(ids.TryGetValue(i,out var key))labels.Add(key,value);
    }
    if(r.Position!=r.Length||labels.Count!=3)throw new InvalidDataException("Incomplete game catalogue");
    return labels;
}

JToken Table(string name){
    var data=files.LoadPackage("SB/Content/Local/Data/"+name+".uasset").GetExports().Single(o=>o.ExportType=="DataTable");
    return JToken.Parse(JsonConvert.SerializeObject(data))["Rows"]!;
}
var labels=SalonLabels(files);
var shop=Table("ShopItemTable");
var items=Table("ItemTable");
var equipment=Table("EquipmentTable");

static double Round(double v)=> Math.Round(v,3);
static double Q(IEnumerable<double> a,double p){
    double[] x=a.Order().ToArray();
    return Round(x[(int)Math.Round(p*(x.Length-1))]);
}
static (double x,double y,double z) Cm(double x,double y,double z)=>
    (.00013198*x+y-.00001112*z-.0116213,.99691938*x-.00013242*y-.07845647*z-.0517605,
         151.76550+.078457*x+.996914746*z);

var report=new List<object>();
foreach(var stage in new[]{"Standard","A2","685","686"}){
    string id=stage=="Standard"?"EVE_HR_Nikke_03":stage=="A2"?"EVE_HR_Nier_03":"EVE_HR_Nikke_02";
    bool custom=id.EndsWith("Nikke_02");
    bool standard=id.EndsWith("Nikke_03");
    string slot=$"SB/Content/DLC_{(id.Contains("Nikke")?2:1)}/Art/Character/PC/00_HR/{id}/{id}";
    string bp=custom?"SB/Content/DLC_1/Art/Character/PC/00_HR/EVE_HR_Nier_03/EVE_HR_Nier_03_AnimBP":slot+"_AnimBP";
    string dir=Path.Combine(args[0],$"build/Flux{stage}/Stage/WindowsNoEditor/SB/Content/Paks");
    if(stage=="686"&&!Directory.Exists(dir))continue;
    using var local=custom?new DefaultFileProvider(dir,SearchOption.TopDirectoryOnly,new VersionContainer(EGame.GAME_UE4_26),StringComparer.OrdinalIgnoreCase):null;
    if(local!=null){
        local.Initialize();
        local.Mount();
        local.MappingsContainer=files.MappingsContainer;
    }
    var pkg=(local??files).LoadPackage(slot+".uasset");
    var mesh=pkg.GetExports().OfType<USkeletalMesh>().Single();
    string alias=custom?"Hair_Nikke_02":standard?"Hair_Nikke_03":"Hair_Nier_003";
    string sku=$"HairSalon_{alias}_x1_Buy";
    string key=(string)items[alias]!["Name"]!;
    string part=(string)items[alias]!["EquipmentAlias"]!;
    string style=labels[key];
    string path=slot.Replace("SB/Content/","/Game/");
    if ((string?)shop[sku]?["ItemAlias"]!=alias ||
        style!=(custom?"Noble Elegance":standard?"Standard Long":"YoRHa Type A No.2 Style") ||
        (string?)equipment[part]?["MountingResourcePath"]! != $"SkeletalMesh'{path}.{id}'" ||
        (!custom && (string?)equipment[part]?["AnimAssetPath"]! != $"{path}_AnimBP.{id}_AnimBP_C"))
        throw new InvalidDataException($"Salon mapping mismatch: {alias}");
    if(custom){
        var driver=JToken.Parse(JsonConvert.SerializeObject(mesh.Properties.Single(p=>p.Name.ToString()=="PostProcessAnimBlueprint").Tag));
        if(((string?)driver["ObjectPath"])?.StartsWith(bp.Replace("SB/Content/","/Game/")+".")!=true||
            (string?)driver["ObjectName"]! != $"AnimBlueprintGeneratedClass'{Path.GetFileName(bp)}_C'")
            throw new InvalidDataException($"Expected the D {stage} post process to reference the YoRHa graph");
    }
    var bones=mesh.ReferenceSkeleton.FinalRefBoneInfo;
    var graph=files.LoadPackage(bp+".uasset").GetExports().Single(o=>o.Name=="Default__"+Path.GetFileName(bp)+"_C");
    var props=JToken.Parse(JsonConvert.SerializeObject(graph))["Properties"]!;
    var active=props.Children<JProperty>().Where(p=>p.Name.StartsWith("AnimGraphNode_KawaiiPhysics"))
        .Select(p=>p.Value).Where(n=>(bool?)n["bEnabled"]==true&&(double?)n["Alpha"]>0).ToArray();
    var longControls=active.Where(n=>n["RootBone"]!["BoneName"]!.ToString().StartsWith("Ab-Long-")).ToArray();
    var sourceNames=bones.Select(b=>b.Name.ToString()).ToArray();
    var cloths=pkg.GetExports().Where(o=>o.ExportType=="ClothingAssetCommon").ToArray();
    var lod=mesh.LODModels![0];
    var buf=lod.VertexBufferGPUSkin;
    var rooted=new List<(int band,double x,double y,double z,double mobile,double fixedWeight)>();
    foreach(var sec in lod.Sections){
        for(int i=(int)sec.BaseVertexIndex;i<sec.BaseVertexIndex+sec.NumVertices;i++){
            var pos=buf.bUseFullPrecisionUVs?buf.VertsFloat[i].Pos:buf.VertsHalf[i].Pos;
            var (x,y,z)=Cm(pos.X,pos.Y,pos.Z);
            if(y<2||z>155)continue;
            var inf=(buf.bUseFullPrecisionUVs?buf.VertsFloat[i].Infs:buf.VertsHalf[i].Infs)!;
            double mobile=0,fixedWeight=0;
            for(int j=0;j<inf.BoneWeight.Length;j++){
                if(inf.BoneWeight[j]==0)continue;
                string name=sourceNames[sec.BoneMap[inf.BoneIndex[j]]];
                double w=inf.BoneWeight[j]/255.0;
                if(name.StartsWith("Ab-Long-"))mobile+=w;
                if(name=="Root")fixedWeight+=w;
            }
            if(mobile>0)rooted.Add((5*(int)Math.Round(z/5),Math.Abs(x),y,z,mobile,fixedWeight));
        }
    }
    var bands=rooted.GroupBy(v=>v.band).OrderByDescending(g=>g.Key).Select(g=>new{
        height=g.Key,count=g.Count(),backMedian=Q(g.Select(v=>v.y),.5),width90=2*Q(g.Select(v=>v.x),.90),
        longWeight=Round(g.Average(v=>v.mobile)),rootWeight=Round(g.Average(v=>v.fixedWeight))
    }).ToArray();
    Console.WriteLine($"{stage} {id} min {rooted.Min(v=>v.z):F1}, bones {bones.Length}, active {active.Length}, long {longControls.Length}, cloth {cloths.Length}");

    var controls=longControls.GroupBy(k=>new {
        start=k["RootBone"]!["BoneName"]!.ToString()[^2..],
        target=(int)k["TargetFramerate"]!, force=(bool)k["OverrideTargetFramerate"]!,
        dummy=(double)k["DummyBoneLength"]!, exclusions=k["ExcludeBones"]!.Count(),
        rotationTeleportThreshold=(double)k["TeleportRotationThreshold"]!,
        wind=(bool)k["bEnableWind"]!, windScale=(double)k["WindScale"]!, gravityZ=(double)k["Gravity"]!["Z"]!,
        worldCollision=(bool)k["bAllowWorldCollision"]!,
        damping=(double)k["PhysicsSettings"]!["Damping"]!,
        locationDamping=(double)k["PhysicsSettings"]!["WorldDampingLocation"]!,
        rotationDamping=(double)k["PhysicsSettings"]!["WorldDampingRotation"]!,
        stiffness=(double)k["PhysicsSettings"]!["Stiffness"]!,
        radius=(double)k["PhysicsSettings"]!["Radius"]!, limitAngle=(double)k["PhysicsSettings"]!["LimitAngle"]!
    }).Select(g=>new{
        settings=g.Key, count=g.Count(),
        localCapsuleRange=new[]{g.Min(k=>k["CapsuleLimits"]!.Count()),g.Max(k=>k["CapsuleLimits"]!.Count())},
        masterCapsuleRange=new[]{g.Min(k=>k["MasterMeshCapsuleLimits"]!.Count()),g.Max(k=>k["MasterMeshCapsuleLimits"]!.Count())}
    }).ToArray();
    var layers=new List<object>();
    foreach(var cloth in cloths){
        var pm=JToken.Parse(JsonConvert.SerializeObject(cloth.Properties.Single(p=>p.Name.ToString().Equals("LodData",StringComparison.OrdinalIgnoreCase)).Tag))[0]!["PhysicalMeshData"]!;
        var weights=pm["WeightMaps"]!.ToDictionary(m=>(int)m["Key"]!,m=>m["Value"]!["Values"]!.Select(v=>(double)v!).ToArray());
        var reach=weights[1];
        var radii=weights[3];
        var stops=Enumerable.Range(0,radii.Length).Where(i=>radii[i]>.001).ToArray();
        var boneNames=JToken.Parse(JsonConvert.SerializeObject(cloth.Properties.Single(p=>p.Name.ToString()=="UsedBoneNames").Tag)).Select(t=>t.ToString()).ToArray();
        var simRows=pm["BoneData"]!;
        var particles=pm["Vertices"]!.Select((point,index)=>{
            int band=5*(int)Math.Round(Cm((double)point["X"]!,(double)point["Y"]!,(double)point["Z"]!).z/5);
            var row=simRows[index]!;
            double mobile=0,root=0;
            for(int j=0;j<(int)row["NumInfluences"]!;j++){
                string suffix=j==0?"":$"[{j}]";
                string name=boneNames[(int)row["BoneIndices"+suffix]!];
                double w=(double)row["BoneWeights"+suffix]!;
                if(name.StartsWith("Ab-Long-"))mobile+=w;
                if(name=="Root")root+=w;
            }
            return (band,mobile,root,reach:reach[index]);
        }).GroupBy(v=>v.band).OrderByDescending(g=>g.Key).Select(g=>new{
            height=g.Key,count=g.Count(),longWeight=Round(g.Average(v=>v.mobile)),
            rootWeight=Round(g.Average(v=>v.root)),meanMaxDistance=Round(g.Average(v=>v.reach))
        }).ToArray();
        var cfg=pkg.GetExports().Single(o=>o.ExportType=="ClothConfigNv"&&o.Outer!.Name==cloth.Name);
        var config=JToken.Parse(JsonConvert.SerializeObject(cfg))["Properties"]!;
        layers.Add(new{
            id=cloth.Name, simulationBands=particles, particles=reach.Length, mobile=reach.Count(r=>r>.001),
            maxDistance=Round(reach.Max()), medianMaxDistance=Q(reach,.5), activeBackstops=stops.Length,
            maxBackstopRadius=Round(radii.DefaultIfEmpty(0).Max()),
            medianGap=stops.Length>0?Q(stops.Select(i=>weights[2][i]-radii[i]),.5):(double?)null,
            solverHz=(double?)config["SolverFrequency"], stiffnessHz=(double?)config["StiffnessFrequency"],
            gravityScale=(double?)config["GravityScale"]??1, collisionThickness=(double?)config["CollisionThickness"],
            damping=config["Damping"], linearDrag=config["LinearDrag"], angularDrag=config["AngularDrag"],
            linearInertia=config["LinearInertiaScale"], angularInertia=config["AngularInertiaScale"]
        });
    }
    report.Add(new{
        name=custom?$"D {stage}":style, salon=new{style,key,sku,alias,part,id}, driver=Path.GetFileName(bp),
        bones=bones.Length, activeKawaii=active.Length, longKawaii=longControls.Length, controls, layers,
        lowestPoint=Round(rooted.Min(v=>v.z)), bands
    });
}
string output=Path.Combine(args[0],"build/Standard686/comparison.json");
File.WriteAllText(output,JsonConvert.SerializeObject(new{
    method="Local metadata and aggregate LOD0 bind pose in D centimetres. Back vertices with positive Ab-Long weight, Y >= 2, Z <= 155. Bands rounded to 5 cm. Width90 = 2 x P90 of absolute X. Kawaii nodes enabled with positive alpha. Base settings only, not runtime motion. Omitted NvCloth gravity defaults to 1.",
    styles=report
},Formatting.Indented));
Console.WriteLine(output);
