param([ValidateSet('All','Paint','Import','Cook','Check')][string]$Mode='All',
      [string]$Engine='C:\GameDev\Unreal\UE_4.26',
      [string]$Game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$work="$root\build\Face685"
$reader="$work\Reader"
$archive="$work\Stage"
[void][IO.Directory]::CreateDirectory($reader)
$env:DOTNET_ROOT=Join-Path $root '.local\sdk'
$env:DOTNET_CLI_HOME=$reader
$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
$env:DOTNET_GENERATE_ASPNET_CERTIFICATE='false'
$env:NUGET_PACKAGES=Join-Path $root '.local\nuget'
$dotnet=Join-Path $env:DOTNET_ROOT 'dotnet.exe'
if($Mode -in 'All','Paint','Check'){
    foreach($file in 'Reader.csproj','Study.cs','Features.cs','Surfaces.cs','CheekScale.cs'){
        Copy-Item -LiteralPath "$PSScriptRoot/Reader/$file" -Destination $reader
    }
    foreach($file in 'face685.cs','face685_check.cs'){
        Copy-Item -LiteralPath "$PSScriptRoot/$file" -Destination $reader
    }
    & $dotnet restore $reader --source $env:NUGET_PACKAGES -p:NuGetAudit=false
    if($LASTEXITCODE){throw "restore failed"}
}
if($Mode -in 'All','Paint'){
    & $dotnet run -c Release --project $reader --no-restore -- paint $root $Game
    if($LASTEXITCODE){throw "Face painting failed"}
    if($Mode -eq 'Paint'){return}
}
if($Mode -ne 'Check'){
    $latest="$work\LastImport.txt"
    $run=if($Mode -eq 'Cook'){(Get-Content -LiteralPath $latest -Raw).Trim()}else{Get-Date -Format 'yyyyMMdd-HHmmss-fff'}
    if($run -notmatch '^\d{8}-\d{6}-\d{3}$'){throw 'Invalid editor project'}
    $dir="$work\Project\$run\SB"
    $proj="$dir\SB.uproject"
    if($Mode -ne 'Cook'){
        if(Test-Path -LiteralPath $dir){throw 'Expected an empty editor project'}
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
        $plugins=@(@{Name='PythonScriptPlugin';Enabled=$true},@{Name='EditorScriptingUtilities';Enabled=$true},@{Name='SteamVR';Enabled=$false},@{Name='OculusVR';Enabled=$false})
        @{FileVersion=3;EngineAssociation='4.26';Plugins=$plugins} | ConvertTo-Json -Depth 5 | Set-Content $proj -Encoding ascii
        & "$Engine/Engine/Binaries/Win64/UE4Editor-Cmd.exe" $proj -run=pythonscript "-script=$PSScriptRoot/author.py" -unattended -nop4 -nosplash -AllowCommandletRendering -d3d11 -nosound -NoPause -stdout
        if($LASTEXITCODE -or !(Select-String -Path "$dir/Saved/Logs/SB.log" -SimpleMatch 'D_ASSETS_OK' -Quiet)){throw "Import failed, see $dir/Saved/Logs/SB.log"}
        Set-Content -LiteralPath $latest -Value $run -Encoding ascii
    }
    if($Mode -eq 'Import'){return}
    $editing=Get-Content -LiteralPath $proj -Raw
    try{
        @{FileVersion=3;EngineAssociation='4.26';Plugins=@()} | ConvertTo-Json | Set-Content $proj -Encoding ascii
        & "$Engine/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun "-project=$proj" -installed -nop4 -platform=Win64 -clientconfig=Shipping -cook -stage -pak -iostore -archive "-archivedirectory=$archive" -unattended -nocompileeditor -utf8output
        if($LASTEXITCODE){throw "BuildCookRun: $LASTEXITCODE"}
    }finally{Set-Content -LiteralPath $proj -Value $editing -Encoding ascii}
}
& $dotnet run -c Release --project $reader --no-restore -- check $root $Game
if($LASTEXITCODE){throw 'Cooked face check failed'}
& python -B "$PSScriptRoot/face685_check.py"
if($LASTEXITCODE){throw 'Cooked face image check failed'}
$dest="$work/DragonD_Experimental"
[void][IO.Directory]::CreateDirectory($dest)
foreach($ext in 'ucas','utoc','pak'){
   $source="$archive/WindowsNoEditor/SB/Content/Paks/pakchunk8243-WindowsNoEditor.$ext"
   $target="$dest/DragonD_03_Face_P.$ext"
   Copy-Item -LiteralPath $source -Destination $target
   if((Get-FileHash -LiteralPath $source).Hash -ne (Get-FileHash -LiteralPath $target).Hash){throw 'Face hash mismatch'}
}
Write-Output 'Three face files verified.'
