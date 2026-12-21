# Local tester for a verified V6.7 installation. No downloads, no game launches.
[CmdletBinding()]
param(
    [ValidateSet('Menu','Corpo','Anterior','Cabeca','Fluxo','Classico','Completa','Voltar','Estado')]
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
        throw "Pasta da V6.7 ausente em $Path"
    }
    $files=@(Get-ChildItem -Force -LiteralPath $Path)
    if($files.Count -ne 3*$targets[$Name].Count){throw "Conteudo inesperado em $Path"}
    $state=@{}
    foreach($key in $targets[$Name]){
        $known=@('67','68')
        if($key -in '04_Hair','05_Noble'){$known+='81'}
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
    $labels=@{'67'='V6.7';'68'='V6.8';'81'='V6.8.1'}
    foreach($key in '02_Outfit','03_Face','04_Hair','05_Noble'){
        $label=$labels[$State[$key]]
        if($key -eq '05_Noble' -and $State[$key] -in '67','68'){$label="Classico $label"}
        Write-Host ('  {0,-14} {1}' -f $key,$label)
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
3   Atualizar a cabeca para V6.8 e manter o movimento do Noble
4   Ativar Noble com novos fios e orelhas nitidas nos dois penteados
5   Restaurar cabelos e orelhas da versao do rosto
6   Testar a V6.8.1 completa
7   Restaurar a V6.7 inteira
0   Sair sem mudar nada
"@
    $choice=Read-Host 'Escolha'
    if($choice -notmatch '^[1-7]$'){return}
    $Modo=@('Estado','Corpo','Anterior','Cabeca','Fluxo','Classico','Completa','Voltar')[[int]$choice]
}
if($Modo -eq 'Estado'){return}
$want=$state.Clone()
if($Modo -in 'Corpo','Completa'){$want['02_Outfit']='68'}
if($Modo -in 'Anterior','Voltar'){$want['02_Outfit']='67'}
if($Modo -in 'Cabeca','Completa','Voltar'){
    $version=if($Modo -eq 'Voltar'){'67'}else{'68'}
    $want['03_Face']=$version
    $want['04_Hair']=$version
}
if($Modo -in 'Completa','Voltar'){
    # Identical 01 trios are always recognised as 67 by Get-StateOfFolder.
    $want['01_Materials']='67'
    foreach($ext in $extensions){
        $file="DragonD_01_Materials_P.$ext"
        if($hashes["67/$file"] -ne $hashes["68/$file"]){$want['01_Materials']=$version}
    }
}
if($Modo -in 'Fluxo','Classico','Cabeca','Completa','Voltar'){
    # Both D hair meshes include the ears. Pair their corresponding maps.
    $flow=($Modo -in 'Fluxo','Completa') -or ($Modo -eq 'Cabeca' -and $state['05_Noble'] -eq '81')
    $want['04_Hair']=if($flow){'81'}else{$want['03_Face']}
    $want['05_Noble']=$want['04_Hair']
}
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
