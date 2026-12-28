using static System.Math;

// Local detail for the front of the ears in the two D hairstyles.
// Keep the seams neutral so the rear Porcelain shell can stay unchanged.
static class NobleEar
{
    const int Size = 1024;
    static double Ease(double x)
    {
        x = Clamp(x, 0, 1);
        return x*x*(3-2*x);
    }
    static double Bell(double x, double width) => Exp(-.5*(x/width)*(x/width));
    static double SRgb(double x) => 1.055*Pow(Clamp(x, .003131, 1), 1/2.4)-.055;

    // ears68.attach_ear emits 91 nonuniform V coordinates. Blender V is
    // root-to-tip. FBX/UE and the top-origin TGA use the opposite direction.
    // Interpolate the actual rows rather than evaluating relief at raw V.
    static double[] AxialCoordinates()
    {
        double[] knots = new double[91], rows = new double[Size];
        for (int i = 0; i <= 90; i++)
        {
            double t = i/90.0;
            knots[i] = t-.075*Bell(t-.34,.14)*Ease(t/.20);
            if (i > 0 && knots[i] <= knots[i-1])
                throw new InvalidDataException("Non-monotone ear UVs.");
        }
        int k = 0;
        for (int y = Size-1; y >= 0; y--)
        {
            double v = 1-(y+.5)/Size;
            while (k < 89 && knots[k+1] < v) k++;
            rows[y] = (k+(v-knots[k])/(knots[k+1]-knots[k]))/90;
        }
        return rows;
    }

    public static void Build(string work)
    {
        var folder = Path.Combine(work,"surfaces");
        Directory.CreateDirectory(folder);
        var rows = AxialCoordinates();
        var height = new double[Size*Size];
        var random = new Random(6805);
        var grain = new double[Size*Size];
        for (int i = 0; i < grain.Length; i++) grain[i] = random.NextDouble()-.5;
        const double r = .638, g = .342, b = .282;
        var neutral = (SRgb(r),SRgb(g),SRgb(b),1.0);
        Surfaces.Tga(Path.Combine(folder,"T_NobleAuricle_A.tga"),Size,Size,(x,y) =>
        {
            double u = (x+.5)/Size, t = rows[y];
            if (u >= .5 || t <= .045 || t >= .995) return neutral;
            int n = y*Size+x;
            double fade = Ease((t-.045)/.088)*Ease((.995-t)/.125)*Ease(Sin(Tau*u)/.38);
            double f = Cos(Tau*u), rim = .86-.145*Ease((t-.47)/.48);
            // Narrow accents lie on the crests of the larger sculpted
            // folds. Keep the shadow in the recess visible under direct sun.
            double roll = Bell(f-rim,.081), lower = Bell(f+.818,.082);
            double groove = Bell(f-rim+.277,.098);
            double bowl = Bell(t-.342,.137)*Bell(f+.061,.417);
            double canal = Bell(t-.241,.042)*Bell(f+.201,.102);
            double stem = Bell(t-(.425+.057*f-.123*f*f),.031)*Bell(f+.102,.378);
            double fork = Bell(f-(.189+.924*(t-.422)),.068)*Bell(t-.499,.118);
            double cross = Bell(f-(.188-1.05*(t-.263)),.072)*Bell(t-.299,.072);
            double tragus = Bell(t-.19,.024)*Bell(f+.026,.154);
            double lip = Bell(t-.313,.074)*Bell(f+.531,.079);
            double tip = Bell(t-.657,.135)*Bell(f-.006,.49);
            double crests = Min(1.25,stem+.82*fork+.83*cross+.76*tragus+.73*lip);
            double pore = .46*grain[n]+.135*(grain[n-1]+grain[n+1]+grain[n-Size]+grain[n+Size]);
            double light = 1+fade*(.151*roll+.079*lower+.187*crests
                -.119*groove-.204*bowl-.334*canal-.044*tip+.038*pore);
            double rose = fade*(.60*Bell(f-.026,.676)*Bell(t-.446,.474)+.28*bowl+.12*canal);
            height[n] = fade*(3.0*roll+1.55*lower+2.48*crests-1.57*groove
                -2.31*bowl-3.02*canal-.50*tip+.178*pore);
            return (SRgb(r*light),SRgb((g-.136*rose)*light),SRgb((b-.088*rose)*light),1.0);
        });
        // DirectX tangent space, as in Skin.Paint. Positive U is right,
        // positive texture V is down. Use negative height gradients in both
        // axes. Do not flip green again on import. BC5 stores linear R/G.
        Surfaces.Tga(Path.Combine(folder,"T_NobleAuricle_N.tga"),Size,Size,(x,y) =>
        {
            int n = y*Size+x;
            if (x==0 || x>=Size/2 || y==0 || y==Size-1) return (.5,.5,1,1);
            double nx = .5*(height[n-1]-height[n+1]);
            double ny = .5*(height[n-Size]-height[n+Size]);
            double nz = 1/Sqrt(1+nx*nx+ny*ny);
            return (.5+.5*nx*nz,.5+.5*ny*nz,.5+.5*nz,1);
        });
        Console.WriteLine("Noble ear: 1024 x 1024 sRGB colour and linear tangent normal.");
    }
}
