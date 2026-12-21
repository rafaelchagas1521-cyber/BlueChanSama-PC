# The mock kit is forced to simulation even with -Simular:$false.
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$build=Join-Path (Split-Path $PSScriptRoot -Parent) 'build'
$kit=Join-Path $build ("test-686-"+[guid]::NewGuid().ToString('N'))
$mock="$kit\simulacao"
$main="$mock\DragonD_Experimental"
$noble="$mock\DragonD_Noble_Experimental"
if(Test-Path -LiteralPath $kit){throw 'Expected a fresh test folder'}
@'
import csv
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from kit686 import prepare, digest
kit = Path(sys.argv[2])
kit.mkdir()
previous, noble = kit / 'previous', kit / 'noble'
manifest = previous / 'hashes.csv'
rows = []
for version, modules in {'67': ('01_Materials', '03_Face'), '82': ('04_Hair',),
                         '84': ('02_Outfit','05_Noble'), '85': ('03_Face','05_Noble'),
                         '86': ('05_Noble',)}.items():
    folder = noble if version == '86' else previous / version
    folder.mkdir(parents=True)
    for module in modules:
        for ext in ('pak', 'ucas', 'utoc'):
            name = f'DragonD_{module}_P.{ext}'
            # Allow the small pak stub to be identical across versions.
            f = folder / name
            f.write_bytes(((version if ext != 'pak' else '') + name).encode('ascii'))
            if version != '86':
                rows.append([version + '/' + name, digest(f)])
with manifest.open('w', encoding='ascii', newline='') as stream:
    csv.writer(stream).writerows([['Id','Hash'], *sorted(rows)])
trusted = digest(manifest)
prior = previous / '85' / 'DragonD_05_Noble_P.ucas'
saved = prior.read_bytes()
for tag, source, match in [
    ('manifest', noble, 'Unexpected V6.8.5 manifest'),
    ('stale', previous / '85', 'Unchanged Noble content'),
    ('changed', noble, 'Changed V6.8.5 archive 85'),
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
'@ | python -B - $PSScriptRoot $kit
if($LASTEXITCODE){throw 'Fixture assembly failed'}
foreach($folder in $main,$noble,"$kit\ensaio"){[void][IO.Directory]::CreateDirectory($folder)}
$prior=@{'01_Materials'='67';'02_Outfit'='84';'03_Face'='85';'04_Hair'='82';'05_Noble'='85'}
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
        $priorHair=if($Hair -eq '86'){'85'}else{'86'}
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
Test-NobleChange Estado 85 0
Test-NobleChange Teste 86 3
Test-NobleChange Teste 86 0
Test-NobleChange Voltar 85 3
Test-NobleChange Voltar 85 0
Test-NobleChange 1 86 3
Test-NobleChange 2 86 0
Test-NobleChange 3 86 0
Test-NobleChange 4 85 3
Test-NobleChange 0 85 0
foreach($mode in 'Cabelo','Roupa'){Test-NobleBlock $mode $mode}
# Deny deletion of the last file. The first two replacements must roll back.
foreach($mode in 'Teste','Voltar'){
    $handle=[IO.File]::Open("$noble\DragonD_05_Noble_P.utoc",'Open','Read','Read')
    try{Test-NobleBlock $mode 'Move'}finally{$handle.Dispose()}
    if($mode -eq 'Teste'){
        Confirm-NobleFixture 85
        Test-NobleChange Teste 86 3
    }else{
        Confirm-NobleFixture 86
        Test-NobleChange Voltar 85 3
    }
}
if(@(Get-ChildItem -Path "$kit\ensaio\*\rejeitado\*\DragonD_05_Noble*" -File).Count -ne 4){throw 'Expected two interrupted swaps'}
Copy-Item -Path "$kit\noble\*.utoc" -Destination $noble -Force
Test-NobleBlock Teste '05_Noble'
Copy-Item -Path "$kit\previous\85\DragonD_05_*.utoc" -Destination $noble -Force
$target="$kit\dados\86\DragonD_05_Noble_P.ucas"
[IO.File]::WriteAllText($target,'invalid')
Test-NobleBlock Teste 'Arquivo inv'
Confirm-NobleFixture 85
Copy-Item -Path "$kit\noble\*.ucas" -Destination $target -Force
foreach($key in $prior.Keys){
    $name="DragonD_$($key)_P.ucas"
    $dest=if($key -eq '05_Noble'){$noble}else{$main}
    [IO.File]::WriteAllText("$dest\$name",'custom')
    Test-NobleBlock Teste $key
    if((Get-Content -LiteralPath "$dest\$name") -ne 'custom'){throw "Custom $key changed"}
    Copy-Item -LiteralPath "$kit\previous\$($prior[$key])\$name" -Destination $dest -Force
}
Confirm-NobleFixture 85
[IO.File]::WriteAllText("$main\unknown.txt",'extra')
Test-NobleBlock Teste 'inesperado'
if((Get-Content -LiteralPath "$main\unknown.txt") -ne 'extra'){throw 'Unexpected data removed'}
[IO.File]::AppendAllText("$kit\dados\hashes.csv",'modified')
Test-NobleBlock Teste 'Lista de verifica'
if(Test-Path -LiteralPath "$kit\copias"){throw 'Real backup path used'}
Write-Output "PASS isolated Noble fixtures in $kit"
