# The mock kit is forced to simulation even with -Simular:$false.
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$build=Join-Path (Split-Path $PSScriptRoot -Parent) 'build'
$kit=Join-Path $build ("test-690-"+[guid]::NewGuid().ToString('N'))
$mock="$kit\simulacao"
$main="$mock\DragonD_Experimental"
$noble="$mock\DragonD_Noble_Experimental"
if(Test-Path -LiteralPath $kit){throw 'Expected a fresh test folder'}
@'
import csv
import json
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from kit690 import prepare, digest, verify_reports
kit = Path(sys.argv[2])
kit.mkdir()
previous = kit / 'previous'
baseline = kit / 'old-89'
outfit = kit / 'new-90'
manifest = previous / 'hashes.csv'
rows = []
for version, module in [('67', '01_Materials'), ('82', '04_Hair'), ('89', '02_Outfit'),
                        ('85', '03_Face'), ('87', '05_Noble'), ('88', '05_Noble'), ('90', '02_Outfit')]:
    folder = outfit if version == '90' else previous / version
    folder.mkdir(parents=True)
    for ext in ('pak', 'ucas', 'utoc'):
        name = f'DragonD_{module}_P.{ext}'
        # Allow the small pak stub to be identical across versions.
        f = folder / name
        f.write_bytes(((version if ext != 'pak' else '') + name).encode('ascii'))
        if version != '90':
            rows.append([version + '/' + name, digest(f)])
baseline.mkdir()
for file in (previous / '89').iterdir():
    (baseline / file.name).write_bytes(file.read_bytes())
# Even an unexpected Noble trio in the source folder must never be staged.
for file in (previous / '87').iterdir():
    (baseline / file.name).write_bytes(b'legacy-' + file.read_bytes())
with manifest.open('w', encoding='ascii', newline='') as stream:
    csv.writer(stream).writerows([['Id','Hash'], *sorted(rows)])
trusted = digest(manifest)
prior = baseline / 'DragonD_02_Outfit_P.ucas'
saved = prior.read_bytes()
for tag, source, match in [
    ('manifest', outfit, 'Unexpected V6.8.9 manifest'),
    ('stale', baseline, 'Unchanged outfit content'),
    ('changed', outfit, 'Changed V6.8.9 archive 89'),
]:
    (kit / tag).mkdir()
    if tag == 'changed':
        prior.write_bytes(b'changed')
    try:
        prepare(kit / tag, previous, baseline, source, fixture_digest='bad' if tag == 'manifest' else trusted)
    except ValueError as error:
        if match not in str(error):
            raise
        print('PASS blocked builder', tag)
    else:
        raise RuntimeError('Fixture passed unexpectedly: ' + tag)
    finally:
        prior.write_bytes(saved)
prepare(kit, previous, baseline, outfit, fixture_digest=trusted)
staged = kit / 'dados'
file = 'DragonD_02_Outfit_P.ucas'
approved = dict(outfit_sha256=digest(staged / '90' / file).lower(), variants=2, joint_check=True,
                hand_poses=51, clothing_check=True, hair_preserved=True, coverage_check=True, boots_check=True)
reports = kit / 'Outfit690'
reports.mkdir()

def check_report(data, reject=None):
    (reports / 'approved.json').write_text(json.dumps(data), encoding='utf-8-sig')
    try:
        verify_reports(staged / '90', root=kit)
    except ValueError as error:
        if not reject or reject not in str(error):
            raise
        print('PASS blocked', reject)
    else:
        if reject:
            raise RuntimeError('Accepted bad report: ' + reject)
        print('PASS approved outfit with', data['hand_poses'], 'poses')

check_report(approved)
check_report(dict(approved, hand_poses=52))
check_report(dict(approved, outfit_sha256=digest(prior)), 'Stale V6.9.0 outfit report')
check_report(dict(approved, variants=1), 'Missing outfit variants')
check_report(dict(approved, hand_poses=50), 'Incomplete hand poses')
for field in ('joint_check', 'clothing_check', 'hair_preserved', 'coverage_check', 'boots_check'):
    for invalid in False, 1, 'true':
        check_report({**approved, field: invalid}, f'Missing approval for {field}')
    check_report({k: v for k, v in approved.items() if k != field}, f'Missing approval for {field}')
