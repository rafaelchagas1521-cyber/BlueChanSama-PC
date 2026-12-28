$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$dir="$root\build\SBTest"
$uproject="$dir\SBTest.uproject"
$settings=Get-Content -LiteralPath $uproject -Raw | ConvertFrom-Json
$shipping=$settings | ConvertTo-Json -Depth 5 | ConvertFrom-Json
$shipping.Plugins=@()
try {
    $shipping | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $uproject -Encoding ascii
    & 'C:\GameDev\Unreal\UE_4.26\Engine\Build\BatchFiles\RunUAT.bat' BuildCookRun "-project=$uproject" -installed -nop4 -platform=Win64 -clientconfig=Shipping -cook -stage -pak -iostore -archive "-archivedirectory=$root\build\TestStage" -unattended -nocompileeditor -utf8output
    if ($LASTEXITCODE) {throw "BuildCookRun: $LASTEXITCODE"}
} finally {
    $settings | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $uproject -Encoding ascii
}
