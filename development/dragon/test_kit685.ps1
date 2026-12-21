# Exercise the joint test and restore operation only on isolated fixtures.
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$build=Join-Path (Split-Path $PSScriptRoot -Parent) 'build'
$kit=Join-Path $build ("test-685-"+[guid]::NewGuid().ToString('N'))
$mock="$kit\simulacao"
$main="$mock\DragonD_Experimental"
$noble="$mock\DragonD_Noble_Experimental"
if(Test-Path -LiteralPath $kit){throw 'Expected a fresh test folder'}
@'
import csv
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from kit683 import REFIT_MODULES, digest
from kit685 import prepare
kit = Path(sys.argv[2])
kit.mkdir()
previous = kit / 'previous'
archive, face, noble = (kit / k for k in ('archive', 'face', 'noble'))
manifest = previous / 'hashes.csv'
rows = []
for version, modules in {**REFIT_MODULES, '85': ('03_Face', '05_Noble')}.items():
    for module in modules:
        folder = previous / version
        if version == '67':
            folder = archive
        if version == '85':
            folder = face if module == '03_Face' else noble
        folder.mkdir(parents=True, exist_ok=True)
        for ext in ('pak', 'ucas', 'utoc'):
            name = 'DragonD_' + module + '_P.' + ext
            f = folder / name
            # The small .pak placeholder can be identical across versions.
            f.write_bytes(((version if ext != 'pak' else '') + name).encode('ascii'))
            if version != '85':
                rows.append([version + '/' + name, digest(f)])
with manifest.open('w', encoding='ascii', newline='') as stream:
    csv.writer(stream).writerows([['Id','Hash'], *sorted(rows)])
trusted = digest(manifest)
for tag, old, new03, new05, match in [
    ('stale03', archive, archive, noble, 'Unchanged content 03'),
    ('stale05', archive, face, previous / '84', 'Unchanged content 05'),
    ('wrong03', face, face, noble, 'Changed V6.8.4 archive 67'),
    ('manifest', archive, face, noble, 'Unexpected V6.8.4 manifest'),
]:
    (kit / tag).mkdir()
    try:
        prepare(kit / tag, previous, old, new03, new05, fixture_digest='bad' if tag == 'manifest' else trusted)
    except ValueError as error:
        if match not in str(error):
            raise
        print('PASS blocked builder', tag)
    else:
        raise RuntimeError('Fixture passed unexpectedly: ' + tag)
