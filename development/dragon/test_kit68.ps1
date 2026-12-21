# Run against a fresh copy of the local kit. The switcher always uses -Simular here.
$ErrorActionPreference='Stop'
$ps="$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe"
$build=Join-Path (Split-Path $PSScriptRoot -Parent) 'build'
$kit=Join-Path $build ('test-681-'+[guid]::NewGuid().ToString('N'))
[void][IO.Directory]::CreateDirectory($kit)
Copy-Item -LiteralPath "$build\Teste-V6.8.1\dados","$build\Teste-V6.8.1\Trocar.ps1" -Destination $kit -Recurse
$mock="$kit\simulacao"
$main="$mock\DragonD_Experimental"
$noble="$mock\DragonD_Noble_Experimental"

$hash=@{}
Import-Csv -LiteralPath "$kit\dados\hashes.csv"|ForEach-Object {$hash[$_.Id]=$_.Hash}
if(Test-Path -LiteralPath $mock){throw 'Expected a new test folder'}
[void][IO.Directory]::CreateDirectory($mock)
Copy-Item -LiteralPath "$build/history/v6.7-preserved/main" -Destination $main -Recurse
Copy-Item -LiteralPath "$build/history/v6.7-preserved/noble" -Destination $noble -Recurse
[IO.File]::WriteAllText("$mock\other-mod.txt",'sentinel')
function Test-DragonSelection($Mode,$Expected){
    $info=& $ps -NoProfile -File "$kit\Trocar.ps1" -Simular -Modo $Mode 2>&1
    if($LASTEXITCODE){$info;throw "Mode $Mode"}
    $actual=@(Get-ChildItem -LiteralPath $mock -Recurse -File -Force)
    if($actual.Count -ne 16 -or (Get-Content -LiteralPath "$mock\other-mod.txt") -ne 'sentinel'){throw "Other files $Mode"}
    foreach($file in $actual){
        if($file.Name -eq 'other-mod.txt'){continue}
        if($file.Name -notmatch '^DragonD_0([1-5])_'){throw 'Unexpected file'}
        $index=[int]$Matches[1]-1
        $version=if($Expected[$index] -eq 'F'){'81'}else{'6'+$Expected[$index]}
        if($hash["$version/$($file.Name)"] -ne (Get-FileHash -LiteralPath $file.FullName).Hash){throw "Wrong hash $Mode $file"}
    }
    Write-Output "PASS $Mode $Expected"
}
Test-DragonSelection 'Estado' '77777'
Test-DragonSelection 'Fluxo' '777FF'
Test-DragonSelection 'Fluxo' '777FF'
Test-DragonSelection 'Classico' '77777'
Test-DragonSelection 'Corpo' '78777'
Test-DragonSelection 'Anterior' '77777'
Test-DragonSelection 'Cabeca' '77888'
Test-DragonSelection 'Fluxo' '778FF'
Test-DragonSelection 'Classico' '77888'
Test-DragonSelection 'Completa' '788FF'
Test-DragonSelection 'Anterior' '778FF'
Test-DragonSelection 'Voltar' '77777'
[IO.File]::WriteAllText("$main\unknown.txt",'extra')
$info=& $ps -NoProfile -File "$kit\Trocar.ps1" -Simular -Modo Completa 2>&1
if(!$LASTEXITCODE -or ("$info" -notmatch 'Conteudo inesperado')){throw 'Unknown data guard failed'}
if((Get-Content -LiteralPath "$main\unknown.txt") -ne 'extra'){throw 'Sentinel changed'}
Write-Output 'PASS unknown file guard'
