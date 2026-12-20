using static System.Math;

// Four original scale finishes, from blue-violet along the cheekbone to
// warm pearl at the tips. The width coordinate follows the curved edges.
static class Nacre
{
    public static void Draw(string folder)
    {
        Directory.CreateDirectory(folder);
        const int w=1024,h=512;
        (double u,double v,int k) Local(int x,int y) =>
            (Clamp(((x%256+.5)/256.0-.5)/.426,-1.0,1.0),Clamp(((y+.5)/h-.064)/.872,0,1),x/256);
        double Sq(double a)=>a*a;
        double Ridge(double u,double v)=>Exp(-Sq((Abs(u)-.918)/.056))+Exp(-Sq((v-.945)/.035));
        double Grain(double u,double v)=>Sin(22*u+13*v)*Cos(19*v-4*u)+.63*Sin(43*u-21*v);
        (double r,double g,double b)[] root=[(.147,.152,.404),(.218,.231,.475),(.327,.176,.459),(.403,.342,.437)];
        (double r,double g,double b)[] tip=[(.225,.79,.979),(.427,.629,.945),(.842,.527,.834),(.774,.708,.714)];
        Surfaces.Tga(Path.Combine(folder,"T_Nacre_A.tga"),w,h,(x,y)=>{
            var (u,v,k)=Local(x,y);
            double f=Clamp(.15+.91*v+.092*u+.105*Sin(3.5*u+6*v+.82*k),0,1);
            double r=Ridge(u,v);
            double shell=.017*Grain(u,v)+.244*r-.258*Pow(Abs(u),7)-.12*Pow(1-v,3)
                +.117*Exp(-Sq((u+.28-.32*v)/.175)-Sq((v-.73)/.175));
            var a=root[k];var b=tip[k];
            double wave=.092*Sin(3.7*u-5*v+.86*k);
            return (a.r+(b.r-a.r)*f+shell+wave,a.g+(b.g-a.g)*f+shell-.58*wave,a.b+(b.b-a.b)*f+shell,1);
        });
        Surfaces.Tga(Path.Combine(folder,"T_Nacre_M.tga"),w,h,(x,y)=>{
            var (u,v,k)=Local(x,y);
            return (.965,.272+.034*k-.066*Ridge(u,v)+.018*Grain(u,v),.211-.04*k,1);
        });
        double Height(double u,double v)=>
            .008*Ridge(u,v)+.00067*Grain(u,v)+.0022*Sin(10*u+7*v+.4*Sin(19*v));
        Surfaces.Tga(Path.Combine(folder,"T_Nacre_N.tga"),w,h,(x,y)=>{
            var (u,v,k)=Local(x,y);
            double nx=(Height(u-.01,v)-Height(u+.01,v))*38;
            double ny=(Height(u,v-.01)-Height(u,v+.01))*34;
            double inverse=1/Sqrt(1+nx*nx+ny*ny);
            return (.5+.5*inverse*nx,.5+.5*inverse*ny,.5+.5*inverse,1);
        });
        Surfaces.Tga(Path.Combine(folder,"T_Clear_M.tga"),8,8,(x,y)=>(0,0,0,1));
    }
}
