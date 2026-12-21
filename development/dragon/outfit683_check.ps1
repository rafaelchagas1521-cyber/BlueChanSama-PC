param([switch]$Refit684,[switch]$Refit689,[switch]$Refit690,[switch]$BuildOnly)
if(([int]$Refit684.IsPresent + [int]$Refit689.IsPresent + [int]$Refit690.IsPresent) -gt 1){throw 'Choose one outfit version'}
$version=if($Refit690){'Outfit690'}elseif($Refit689){'Outfit689'}elseif($Refit684){'Outfit684'}else{'Outfit683'}
$ErrorActionPreference='Stop'
$here=Join-Path (Split-Path $PSScriptRoot -Parent) "build\$version\Reader"
New-Item -ItemType Directory -Path $here -Force | Out-Null
Copy-Item -LiteralPath "$PSScriptRoot/Reader/Reader.csproj" -Destination $here
Copy-Item -LiteralPath "$PSScriptRoot/outfit683.cs" -Destination (Join-Path $here 'Program.cs')
$env:DOTNET_ROOT=Join-Path (Split-Path $PSScriptRoot -Parent) '.local\sdk'
$env:DOTNET_CLI_HOME=$here
$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
$env:DOTNET_GENERATE_ASPNET_CERTIFICATE='false'
$env:NUGET_PACKAGES=Join-Path (Split-Path $PSScriptRoot -Parent) '.local\nuget'
$cli=Join-Path $env:DOTNET_ROOT 'dotnet.exe'
& $cli restore $here --source $env:NUGET_PACKAGES -p:NuGetAudit=false
if($LASTEXITCODE){throw "restore failed"}
if ($BuildOnly) { & $cli build --no-restore $here } else { & $cli run --no-restore --project $here -- (Split-Path $PSScriptRoot -Parent) $version }
if($LASTEXITCODE){throw "validation failed"}
