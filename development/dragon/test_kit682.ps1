# Exercise the real builder and switcher against tiny, isolated fixtures only.
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$build=Join-Path (Split-Path $PSScriptRoot -Parent) 'build'
$kit=Join-Path $build ('test-682-'+[guid]::NewGuid().ToString('N'))
$mock="$kit\simulacao"
$main="$mock\DragonD_Experimental"
$noble="$mock\DragonD_Noble_Experimental"
if(Test-Path -LiteralPath $kit){throw 'Expected a fresh test folder'}
@"
import csv
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from kit682 import MODULES, digest, prepare
kit = Path(sys.argv[2])
kit.mkdir()
previous = kit / 'fixtures'
manifest = previous / 'hashes.csv'
rows = []
for version, modules in MODULES.items():
    folder = previous / version
    folder.mkdir(parents=True)
    for module in modules:
        for ext in ('pak', 'ucas', 'utoc'):
            name = 'DragonD_' + module + '_P.' + ext
            f = folder / name
            f.write_bytes(((version if ext != 'pak' else '') + name).encode('ascii'))
            if version != '82':
                rows.append([version + '/' + name, digest(f)])
with manifest.open('w', encoding='ascii', newline='') as stream:
    csv.writer(stream).writerows([['Id','Hash'], *rows])
prepare(kit, previous, previous/'82', previous/'82', digest(manifest))
"@ | python -B - $PSScriptRoot $kit
if($LASTEXITCODE){throw 'Fixture assembly failed'}
foreach($folder in $main,$noble){[void][IO.Directory]::CreateDirectory($folder)}
Copy-Item -Path "$kit\fixtures\67\*","$kit\fixtures\81\DragonD_04_*" -Destination $main
Copy-Item -Path "$kit\fixtures\81\DragonD_05_*" -Destination $noble
[IO.File]::WriteAllText("$mock\other-mod.txt",'sentinel')
$hashes=@{}
Import-Csv -LiteralPath "$kit\dados\hashes.csv" | ForEach-Object {$hashes[$_.Id]=$_.Hash}
if($hashes.Count -ne 24){throw 'Manifest incomplete'}
if(@(Get-ChildItem "$kit\dados\*\DragonD_*").Count -ne 18){throw 'Unexpected package count'}
function Confirm-DragonFixture($Outfit,$Hair){
    $expected=@('67',$Outfit,'67',$Hair,$Hair)
    $actual=@(Get-ChildItem -LiteralPath $mock -Recurse -File -Force)
    if($actual.Count -ne 16 -or (Get-Content -LiteralPath "$mock\other-mod.txt") -ne 'sentinel'){throw 'Other files changed'}
    foreach($file in $actual){
        if($file.Name -eq 'other-mod.txt'){continue}
        if($file.Name -notmatch '^DragonD_0([1-5])_'){throw 'Unexpected file'}
        $version=$expected[([int]$Matches[1]-1)]
        if($hashes["$version/$($file.Name)"] -ne (Get-FileHash -LiteralPath $file.FullName).Hash){throw "Wrong hash at $file"}
    }
}
function Test-DragonFixture($Mode,$Outfit,$Hair,$Moved){
    $before=@(Get-ChildItem -Path "$kit\ensaio\*\anterior\*\DragonD_*" -File -ErrorAction SilentlyContinue)
    & "$kit\Trocar.ps1" -Simular -Modo $Mode 6>$null
    Confirm-DragonFixture $Outfit $Hair
    $after=@(Get-ChildItem -Path "$kit\ensaio\*\anterior\*\DragonD_*" -File -ErrorAction SilentlyContinue)
    if($after.Count -ne $before.Count+$Moved -or ($after | Where-Object Name -match 'DragonD_0[13]_')){throw "Wrong backup set for $Mode"}
    Write-Output "PASS $Mode body=$Outfit hair=$Hair moved=$Moved"
}
function Test-DragonBlock($Match){
    $problem=''
    try{& "$kit\Trocar.ps1" -Simular -Modo Teste 6>$null}catch{$problem=$_.Exception.Message}
    if(!$problem -or $problem -notmatch $Match){throw "Expected rejection $Match, got $problem"}
    Write-Output "PASS blocked $Match"
}
[void][IO.Directory]::CreateDirectory("$kit\ensaio")
Test-DragonFixture Estado 67 81 0
Test-DragonFixture Teste 68 82 9
Test-DragonFixture Teste 68 82 0
Test-DragonFixture Anterior 67 82 3
Test-DragonFixture Corpo 68 82 3
Test-DragonFixture Classico 68 81 6
Test-DragonFixture Cabelo 68 82 6
Test-DragonFixture Voltar 67 81 9
Test-DragonFixture Cabelo 67 82 6
Test-DragonFixture Classico 67 81 6
Test-DragonFixture Corpo 68 81 3
Test-DragonFixture Voltar 67 81 3
# A read lock on a later file forces a rollback after 02 and 04 have moved.
$handle=[IO.File]::Open("$noble\DragonD_05_Noble_P.ucas",'Open','Read','Read')
try{Test-DragonBlock 'Move'}finally{$handle.Dispose()}
Confirm-DragonFixture 67 81
Copy-Item -Path "$kit\fixtures\82\DragonD_05_*" -Destination $noble -Force
Test-DragonBlock 'incompatíveis'
Copy-Item -Path "$kit\fixtures\81\DragonD_05_*" -Destination $noble -Force
$corrupt="$kit\dados\82\DragonD_05_Noble_P.utoc"
[IO.File]::WriteAllText($corrupt,'invalid')
Test-DragonBlock 'Arquivo inválido'
Confirm-DragonFixture 67 81
Copy-Item -LiteralPath "$kit\fixtures\82\DragonD_05_Noble_P.utoc" -Destination $corrupt -Force
[IO.File]::WriteAllText("$main\DragonD_03_Face_P.ucas",'custom')
Test-DragonBlock '03_Face'
if((Get-Content -LiteralPath "$main\DragonD_03_Face_P.ucas") -ne 'custom'){throw 'Custom face changed'}
Copy-Item -LiteralPath "$kit\fixtures\67\DragonD_03_Face_P.ucas" -Destination $main -Force
[IO.File]::WriteAllText("$main\unknown.txt",'extra')
Test-DragonBlock 'Conteúdo inesperado'
if((Get-Content -LiteralPath "$main\unknown.txt") -ne 'extra'){throw 'Unexpected data removed'}
[IO.File]::AppendAllText("$kit\dados\hashes.csv",'modified')
Test-DragonBlock 'Lista de verificação inválida'
if(Test-Path -LiteralPath "$kit\copias"){throw 'Real backup path used'}
Write-Output "PASS isolated fixtures in $kit"
