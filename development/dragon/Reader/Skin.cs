using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Assets.Exports.Animation;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using CUE4Parse.UE4.Assets.Exports.Texture;
using Newtonsoft.Json;
using System.Numerics;
using static System.Math;

// Project the original D drawing onto UV0. Only its coordinates and
// measurements leave this pass. No facial mesh or morph data is exported.
static partial class Skin
{
    const string Head="SB/Content/Art/Character/PC/CH_P_EVE_Head/";
    const int Pitch=143;
    public record struct Anchor(int A,int B,int C,float U,float V)
    {
        public Vector3 At(Vector3[] p) => p[A]*(1-U-V)+p[B]*U+p[C]*V;
        public Vector2 At(Vector2[] p) => p[A]*(1-U-V)+p[B]*U+p[C]*V;
    }
    public static void Build(DefaultFileProvider game,string work)
    {
        var points=JsonConvert.DeserializeObject<double[][]>(File.ReadAllText(Path.Combine(work,"contact.json")))!;
        if(points.Length!=38*Pitch)throw new InvalidDataException("Scale grid");
        Vector2[]? uv=null;
        foreach(string id in new[]{"CH_P_EVE_Face_Jali3","CH_P_EVE_Face_003"})
        {
            var mesh=game.LoadPackage(Head+id+".uasset").GetExports().OfType<USkeletalMesh>().Single();
            var mat=mesh.SkeletalMaterials[3].MaterialInterface!.ToString()!;
            if(!mat.Contains("MI_EVE_Head_V02") || !mesh.SkeletalMaterials[4].MaterialInterface!.ToString()!.Contains("MI_EyeRefractive1."))
                throw new InvalidDataException(id);
            var material=game.LoadPackage(mat.Split('\'')[1].Split('.')[0].Replace("/Game/","SB/Content/")+".uasset")
                .GetExports().Single(o=>o.GetType().Name=="UMaterialInstanceConstant");
            var textures=Newtonsoft.Json.Linq.JToken.Parse(JsonConvert.SerializeObject(material))["Properties"]!["TextureParameterValues"]!
                .ToDictionary(t=>t["ParameterInfo"]!["Name"]!.ToString(),t=>t["ParameterValue"]!["ObjectPath"]!.ToString());
            foreach(var (name,suffix) in new[]{("BaseColor","A"),("BaseNormal","N")})
                if(textures[name]!="/Game/Art/Character/PC/CH_P_EVE_Head/Textures/Tex_P_EVE_Head_"+suffix+".0")
                    throw new InvalidDataException("Unexpected head map "+name);
            var lod=mesh.LODModels![0];
            var vb=lod.VertexBufferGPUSkin;
            if(!vb.bUseFullPrecisionUVs)throw new InvalidDataException("UV precision");
            var xyz=vb.VertsFloat.Select(v=>new Vector3(-v.Pos.Y,-v.Pos.X,v.Pos.Z)).ToArray();
            var uv0=vb.VertsFloat.Select(v=>new Vector2(v.UVs[0].U,v.UVs[0].V)*2048).ToArray();
            var ii=lod.Indices!.Buffer!;
            var section=lod.Sections.Single(s=>s.MaterialIndex==3);
            var candidates=new List<(int a,int b,int c)>();
            for(int i=(int)section.BaseIndex;i<section.BaseIndex+3*section.NumTriangles;i+=3)
            {
                int a=(int)ii[i],b=(int)ii[i+1],c=(int)ii[i+2];
                if(new[]{a,b,c}.Any(j=>xyz[j].Y < -4 && Abs(xyz[j].X)>2.65 && xyz[j].Z>153.9 && xyz[j].Z<159))
                    candidates.Add((a,b,c));
            }
            Anchor Bind(double[] p)
            {
                float best=float.PositiveInfinity;
                Anchor hit=default;
                foreach(var (a,b,c) in candidates)
                {
                    var pa=xyz[a]; var e=xyz[b]-pa; var f=xyz[c]-pa;
                    double x=p[0]-pa.X,z=p[2]-pa.Z;
                    double det=e.X*f.Z-e.Z*f.X;
                    if(Abs(det)<1e-8)continue;
                    double u=(x*f.Z-z*f.X)/det,v=(z*e.X-x*e.Z)/det;
                    if(u<-.000001||v<-.000001||u+v>1.000001)continue;
                    var h=new Anchor(a,b,c,(float)u,(float)v);
                    var y=h.At(xyz).Y;
                    if(y<best){best=y;hit=h;}
                }
                if(!float.IsFinite(best)||Abs(best-p[1])>1.5)throw new InvalidDataException("Cheek projection");
                return hit;
            }
            var anchors=points.Select(Bind).ToArray();
            var mapped=anchors.Select(a=>a.At(uv0)).ToArray();
            if(mapped.Any(p=>Abs(p.X-1024)<265||Abs(p.X-1024)>610||p.Y<735||p.Y>1220))
                throw new InvalidDataException("Cheek bounds");
            if(uv!=null){
                var spread=uv.Zip(mapped,Vector2.Distance).Max();
                Console.WriteLine($"Variant UV spread at 5434 points {spread:F3} texels");
                if(spread>12)throw new InvalidDataException("Skin layout changed");
            }
            uv??=mapped;
            var morphs=mesh.MorphTargets!.Select(p=>p.Load<UMorphTarget>()!).ToArray();
            int count=0;
            double peak=0;
            var selected=new List<string>();
            var smile=(Vector3[])xyz.Clone();
            foreach(var morph in morphs)
            {
                if(morph.MorphLODModels is not {Length:>0})throw new InvalidDataException(morph.Name);
                var target=(Vector3[])xyz.Clone();
                float weight=morph.Name switch {"lipCorner_pull"=>.43f,"lipCorner_up"=>.38f,"squint"=>.26f,
                    "dimple"=>.18f,"jaw_open"=>.036f,_=>0};
                if(weight>0)selected.Add(morph.Name);
                foreach(var d in morph.MorphLODModels[0].Vertices)
                {
                    var delta=new Vector3(-d.PositionDelta.Y,-d.PositionDelta.X,d.PositionDelta.Z);
                    target[d.SourceIdx]+=delta;
                    if(weight>0)smile[d.SourceIdx]+=weight*delta;
                }
                double distance=0;
                foreach(var a in anchors){
                    var pos=a.At(target);
                    var move=Vector3.Distance(pos,a.At(xyz));
                    if(!float.IsFinite(move))throw new InvalidDataException(morph.Name);
                    distance=Max(distance,move);
                }
                peak=Max(distance,peak);
                if(distance>.001)count++;
            }
            Console.WriteLine($"{id} {morphs.Length} morphs, {count} move cheek points, peak {10*peak:F3} mm, smile: {string.Join(',',selected)}");
            if(morphs.Length!=(id.EndsWith("Jali3")?169:53)||count==0)throw new InvalidDataException("Face animation");
            if(id.EndsWith("Jali3"))
            {
                if(selected.Count<4)throw new InvalidDataException("Smile controls");
                var move=anchors.Select(a=>10*Vector3.Distance(a.At(smile),a.At(xyz))).ToArray();
                var rise=anchors.Select(a=>10*(a.At(xyz).Y-a.At(smile).Y)).ToArray();
                Console.WriteLine($"Smile: displacement {move.Min():F3}..{move.Max():F3} mm, mean outward {rise.Average():F3} mm");
                if(move.Max()<.2)throw new InvalidDataException("No cheek movement");
                var faceIndices=ii.Skip((int)section.BaseIndex)
                    .Take(3*(int)section.NumTriangles).Select(j=>(int)j).ToArray();
                CheckExpression(xyz,smile,uv0,faceIndices);
                Paint(game,work,uv);
                var eyebrow=lod.Sections.Single(s=>mesh.SkeletalMaterials[s.MaterialIndex]
                    .MaterialInterface!.ToString()!.Contains("MI_EyeBrow1."));
                var browIndices=ii.Skip((int)eyebrow.BaseIndex)
                    .Take(3*(int)eyebrow.NumTriangles).Select(j=>(int)j).ToArray();
                BrowMap(game,work,uv0,browIndices);
                Study.Compare(work,xyz,smile,uv0,faceIndices,browIndices);
                // A diagnostic render uses the same UV and triangles in both poses.
                var samples=anchors.Select((a,i)=>new{u=uv[i].X,v=uv[i].Y,
                    rest=a.At(xyz).ToArray3(),smile=a.At(smile).ToArray3()}).ToArray();
                File.WriteAllText(Path.Combine(work,"uv-fit.json"),JsonConvert.SerializeObject(samples));
            }
        }
    }
    static float[] ToArray3(this Vector3 p)=>[p.X,p.Y,p.Z];
    // Decode BC1 RGB565 and unsigned BC4 channels (R/G of a BC5 normal).
    static (int r,int g,int b) Rgb(ushort c)
    {
        int r=c>>11,g=c>>5&63,b=c&31;
        return (r*8+r/4,g*4+g/16,b*8+b/4);
    }
    static (int r,int g,int b) Color(byte[] map,int x,int y)
    {
        int off=(y/4*512+x/4)*8;
        ushort a=BitConverter.ToUInt16(map,off), b=BitConverter.ToUInt16(map,off+2);
        var p=Rgb(a);var q=Rgb(b);
        int i=(BitConverter.ToInt32(map,off+4)>>(2*((y%4)*4+x%4)))&3;
        if(i==0)return p;
        if(i==1)return q;
        if(a<=b)return i==2 ? ((p.r+q.r)/2,(p.g+q.g)/2,(p.b+q.b)/2) : (0,0,0);
        int t=i-1;
        return (((3-t)*p.r+t*q.r)/3,((3-t)*p.g+t*q.g)/3,((3-t)*p.b+t*q.b)/3);
    }
    static int Channel(byte[] map,int off,int x,int y)
    {
        int a=map[off], b=map[off+1];
        int i=(int)(BitConverter.ToUInt64(map,off)>>(16+3*((y%4)*4+x%4)))&7;
        if(i<2)return i==0?a:b;
        if(a<=b && i>=6)return i==6?0:255;
        int n=a>b?7:5;
        return ((n+1-i)*a+(i-1)*b)/n;
    }
    static void Paint(DefaultFileProvider game,string work,Vector2[] uv)
    {
        byte[] Read(string name,string format,int size,bool srgb)
        {
            var tex=game.LoadPackage(Head+"Textures/Tex_P_EVE_Head_"+name+".uasset").GetExports().OfType<UTexture2D>().Single();
            var mip=tex.GetFirstMip()!;
            if(tex.Format.ToString()!=format||tex.SRGB!=srgb||mip.SizeX!=size||mip.SizeY!=size)
                throw new InvalidDataException("Unrecognized source "+name);
            return mip.BulkData!.Data!;
        }
        var diffuse=Read("A","PF_DXT1",2048,true);
        var normal=Read("N","PF_BC5",4096,false);
        var field=Relief(uv);
        string Output(string suffix)=>Path.Combine(work,"surfaces","Tex_P_EVE_Head_"+suffix+".tga");
        Directory.CreateDirectory(Path.Combine(work,"surfaces"));
        int scales=0,lips=0,nose=0;
        Surfaces.Tga(Output("A"),2048,2048,(x,y)=>{
            var (red,green,blue)=Color(diffuse,x,y);
            double r=red,g=green,b=blue;
            double w=Abs(x+.5-1024);
            if(w>292&&w<535&&y>777&&y<1150){
                double sr=0,sg=0,sb=0,sa=0;
                for(int j=0;j<2;j++)for(int i=0;i<2;i++){
                    var l=field[(2*y-Y0+j)*W+2*x-X0+i];
                    sa+=l.Alpha;sr+=l.R*l.Alpha;sg+=l.G*l.Alpha;sb+=l.B*l.Alpha;
                }
                if(sa>0){
                    double pore=Clamp((red-204)*.38,-7,6);
                    r+=(sr+sa*(pore-r))/4;g+=(sg+sa*(pore-g))/4;b+=(sb+sa*(pore-b))/4;
                    scales++;
                }
            }
            double powder=BrowShade(w,y+.5);
            r-=46*powder;g-=38*powder;b-=23*powder;
            // A faint rose transition on the high cheek. Leave the eye
            // margins, scales, nose and lower face untouched.
            if(w>114 && w<292 && y>830 && y<1052){
                double flush=Bell((w-229)/69)*Bell((y-921+.18*(w-200))/58)
                            *Ease((w-114)/46)*Ease((292-w)/32)
                            *Ease((y-830)/36)*Ease((1052-y)/49);
                r+=2.5*flush;g-=4.6*flush;b-=1.1*flush;
            }
            if(w<193 && y>=1150 && y<1376){
                var (mask,bottom,light)=Lip(w,y+.5);
                double a=mask*(.87+.13*Ease((red-green-34)/40));
                // The base skin already contains red pigment at the corners.
                // Reduce its chroma locally while retaining the crease value.
                double outer=Ease((w-118)/36)*Ease((189-w)/26);
                double veil=outer*Bell((y-1253)/34.0)*Ease((red-green-48)/27.0);
                r-=9*veil;g+=6*veil;b+=5*veil;
                if(a>0){
                    double lum=(green-113)*.62+(red-190)*.39;
                    double inside=Ease((170-red)/46.0);
                    double accent=14*light+3*bottom;
                    r=Mix(r,140+8*bottom+lum+accent,a);
                    g=Mix(g,108+6*bottom+lum+accent-9*inside,a);
                    b=Mix(b,135+6*bottom+lum+1.16*accent-29*inside,a);
                    if(a>.5)lips++;
                }
            }
            if(w<516 && (y>1151 || w<253)){
                var (_,tone)=Form(w,y+.5);
                r+=tone;g+=tone;b+=tone;
                // Measure the tip separately from the new bridge and alar shading.
                if(w<80 && y>930 && y<1060 && Abs(tone)>.5)nose++;
            }
            return (r/255,g/255,b/255,1);
        });
        Console.WriteLine($"Tint coverage: scales {scales} lips {lips} nose {nose}");
        if(scales is <30000 or >105000||lips is <13000 or >50000||nose is <8000 or >20000)
            throw new InvalidDataException("Unexpected coverage");
        // DirectX tangent convention. Smooth height before differentiation to
        // avoid stepped highlights. Add only a small slope to the native normal.
        for(int j=0;j<H;j++){
            double y=(j+Y0+.5)/2;
            for(int i=0;i<W;i++){
                double x=Abs((i+X0+.5)/2-1024);
                if(x>=516 || (x>=253 && y<=1152))continue;
                field[j*W+i].Height=(float)Form(x,y).height;
            }
        }
        var tmp=new float[W*H];
        foreach(int step in new[]{1,W,1,W}){
            for(int n=2*W;n<field.Length-2*W;n++)
                tmp[n]=(field[n-2*step].Height+4*field[n-step].Height+6*field[n].Height+
                    4*field[n+step].Height+field[n+2*step].Height)/16;
            for(int n=0;n<field.Length;n++)field[n].Height=tmp[n];
        }
        Surfaces.Tga(Output("N"),4096,4096,(x,y)=>{
            int off=(y/4*1024+x/4)*16;
            double nx=Channel(normal,off,x,y)/127.5-1,ny=Channel(normal,off+8,x,y)/127.5-1;
            if(x>X0&&x<X0+W-1&&y>Y0&&y<Y0+H-1){
                int n=(y-Y0)*W+x-X0;
                nx+=.79*(tmp[n-1]-tmp[n+1]);
                ny+=.79*(tmp[n-W]-tmp[n+W]);
            }
            double nz=Sqrt(Max(0,1-nx*nx-ny*ny));
            return (.5+.5*nx,.5+.5*ny,.5+.5*nz,1);
        });
        Console.WriteLine("Integrated skin colour and relief generated");
    }
}
