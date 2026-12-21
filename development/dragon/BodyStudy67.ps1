# Generate a clothed, local study with no changes to the active character.
param([switch]$Render,[string]$Game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade',
      [string]$Blender='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$variables=@('DOTNET_GENERATE_ASPNET_CERTIFICATE','DOTNET_PROCESSOR_COUNT','DOTNET_CLI_HOME','NUGET_PACKAGES','DOTNET_CLI_TELEMETRY_OPTOUT','DOTNET_ROOT')
$backup=@{}
foreach($key in $variables){$backup[$key]=[Environment]::GetEnvironmentVariable($key)}
Push-Location -LiteralPath $root
try{
    New-Item -Path '.local/body67','build/BodyStudy67' -Type Directory -Force | Out-Null
    $env:DOTNET_GENERATE_ASPNET_CERTIFICATE='false'
    $env:DOTNET_PROCESSOR_COUNT='3'
    $env:DOTNET_CLI_HOME="$PWD\.local\body67"
    $env:NUGET_PACKAGES="$PWD\.local\nuget"
    $env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
    $env:DOTNET_ROOT="$PWD\.local\sdk"
    $proj=Get-Content -LiteralPath dragon/Reader/Reader.csproj -Raw
    $proj=$proj.Replace('<Nullable>','<NuGetAudit>false</NuGetAudit><Nullable>')
    [IO.File]::WriteAllText("$PWD\.local\body67\BodyStudy67.csproj",$proj)
    Copy-Item -LiteralPath dragon/BodyStudy67.cs -Destination '.local/body67/Program.cs' -Force
    & .local/sdk/dotnet.exe restore .local/body67/BodyStudy67.csproj --source "$env:NUGET_PACKAGES" --verbosity quiet
    if($LASTEXITCODE){throw 'Local dependencies unavailable'}
    & .local/sdk/dotnet.exe run --project .local/body67/BodyStudy67.csproj --no-restore -- $PWD.Path $game
    if($LASTEXITCODE){throw 'Reading contours failed'}
    $options=@()
    if($Render){$options+='--render'}
    & $Blender -b --factory-startup -t 3 --python-exit-code 1 -P dragon/body_study67.py -- @options
    if($LASTEXITCODE){throw 'Body study failed'}
}finally{
    Pop-Location
    foreach($key in $variables){[Environment]::SetEnvironmentVariable($key,$backup[$key])}
}
