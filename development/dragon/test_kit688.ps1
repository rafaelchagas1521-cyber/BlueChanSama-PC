# The mock kit is forced to simulation even with -Simular:$false.
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$build=Join-Path (Split-Path $PSScriptRoot -Parent) 'build'
$kit=Join-Path $build ("test-688-"+[guid]::NewGuid().ToString('N'))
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
from kit688 import prepare, digest, verify_reports
kit = Path(sys.argv[2])
kit.mkdir()
previous, noble = kit / 'previous', kit / 'noble'
manifest = previous / 'hashes.csv'
rows = []
for version, modules in {'67': ('01_Materials',), '82': ('04_Hair',),
                         '84': ('02_Outfit',), '85': ('03_Face',), '86': ('05_Noble',), '87': ('05_Noble',),
                         '88': ('05_Noble',)}.items():
    folder = noble if version == '88' else previous / version
    folder.mkdir(parents=True)
    for module in modules:
        for ext in ('pak', 'ucas', 'utoc'):
            name = f'DragonD_{module}_P.{ext}'
            # Allow the small pak stub to be identical across versions.
            f = folder / name
            f.write_bytes(((version if ext != 'pak' else '') + name).encode('ascii'))
            if version != '88':
                rows.append([version + '/' + name, digest(f)])
with manifest.open('w', encoding='ascii', newline='') as stream:
    csv.writer(stream).writerows([['Id','Hash'], *sorted(rows)])
trusted = digest(manifest)
prior = previous / '87' / 'DragonD_05_Noble_P.ucas'
saved = prior.read_bytes()
for tag, source, match in [
    ('manifest', noble, 'Unexpected V6.8.7 manifest'),
    ('stale', previous / '87', 'Unchanged Noble content'),
    ('changed', noble, 'Changed V6.8.7 archive 87'),
]:
    (kit / tag).mkdir()
    if tag == 'changed':
        prior.write_bytes(b'changed')
    try:
        prepare(kit / tag, previous, source, fixture_digest='bad' if tag == 'manifest' else trusted)
    except ValueError as error:
        if match not in str(error):
            raise
        print('PASS blocked builder', tag)
    else:
        raise RuntimeError('Fixture passed unexpectedly: ' + tag)
    finally:
        prior.write_bytes(saved)
prepare(kit, previous, noble, fixture_digest=trusted)
staged = kit / 'dados'
file = 'DragonD_05_Noble_P.ucas'
tag = digest(staged / '88' / file).lower()
old = digest(staged / '87' / file).lower()
front = dict(hair_sha256=tag, eye_rays_per_pose=252, poses=[dict(eyes_hit=[], hits={}) for _ in range(19)],
             profile_688=dict(exposed_cap_samples=0, exposed_bun_samples=0))
rear = dict(hair_sha256=tag, previous_sha256=old, identical=True)
reports = kit / 'Front688'
reports.mkdir()

def check_reports(f, r, reject=None):
    for name, data in [('front.json', f), ('rear.json', r)]:
        (reports / name).write_text(json.dumps(data), encoding='utf-8')
    try:
        verify_reports(staged / '88', previous=staged / '87', root=kit)
    except ValueError as error:
        if not reject or reject not in str(error):
            raise
        print('PASS blocked', reject)
    else:
        if reject:
            raise RuntimeError('Accepted bad report: ' + reject)
        print('PASS reports with', len(f['poses']), 'poses')

check_reports(front, rear)
check_reports(dict(front, poses=front['poses'] + [dict(eyes_hit=[], hits={})]), rear)
check_reports(dict(front, hair_sha256=old), rear, 'Stale V6.8.8 test report: front')
check_reports(front, dict(rear, hair_sha256=old), 'Stale V6.8.8 test report: rear')
check_reports(front, dict(rear, previous_sha256=tag), 'Stale V6.8.7 rear reference')
for invalid in False, 1, 'true':
    check_reports(front, dict(rear, identical=invalid), 'Rear geometry or physics changed')
for field in front['profile_688']:
    check_reports(dict(front, profile_688={**front['profile_688'], field: 1}), rear, 'Crown coverage')
check_reports(dict(front, profile_688={}), rear, 'Crown coverage')
check_reports(dict(front, eye_rays_per_pose=251), rear, 'Fringe clearance')
check_reports(dict(front, poses=front['poses'][:-1]), rear, 'Fringe clearance')
for bad in [dict(eyes_hit=[1], hits={}), dict(eyes_hit=[], hits={'brow': 1})]:
    check_reports(dict(front, poses=front['poses'] + [bad]), rear, 'Fringe clearance')
