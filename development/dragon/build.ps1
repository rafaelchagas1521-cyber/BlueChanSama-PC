param([ValidateSet('Import','Cook','All')]$Mode='All',[string]$Engine='C:\GameDev\Unreal\UE_4.26')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$dir="$root\build\DragonProject\SB"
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
    $p | ConvertTo-Json -Depth 5 | Set-Content $proj -Encoding ascii
}
if($Mode -ne 'Cook'){
    Write-SBProject $true
    & "$Engine/Engine/Binaries/Win64/UE4Editor-Cmd.exe" $proj -run=pythonscript "-script=$PSScriptRoot/author.py" -unattended -nop4 -nosplash -AllowCommandletRendering -d3d11 -nosound -NoPause -stdout
    if ($LASTEXITCODE -or !(Select-String -Path "$dir/Saved/Logs/SB.log" -SimpleMatch 'D_ASSETS_OK' -Quiet)) {throw 'Import failed, see SB.log'}
}
if($Mode -ne 'Import'){
    Write-SBProject $false
    try {
        & "$Engine/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun "-project=$proj" -installed -nop4 -platform=Win64 -clientconfig=Shipping -cook -stage -pak -iostore -archive "-archivedirectory=$root\build\DragonStage" -unattended -nocompileeditor -utf8output
        if ($LASTEXITCODE) {throw "BuildCookRun: $LASTEXITCODE"}
    } finally {Write-SBProject $true}
}
