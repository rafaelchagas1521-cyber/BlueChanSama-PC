# Exercise the real builder and switcher against tiny, isolated fixtures only.
param([switch]$Refit684)
$current=if($Refit684){'84'}else{'83'}
$body=if($Refit684){'83'}else{'68'}
$hair=if($Refit684){'83'}else{'82'}
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$build=Join-Path (Split-Path $PSScriptRoot -Parent) 'build'
$kit=Join-Path $build ("test-6$current-"+[guid]::NewGuid().ToString('N'))
$mock="$kit\simulacao"
$main="$mock\DragonD_Experimental"
$noble="$mock\DragonD_Noble_Experimental"
if(Test-Path -LiteralPath $kit){throw 'Expected a fresh test folder'}
@"
import csv
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from kit683 import MODULES, REFIT_MODULES, digest, prepare
refit = '$current' == '84'
kit = Path(sys.argv[2])
kit.mkdir()
previous = kit / 'fixtures'
manifest = previous / 'hashes.csv'
outfit, noble = kit / 'outfit', kit / 'noble'
rows = []
for version, modules in (REFIT_MODULES if refit else MODULES).items():
    for module in modules:
        folder = previous / version
        if version == '67':
            folder = kit / 'immutable'
        if version == '$current':
            folder = outfit if module == '02_Outfit' else noble
        folder.mkdir(parents=True, exist_ok=True)
        for ext in ('pak', 'ucas', 'utoc'):
            name = 'DragonD_' + module + '_P.' + ext
            f = folder / name
            f.write_bytes(((version if ext != 'pak' else '') + name).encode('ascii'))
            if version != '$current':
                rows.append([version + '/' + name, digest(f)])
with manifest.open('w', encoding='ascii', newline='') as stream:
    csv.writer(stream).writerows([['Id','Hash'], *rows])
for tag, args in [('old02', (previous / '$body', noble)), ('old05', (outfit, previous / '$hair'))]:
    (kit / tag).mkdir()
    try:
        prepare(kit / tag, previous, *args, digest(manifest), refit=refit)
    except ValueError as error:
        if 'content still present' not in str(error):
            raise
    else:
        raise RuntimeError('Stale payload passed the builder')
prepare(kit, previous, outfit, noble, digest(manifest), refit=refit)
"@ | python -B - $PSScriptRoot $kit
if($LASTEXITCODE){throw 'Fixture assembly failed'}
foreach($folder in $main,$noble){[void][IO.Directory]::CreateDirectory($folder)}
Copy-Item -Path "$kit\immutable\*","$kit\fixtures\$body\DragonD_02_*","$kit\fixtures\82\DragonD_04_*" -Destination $main
Copy-Item -Path "$kit\fixtures\$hair\DragonD_05_*" -Destination $noble
[IO.File]::WriteAllText("$mock\other-mod.txt",'sentinel')
$hashes=@{}
Import-Csv -LiteralPath "$kit\dados\hashes.csv" | ForEach-Object {$hashes[$_.Id]=$_.Hash}
if($hashes.Count -ne 21){throw 'Manifest incomplete'}
if(@(Get-ChildItem "$kit\dados\*\DragonD_*").Count -ne 12){throw 'Unexpected package count'}
function Confirm-DragonFixture($Outfit,$Hair){
    $expected=@('67',$Outfit,'67','82',$Hair)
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
    if($after.Count -ne $before.Count+$Moved -or ($after | Where-Object Name -match 'DragonD_0[134]_')){throw "Wrong backup set for $Mode"}
    Write-Output "PASS $Mode body=$Outfit hair=$Hair moved=$Moved"
}
function Test-DragonBlock($Match){
    $problem=''
    try{& "$kit\Trocar.ps1" -Simular -Modo Teste 6>$null}catch{$problem=$_.Exception.Message}
    if(!$problem -or $problem -notmatch $Match){throw "Expected rejection $Match, got $problem"}
    Write-Output "PASS blocked $Match"
}
[void][IO.Directory]::CreateDirectory("$kit\ensaio")
Test-DragonFixture Estado $body $hair 0
Test-DragonFixture Teste $current $current 6
Test-DragonFixture Teste $current $current 0
Test-DragonFixture Cabelo $body $current 3
Test-DragonFixture Roupa $current $hair 6
Test-DragonFixture Teste $current $current 3
Test-DragonFixture Voltar $body $hair 6
Test-DragonFixture Cabelo $body $current 3
Test-DragonFixture Voltar $body $hair 3
Test-DragonFixture Roupa $current $hair 3
Test-DragonFixture Voltar $body $hair 3
Test-DragonFixture Voltar $body $hair 0
# A read lock on a later file forces a rollback after module 02 has moved.
$handle=[IO.File]::Open("$noble\DragonD_05_Noble_P.ucas",'Open','Read','Read')
try{Test-DragonBlock 'Move'}finally{$handle.Dispose()}
Confirm-DragonFixture $body $hair
$corrupt="$kit\dados\$current\DragonD_05_Noble_P.utoc"
[IO.File]::WriteAllText($corrupt,'invalid')
Test-DragonBlock 'Arquivo inválido'
Confirm-DragonFixture $body $hair
Copy-Item -LiteralPath "$kit\noble\DragonD_05_Noble_P.utoc" -Destination $corrupt -Force
foreach($key in '01_Materials','03_Face','04_Hair'){
    $name="DragonD_$($key)_P.ucas"
    $original=if($key -eq '04_Hair'){"$kit\fixtures\82\$name"}else{"$kit\immutable\$name"}
    [IO.File]::WriteAllText("$main\$name",'custom')
    Test-DragonBlock $key
    if((Get-Content -LiteralPath "$main\$name") -ne 'custom'){throw "Custom $key changed"}
    Copy-Item -LiteralPath $original -Destination $main -Force
}
Confirm-DragonFixture $body $hair
[IO.File]::WriteAllText("$main\unknown.txt",'extra')
Test-DragonBlock 'Conteúdo inesperado'
if((Get-Content -LiteralPath "$main\unknown.txt") -ne 'extra'){throw 'Unexpected data removed'}
[IO.File]::AppendAllText("$kit\dados\hashes.csv",'modified')
Test-DragonBlock 'Lista de verificação inválida'
if(Test-Path -LiteralPath "$kit\copias"){throw 'Real backup path used'}
Write-Output "PASS isolated fixtures in $kit"
