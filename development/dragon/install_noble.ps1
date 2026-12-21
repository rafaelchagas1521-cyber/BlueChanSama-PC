param([switch]$Update,[string]$Game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$dest="$Game\SB\Content\Paks\~mods\DragonD_Noble_Experimental"
$src="$root\build\Noble67\DragonD_Noble_Experimental"
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$stage="$root\build\ready-noble-$stamp"
$history="$root\build\history\noble-$stamp"
$base=Join-Path (Split-Path $dest -Parent) 'DragonD_Experimental'
function Confirm-NobleClosed {
    if(Get-Process -Name 'SB-Win64-Shipping','StellarBlade' -ErrorAction SilentlyContinue){throw 'Close Stellar Blade before installing'}
}
Confirm-NobleClosed
if(!(Test-Path -LiteralPath "$Game\SB\Binaries\Win64\SB-Win64-Shipping.exe")){throw 'Check the game location'}
if([IO.Path]::GetPathRoot($dest) -ne [IO.Path]::GetPathRoot($stage)){throw 'Use same volume for staging'}
if([bool](Test-Path -LiteralPath $dest) -ne [bool]$Update){throw 'Check the existing Noble module and update mode'}
foreach($path in @($dest,$src,$base,$stage,$history)){
    $current=[IO.DirectoryInfo]::new([IO.Path]::GetFullPath($path))
    while($current){
        if($current.Exists -and ($current.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Unexpected junction'}
        $current=$current.Parent
    }
}
$names=foreach($ext in 'pak','ucas','utoc'){"DragonD_05_Noble_P.$ext"}
function Get-NobleFiles([string]$Path){
    $items=Get-ChildItem -Force -LiteralPath $Path
    if($items.Count -ne 3 -or ($items | Where-Object {$_.LinkType -or $_.PSIsContainer -or $_.Name -notin $names})){throw "Unexpected contents $Path"}
    foreach($item in $items){
        [pscustomobject]@{Name=$item.Name;Hash=(Get-FileHash -LiteralPath $item.FullName).Hash}
    }
}
foreach($id in '01_Materials','04_Hair'){
    foreach($ext in 'pak','ucas','utoc'){
        if(!(Test-Path -LiteralPath "$base\DragonD_$($id)_P.$ext" -PathType Leaf)){throw "Missing $id"}
    }
}
$items=Get-NobleFiles $src
$report=Get-Content -LiteralPath "$root\build\Noble67\check.json" -Raw | ConvertFrom-Json
if($report.chains -ne 10 -or $report.poses.Count -ne 7 -or $report.cycle.Count -ne 60 -or $report.sprint.Count -ne 2){throw 'Run noble.ps1 first'}
foreach($p in @($report.poses)+@($report.cycle)+@($report.sprint)){
    if(@($p.contacts.PSObject.Properties).Count){throw 'Contact detected'}
}
New-Item -ItemType Directory -Path $stage,$history | Out-Null
foreach($entry in $items){
    $ext=[IO.Path]::GetExtension($entry.Name)
    $source="$root\build\Noble67\Stage\WindowsNoEditor\SB\Content\Paks\pakchunk8245-WindowsNoEditor$ext"
    if((Get-FileHash -LiteralPath $source).Hash -ne $entry.Hash){throw 'Unverified module'}
    [IO.File]::Copy("$src\$($entry.Name)","$stage\$($entry.Name)",$false)
}
if(Compare-Object $items (Get-NobleFiles $stage) -Property Name,Hash){throw 'Stage failed'}
if($Update){
    $old=Get-NobleFiles $dest
    if(!(Compare-Object $items $old -Property Name,Hash)){throw 'Already current'}
    $old | Export-Csv -NoTypeInformation -LiteralPath "$history\previous.csv"
}
$items | Export-Csv -NoTypeInformation -LiteralPath "$history\installed.csv"
Confirm-NobleClosed
if($Update){[IO.Directory]::Move($dest,"$history\previous")}
try{
    [IO.Directory]::Move($stage,$dest)
    if(Compare-Object $items (Get-NobleFiles $dest) -Property Name,Hash){throw 'Invalid installed contents'}
}catch{
    if(!(Test-Path -LiteralPath $stage) -and (Test-Path -LiteralPath $dest)){[IO.Directory]::Move($dest,$stage)}
    if($Update){[IO.Directory]::Move("$history\previous",$dest)}
    throw
}
Write-Output "Installed 3 verified Noble files. History $history"