'@ | python -B - $PSScriptRoot $kit
if($LASTEXITCODE){throw 'Fixture assembly failed'}
foreach($folder in $main,$noble,"$kit\ensaio"){[void][IO.Directory]::CreateDirectory($folder)}
$prior=@{'01_Materials'='67';'02_Outfit'='84';'03_Face'='85';'04_Hair'='82';'05_Noble'='87'}
foreach($key in $prior.Keys){
    $dest=if($key -eq '05_Noble'){$noble}else{$main}
    Copy-Item -Path "$kit\previous\$($prior[$key])\DragonD_$($key)_P.*" -Destination $dest
}
[IO.File]::WriteAllText("$mock\other-mod.txt",'sentinel')
$hashes=@{}
Import-Csv -LiteralPath "$kit\dados\hashes.csv" | ForEach-Object {$hashes[$_.Id]=$_.Hash}
if($hashes.Count -ne 18){throw 'Manifest incomplete'}
$packages=@(Get-ChildItem -Path "$kit\dados\*\DragonD_*" -File)
if($packages.Count -ne 6 -or ($packages|Where-Object Name -notmatch 'DragonD_05_Noble_')){throw 'Wrong payload'}
if(@(Get-ChildItem "$kit\*.cmd").Count -ne 3 -or (Get-ChildItem "$kit\[23]*.cmd")){throw 'Unexpected launchers'}
if(!(Select-String -LiteralPath "$kit\Trocar.ps1" -Pattern "if('yes' -ne 'no'){" -SimpleMatch)){throw 'Isolation missing'}
function Confirm-NobleFixture($Hair){
    $expected=@('67','84','85','82',$Hair)
    $actual=@(Get-ChildItem -LiteralPath $mock -Recurse -File -Force)
    if($actual.Count -ne 16 -or (Get-Content -LiteralPath "$mock\other-mod.txt") -ne 'sentinel'){throw 'Other files changed'}
    foreach($file in $actual){
        if($file.Name -eq 'other-mod.txt'){continue}
        if($file.Name -notmatch '^DragonD_0([1-5])_'){throw 'Unexpected file'}
        $version=$expected[([int]$Matches[1]-1)]
        if($hashes["$version/$($file.Name)"] -ne (Get-FileHash -LiteralPath $file.FullName).Hash){throw "Wrong hash at $file"}
    }
}
function Test-NobleChange($Mode,$Hair,$Moved){
    $before=@(Get-ChildItem -Path "$kit\ensaio\*\anterior\*\DragonD_*" -File -ErrorAction SilentlyContinue)
    if($Mode -match '^[0-4]$'){
        $Mode | & "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File "$kit\Trocar.ps1" -Modo Menu > $null
        if($LASTEXITCODE){throw "Menu $Mode failed"}
    }else{
        & "$kit\Trocar.ps1" -Simular:$false -Modo $Mode 6>$null
    }
    Confirm-NobleFixture $Hair
    $after=@(Get-ChildItem -Path "$kit\ensaio\*\anterior\*\DragonD_*" -File -ErrorAction SilentlyContinue)
    if($after.Count -ne $before.Count+$Moved -or ($after | Where-Object Name -notmatch 'DragonD_05_Noble_')){throw "Wrong backup set for $Mode"}
    if($Moved){
        $priorHair=if($Hair -eq '88'){'87'}else{'88'}
        foreach($f in $after){
            if($f.FullName -in $before.ForEach({$_.FullName})){continue}
            if((Get-FileHash -LiteralPath $f.FullName).Hash -ne $hashes["$priorHair/$($f.Name)"]){throw 'Incorrect backup'}
        }
    }
    Write-Output "PASS $Mode hair=$Hair moved=$Moved"
}
function Test-NobleBlock($Mode,$Match){
    $problem=''
    try{& "$kit\Trocar.ps1" -Simular -Modo $Mode 6>$null}catch{$problem=$_.Exception.Message}
    if(!$problem -or $problem -notmatch $Match){throw "Expected rejection $Match, got $problem"}
    Write-Output "PASS blocked $Mode $Match"
}
Test-NobleChange Estado 87 0
Test-NobleChange Teste 88 3
Test-NobleChange Teste 88 0
Test-NobleChange Voltar 87 3
Test-NobleChange Voltar 87 0
Test-NobleChange 1 88 3
Test-NobleChange 2 88 0
Test-NobleChange 3 88 0
Test-NobleChange 4 87 3
Test-NobleChange 0 87 0
foreach($mode in 'Cabelo','Roupa'){Test-NobleBlock $mode $mode}
# Deny deletion of the last file. The first two replacements must roll back.
foreach($mode in 'Teste','Voltar'){
    $handle=[IO.File]::Open("$noble\DragonD_05_Noble_P.utoc",'Open','Read','Read')
    try{Test-NobleBlock $mode 'Move'}finally{$handle.Dispose()}
    if($mode -eq 'Teste'){
        Confirm-NobleFixture 87
        Test-NobleChange Teste 88 3
    }else{
        Confirm-NobleFixture 88
        Test-NobleChange Voltar 87 3
    }
}
if(@(Get-ChildItem -Path "$kit\ensaio\*\rejeitado\*\DragonD_05_Noble*" -File).Count -ne 4){throw 'Expected two interrupted swaps'}
Copy-Item -Path "$kit\noble\*.utoc" -Destination $noble -Force
Test-NobleBlock Teste '05_Noble'
Copy-Item -Path "$kit\previous\87\DragonD_05_*.utoc" -Destination $noble -Force
$target="$kit\dados\88\DragonD_05_Noble_P.ucas"
[IO.File]::WriteAllText($target,'invalid')
Test-NobleBlock Teste 'Arquivo inv'
Confirm-NobleFixture 87
Copy-Item -Path "$kit\noble\*.ucas" -Destination $target -Force
foreach($key in $prior.Keys){
    $name="DragonD_$($key)_P.ucas"
    $dest=if($key -eq '05_Noble'){$noble}else{$main}
    [IO.File]::WriteAllText("$dest\$name",'custom')
    Test-NobleBlock Teste $key
    if((Get-Content -LiteralPath "$dest\$name") -ne 'custom'){throw "Custom $key changed"}
    Copy-Item -LiteralPath "$kit\previous\$($prior[$key])\$name" -Destination $dest -Force
}
Confirm-NobleFixture 87
[IO.File]::WriteAllText("$main\unknown.txt",'extra')
Test-NobleBlock Teste 'inesperado'
if((Get-Content -LiteralPath "$main\unknown.txt") -ne 'extra'){throw 'Unexpected data removed'}
[IO.File]::AppendAllText("$kit\dados\hashes.csv",'modified')
Test-NobleBlock Teste 'Lista de verifica'
if(Test-Path -LiteralPath "$kit\copias"){throw 'Real backup path used'}
Write-Output "PASS isolated Noble fixtures in $kit"