'@ | python -B - $PSScriptRoot $kit
if($LASTEXITCODE){throw 'Fixture assembly failed'}
foreach($folder in $main,$noble,"$kit\ensaio"){[void][IO.Directory]::CreateDirectory($folder)}
$prior=@{'01_Materials'='67';'02_Outfit'='89';'03_Face'='85';'04_Hair'='82';'05_Noble'='88'}
foreach($key in $prior.Keys){
    $dest=if($key -eq '05_Noble'){$noble}else{$main}
    Copy-Item -Path "$kit\previous\$($prior[$key])\DragonD_$($key)_P.*" -Destination $dest
}
[IO.File]::WriteAllText("$mock\other-mod.txt",'sentinel')
$hashes=@{}
Import-Csv -LiteralPath "$kit\dados\hashes.csv" | ForEach-Object {$hashes[$_.Id]=$_.Hash}
if($hashes.Count -ne 18){throw 'Manifest incomplete'}
$packages=@(Get-ChildItem -Path "$kit\dados\*\DragonD_*" -File)
if($packages.Count -ne 6 -or ($packages|Where-Object Name -notmatch 'DragonD_02_Outfit_')){throw 'Wrong payload'}
if(@(Get-ChildItem "$kit\*.cmd").Count -ne 3 -or (Get-ChildItem "$kit\[23]*.cmd")){throw 'Unexpected launchers'}
foreach($name in 'Escolher','1-Testar-V6.9.0','4-Voltar-V6.8.9'){
    if(!(Test-Path -LiteralPath "$kit\$name.cmd" -PathType Leaf)){throw "Missing launcher $name"}
}
if(!(Select-String -LiteralPath "$kit\Trocar.ps1" -Pattern "if('yes' -ne 'no'){" -SimpleMatch)){throw 'Isolation missing'}
function Confirm-OutfitFixture($Body){
    $expected=@('67',$Body,'85','82','88')
    $actual=@(Get-ChildItem -LiteralPath $mock -Recurse -File -Force)
    if($actual.Count -ne 16 -or (Get-Content -LiteralPath "$mock\other-mod.txt") -ne 'sentinel'){throw 'Other files changed'}
    foreach($file in $actual){
        if($file.Name -eq 'other-mod.txt'){continue}
        if($file.Name -notmatch '^DragonD_0([1-5])_'){throw 'Unexpected file'}
        $version=$expected[([int]$Matches[1]-1)]
        if($hashes["$version/$($file.Name)"] -ne (Get-FileHash -LiteralPath $file.FullName).Hash){throw "Wrong hash at $file"}
    }
}
function Test-OutfitChange($Mode,$Body,$Moved){
    $before=@(Get-ChildItem -Path "$kit\ensaio\*\anterior\*\DragonD_*" -File -ErrorAction SilentlyContinue)
    if($Mode -match '^[0-4]$'){
        $Mode | & "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File "$kit\Trocar.ps1" -Modo Menu > $null
        if($LASTEXITCODE){throw "Menu $Mode failed"}
    }else{
        & "$kit\Trocar.ps1" -Simular:$false -Modo $Mode 6>$null
    }
    Confirm-OutfitFixture $Body
    $after=@(Get-ChildItem -Path "$kit\ensaio\*\anterior\*\DragonD_*" -File -ErrorAction SilentlyContinue)
    if($after.Count -ne $before.Count+$Moved -or ($after | Where-Object Name -notmatch 'DragonD_02_Outfit_')){throw "Wrong backup set for $Mode"}
    if($Moved){
        $priorBody=if($Body -eq '90'){'89'}else{'90'}
        foreach($f in $after){
            if($f.FullName -in $before.ForEach({$_.FullName})){continue}
            if((Get-FileHash -LiteralPath $f.FullName).Hash -ne $hashes["$priorBody/$($f.Name)"]){throw 'Incorrect backup'}
        }
    }
    Write-Output "PASS $Mode body=$Body moved=$Moved"
}
function Test-OutfitBlock($Mode,$Match){
    $problem=''
    try{& "$kit\Trocar.ps1" -Simular -Modo $Mode 6>$null}catch{$problem=$_.Exception.Message}
    if(!$problem -or $problem -notmatch $Match){throw "Expected rejection $Match, got $problem"}
    Write-Output "PASS blocked $Mode $Match"
}
foreach($ext in 'pak','ucas','utoc'){
    $file="DragonD_05_Noble_P.$ext"
    $approved=(Get-FileHash -LiteralPath "$kit\previous\88\$file").Hash
    if($hashes["88/$file"] -ne $approved -or $hashes.ContainsKey("87/$file")){throw 'Wrong Noble reference'}
}
$state=(& "$kit\Trocar.ps1" -Modo Estado 6>&1 | Out-String)
if($state -notmatch '02_Outfit +V6\.8\.9' -or $state -notmatch '05_Noble +V6\.8\.8'){throw 'Wrong old state'}
Test-OutfitChange Estado 89 0
Test-OutfitChange Teste 90 3
Test-OutfitChange Teste 90 0
$state=(& "$kit\Trocar.ps1" -Modo Estado 6>&1 | Out-String)
if($state -notmatch '02_Outfit +V6\.9\.0' -or $state -notmatch '05_Noble +V6\.8\.8'){throw 'Wrong new state'}
Test-OutfitChange Voltar 89 3
Test-OutfitChange Voltar 89 0
Test-OutfitChange 1 90 3
Test-OutfitChange 2 90 0
Test-OutfitChange 3 90 0
Test-OutfitChange 4 89 3
Test-OutfitChange 0 89 0
foreach($mode in 'Cabelo','Roupa'){Test-OutfitBlock $mode $mode}
# Deny deletion of the last file. The first two replacements must roll back.
foreach($mode in 'Teste','Voltar'){
    $handle=[IO.File]::Open("$main\DragonD_02_Outfit_P.utoc",'Open','Read','Read')
    try{Test-OutfitBlock $mode 'Move'}finally{$handle.Dispose()}
    if($mode -eq 'Teste'){
        Confirm-OutfitFixture 89
        Test-OutfitChange Teste 90 3
    }else{
        Confirm-OutfitFixture 90
        Test-OutfitChange Voltar 89 3
    }
}
if(@(Get-ChildItem -Path "$kit\ensaio\*\rejeitado\*\DragonD_02_Outfit*" -File).Count -ne 4){throw 'Expected two interrupted swaps'}
Copy-Item -Path "$kit\new-90\*.utoc" -Destination $main -Force
Test-OutfitBlock Teste '02_Outfit'
Copy-Item -Path "$kit\previous\89\DragonD_02_*.utoc" -Destination $main -Force
$target="$kit\dados\90\DragonD_02_Outfit_P.ucas"
[IO.File]::WriteAllText($target,'invalid')
Test-OutfitBlock Teste 'Arquivo inv'
Confirm-OutfitFixture 89
Copy-Item -Path "$kit\new-90\*.ucas" -Destination $target -Force
foreach($key in $prior.Keys){
    $name="DragonD_$($key)_P.ucas"
    $dest=if($key -eq '05_Noble'){$noble}else{$main}
    [IO.File]::WriteAllText("$dest\$name",'custom')
    Test-OutfitBlock Teste $key
    if((Get-Content -LiteralPath "$dest\$name") -ne 'custom'){throw "Custom $key changed"}
    Copy-Item -LiteralPath "$kit\previous\$($prior[$key])\$name" -Destination $dest -Force
}
Confirm-OutfitFixture 89
Copy-Item -LiteralPath "$kit\previous\87\DragonD_05_Noble_P.ucas" -Destination $noble -Force
Test-OutfitBlock Teste '05_Noble'
Copy-Item -LiteralPath "$kit\previous\88\DragonD_05_Noble_P.ucas" -Destination $noble -Force
Confirm-OutfitFixture 89
[IO.File]::WriteAllText("$main\unknown.txt",'extra')
Test-OutfitBlock Teste 'inesperado'
if((Get-Content -LiteralPath "$main\unknown.txt") -ne 'extra'){throw 'Unexpected data removed'}
[IO.File]::AppendAllText("$kit\dados\hashes.csv",'modified')
Test-OutfitBlock Teste 'Lista de verifica'
if(Test-Path -LiteralPath "$kit\copias"){throw 'Real backup path used'}
Write-Output "PASS isolated outfit fixtures in $kit"
