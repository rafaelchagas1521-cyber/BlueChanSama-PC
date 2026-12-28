# Read only the metadata and aggregate weight profiles for Standard Long, A2 and D.
param([string]$Game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$base=Join-Path $root 'build/Standard686'
[void][IO.Directory]::CreateDirectory($base)
$names='DOTNET_ROOT','NUGET_PACKAGES','DOTNET_CLI_HOME','DOTNET_GENERATE_ASPNET_CERTIFICATE','DOTNET_CLI_TELEMETRY_OPTOUT'
$previous=@{}
foreach($k in $names){$previous[$k]=[Environment]::GetEnvironmentVariable($k,'Process')}
try {
    $env:DOTNET_ROOT=Join-Path $root '.local/sdk'
    $env:NUGET_PACKAGES=Join-Path $root '.local/nuget'
    $env:DOTNET_CLI_HOME=$base
    $env:DOTNET_GENERATE_ASPNET_CERTIFICATE='false'
    $env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
    $dotnet=Join-Path $env:DOTNET_ROOT 'dotnet.exe'
    Copy-Item -LiteralPath "$PSScriptRoot\Reader\Reader.csproj" -Destination "$base\Reader.csproj"
    Copy-Item -LiteralPath "$PSScriptRoot\Standard686.cs" -Destination "$base\Program.cs"
    & $dotnet restore $base --source $env:NUGET_PACKAGES -p:NuGetAudit=false
    if($LASTEXITCODE){throw 'Standard reader restore failed'}
    & $dotnet run --no-restore --project $base -- $root $Game
    if($LASTEXITCODE){throw 'Standard rig inspection failed'}
} finally {
    foreach($k in $names){[Environment]::SetEnvironmentVariable($k,$previous[$k],'Process')}
}
