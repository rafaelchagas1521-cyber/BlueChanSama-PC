using UnrealBuildTool;
public class DragonCloth : ModuleRules
{
    public DragonCloth(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage=PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new string[] {
            "Core", "CoreUObject", "Engine", "UnrealEd", "ClothingSystemRuntimeInterface",
            "ClothingSystemRuntimeCommon", "ClothingSystemRuntimeNv", "ClothingSystemEditorInterface"
        });
    }
}