# Build an optional hair module only. Never write to the game installation.
param([switch]$CheckOnly,[switch]$Preview,[switch]$Flow,[switch]$Record,
      [string]$Blender='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe',
      [string]$Engine='C:\GameDev\Unreal\UE_4.26',[string]$Game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$id='Noble'
$ordinal='05'
$chunk='8245'
$out="$root\build\Noble67"

$mode=$id.ToLowerInvariant()
$flag="--$mode"
$env:DOTNET_CLI_HOME="$root\.local"
$env:NUGET_PACKAGES="$root\.local\nuget"
$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
$dotnet='dotnet'
if(Test-Path "$root\.local\sdk\dotnet.exe"){
    $env:DOTNET_ROOT="$root\.local\sdk"
    $dotnet="$env:DOTNET_ROOT\dotnet.exe"
}
function Read-NobleRig([string]$Mode){
    & $dotnet run --project "$PSScriptRoot\Reader\Reader.csproj" --no-restore -- $Mode $root $Game
    if($LASTEXITCODE){throw "Reader failed for $Mode"}
}
function Invoke-NobleBlender([string]$File,[string[]]$Flags=@()){
    & $Blender -b --factory-startup -t 5 --python-exit-code 1 -P "$PSScriptRoot\$File" -- @Flags
    if($LASTEXITCODE){throw "Blender failed for $File"}
}
$exportFlags=@($flag)
if($Flow){
    Read-NobleRig 'a2-rig'
    $exportFlags+='--flow'
}
Read-NobleRig "$mode-rig"
if(!$CheckOnly){
    Invoke-NobleBlender 'hair_noble.py' $exportFlags
    & "$PSScriptRoot\build.ps1" All -Noble -Engine $Engine
    if($LASTEXITCODE){throw 'Hair cook failed'}
}
Read-NobleRig $mode
$spec=Get-Content -LiteralPath "$out\exports.json" -Raw | ConvertFrom-Json
if([bool]$Flow -ne ($spec.motion_reference -eq 'A2')){throw 'Noble variant mismatch'}
Invoke-NobleBlender 'check_geometry.py' @('--native',$flag)
$flags=@('--sequence',$flag)
if($Preview -or $Record){$flags+='--record'}
Invoke-NobleBlender 'check_noble.py' $flags
if($Preview){
    Invoke-NobleBlender 'hair_studio.py' @($flag,'--sequence')
    & ffmpeg -nostdin -loglevel error -y -framerate 24 -i "$out\sequence\%03d.png" -frames:v 60 -c:v libx264 -threads 4 -pix_fmt yuv420p -crf 15 -movflags +faststart "$out\Movimento-D.mp4"
    if($LASTEXITCODE){throw 'Hair preview failed'}
}
$src="$out\Stage\WindowsNoEditor\SB\Content\Paks"
$folder="DragonD_${id}_Experimental"
$dest=Join-Path $out $folder
New-Item -ItemType Directory -Force -Path $dest | Out-Null
$expected=@{}
foreach($ext in 'pak','ucas','utoc'){
    $file="DragonD_${ordinal}_${id}_P.$ext"
    $original="$src\pakchunk${chunk}-WindowsNoEditor.$ext"
    if((Get-Item -LiteralPath $original).Length -lt 100){throw "Missing data for $ext"}
    $expected["$folder/$file"]=(Get-FileHash -LiteralPath $original).Hash
    Copy-Item -LiteralPath $original -Destination "$dest\$file" -Force
}
if(@(Get-ChildItem -Force -LiteralPath $dest).Count -ne 3){throw 'Unexpected contents of hair folder'}
$zip="$out\D-$id-Experimental.zip"
Compress-Archive -LiteralPath $dest -DestinationPath $zip -Force
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive=[IO.Compression.ZipFile]::OpenRead($zip)
try{
    foreach($entry in $archive.Entries){
        $name=$entry.FullName.Replace('\','/')
        if(!$expected.ContainsKey($name)){throw "Unexpected file $name"}
        $stream=$entry.Open()
        try{
            if((Get-FileHash -InputStream $stream -Algorithm SHA256).Hash -ne $expected[$name]){
                throw "Archive verification failed for $name"
            }
        }finally{$stream.Dispose()}
        $expected.Remove($name)
    }
    if($expected.Count){throw 'Incomplete archive'}
}finally{$archive.Dispose()}
Write-Output "Verified $ordinal hair only. Keep the matching modules 01-04. $zip"
