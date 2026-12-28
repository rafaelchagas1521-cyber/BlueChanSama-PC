param([switch]$Fit682,[switch]$CheckOnly,[string]$Blender='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe',
      [string]$Engine='C:\GameDev\Unreal\UE_4.26',[string]$Game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$base="$root\build\face6"
$out="$root\build\Motion65\face6"
if(!$CheckOnly){
New-Item -ItemType Directory -Force -Path "$out\surfaces" | Out-Null
foreach($name in 'CH_P_EVE_09.fbx','CH_P_EVE_09_NoHair.fbx','contact.json','D-attachments.blend'){
    Copy-Item -LiteralPath (Join-Path $base $name) -Destination $out
}
Get-ChildItem "$base\surfaces" -File -Filter '*.tga' |Copy-Item -Destination "$out\surfaces"
$earSource="$root\build\Noble67\surfaces"
$extraArgs=@()
if($Fit682){
    $earSource="$root\build\Ears682\surfaces"
    $extraArgs=@('--','--fit682')
}
foreach($channel in 'A','N'){
    $tex="$earSource\T_NobleAuricle_$channel.tga"
    if(!(Test-Path -LiteralPath $tex)){throw 'Run noble.ps1 -Flow to generate the ear maps first'}
    Copy-Item -LiteralPath $tex -Destination "$out\surfaces\T_BaseAuricle_$channel.tga"
}
& $Blender -b --factory-startup -t 8 --python-exit-code 1 -P "$PSScriptRoot\hair_motion.py" @extraArgs
if($LASTEXITCODE){throw 'Motion export failed'}
& "$PSScriptRoot\build.ps1" All -NativeFace -Motion -Engine $Engine
if($LASTEXITCODE){throw 'Motion cook failed'}
}
$env:DOTNET_CLI_HOME="$root\.local"
$env:NUGET_PACKAGES="$root\.local\nuget"
$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
$dotnet='dotnet'
if(Test-Path "$root\.local\sdk\dotnet.exe"){
    $env:DOTNET_ROOT="$root\.local\sdk"
    $dotnet="$env:DOTNET_ROOT\dotnet.exe"
}
& $dotnet run --project "$PSScriptRoot\Reader\Reader.csproj" --no-restore -- motion $root $Game
if($LASTEXITCODE){throw 'Motion read failed'}
& python "$PSScriptRoot\verify_face.py" --motion
if($LASTEXITCODE){throw 'Motion package failed'}
& $Blender -b --factory-startup -t 8 --python-exit-code 1 -P "$PSScriptRoot\check_geometry.py" -- --native --motion
if($LASTEXITCODE){throw 'Rest pose failed'}
& $Blender -b --factory-startup -t 8 --python-exit-code 1 -P "$PSScriptRoot\check_motion.py"
if($LASTEXITCODE){throw 'Motion failed'}
# Reuse all nine stable assets outside the hair module, without modifying
# the active build, the installation or the archived stable release.
$ref="$root\build\D-Experimental"
$stage="$root\build\Motion65\Stage\WindowsNoEditor\SB\Content\Paks"
$files="$root\build\Motion65\D-Experimental"
New-Item -ItemType Directory -Force -Path $files|Out-Null
foreach($id in '01_Materials','02_Outfit','03_Face','04_Hair'){
    foreach($ext in 'pak','ucas','utoc'){
        $name="DragonD_${id}_P.$ext"
        $src=if($id -eq '04_Hair'){"$stage\pakchunk8244-WindowsNoEditor.$ext"}else{"$ref\$name"}
        Copy-Item -LiteralPath $src -Destination "$files\$name"
        if((Get-FileHash -LiteralPath $src).Hash -ne (Get-FileHash -LiteralPath "$files\$name").Hash){throw $name}
    }
}
$items=Get-ChildItem -LiteralPath $files
if($items.Count -ne 12){throw 'Unexpected file count'}
Compress-Archive -LiteralPath $items.FullName -DestinationPath "$root\build\Motion65\D-Experimental-Motion.zip" -Force
Write-Output '12 motion files ready'
