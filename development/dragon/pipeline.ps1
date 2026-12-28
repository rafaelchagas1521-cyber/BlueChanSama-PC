param(
    [ValidateSet('Fit','Export','Check','All','Studio','Face','CheckFace')][string]$Step='Check',
    [switch]$StudyBody,
    [string]$Blender='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe',
    [string]$Engine='C:\GameDev\Unreal\UE_4.26',
    [string]$Game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade'
)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
$env:DOTNET_CLI_HOME="$root\.local"
$env:NUGET_PACKAGES="$root\.local\nuget"
$dotnet='dotnet'
if(Test-Path "$root\.local\sdk\dotnet.exe"){
    $env:DOTNET_ROOT="$root\.local\sdk"
    $dotnet="$env:DOTNET_ROOT\dotnet.exe"
}
function Read-ModelData([string]$Mode){
    & $dotnet run --project "$PSScriptRoot\Reader\Reader.csproj" -- $Mode $root $Game
    if ($LASTEXITCODE) { throw "Failed to inspect $Mode" }
}
function Invoke-ModelBlender([string]$Script,[string[]]$Options){
    & $Blender -b --factory-startup -t 8 --python-exit-code 1 -P "$PSScriptRoot\$Script.py" -- @Options
    if ($LASTEXITCODE) {throw "Failed at $Script"}
}
if($Step -in 'Face','CheckFace'){
    if($Step -eq 'Face'){
        Invoke-ModelBlender face6 @('contact')
        Read-ModelData 'fit-face'
        $flags=if($StudyBody){@('--study-body','assemble')}else{@('assemble')}
        Invoke-ModelBlender face6 $flags
        & "$PSScriptRoot\build.ps1" All -NativeFace -Engine $Engine
    }
    Read-ModelData native
    & python "$PSScriptRoot\verify_face.py"
    if($LASTEXITCODE){throw 'Invalid native face release'}
    Invoke-ModelBlender check_geometry @('--native')
    if($Step -eq 'Face'){Invoke-ModelBlender hair_studio @()}
    & "$PSScriptRoot\release.ps1" Prepare -NativeFace
    return
}
if($Step -eq 'Studio'){ Invoke-ModelBlender studio @() }
if($Step -in 'Fit','All','Export'){
    Read-ModelData source
    $options=@('body','render','portrait','pose','lids')
    if($Step -ne 'Fit'){$options+='export'}
    Invoke-ModelBlender make $options
}
if($Step -eq 'All'){ Read-ModelData maps; & "$PSScriptRoot\build.ps1" All -Engine $Engine }
if($Step -in 'All','Check'){
    Read-ModelData build
    & python "$PSScriptRoot\verify.py"
    if($LASTEXITCODE){throw 'Invalid references'}
    Invoke-ModelBlender check_geometry @()
    Invoke-ModelBlender check_fit @()
    & "$PSScriptRoot\release.ps1" Prepare
}
