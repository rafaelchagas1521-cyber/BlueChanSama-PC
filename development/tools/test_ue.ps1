param([string]$Engine='C:\GameDev\Unreal\UE_4.26')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$cmd=Join-Path $Engine 'Engine/Binaries/Win64/UE4Editor-Cmd.exe'
$dir=Join-Path $root 'build/SBTest'
New-Item -ItemType Directory -Force -Path "$dir/Content","$dir/Config" | Out-Null
Copy-Item "$root/SB/Config/DefaultGame.ini" "$dir/Config/DefaultGame.ini"
$project=Get-Content "$root/SB/SB.uproject" -Raw | ConvertFrom-Json
$project.Plugins=@($project.Plugins | Where-Object Name -ne KawaiiPhysics)+@(@{Name='PythonScriptPlugin';Enabled=$true},@{Name='EditorScriptingUtilities';Enabled=$true})
$project | ConvertTo-Json -Depth 5 | Set-Content "$dir/SBTest.uproject" -Encoding ascii
& $cmd "$dir/SBTest.uproject" -run=pythonscript "-script=$PSScriptRoot/ue_import.py" -unattended -nop4 -nosplash -AllowCommandletRendering -d3d11 -nosound -NoPause -stdout
if ($LASTEXITCODE -or !(Select-String -Path "$dir/Saved/Logs/SBTest.log" -SimpleMatch 'D_IMPORT_OK' -Quiet)) {throw 'Check SBTest/Saved/Logs/SBTest.log'}
