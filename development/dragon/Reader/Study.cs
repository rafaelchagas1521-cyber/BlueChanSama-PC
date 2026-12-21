using System.Numerics;
using static System.MathF;

// Local-only close-ups of the skin. Rasterize at the native UV coordinates,
// before the game's exposure, subsurface scattering, hair and makeup layers.
static class Study
{
    const int Size=480;
    public static void Compare(string work,Vector3[] rest,Vector3[] smile,Vector2[] uv,int[] faces)
    {
        var color=File.ReadAllBytes(Path.Combine(work,"surfaces/Tex_P_EVE_Head_A.tga"));
        var normal=File.ReadAllBytes(Path.Combine(work,"surfaces/Tex_P_EVE_Head_N.tga"));
        var light=Vector3.Normalize(new Vector3(.28f,-.76f,.59f));
        var mild=rest.Zip(smile,(a,b)=>Vector3.Lerp(a,b,.52f)).ToArray();

        void Draw(string name,Vector3[] pose,float degrees,float size,float cx,float cy,float cz)
        {
            float angle=degrees*PI/180;
            var eye=new Vector3(Sin(angle),-Cos(angle),0);
            var right=new Vector3(Cos(angle),Sin(angle),0);
            var center=new Vector3(cx,cy,cz);
            var halfway=Vector3.Normalize(light+eye);
            var normals=new Vector3[pose.Length];
            var projected=pose.Select(p=>new Vector3(Size*(.5f+Vector3.Dot(p-center,right)/size),
                Size*(.5f-(p.Z-cz)/size),Vector3.Dot(p,eye))).ToArray();
            var pixels=new byte[Size*Size*3];
            var depth=Enumerable.Repeat(float.NegativeInfinity,Size*Size).ToArray();
            for(int i=0;i<pixels.Length;i+=3){pixels[i]=43;pixels[i+1]=29;pixels[i+2]=26;}
            for(int i=0;i<faces.Length;i+=3){
                int a=faces[i],b=faces[i+1],c=faces[i+2];
                var n=Vector3.Cross(pose[b]-pose[a],pose[c]-pose[a]);
                normals[a]+=n;normals[b]+=n;normals[c]+=n;
            }
            for(int j=0;j<normals.Length;j++)
                if(normals[j].LengthSquared()>1e-14)normals[j]=Vector3.Normalize(normals[j]);
            for(int i=0;i<faces.Length;i+=3){
                int a=faces[i],b=faces[i+1],c=faces[i+2];
                var pa=projected[a];var pb=projected[b];var pc=projected[c];
                var lo=Vector3.Min(pa,Vector3.Min(pb,pc));
                var hi=Vector3.Max(pa,Vector3.Max(pb,pc));
                if(hi.X<0||hi.Y<0||lo.X>=Size||lo.Y>=Size)continue;
                var d=pb-pa;var e=pc-pa;
                float det=d.X*e.Y-d.Y*e.X;
                if(Abs(det)<1e-6)continue;
                for(int y=Math.Max(0,(int)lo.Y);y<=hi.Y&&y<Size;y++)
                for(int x=Math.Max(0,(int)lo.X);x<=hi.X&&x<Size;x++){
                    float sx=x+.5f-pa.X,sy=y+.5f-pa.Y;
                    float u=(sx*e.Y-sy*e.X)/det,v=(sy*d.X-sx*d.Y)/det,w=1-u-v;
                    if(u<-.00001f||v<-.00001f||w<-.00001f)continue;
                    float z=pa.Z+u*d.Z+v*e.Z;
                    int k=y*Size+x;
                    if(z<=depth[k])continue;
                    depth[k]=z;
                    var t=w*uv[a]+u*uv[b]+v*uv[c];
                    if(t.X<1||t.Y<1||t.X>=2047||t.Y>=2047)continue;
                    var n=Vector3.Normalize(w*normals[a]+u*normals[b]+v*normals[c]);
                    if(Vector3.Dot(n,eye)<0)n=-n;
                    var across=Vector3.Normalize(Vector3.Cross(Vector3.UnitZ,n));
                    var down=Vector3.Cross(across,n);
                    int no=18+4*((int)(2*t.Y)*4096+(int)(2*t.X));
                    n=Vector3.Normalize(n+across*(normal[no+2]/127.5f-1)+down*(normal[no+1]/127.5f-1));
                    float diffuse=Sqrt(.33f+.77f*Max(0,Vector3.Dot(n,light)));
                    float spec=22*Pow(Max(0,Vector3.Dot(n,halfway)),55);
                    float fx=t.X-.5f,fy=t.Y-.5f;
                    int offset=18+4*((int)fy*2048+(int)fx);
                    fx-=(int)fx;fy-=(int)fy;
                    for(int lane=0;lane<3;lane++){
                        int j=offset+lane;
                        float rgb=(1-fy)*((1-fx)*color[j]+fx*color[j+4])+fy*((1-fx)*color[j+8192]+fx*color[j+8196]);
                        float tint=lane==2?1.02f:lane==1?.91f:.92f;
                        pixels[3*k+lane]=(byte)Math.Clamp(Round(rgb*diffuse*tint+spec),0,255);
                    }
                }
            }
            using var file=new BinaryWriter(File.Create(Path.Combine(work,"study-"+name+".bmp")));
            file.Write((ushort)0x4d42);file.Write(54+pixels.Length);file.Write(0);file.Write(54);
            file.Write(40);file.Write(Size);file.Write(-Size);file.Write((ushort)1);file.Write((ushort)24);
            file.Write(0);file.Write(pixels.Length);file.Write(new byte[16]);file.Write(pixels);
        }
        Draw("frente",rest,0,3.98f,4.12f,-8,156.59f);
        Draw("angulo",rest,38,3.98f,4.12f,-8,156.59f);
        Draw("perfil",rest,76,3.98f,4.12f,-8,156.59f);
        Draw("leve",mild,0,3.98f,4.12f,-8,156.59f);
        Draw("sorriso",smile,0,3.98f,4.12f,-8,156.59f);
        Draw("sorriso-angulo",smile,38,3.98f,4.12f,-8,156.59f);
        Draw("batom",rest,0,5.8f,0,-10,155.08f);
    }
}
