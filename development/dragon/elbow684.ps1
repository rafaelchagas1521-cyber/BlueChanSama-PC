# Compile a standalone test against the engine's local CPU solver. This binary
# lives under build/Collision684 and is never packaged with 02 or 05.
param(
    [switch]$Hip,[switch]$Drape,[switch]$Arc,
    [string]$Game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade',
    [string]$Python='C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe'
)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$number=if($Arc){'687'}elseif($Drape){'686'}elseif($Hip){'685'}else{'684'}
$fixture=Join-Path $root "build\Collision$number"
$flags=@()
if($Arc){$flags+=@('--arc')}elseif($Drape){$flags+=@('--drape')}elseif($Hip){$flags+=@('--hip')}
$engine='C:\GameDev\Unreal\UE_4.26\Engine'
$physx="$engine\Source\ThirdParty\PhysX3"
$libs="$physx\Lib\Win64\VS2015"
$vcvars='C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'
$pathBefore=$env:Path
$gameBefore=$env:D_CONTACT_GAME
New-Item -Path $fixture -ItemType Directory -Force | Out-Null
Push-Location -LiteralPath $fixture
try {
    $env:Path="$engine\Binaries\ThirdParty\PhysX3\Win64\VS2015;$pathBefore"
    $env:D_CONTACT_GAME=(Resolve-Path -LiteralPath "$Game\SB\Content\Paks").Path
    & cmd.exe /d /c "call ""$vcvars"" >nul && cl.exe /nologo /std:c++17 /DNDEBUG /O2 /EHsc /MD /I$physx\NvCloth\include /I$physx\NvCloth\extensions\include /I$physx\PxShared\include /I$physx\PxShared\src\foundation\include ..\..\dragon\elbow684.cpp $libs\NvCloth_x64.lib $libs\PxFoundation_x64.lib /Fe:elbow684.exe"
    if ($LASTEXITCODE) {throw "NvCloth test compilation failed: $LASTEXITCODE"}
    & $Python -B "$PSScriptRoot\elbow684.py" @flags
    if ($LASTEXITCODE) {throw "Arm sweep test failed: $LASTEXITCODE"}
    if($Arc -or $Drape -or $Hip){
        $verified=Get-Content "$fixture\elbow$number.json" -Raw|ConvertFrom-Json
        $hair=Get-FileHash -LiteralPath "$root\build\Flux$number\Stage\WindowsNoEditor\SB\Content\Paks\pakchunk8245-WindowsNoEditor.ucas"
        if(!$verified.passed -or $verified.sha256.hair -ne $hair.Hash){throw 'Solver read the wrong package'}
    }
} finally {
    Pop-Location
    $env:Path=$pathBefore
    $env:D_CONTACT_GAME=$gameBefore
}