prepare(kit, previous, archive, face, noble, fixture_digest=trusted)
'@ | python -B - $PSScriptRoot $kit
if($LASTEXITCODE){throw 'Fixture assembly failed'}
foreach($folder in $main,$noble,"$kit\ensaio"){[void][IO.Directory]::CreateDirectory($folder)}
Copy-Item -Path "$kit\archive\*","$kit\previous\84\DragonD_02_*","$kit\previous\82\DragonD_04_*" -Destination $main
Copy-Item -Path "$kit\previous\84\DragonD_05_*" -Destination $noble
[IO.File]::WriteAllText("$mock\other-mod.txt",'sentinel')
$hashes=@{}
Import-Csv -LiteralPath "$kit\dados\hashes.csv" | ForEach-Object {$hashes[$_.Id]=$_.Hash}
if($hashes.Count -ne 21){throw 'Manifest incomplete'}
if(@(Get-ChildItem "$kit\dados\*\DragonD_*").Count -ne 12){throw 'Unexpected package count'}
if(@(Get-ChildItem "$kit\*.cmd").Count -ne 3 -or (Get-ChildItem "$kit\[23]*.cmd")){throw 'Unexpected launchers'}
if(!(Select-String -LiteralPath "$kit\Trocar.ps1" -Pattern '$Simular=$true' -SimpleMatch)){throw 'Isolation missing'}
function Confirm-JointFixture($Face,$Hair){
    $expected=@('67','84',$Face,'82',$Hair)
    $actual=@(Get-ChildItem -LiteralPath $mock -Recurse -File -Force)
    if($actual.Count -ne 16 -or (Get-Content -LiteralPath "$mock\other-mod.txt") -ne 'sentinel'){throw 'Other files changed'}
    foreach($file in $actual){
        if($file.Name -eq 'other-mod.txt'){continue}
        if($file.Name -notmatch '^DragonD_0([1-5])_'){throw 'Unexpected file'}
        $version=$expected[([int]$Matches[1]-1)]
        if($hashes["$version/$($file.Name)"] -ne (Get-FileHash -LiteralPath $file.FullName).Hash){throw "Wrong hash at $file"}
    }
}
function Test-JointChange($Mode,$Face,$Hair,$Moved){
    $before=@(Get-ChildItem -Path "$kit\ensaio\*\anterior\*\DragonD_*" -File -ErrorAction SilentlyContinue)
    if($Mode -match '^[0-4]$'){
        $Mode | & "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File "$kit\Trocar.ps1" -Simular -Modo Menu > $null
        if($LASTEXITCODE){throw "Menu $Mode failed"}
    }else{
        & "$kit\Trocar.ps1" -Simular -Modo $Mode 6>$null
    }
    Confirm-JointFixture $Face $Hair
    $after=@(Get-ChildItem -Path "$kit\ensaio\*\anterior\*\DragonD_*" -File -ErrorAction SilentlyContinue)
    if($after.Count -ne $before.Count+$Moved -or ($after | Where-Object Name -match 'DragonD_0[124]_')){throw "Wrong backup set for $Mode"}
    Write-Output "PASS $Mode face=$Face hair=$Hair moved=$Moved"
}
function Test-JointBlock($Mode,$Match){
    $problem=''
    try{& "$kit\Trocar.ps1" -Simular -Modo $Mode 6>$null}catch{$problem=$_.Exception.Message}
    if(!$problem -or $problem -notmatch $Match){throw "Expected rejection $Match, got $problem"}
    Write-Output "PASS blocked $Mode $Match"
}
Test-JointChange Estado 67 84 0
Test-JointChange Teste 85 85 6
Test-JointChange Teste 85 85 0
Test-JointChange Voltar 67 84 6
Test-JointChange Voltar 67 84 0
Test-JointChange 1 85 85 6
Test-JointChange 2 85 85 0
Test-JointChange 3 85 85 0
Test-JointChange 4 67 84 6
Test-JointChange 0 67 84 0
foreach($mode in 'Cabelo','Roupa'){Test-JointBlock $mode $mode}
# A read lock on the last module forces rollback after the first was placed.
foreach($mode in 'Teste','Voltar'){
    $handle=[IO.File]::Open("$noble\DragonD_05_Noble_P.ucas",'Open','Read','Read')
    try{Test-JointBlock $mode 'Move'}finally{$handle.Dispose()}
    if($mode -eq 'Teste'){
        Confirm-JointFixture 67 84
        Test-JointChange Teste 85 85 6
    }else{
        Confirm-JointFixture 85 85
        Test-JointChange Voltar 67 84 6
    }
}
Copy-Item -Path "$kit\face\*" -Destination $main -Force
Test-JointBlock Teste 'incompatíveis'
Copy-Item -Path "$kit\archive\DragonD_03_Face*" -Destination $main -Force
foreach($source in 'face','noble'){
    $original=Get-ChildItem -Path "$kit\$source\*.utoc"
    $target="$kit\dados\85\$($original.Name)"
    [IO.File]::WriteAllText($target,'invalid')
    Test-JointBlock Teste 'Arquivo inválido'
    Confirm-JointFixture 67 84
    Copy-Item -LiteralPath $original.FullName -Destination $target -Force
}
foreach($key in '01_Materials','02_Outfit','03_Face','04_Hair','05_Noble'){
    $name="DragonD_$($key)_P.ucas"
    $orig=if($key -eq '04_Hair'){"$kit\previous\82"}elseif($key -in '02_Outfit','05_Noble'){"$kit\previous\84"}else{"$kit\archive"}
    $dest=if($key -eq '05_Noble'){$noble}else{$main}
    [IO.File]::WriteAllText("$dest\$name",'custom')
    Test-JointBlock Teste $key
    if((Get-Content -LiteralPath "$dest\$name") -ne 'custom'){throw "Custom $key changed"}
    Copy-Item -LiteralPath "$orig\$name" -Destination $dest -Force
}
Confirm-JointFixture 67 84
[IO.File]::WriteAllText("$main\unknown.txt",'extra')
Test-JointBlock Teste 'Conteúdo inesperado'
if((Get-Content -LiteralPath "$main\unknown.txt") -ne 'extra'){throw 'Unexpected data removed'}
[IO.File]::AppendAllText("$kit\dados\hashes.csv",'modified')
Test-JointBlock Teste 'Lista de verificação inválida'
if(Test-Path -LiteralPath "$kit\copias"){throw 'Real backup path used'}
Write-Output "PASS isolated joint fixtures in $kit"
