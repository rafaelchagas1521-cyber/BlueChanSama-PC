#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "DragonClothLibrary.generated.h"

UCLASS()
class DRAGONCLOTH_API UDragonClothLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category="D")
    static bool BindLayers(USkeletalMesh* Mesh, UClass* Driver, bool bWaist = false, bool bArms = false, bool bHip = false, bool bDrape = false, bool bArc = false);
};
