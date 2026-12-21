param(
    [ValidateSet('Prepare','Install','Update','Disable','Enable','CheckVariant')][string]$Action='Prepare',
    [string]$Game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade',
    [switch]$NativeFace,
    [switch]$Motion,
    [switch]$HeadOnly
)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$origin=Join-Path $root 'build\DragonStage\WindowsNoEditor\SB\Content\Paks'
$release=Join-Path $root 'build\D-Experimental'
if($HeadOnly -and (!$NativeFace -or $Action -ne 'Update')){throw 'HeadOnly requires Update -NativeFace'}
if($Motion){
    if(!$NativeFace -or $Action -notin 'CheckVariant','Update'){throw 'Use CheckVariant or Update with -NativeFace -Motion'}
    $release=Join-Path $root 'build\Motion65\D-Experimental'
}
if($Action -eq 'CheckVariant' -and !$NativeFace){throw 'CheckVariant requires -NativeFace'}
$folder=Join-Path $Game 'SB\Content\Paks\~mods\DragonD_Experimental'
$disabled=Join-Path $root 'build\D-disabled'
if($Action -notin 'Prepare','CheckVariant' -and (Get-Process -Name 'SB-Win64-Shipping','StellarBlade' -ErrorAction SilentlyContinue)){throw 'Close Stellar Blade first.'}
$parts=@{8241='01_Materials';8242='02_Outfit';8243='03_Face';8244='04_Hair'}
$names=foreach ($chunk in 8241..8244) {
    foreach ($ext in 'pak','ucas','utoc') {
        $from=$origin
        if($NativeFace -and $chunk -gt 8241){
            $from=Join-Path $root 'build\FaceStage\WindowsNoEditor\SB\Content\Paks'
        }
        if($Motion -and $chunk -eq 8244){
            $from=Join-Path $root 'build\Motion65\Stage\WindowsNoEditor\SB\Content\Paks'
        }
        $src=Join-Path $from "pakchunk$chunk-WindowsNoEditor.$ext"
        $name="DragonD_$($parts[$chunk])_P.$ext"
        if($NativeFace -and $Action -in 'Update','CheckVariant'){
            $ready=Join-Path $release $name
            if((Get-FileHash -LiteralPath $ready).Hash -ne (Get-FileHash -LiteralPath $src).Hash){
                throw "Unexpected build for $name. Revalidate the selected variant before updating."
            }
        }
        if($Action -in 'Prepare','Install'){
            New-Item -ItemType Directory -Path $release -Force | Out-Null
            $target=Join-Path $release $name
            if ((Get-Item -LiteralPath $src).Length -lt 100) {throw "Invalid $src"}
            Copy-Item -LiteralPath $src -Destination $target
            if ((Get-FileHash -LiteralPath $src).Hash -ne (Get-FileHash -LiteralPath $target).Hash) {throw "Bad copy $name"}
        }
        $name
    }
}
if($Action -in 'Install','Prepare'){
    $items=$names | ForEach-Object {Join-Path $release $_}
    Compress-Archive -LiteralPath $items -DestinationPath "$release.zip" -Force
}
if ($Action -eq 'Update') {
    # Stage a checked copy on the same drive. Keep the previous working files for rollback.
    if ([IO.Path]::GetPathRoot($folder) -ne [IO.Path]::GetPathRoot($root)) {throw 'Stage an update on the same volume as the game'}
    $stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
    $staged=Join-Path $root "build\ready-$stamp"
    $previous=Join-Path $root "build\history\installed-$stamp"
    if (!(Test-Path -LiteralPath (Join-Path $Game 'SB\Binaries\Win64\SB-Win64-Shipping.exe'))) {throw 'Game not found'}
    $src=Get-Item -LiteralPath $folder
    if ($src.FullName -ne [IO.Path]::GetFullPath($folder)) {throw 'Unexpected mod path'}
    $entries=Get-ChildItem -LiteralPath $src.FullName -Force
    if ($entries.Count -ne $names.Count -or ($entries | Where-Object {$_.PSIsContainer -or $_.LinkType -or $_.Name -notin $names})) {throw 'Unexpected folder content'}
    foreach($path in @($folder,$previous,$staged,$release)){
        $current=[IO.DirectoryInfo]::new([IO.Path]::GetFullPath($path))
        while($current){
            if($current.Exists -and ($current.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Unexpected junction'}
            $current=$current.Parent
        }
    }
    if(Test-Path -LiteralPath $previous){throw 'Backup exists'}
    New-Item -ItemType Directory -Path $staged | Out-Null
    New-Item -ItemType Directory -Force -Path (Split-Path $previous -Parent) | Out-Null
    foreach($name in $names){
        # A fresh UE cook can assign a new package ID to an unchanged
        # costume. Keep the current materials and outfit together.
        $file=if($HeadOnly -and $name -match '^DragonD_0[12]_'){
            Join-Path $folder $name
        }else{Join-Path $release $name}
        $copy=Join-Path $staged $name
        [IO.File]::Copy($file,$copy,$false)
        if((Get-FileHash -LiteralPath $file).Hash -ne (Get-FileHash -LiteralPath $copy).Hash){throw "Bad copy: $name"}
    }
    if(Get-Process -Name 'SB-Win64-Shipping','StellarBlade' -ErrorAction SilentlyContinue){throw 'Close Stellar Blade first.'}
    [IO.Directory]::Move($src.FullName,[IO.Path]::GetFullPath($previous))
    try { [IO.Directory]::Move([IO.Path]::GetFullPath($staged),$src.FullName) }
    catch { [IO.Directory]::Move([IO.Path]::GetFullPath($previous),$src.FullName); throw }
    Write-Output "Previous version stored at $previous"
}
if ($Action -eq 'Install') {
    if (!(Test-Path -LiteralPath (Join-Path $Game 'SB\Binaries\Win64\SB-Win64-Shipping.exe'))) {throw 'Game not found'}
    if (Test-Path -LiteralPath $folder) {throw 'Installation already exists'}
    New-Item -ItemType Directory -Path $folder | Out-Null
    foreach ($file in $items) {
        $dest=Join-Path $folder (Split-Path $file -Leaf)
        [IO.File]::Copy($file,$dest,$false)
        if ((Get-FileHash -LiteralPath $file).Hash -ne (Get-FileHash -LiteralPath $dest).Hash) {throw "Bad installation $dest"}
    }
}
if ($Action -in 'Disable','Enable') {
    $from,$to=if($Action -eq 'Disable'){$folder,$disabled}else{$disabled,$folder}
    if (Test-Path -LiteralPath $to) {throw 'Destination occupied'}
    $src=Get-Item -LiteralPath $from
    if($src.LinkType -or $src.FullName -ne [IO.Path]::GetFullPath($from)) {throw 'Unexpected folder'}
    $entries=Get-ChildItem -LiteralPath $from -Force
    if ($entries.Count -ne $names.Count -or ($entries | Where-Object {$_.PSIsContainer -or $_.LinkType -or $_.Name -notin $names})) {throw 'Unexpected folder content'}
    foreach($path in @($from,$to)){
        $current=[IO.DirectoryInfo]::new([IO.Path]::GetFullPath($path))
        while($current){
            if($current.Exists -and ($current.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Unexpected junction'}
            $current=$current.Parent
        }
    }
    Move-Item -LiteralPath $src.FullName -Destination ([IO.Path]::GetFullPath($to))
}
Write-Output "$Action verified for $($names.Count) files"
