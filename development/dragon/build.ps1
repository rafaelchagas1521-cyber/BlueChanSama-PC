param([ValidateSet('Import','Cook','All')]$Mode='All',[string]$Engine='C:\GameDev\Unreal\UE_4.26',[switch]$NativeFace,[switch]$Motion,[switch]$Noble,[switch]$A2,[switch]$Flux682,[switch]$Flux683,[switch]$Outfit683,[switch]$Flux684,[switch]$Flux685,[switch]$Flux686,[switch]$Flux687,[switch]$Flux688,[switch]$Outfit684,[switch]$Outfit689,[switch]$Outfit690)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
# UE 4.26 reimport can reuse an old slot when the FBX material list changes.
# Give each import its own empty editor project. Keep previous projects for diagnosis.
$work="$root\build\DragonProject"
$archive="$root\build\DragonStage"
if($NativeFace){
    $work="$root\build\NativeFace"
    $archive="$root\build\FaceStage"
}
if($Motion){
    if(!$NativeFace){throw 'Motion needs NativeFace'}
    $work=Join-Path $work 'Motion65'
    $archive="$root\build\Motion65\Stage"
}
if($Noble){
    if($NativeFace -or $Motion){throw 'Noble is a standalone hair build'}
    $work="$root\build\Noble67\Project"
    $archive="$root\build\Noble67\Stage"
}
if($A2){
    if($NativeFace -or $Motion -or $Noble){throw 'A2 is a standalone hair build'}
    $work="$root\build\A268\Project"
    $archive="$root\build\A268\Stage"
}
if(([int]$Flux682.IsPresent + [int]$Flux683.IsPresent + [int]$Flux684.IsPresent + [int]$Flux685.IsPresent + [int]$Flux686.IsPresent + [int]$Flux687.IsPresent + [int]$Flux688.IsPresent) -gt 1 -or (([int]$Outfit683.IsPresent + [int]$Outfit684.IsPresent + [int]$Outfit689.IsPresent + [int]$Outfit690.IsPresent) -gt 1)){throw 'Choose a single version'}
$fluxDir=if($Flux688){'Flux688'}elseif($Flux687){'Flux687'}elseif($Flux686){'Flux686'}elseif($Flux685){'Flux685'}elseif($Flux684){'Flux684'}elseif($Flux683){'Flux683'}else{'Flux682'}
if($Flux682 -or $Flux683 -or $Flux684 -or $Flux685 -or $Flux686 -or $Flux687 -or $Flux688) {
    if($NativeFace -or $Motion -or $Noble -or $A2){throw 'Flux builds only the Noble slot'}
    $work="$root\build\$fluxDir\Project"
    $archive="$root\build\$fluxDir\Stage"
}
if($Outfit683 -or $Outfit684 -or $Outfit689 -or $Outfit690){
    $outfitDir=if($Outfit690){'Outfit690'}elseif($Outfit689){'Outfit689'}elseif($Outfit684){'Outfit684'}else{'Outfit683'}
    if($NativeFace -or $Motion -or $Noble -or $A2 -or $Flux682 -or $Flux683 -or $Flux684 -or $Flux685 -or $Flux686 -or $Flux687 -or $Flux688){throw 'Outfit builds only the 02 module'}
    $work="$root\build\$outfitDir\Project"
    $archive="$root\build\$outfitDir\Stage"
}
$lastImport=Join-Path $work 'LastImport.txt'
if ($Mode -ne 'Cook') {
    $run=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
    $dir=Join-Path $work "$run\SB"
    if(Test-Path -LiteralPath $dir){throw 'Expected an empty editor project'}
} else {
    $run=(Get-Content -LiteralPath $lastImport -Raw).Trim()
    if($run -notmatch '^\d{8}-\d{6}-\d{3}$'){throw 'Invalid editor project'}
    $dir=Join-Path $work "$run\SB"
    if(!(Test-Path -LiteralPath "$dir\SB.uproject")){throw 'No valid import to cook'}
}
Write-Output "Using generated project $dir"
$proj="$dir\SB.uproject"
New-Item -ItemType Directory -Force -Path "$dir/Content","$dir/Config" | Out-Null
Copy-Item "$root/SB/Config/DefaultGame.ini" "$dir/Config/DefaultGame.ini"
Add-Content "$dir/Config/DefaultGame.ini" @"
bShareMaterialShaderCode=False
bSharedMaterialNativeLibraries=False
bUseZenStore=False
"@
@"
[/Script/WindowsTargetPlatform.WindowsTargetSettings]
!TargetedRHIs=ClearArray
+TargetedRHIs=PCD3D_SM5
"@ | Set-Content "$dir/Config/DefaultEngine.ini"
function Write-SBProject([bool]$Editing) {
    $p=@{FileVersion=3;EngineAssociation='4.26';Plugins=@()}
    if($Editing){$p.Plugins=@(@{Name='PythonScriptPlugin';Enabled=$true},@{Name='EditorScriptingUtilities';Enabled=$true},@{Name='SteamVR';Enabled=$false},@{Name='OculusVR';Enabled=$false})}
    if($Editing -and ($Flux682 -or $Flux683 -or $Flux684 -or $Flux685 -or $Flux686 -or $Flux687 -or $Flux688)){
        $p.Plugins+=@{Name='DragonCloth';Enabled=$true}
        $plug="$dir/Plugins/DragonCloth"
        New-Item -ItemType Directory -Force -Path "$plug/Binaries/Win64" |Out-Null
        Copy-Item -LiteralPath "$PSScriptRoot/DragonCloth/DragonCloth.uplugin" -Destination $plug
        foreach($f in 'UE4Editor.modules','UE4Editor-DragonCloth.dll'){
            Copy-Item -LiteralPath "$root/build/$fluxDir/Tools/Plugins/DragonCloth/Binaries/Win64/$f" -Destination "$plug/Binaries/Win64"
        }
    }
    $p | ConvertTo-Json -Depth 5 | Set-Content $proj -Encoding ascii
}
if($Mode -ne 'Cook'){
    Write-SBProject $true
    & "$Engine/Engine/Binaries/Win64/UE4Editor-Cmd.exe" $proj -run=pythonscript "-script=$PSScriptRoot/author.py" -unattended -nop4 -nosplash -AllowCommandletRendering -d3d11 -nosound -NoPause -stdout
    if ($LASTEXITCODE -or !(Select-String -Path "$dir/Saved/Logs/SB.log" -SimpleMatch 'D_ASSETS_OK' -Quiet)) {throw "Import failed, see $dir/Saved/Logs/SB.log"}
    Set-Content -LiteralPath $lastImport -Value $run -Encoding ascii
}
if($Mode -ne 'Import'){
    Write-SBProject $false
    try {
        $cook='-cook'
        if($Flux684 -or $Flux685 -or $Flux686 -or $Flux687 -or $Flux688){
            & "$Engine/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun "-project=$proj" -installed -nop4 -platform=Win64 -clientconfig=Shipping -cook -unattended -nocompileeditor -utf8output
            if ($LASTEXITCODE) {throw "Hair cook failed: $LASTEXITCODE"}
            & python -B "$PSScriptRoot/collision684.py" $dir
            if ($LASTEXITCODE) {throw 'Could not enable contact on the three D layers'}
            $cook='-skipcook'
        }
        & "$Engine/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun "-project=$proj" -installed -nop4 -platform=Win64 -clientconfig=Shipping $cook -stage -pak -iostore -archive "-archivedirectory=$archive" -unattended -nocompileeditor -utf8output
        if ($LASTEXITCODE) {throw "BuildCookRun: $LASTEXITCODE"}
    } finally {Write-SBProject $true}
}
