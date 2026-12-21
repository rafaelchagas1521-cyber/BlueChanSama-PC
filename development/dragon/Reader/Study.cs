using System.Numerics;
using static System.MathF;

// Local-only close-ups of the skin. Rasterize at the native UV coordinates,
// before the game's exposure, subsurface scattering, hair and makeup layers.
static class Study
{
    const int Output=480;
    public static void Compare(string work,Vector3[] rest,Vector3[] smile,Vector2[] uv,int[] faces,int[] brow,
                               string? outputDirectory=null)
    {
        var color=File.ReadAllBytes(Path.Combine(work,"surfaces/Tex_P_EVE_Head_A.tga"));
        int width=BitConverter.ToUInt16(color,12);
        if(width is not (2048 or 4096) || BitConverter.ToUInt16(color,14)!=width ||
           color.Length!=18+width*width*4)throw new InvalidDataException("Skin colour map");
        int stride=4*width;
        int density=width/2048;
        var normal=File.ReadAllBytes(Path.Combine(work,"surfaces/Tex_P_EVE_Head_N.tga"));
        var mask=File.ReadAllBytes(Path.Combine(work,"surfaces/T_Brow_O.tga"));
        var light=Vector3.Normalize(new Vector3(.28f,-.76f,.59f));
        var mild=rest.Zip(smile,(a,b)=>Vector3.Lerp(a,b,.52f)).ToArray();

        void Draw(string name,Vector3[] pose,float degrees,float size,float cx,float cy,float cz)
        {
            // Integrate four samples per pixel on wider views to reduce pore aliasing.
            int scale=size>=4.5f ? 2 : 1, Size=scale*Output;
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
                var duv=uv[b]-uv[a];var dvv=uv[c]-uv[a];
                float jac=duv.X*dvv.Y-duv.Y*dvv.X;
                if(Abs(jac)<1e-8f)continue;
                var tangent=((pose[b]-pose[a])*dvv.Y-(pose[c]-pose[a])*duv.Y)/jac;
                var bitangent=((pose[c]-pose[a])*duv.X-(pose[b]-pose[a])*dvv.X)/jac;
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
                    var across=Vector3.Normalize(tangent-n*Vector3.Dot(tangent,n));
                    var down=Vector3.Cross(n,across);
                    if(Vector3.Dot(down,bitangent)<0)down=-down;
                    int no=18+4*((int)(2*t.Y)*4096+(int)(2*t.X));
                    float dx=normal[no+2]/127.5f-1,dy=normal[no+1]/127.5f-1;
                    n=Vector3.Normalize(n*Sqrt(Max(0,1-dx*dx-dy*dy))+across*dx+down*dy);
                    float diffuse=Sqrt(.33f+.77f*Max(0,Vector3.Dot(n,light)));
                    float spec=22*Pow(Max(0,Vector3.Dot(n,halfway)),55);
                    float fx=t.X*density-.5f,fy=t.Y*density-.5f;
                    int offset=18+4*((int)fy*width+(int)fx);
                    fx-=(int)fx;fy-=(int)fy;
                    for(int lane=0;lane<3;lane++){
                        int j=offset+lane;
                        float rgb=(1-fy)*((1-fx)*color[j]+fx*color[j+4])+fy*((1-fx)*color[j+stride]+fx*color[j+stride+4]);
                        float tint=lane==2?1.02f:lane==1?.91f:.92f;
                        pixels[3*k+lane]=(byte)Math.Clamp(Round(rgb*diffuse*tint+spec),0,255);
                    }
                }
            }
            // Orthographic spot check of animated brow cards. Approximate
            // linear opacity here. The game supplies the real hair shader.
            if(name.StartsWith("sobrancelha")){
                for(int i=0;i<brow.Length;i+=3){
                    int a=brow[i],b=brow[i+1],c=brow[i+2];
                    var p=projected[a];var q=projected[b];var r=projected[c];
                    var lo=Vector3.Min(p,Vector3.Min(q,r));var hi=Vector3.Max(p,Vector3.Max(q,r));
                    var d=q-p;var e=r-p;
                    float det=d.X*e.Y-d.Y*e.X;
                    if(Abs(det)<1e-6)continue;
                    for(int y=Math.Max(0,(int)lo.Y);y<=hi.Y&&y<Size;y++)
                    for(int x=Math.Max(0,(int)lo.X);x<=hi.X&&x<Size;x++){
                        float sx=x+.5f-p.X,sy=y+.5f-p.Y;
                        float u=(sx*e.Y-sy*e.X)/det,v=(sy*d.X-sx*d.Y)/det,w=1-u-v;
                        int k=y*Size+x;
                        if(Min(w,Min(u,v))<0||p.Z+u*d.Z+v*e.Z<depth[k]-.008f)continue;
                        var t=(w*uv[a]+u*uv[b]+v*uv[c])*.25f;
                        float opacity=Pow(mask[18+4*((int)t.Y*512+(int)t.X)]/255f,2.2f);
                        for(int lane=0;lane<3;lane++){
                            int n=k*3+lane;
                            pixels[n]=(byte)Round(pixels[n]*(1-opacity)+(lane==1?19:28)*opacity);
                        }
                    }
                }
            }
            if(scale==2){
                var output=new byte[Output*Output*3];
                for(int y=0;y<Output;y++)
                for(int x=0;x<Output;x++)
                for(int lane=0;lane<3;lane++){
                    int j=6*(y*Size+x)+lane;
                    output[3*(y*Output+x)+lane]=(byte)((pixels[j]+pixels[j+3]+pixels[j+3*Size]+pixels[j+3*Size+3]+2)/4);
                }
                pixels=output;
            }
            using var file=new BinaryWriter(File.Create(Path.Combine(outputDirectory??work,"study-"+name+".bmp")));
            file.Write((ushort)0x4d42);file.Write(54+pixels.Length);file.Write(0);file.Write(54);
            file.Write(40);file.Write(Output);file.Write(-Output);file.Write((ushort)1);file.Write((ushort)24);
            file.Write(0);file.Write(pixels.Length);file.Write(new byte[16]);file.Write(pixels);
        }
        Draw("sobrancelha",rest,0,5.1f,3.16f,-8,160.8f);
        Draw("sobrancelha-sorriso",smile,0,5.1f,3.16f,-8,160.8f);
        Draw("frente",rest,0,3.98f,4.12f,-8,156.59f);
        Draw("angulo",rest,38,3.98f,4.12f,-8,156.59f);
        Draw("perfil",rest,76,3.98f,4.12f,-8,156.59f);
        Draw("leve",mild,0,3.98f,4.12f,-8,156.59f);
        Draw("sorriso",smile,0,3.98f,4.12f,-8,156.59f);
        Draw("sorriso-angulo",smile,38,3.98f,4.12f,-8,156.59f);
        Draw("batom",rest,0,5.8f,0,-10,155.08f);
        Draw("arco",rest,0,3.6f,0,-10,154.97f);
        Draw("arco-sorriso",smile,0,3.6f,0,-10,154.97f);
        Draw("boca-angulo",rest,45,6.2f,0,-10,155);
        Draw("batom-leve",mild,0,5.8f,0,-10,155.08f);
        Draw("batom-sorriso",smile,0,5.8f,0,-10,155.08f);
        Draw("contorno-sorriso",smile,0,11.3f,0,-10,154);
        Draw("contorno-leve",mild,0,11.3f,0,-10,154);
        Draw("contorno-angulo-sorriso",smile,40,11.3f,0,-9,154);
        Draw("contorno",rest,0,11.3f,0,-10,154);
        Draw("contorno-angulo",rest,40,11.3f,0,-9,154);
        Draw("contorno-perfil",rest,90,10,0,-9,154);
        light=Vector3.Normalize(new Vector3(-.77f,-.54f,.35f));
        Draw("relevo",rest,0,5.8f,0,-10,155.08f);
        Draw("relevo-sorriso",smile,0,5.8f,0,-10,155.08f);
    }
}
