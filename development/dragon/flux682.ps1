# Editor-only build. No game writes. Run from the project folder.
param([switch]$CheckOnly,[switch]$Waist,[switch]$Sides,[switch]$Hip,[switch]$Drape,[switch]$Arc,[switch]$Locks,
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
if($Locks){$Arc=$true}
if($Arc){$Drape=$true}
if($Drape){$Hip=$true}
if($Hip){$Sides=$true}
if($Sides){$Waist=$true}
$name=if($Locks){'Flux688'}elseif($Arc){'Flux687'}elseif($Drape){'Flux686'}elseif($Hip){'Flux685'}elseif($Sides){'Flux684'}elseif($Waist){'Flux683'}else{'Flux682'}
$out="$root\build\$name"
$profile=$name.ToLowerInvariant()
$buildFlags=@{$name=$true}
if($Waist -and !(Test-Path -LiteralPath "$root\build\Outfit683\D-attachments.blend")){throw 'Prepare the V6.8.3 costume scene first'}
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
        if(!$env:UE_SDKS_ROOT -and (Test-Path "$root\build\Flux682\EditorIncludes\HostWin64")){$env:UE_SDKS_ROOT="$root\build\Flux682\EditorIncludes"}
        & "$Engine\Engine\Binaries\DotNET\UnrealBuildTool.exe" UE4Editor Win64 Development "-Project=$proj" -NoHotReloadFromIDE -NoEngineChanges -NoUBTMakefiles -MaxParallelActions=4
        if($LASTEXITCODE){throw 'Editor plugin failed'}
    } finally { $env:UE_SDKS_ROOT=$oldSdk }
    & $dotnet run --project dragon/Reader/Reader.csproj --no-restore -- a2-rig $root $Game
    if($LASTEXITCODE){throw 'A2 dependency verification failed'}
    foreach($file in 'rig.json','EVE_HR_Nier_03.json'){Copy-Item -LiteralPath "build\A268\$file" -Destination $out}
    & $Blender -b --factory-startup -t 6 --python-exit-code 1 -P dragon/hair_noble.py -- "--$profile"
    if($LASTEXITCODE){throw 'Hair export failed'}
    & "$PSScriptRoot\build.ps1" All -Engine $Engine @buildFlags
    if($LASTEXITCODE){throw 'Noble cook failed'}
    # The 683 and 684 kits reuse the installed 04 unchanged.
    if(!$Waist){
    $surfaces="$root\build\Ears682\surfaces"
    [void][IO.Directory]::CreateDirectory($surfaces)
    foreach($key in 'A','N'){Copy-Item -LiteralPath "$out\surfaces\T_NobleAuricle_$key.tga" -Destination $surfaces}
    & "$PSScriptRoot\motion.ps1" -Fit682 -Engine $Engine -Game $Game -Blender $Blender
    if($LASTEXITCODE){throw 'Motion build failed'}
    }
}
& $dotnet run --project dragon/Reader/Reader.csproj --no-restore -- $profile $root $Game *> "$out\read.log"
if($LASTEXITCODE){Get-Content "$out\read.log" -Tail 18;throw "Layer check failed"}
Get-Content "$out\read.log" -Tail 6
& $blender -b --factory-startup -t 6 --python-exit-code 1 -P dragon/check_geometry.py -- --native --noble "--$profile" *> "$out\geo.log"
Get-Content "$out\geo.log" -Tail 9
if($LASTEXITCODE){throw 'Cooked geometry mismatch'}
if($Sides -and !(Test-Path "$root\build\Outfit684\D-attachments.blend")){throw 'Prepare the matching V6.8.4 costume first'}
foreach($m in 'new','old'){
    $flags=@("--$profile",'--sequence')
    if($m -eq 'old'){$flags+='--oldbody'}
    $log="$out\poses-$m.log"
    & $blender -b --factory-startup -t 6 --python-exit-code 1 -P dragon/check_noble.py -- @flags *> $log
    Get-Content $log -Tail 12
    if($LASTEXITCODE){throw 'Pose check failed'}
}
$l=Get-Content "$out\layers.json" -Raw|ConvertFrom-Json
if(!$l.ok -or $l.layers.Count -ne 3 -or $l.files.Count -ne 8){throw 'Layer test'}
$cards=if($Waist){224}else{174}
if($Waist){
    $counts=106,78,40
    $reaches=if($Hip){55,48,36}else{35,31,25}
    for($k=0;$k -lt 3;$k++){
        $topology=$l.layers[$k].topology
        if($topology.islands -ne $counts[$k] -or $topology.maxDistanceCm -lt $reaches[$k]){throw "Invalid movement range on layer $k"}
    }
}
foreach($report in 'check','check-original'){
    $r=Get-Content "$out\$report.json" -Raw |ConvertFrom-Json
    if(!$r.flux -or $r.cards -ne $cards -or $r.cycle.Count -ne 60 -or $r.sprint.Count -ne 2 -or $r.poses.Count -ne 7){throw "Pose test $report"}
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
