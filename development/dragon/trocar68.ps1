# Local tester for a verified V6.7 installation. No downloads, no game launches.
[CmdletBinding()]
param(
    [ValidateSet('Menu','Corpo','Anterior','Cabeca','A2','SemA2','Completa','Voltar','Estado')]
    [string]$Modo='Menu',
    [switch]$Simular
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade'
$mods="$game\SB\Content\Paks\~mods"
if($Simular){$mods="$PSScriptRoot\simulacao"}
$packs="$PSScriptRoot\dados"
$targets=[ordered]@{
    DragonD_Experimental=@('01_Materials','02_Outfit','03_Face','04_Hair')
    DragonD_Noble_Experimental=@('05_Noble')
    DragonD_A2_Experimental=@('06_A2')
}
$extensions='pak','ucas','utoc'
function Confirm-DragonPath([string]$Path){
    $p=[IO.DirectoryInfo]::new([IO.Path]::GetFullPath($Path))
    while($p){
        if($p.Exists -and ($p.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw "Link inesperado em $p"}
        $p=$p.Parent
    }
}
function Confirm-GameClosed {
    if(!$Simular -and (Get-Process -Name 'SB-Win64-Shipping','StellarBlade' -ErrorAction SilentlyContinue)){
        throw 'Feche Stellar Blade antes da troca. A sessao em andamento sera mantida.'
    }
}
function Get-DragonHash([string]$Path){
    $item=Get-Item -Force -LiteralPath $Path
    if($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw "Arquivo inesperado em $Path"}
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
}
function Get-StateOfFolder([string]$Path,[string]$Name){
    Confirm-DragonPath $Path
    if(!(Test-Path -LiteralPath $Path)){
        if($Name -eq 'DragonD_A2_Experimental'){return @{'06_A2'='off'}}
        throw "Pasta da V6.7 ausente em $Path"
    }
    $files=@(Get-ChildItem -Force -LiteralPath $Path)
    if($files.Count -ne 3*$targets[$Name].Count){throw "Conteudo inesperado em $Path"}
    $state=@{}
    foreach($key in $targets[$Name]){
        $known=@('67','68')
        if($key -eq '06_A2'){$known=@('68')}
        foreach($ext in $extensions){
            $file="DragonD_$($key)_P.$ext"
            $hash=Get-DragonHash "$Path\$file"
            $known=@($known|Where-Object {$hash -eq $hashes["$_/$file"]})
        }
        if(!$known.Count){throw "O modulo $key foi modificado ou esta incompleto. Troca bloqueada."}
        $state[$key]=$known[0]
    }
    return $state
}
function Get-DragonState{
    $current=@{}
    foreach($name in $targets.Keys){
        $current+=Get-StateOfFolder "$mods\$name" $name
    }
    return $current
}
function Show-DragonState($State){
    $labels=@{'67'='V6.7';'68'='V6.8';'off'='desativado'}
    foreach($key in '02_Outfit','03_Face','04_Hair','05_Noble','06_A2'){
        Write-Host ('  {0,-14} {1}' -f $key,$labels[$State[$key]])
    }
}
function Test-DragonMatch($A,$B,$Keys){
    foreach($k in $Keys){if($A[$k] -ne $B[$k]){return $false}}
    return $true
}
Confirm-DragonPath $PSScriptRoot
Confirm-DragonPath $mods
if(!$Simular -and !(Test-Path -LiteralPath "$game\SB\Binaries\Win64\SB-Win64-Shipping.exe" -PathType Leaf)){throw 'Jogo nao localizado.'}
if([IO.Path]::GetPathRoot($mods) -ne [IO.Path]::GetPathRoot($PSScriptRoot)){throw 'Use o pacote na mesma unidade do jogo.'}
Confirm-DragonPath $packs
if((Get-DragonHash "$packs\hashes.csv") -ne '@DIGEST@'){throw 'Lista de verificacao invalida.'}
$hashes=@{}
foreach($row in Import-Csv -LiteralPath "$packs\hashes.csv"){$hashes[$row.Id]=$row.Hash}
$state=Get-DragonState
Write-Host 'D | Estado atual'
Show-DragonState $state
if($Modo -eq 'Menu'){
    Write-Host @"
1   Testar so o corpo inspirado na EVE
2   Voltar so o corpo para a V6.7
3   Atualizar rosto, orelhas, cabelo base e Noble
4   Ativar a variante da D em YoRHa Type A No.2 Style
5   Desativar a opcao A2 da D
6   Testar tudo da V6.8
7   Restaurar a V6.7 inteira
0   Sair sem mudar nada
"@
    $choice=Read-Host 'Escolha'
    if($choice -notmatch '^[1-7]$'){return}
    $Modo=@('Estado','Corpo','Anterior','Cabeca','A2','SemA2','Completa','Voltar')[[int]$choice]
}
if($Modo -eq 'Estado'){return}
$want=$state.Clone()
if($Modo -in 'Corpo','Completa'){$want['02_Outfit']='68'}
if($Modo -in 'Anterior','Voltar'){$want['02_Outfit']='67'}
if($Modo -in 'Cabeca','Completa','Voltar'){
    foreach($key in '03_Face','04_Hair','05_Noble'){
        $want[$key]=if($Modo -eq 'Voltar'){'67'}else{'68'}
    }
}
if($Modo -in 'A2','Completa'){$want['06_A2']='68'}
if($Modo -in 'SemA2','Voltar'){$want['06_A2']='off'}
$changed=@($targets.Keys | Where-Object {!(Test-DragonMatch $state $want $targets[$_])})
if(!$changed.Count){Write-Host 'A selecao ja esta ativa.';return}
Confirm-GameClosed
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$run="$PSScriptRoot\copias\$stamp-$Modo"
if($Simular){$run="$PSScriptRoot\ensaio\$stamp-$Modo"}
Confirm-DragonPath $run
if(Test-Path -LiteralPath $run){throw 'Ja existe uma copia com este nome.'}
$incoming="$run\entrada"
$backup="$run\anterior"
$failed="$run\rejeitado"
foreach($dir in $incoming,$backup,$failed){[void][IO.Directory]::CreateDirectory($dir)}
foreach($name in $changed){
    $tmp="$incoming\$name"
    foreach($key in $targets[$name]){
        $v=$want[$key]
        if($v -eq 'off'){continue}
        [void][IO.Directory]::CreateDirectory($tmp)
        foreach($ext in $extensions){
            $file="DragonD_$($key)_P.$ext"
            Confirm-DragonPath "$packs\$v"
            $source="$packs\$v\$file"
            if((Get-DragonHash $source) -ne $hashes["$v/$file"]){throw "Arquivo invalido em $source"}
            [IO.File]::Copy($source,"$tmp\$file")
        }
    }
    $check=Get-StateOfFolder $tmp $name
    if(!(Test-DragonMatch $check $want $targets[$name])){throw "Copia incorreta em $tmp"}
}
if(!(Test-DragonMatch (Get-DragonState) $state $state.Keys)){throw 'A instalacao mudou durante a preparacao.'}
Confirm-GameClosed
$moved=@()
$placed=@()
try{
    foreach($name in $changed){
        if(Test-Path -LiteralPath "$mods\$name"){
            [IO.Directory]::Move("$mods\$name","$backup\$name")
            $moved+=$name
        }
        if(Test-Path -LiteralPath "$incoming\$name"){
            [IO.Directory]::Move("$incoming\$name","$mods\$name")
            $placed+=$name
        }
    }
    $check=Get-DragonState
    if(!(Test-DragonMatch $check $want $want.Keys)){throw 'Verificacao final falhou.'}
}catch{
    Write-Warning "Falha na troca. Restaurando os arquivos de $backup"
    foreach($name in $placed){[IO.Directory]::Move("$mods\$name","$failed\$name")}
    foreach($name in $moved){[IO.Directory]::Move("$backup\$name","$mods\$name")}
    if(!(Test-DragonMatch (Get-DragonState) $state $state.Keys)){throw "Confira o backup em $backup"}
    throw
}
Write-Host 'Troca conferida. Pode abrir o jogo.'
Show-DragonState $check
if($moved.Count){Write-Host "Copia preservada em $backup"}
if($check['06_A2'] -eq '68'){Write-Host 'No salao, compare Noble Elegance e YoRHa Type A No.2 Style.'}
