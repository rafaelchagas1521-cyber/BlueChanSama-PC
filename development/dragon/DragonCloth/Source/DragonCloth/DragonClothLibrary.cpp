#include "DragonClothLibrary.h"
#include "Modules/ModuleManager.h"
#include "Engine/SkeletalMesh.h"
#include "SkeletalMeshTypes.h"
#include "Animation/AnimInstance.h"
#include "ClothingSystemEditorInterfaceModule.h"
#include "ClothingAssetFactoryInterface.h"
#include "ClothingAsset.h"
#include "ClothConfigNv.h"
#include "Rendering/SkeletalMeshModel.h"
#include "Rendering/SkeletalMeshLODModel.h"
IMPLEMENT_MODULE(FDefaultModuleImpl, DragonCloth)
bool UDragonClothLibrary::BindLayers(USkeletalMesh* Mesh, UClass* Driver, bool bWaist, bool bArms, bool bHip, bool bDrape, bool bArc)
{
    if (!Mesh || !Driver || !Driver->IsChildOf(UAnimInstance::StaticClass())) { UE_LOG(LogTemp, Error, TEXT("D_FLOW aborted at line %d"),__LINE__); return false; }
    if (Mesh->GetName()!=TEXT("EVE_HR_Nikke_02") || Mesh->MeshClothingAssets.Num()) { UE_LOG(LogTemp, Error, TEXT("D_FLOW aborted at line %d"),__LINE__); return false; }
    auto& Module=FModuleManager::LoadModuleChecked<FClothingSystemEditorInterfaceModule>(TEXT("ClothingSystemEditorInterface"));
    UClothingAssetFactoryBase* Factory=Module.GetClothingAssetFactory();
    if (!Factory) { UE_LOG(LogTemp, Error, TEXT("D_FLOW aborted at line %d"),__LINE__); return false; }
    // Keep Persona from rebuilding the LOD until its source section
    // records contain the same clothing references as the render data.
    FScopedSkeletalMeshPostEditChange Scope(Mesh);
    Mesh->Modify();
    Mesh->PostProcessAnimBlueprint=Driver;
    // Release the ends progressively. Reduce the inner envelope where
    // D's tail and the back of her skirt are closer than on the short cut.
    const float Reach[3][11]={
        {0,0,.08f,.35f,1.47f,3.7f,6.8f,10.8f,16.2f,23.4f,31.7f},
        {0,0,.07f,.26f,.83f,2.1f,4.2f,7.6f,12.8f,19.3f,26.f},
        {0,0,.01f,.68f,2.5f,5.2f,7.1f,9.f,12.f,15.f,18.f}
    };
    // Waist cut. Measure the leash in real cm below the crown. The
    // distances are relative to an already animated strand, so a second
    // cap based on rest-space depth would lock it to the upwards swing.
    const float Drop[3][15]={
        {0,0,.01f,.01f,.10f,.36f,1.5f,3.79f,6.95f,10.96f,16.6f,23.87f,32.03f,40.f,44.18f},
        {0,0,0,.01f,.09f,.28f,.8f,2.01f,4.3f,7.67f,13.09f,20.28f,29.02f,37.31f,39.66f},
        {0,0,0,0,.01f,.89f,3.75f,7.35f,11.34f,15.73f,21.37f,26.15f,30.57f,33.12f,33.12f}
    };
    for (int32 L=0;L<3;++L)
    {
        FString Slot=FString::Printf(TEXT("DLayer%d"),L);
        FSkeletalMeshLODModel& Lod=Mesh->GetImportedModel()->LODModels[0];
        int32 Index=INDEX_NONE;
        for(int32 S=0; S<Lod.Sections.Num(); ++S)
        {
            const auto& M=Mesh->Materials[Lod.Sections[S].MaterialIndex];
            if (M.MaterialSlotName.ToString()==Slot)
            {
                if (Index!=INDEX_NONE) { UE_LOG(LogTemp, Error, TEXT("D_FLOW aborted at line %d"),__LINE__); return false; }
                Index=S;
            }
        }
        if (Index==INDEX_NONE) { UE_LOG(LogTemp, Error, TEXT("D_FLOW aborted at line %d"),__LINE__); return false; }
        FSkeletalMeshClothBuildParams Params;
        Params.LodIndex=0;
        Params.SourceSection=Index;
        Params.AssetName=TEXT("DFlow_")+Slot;
        Params.bRemoveFromMesh=false;
        auto* Cloth=Cast<UClothingAssetCommon>(Factory->CreateFromSkeletalMesh(Mesh,Params));
        if (!Cloth || Cloth->LodData.Num()!=1) { UE_LOG(LogTemp, Error, TEXT("D_FLOW aborted at line %d"),__LINE__); return false; }
        Mesh->AddClothingAsset(Cloth);
        auto* C=Cloth->GetClothConfig<UClothConfigNv>();
        if (!C) { UE_LOG(LogTemp, Error, TEXT("D_FLOW aborted at line %d"),__LINE__); return false; }
        C->Damping=FVector(.5f+.05f*L);
        C->GravityScale=.6f+.2f*L;
        // Swept elbow tests also check the space between the particles.
        // Give the middle layer the same clearance as the outer strands.
        C->CollisionThickness=(bHip || L==0 || (bArms && L==1))?1.2f:(L==1?.8f:.5f);
        // A small extra clearance for the layer closest to the elbow.
        if (bArc && L==2) C->CollisionThickness=1.43f;
        C->SolverFrequency=(bArms && L==1)?90.f:60.f;
        C->StiffnessFrequency=150.f;
        C->ShearConstraint.Stiffness=.1f;
        C->ShearConstraint.StiffnessMultiplier=.1f;
        C->ShearConstraint.StretchLimit=.1f;
        C->LinearDrag=FVector(.1f);
        C->AngularDrag=FVector(.2f,.2f,.1f);
        const float XY=L==0?.5f:.4f;
        C->LinearInertiaScale=FVector(XY,XY,.2f-.05f*L);
        C->AngularInertiaScale=FVector(XY+.2f,XY+.2f,.2f-.05f*L);
        FClothLODDataCommon& Data=Cloth->LodData[0];
        Data.PointWeightMaps.SetNum(bHip?3:1);
        FPointWeightMap& Map=Data.PointWeightMaps[0];
        Map.Name=TEXT("Fall");
        Map.CurrentTarget=(uint8)EWeightMapTargetCommon::MaxDistance;
        Map.bEnabled=true;
        Map.Values.Reset();
        if (bHip)
        {
            auto& Offset=Data.PointWeightMaps[1];
            Offset.Name=TEXT("TailOffset");
            Offset.CurrentTarget=(uint8)EWeightMapTargetCommon::BackstopDistance;
            Offset.bEnabled=true;
            Offset.Values.Reset();
            auto& Radius=Data.PointWeightMaps[2];
            Radius.Name=TEXT("TailRadius");
            Radius.CurrentTarget=(uint8)EWeightMapTargetCommon::BackstopRadius;
            Radius.bEnabled=true;
            Radius.Values.Reset();
        }
        int32 Pinned=0;
        for (const FVector& Pos:Data.PhysicalMeshData.Vertices)
        {
            const float Z=151.7655f+.078457f*Pos.X+.996915f*Pos.Z;
            const float Y=.996919f*Pos.X-.078456f*Pos.Z-.052f;
            const float T=FMath::Clamp((160.f-Z)/7.85f,0.f,10.f);
            const int K=FMath::Min(9,FMath::FloorToInt(T));
            float Freedom=FMath::Lerp(Reach[L][K],Reach[L][K+1],T-K);
            const float Edge=FMath::SmoothStep(13.f,24.f,FMath::Abs(Pos.Y));
            const float Sweep=FMath::SmoothStep(0.f,24.f,112.f-Z);
            const float Back=FMath::Max(0.f,Y-(15.f+Sweep*25.f));
            Freedom=FMath::Min(Freedom,Back+Edge*9.f+1.2f+2.f*Sweep);
            if (bWaist)
            {
                const float Station=FMath::Clamp((170.f-Z)*.2f,0.f,14.f);
                const int I=FMath::Min(13,FMath::FloorToInt(Station));
                Freedom=FMath::Lerp(Drop[L][I],Drop[L][I+1],Station-I);
            }
            // Preserve upper arm response. Past the last A2 bone let the
            // solver continue the strand instead of tapering mobility to zero.
            // The three curves are continuous at the old 100 cm cut.
            if (bHip && Z<100.f)
            {
                const float Fall=FMath::Clamp(100.f-Z,0.f,32.f);
                Freedom+=Fall*(L==0?.49f:L==1?.47f:.43f);
            }
            if (bArc)
            {
                // Only support the flank near the tail. Release the tips
                // completely and give the last 30 cm extra travel relative
                // to the moving guides without changing the A2 mid-length.
                const float Band=FMath::SmoothStep(0.f,15.f,122.f-Z)*FMath::SmoothStep(86.f,98.f,Z);
                const float Radius=200.f*Band;
                Data.PointWeightMaps[1].Values.Add(Radius+.24f);
                Data.PointWeightMaps[2].Values.Add(Radius);
                Freedom+=14.f*FMath::SmoothStep(0.f,30.f,106.f-Z);
            }
            else if (bDrape)
            {
                // A shallow surface across the tail root avoids amplifying
                // sideways travel as the head pitches. Fade through the bend
                // and let the free ends swing clear below it.
                const float Band=FMath::SmoothStep(0.f,13.f,118.f-Z)*FMath::SmoothStep(87.f,102.f,Z);
                const float Radius=200.f*Band;
                const float Gap=.46f+.60f*FMath::SmoothStep(0.f,16.f,100.f-Z);
                Data.PointWeightMaps[1].Values.Add(Radius+Gap);
                Data.PointWeightMaps[2].Values.Add(Radius);
                // Keep the full A2 travel envelope here. Only the inward
                // motion is bounded. The hem is free to swing and settle.
            }
            else if (bHip)
            {
                // UE4.26 NvCloth offsets the centre, not the surface, along
                // the skinned normal. Leave 1 to 2.5 mm before contact.
                const float Band=FMath::SmoothStep(0.f,12.f,122.f-Z)*FMath::SmoothStep(70.f,82.f,Z);
                const float Radius=72.f*Band;
                const float Gap=.10f+.15f*FMath::SmoothStep(0.f,16.f,99.f-Z);
                Data.PointWeightMaps[1].Values.Add(Radius+Gap);
                Data.PointWeightMaps[2].Values.Add(Radius);
                // At the bend a ribbon can slide tangentially under the
                // tail. Limit this only in its corridor, release the tips.
                const float X=.000132f*Pos.X+Pos.Y-.000011f*Pos.Z-.01162f;
                const float Guard=FMath::SmoothStep(-10.f,-1.f,X)*FMath::SmoothStep(0.f,13.f,118.f-Z)*FMath::SmoothStep(70.f,81.f,Z);
                Freedom=FMath::Lerp(Freedom,FMath::Min(Freedom,10.f),Guard);
            }
            if (Freedom<.009f) { Freedom=0; ++Pinned; }
            Map.Values.Add(Freedom);
        }
        if (Pinned<10 || Pinned>=Map.Values.Num()) { UE_LOG(LogTemp, Error, TEXT("D_FLOW aborted at line %d"),__LINE__); return false; }
        Cloth->ApplyParameterMasks();
        if (!Cloth->BindToSkeletalMesh(Mesh,0,Index,0)) { UE_LOG(LogTemp, Error, TEXT("D_FLOW aborted at line %d"),__LINE__); return false; }
        if (bArc)
        {
            // The backstop direction is independent of the shading surface.
            // A normal facing up the old curve made a shelf rotate rigidly
            // around the head. Deflect down the side of the scales instead.
            // In the lumbar region rotate the support back toward the spine.
            // Transform each direction into the FBX rig, including UE's Y flip.
            auto& Physical=Cloth->LodData[0].PhysicalMeshData;
            if (Physical.Normals.Num()!=Physical.Vertices.Num()) return false;
            for (int32 I=0; I<Physical.Vertices.Num(); ++I)
            {
                const FVector& P=Physical.Vertices[I];
                const float Z=151.7655f+.078457f*P.X+.996915f*P.Z;
                if (Z<=86.f || Z>=122.f) continue;
                const float T=FMath::SmoothStep(103.f,114.f,Z);
                const float X=-1.f+.70f*T, Y=.65f+.259f*T, Up=.23f+.21f*T;
                Physical.Normals[I]=FVector(.000132f*X+.996916f*Y+.078457f*Up,
                                             X-.000132f*Y, -.000011f*X-.078457f*Y+.99692f*Up).GetSafeNormal();
            }
        }
        auto& Src=Lod.UserSectionsData.FindOrAdd(Lod.Sections[Index].OriginalDataSectionIndex);
        Src.CorrespondClothAssetIndex=Mesh->MeshClothingAssets.Find(Cloth);
        Src.ClothingData.AssetGuid=Cloth->GetAssetGuid();
        Src.ClothingData.AssetLodIndex=0;
        UE_LOG(LogTemp, Display, TEXT("D_FLOW %s verts %d pinned %d"),*Slot, Map.Values.Num(),Pinned);
    }
    Mesh->MarkPackageDirty();
    return Mesh->MeshClothingAssets.Num()==3;
}
