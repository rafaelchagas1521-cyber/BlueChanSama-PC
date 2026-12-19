param(
    [ValidateSet('Study','Compare','Open','Check','Package')] [string]$Task='Check',
    [string]$Blender='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe',
    [string]$Engine="$env:USERPROFILE\Epic Games\UE_4.26",
    [string]$Game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade'
)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    New-Item -ItemType Directory -Force -Path build,.local/imports,SB/Content | Out-Null
    function Invoke-StudyStep([string]$File) {
        & $Blender -b --factory-startup --python-exit-code 1 -P "tools/$File.py"
        if ($LASTEXITCODE) { throw "$File failed" }
    }
    switch ($Task) {
        Check {
            foreach ($file in @($Blender,'.local/FModel/FModel.exe','.local/UEFormat/io_scene_ueformat/__init__.py','.local/FBX/addon/__init__.py','SB/Plugins/KawaiiPhysics/KawaiiPhysics.uplugin',"$Engine/Engine/Binaries/Win64/UE4Editor.exe","$Game/SB/Binaries/Win64/*Shipping.exe","$Game/SB/Content/Paks/pakchunk0-WindowsNoEditor.ucas")) {
                [pscustomobject]@{Found=(Test-Path $file);Path=$file}
            }
        }
        Study {
            foreach ($step in 'study','test_fbx','fit') { Invoke-StudyStep $step }
        }
        Open { & $Blender 'build/D-fit.blend' -P tools/plugins.py }
        Compare { Invoke-StudyStep 'compare' }
        Package {
            $uat=Join-Path $Engine 'Engine/Build/BatchFiles/RunUAT.bat'
            if (!(Test-Path $uat)) {throw 'RunUAT missing'}
            if (!(Get-ChildItem SB/Content -Recurse -Filter *.uasset)) {throw 'No imported assets'}
            & $uat BuildCookRun "-project=$PSScriptRoot\SB\SB.uproject" -installed -nop4 -platform=Win64 -clientconfig=Shipping -cook -stage -pak -iostore -archive "-archivedirectory=$PSScriptRoot\build\stage" -unattended
            if ($LASTEXITCODE) {throw 'Packaging failed'}
        }
    }
} finally { Pop-Location }

