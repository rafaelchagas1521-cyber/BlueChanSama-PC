# Editor-only build. No game writes. Run from the project folder.
param([switch]$CheckOnly,
      [string]$Engine='C:\GameDev\Unreal\UE_4.26',
      [string]$Game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade',
      [string]$Blender='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
if((Get-Location).Path -ne $root){throw 'Run this script from the project root'}
$env:DOTNET_CLI_HOME="$root\.local"
$env:NUGET_PACKAGES="$root\.local\nuget"
$env:DOTNET_ROOT="$root\.local\sdk"
$dotnet="$env:DOTNET_ROOT\dotnet.exe"
$out="$root\build\Flux682"
if(!$CheckOnly){
    $tools="$out\Tools"
    [void][IO.Directory]::CreateDirectory("$tools\Plugins")
    Copy-Item -LiteralPath "$PSScriptRoot\DragonCloth" -Destination "$tools\Plugins" -Recurse -Force
    $proj="$tools\SB.uproject"
    '{"FileVersion":3,"EngineAssociation":"4.26","Plugins":[{"Name":"DragonCloth","Enabled":true}]}' | Set-Content -LiteralPath $proj -Encoding Ascii
    # Use the project's local editor-only include path if available. This
    # tool has no CLR dependencies. Swarm is not built or installed here.
    $oldSdk=$env:UE_SDKS_ROOT
    try {
        if(!$oldSdk -and (Test-Path "$out\EditorIncludes\HostWin64")){$env:UE_SDKS_ROOT="$out\EditorIncludes"}
        & "$Engine\Engine\Binaries\DotNET\UnrealBuildTool.exe" UE4Editor Win64 Development "-Project=$proj" -NoHotReloadFromIDE -NoEngineChanges -NoUBTMakefiles -MaxParallelActions=4
        if($LASTEXITCODE){throw 'Editor plugin failed'}
    } finally { $env:UE_SDKS_ROOT=$oldSdk }
    & $dotnet run --project dragon/Reader/Reader.csproj --no-restore -- a2-rig $root $Game
    if($LASTEXITCODE){throw 'A2 dependency verification failed'}
    foreach($file in 'rig.json','EVE_HR_Nier_03.json'){Copy-Item -LiteralPath "build\A268\$file" -Destination $out}
    & $Blender -b --factory-startup -t 6 --python-exit-code 1 -P dragon/hair_noble.py -- --flux682
    if($LASTEXITCODE){throw 'Hair export failed'}
    & "$PSScriptRoot\build.ps1" All -Engine $Engine -Flux682
    if($LASTEXITCODE){throw 'Noble cook failed'}
    $surfaces="$root\build\Ears682\surfaces"
    [void][IO.Directory]::CreateDirectory($surfaces)
    foreach($key in 'A','N'){Copy-Item -LiteralPath "$out\surfaces\T_NobleAuricle_$key.tga" -Destination $surfaces}
    & "$PSScriptRoot\motion.ps1" -Fit682 -Engine $Engine -Game $Game -Blender $Blender
    if($LASTEXITCODE){throw 'Motion build failed'}
}
& $dotnet run --project dragon/Reader/Reader.csproj --no-restore -- flux682 $root $Game *> build/Flux682/read.log
if($LASTEXITCODE){Get-Content build/Flux682/read.log -Tail 18;throw "Layer check failed"}
Get-Content build/Flux682/read.log -Tail 6
& $blender -b --factory-startup -t 6 --python-exit-code 1 -P dragon/check_geometry.py -- --native --noble --flux682 *> build/Flux682/geo.log
Get-Content build/Flux682/geo.log -Tail 9
if($LASTEXITCODE){throw 'Cooked geometry mismatch'}
foreach($m in 'new','old'){
    $flags=@('--flux682','--sequence')
    if($m -eq 'old'){$flags+='--oldbody'}
    $log="build/Flux682/poses-$m.log"
    & $blender -b --factory-startup -t 6 --python-exit-code 1 -P dragon/check_noble.py -- @flags *> $log
    Get-Content $log -Tail 12
    if($LASTEXITCODE){throw 'Pose check failed'}
}
$l=Get-Content "$out\layers.json" -Raw|ConvertFrom-Json
if(!$l.ok -or $l.layers.Count -ne 3 -or $l.files.Count -ne 8){throw 'Layer test'}
foreach($report in 'check','check-original'){
    $r=Get-Content "$out\$report.json" -Raw |ConvertFrom-Json
    if(!$r.flux -or $r.cards -ne 174 -or $r.cycle.Count -ne 60 -or $r.sprint.Count -ne 2 -or $r.poses.Count -ne 7){throw "Pose test $report"}
    foreach($item in @($r.poses)+@($r.sprint)+@($r.cycle)){if(@($item.contacts.PSObject.Properties).Count){throw "Contact in $report"}}
}
$dest="$out\DragonD_Noble_Experimental"
[void][IO.Directory]::CreateDirectory($dest)
foreach($ext in 'pak','ucas','utoc'){
    $src="$out\Stage\WindowsNoEditor\SB\Content\Paks\pakchunk8245-WindowsNoEditor.$ext"
    $target="$dest\DragonD_05_Noble_P.$ext"
    if((Get-Item $src).LastWriteTime -gt (Get-Item "$out\layers.json").LastWriteTime){throw 'Stale verification'}
    Copy-Item -LiteralPath $src -Destination $target -Force
    if((Get-FileHash -LiteralPath $src).Hash -ne (Get-FileHash -LiteralPath $target).Hash){throw 'Noble hash'}
}
Write-Output 'All three 05 files checked.'