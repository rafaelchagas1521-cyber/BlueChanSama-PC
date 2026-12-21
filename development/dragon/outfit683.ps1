param([ValidateSet('Import','Cook','All')]$Mode='All',[switch]$Refit684,[string]$Engine='C:\GameDev\Unreal\UE_4.26')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$version=if($Refit684){'Outfit684'}else{'Outfit683'}
$workspace=Join-Path $root "build\$version"
$archive=Join-Path $workspace 'Stage'
& "$PSScriptRoot\build.ps1" -Mode $Mode -Engine $Engine -Outfit683:(!$Refit684) -Outfit684:$Refit684
if($Mode -eq 'Import'){return}
$stage=Join-Path $archive 'WindowsNoEditor\SB\Content\Paks'
$dest=Join-Path $workspace 'DragonD_Experimental'
New-Item -ItemType Directory -Force -Path $dest | Out-Null
foreach($ext in 'pak','utoc','ucas'){
    $file=Join-Path $stage "pakchunk8242-WindowsNoEditor.$ext"
    $target=Join-Path $dest "DragonD_02_Outfit_P.$ext"
    if((Get-Item -LiteralPath $file).Length -lt 100){throw "Invalid staged $ext"}
    Copy-Item -LiteralPath $file -Destination $target
    if((Get-FileHash -LiteralPath $file).Hash -ne (Get-FileHash -LiteralPath $target).Hash){throw "Failed copy of $ext"}
    Get-Item -LiteralPath $target | Select-Object Name,Length
}
