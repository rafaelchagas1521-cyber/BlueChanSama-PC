# V6.8.3/4 allow outfit and Noble comparisons. V6.8.5 swaps face and Noble together.
[CmdletBinding()]
param(
    [ValidateSet('Menu','Estado','Teste','Cabelo','Roupa','Voltar')]
    [string]$Modo='Menu',
    [switch]$Simular
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade'
$mods="$game\SB\Content\Paks\~mods"
if($Simular){$mods="$PSScriptRoot\simulacao"}
$packs="$PSScriptRoot\dados"
$groups=[ordered]@{
    DragonD_Experimental=@('01_Materials','02_Outfit','03_Face','04_Hair')
    DragonD_Noble_Experimental=@('05_Noble')
}
$versions=@{
    '01_Materials'=@('67')
    '02_Outfit'=@('@OLD_BODY@','@CURRENT@')
    '03_Face'=@('67')
    '04_Hair'=@('82')
    '05_Noble'=@('@OLD_HAIR@','@CURRENT@')
}
$joint='@CURRENT@' -eq '85'
if($joint){
    $versions['02_Outfit']=@('@OLD_BODY@')
    $versions['03_Face']=@('67','@CURRENT@')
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
        throw 'Feche Stellar Blade antes da troca. A sessão em andamento será mantida.'
    }
}
function Get-DragonHash([string]$Path){
    $item=Get-Item -Force -LiteralPath $Path
    if($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw "Arquivo inesperado em $Path"}
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
}
function Get-DragonState {
    $current=@{}
    foreach($folder in $groups.Keys){
        $path="$mods\$folder"
        Confirm-DragonPath $path
        $files=@(Get-ChildItem -Force -LiteralPath $path)
        if($files.Count -ne 3*$groups[$folder].Count){throw "Conteúdo inesperado em $path"}
        foreach($key in $groups[$folder]){
            $known=$versions[$key]
            foreach($ext in $extensions){
                $file="DragonD_$($key)_P.$ext"
                $hash=Get-DragonHash "$path\$file"
                $known=@($known | Where-Object {$hash -eq $hashes["$_/$file"]})
            }
            if($known.Count -ne 1){throw "Módulo $key desconhecido ou incompleto. Troca bloqueada."}
            $current[$key]=$known[0]
        }
    }
    if($joint -and (($current['03_Face'] -eq '@CURRENT@') -ne ($current['05_Noble'] -eq '@CURRENT@'))){
        throw 'Versões de rosto e cabelo incompatíveis. Troca bloqueada.'
    }
    return $current
}
function Show-DragonState($State){
    $labels=@{'67'='V6.7';'68'='V6.8';'82'='V6.8.2';'83'='V6.8.3';'84'='V6.8.4';'85'='V6.8.5'}
    foreach($key in '02_Outfit','03_Face','04_Hair','05_Noble'){
        Write-Host ('  {0,-14} {1}' -f $key,$labels[$State[$key]])
    }
}
function Confirm-DragonState($Expected){
    $actual=Get-DragonState
    foreach($key in $versions.Keys){
        if($actual[$key] -ne $Expected[$key]){throw "Estado inesperado em $key"}
    }
}
Confirm-DragonPath $PSScriptRoot
Confirm-DragonPath $mods
Confirm-DragonPath $packs
if(!$Simular){
    if(!(Test-Path -LiteralPath "$game\SB\Binaries\Win64\SB-Win64-Shipping.exe" -PathType Leaf)){throw 'Jogo não localizado.'}
    if($PSScriptRoot.StartsWith("$game\",[StringComparison]::OrdinalIgnoreCase)){throw 'Mantenha o kit fora da pasta do jogo.'}
}
if([IO.Path]::GetPathRoot($mods) -ne [IO.Path]::GetPathRoot($PSScriptRoot)){throw 'Use o kit na unidade do jogo.'}
if((Get-DragonHash "$packs\hashes.csv") -ne '@DIGEST@'){throw 'Lista de verificação inválida.'}
$hashes=@{}
foreach($row in Import-Csv -LiteralPath "$packs\hashes.csv"){$hashes[$row.Id]=$row.Hash}
$state=Get-DragonState
Write-Host 'D | Estado atual'
Show-DragonState $state
if($Modo -eq 'Menu'){
    if($joint){
        Write-Host @"
1   Testar rosto e cabelo Noble @NEW_VERSION@ juntos
4   Voltar ao conjunto @OLD_VERSION@
0   Sair sem mudar nada
"@
    }else{
        Write-Host @"
1   Testar cabelo Noble e roupa @NEW_VERSION@
2   Só cabelo novo com a roupa anterior
3   Só roupa nova com o Noble anterior
4   Voltar ao conjunto @OLD_VERSION@
0   Sair sem mudar nada
"@
    }
    $choice=Read-Host 'Escolha'
    if($joint -and $choice -notin '1','4'){return}
    if($choice -notmatch '^[1-4]$'){return}
    $Modo=@('Estado','Teste','Cabelo','Roupa','Voltar')[[int]$choice]
}
if($Modo -eq 'Estado'){return}
$want=$state.Clone()
if($joint){
    if($Modo -notin 'Teste','Voltar'){throw 'Use a troca conjunta de rosto e cabelo.'}
    $want['03_Face']=if($Modo -eq 'Teste'){'@CURRENT@'}else{'67'}
    $want['05_Noble']=if($Modo -eq 'Teste'){'@CURRENT@'}else{'@OLD_HAIR@'}
    $changed=@('03_Face','05_Noble' | Where-Object {$want[$_] -ne $state[$_]})
    if($changed.Count -eq 1){throw 'A troca deve incluir os dois módulos.'}
}else{
    # Each choice is an exact profile so A/B comparisons work in either order.
    $want['02_Outfit']=if($Modo -in 'Teste','Roupa'){'@CURRENT@'}else{'@OLD_BODY@'}
    $want['05_Noble']=if($Modo -in 'Teste','Cabelo'){'@CURRENT@'}else{'@OLD_HAIR@'}
    $changed=@('02_Outfit','05_Noble' | Where-Object {$want[$_] -ne $state[$_]})
}
if(!$changed.Count){Write-Host 'A seleção já está ativa.';return}
Confirm-GameClosed
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$run="$PSScriptRoot\copias\$stamp-$Modo"
if($Simular){$run="$PSScriptRoot\ensaio\$stamp-$Modo"}
Confirm-DragonPath $run
if(Test-Path -LiteralPath $run){throw 'Já existe uma cópia com este nome.'}
$incoming="$run\entrada"
$backup="$run\anterior"
$failed="$run\rejeitado"
$jobs=foreach($folder in $groups.Keys){
    foreach($key in $groups[$folder]){
        if($key -notin $changed){continue}
        foreach($dir in $incoming,$backup,$failed){[void][IO.Directory]::CreateDirectory("$dir\$folder")}
        $v=$want[$key]
        Confirm-DragonPath "$packs\$v"
        foreach($ext in $extensions){
            $file="DragonD_$($key)_P.$ext"
            $source="$packs\$v\$file"
            $rel="$folder\$file"
            if((Get-DragonHash $source) -ne $hashes["$v/$file"]){throw "Arquivo inválido em $source"}
            [IO.File]::Copy($source,"$incoming\$rel")
            if((Get-DragonHash "$incoming\$rel") -ne $hashes["$v/$file"]){throw "Cópia incorreta de $file"}
            [pscustomobject]@{Relative=$rel;OldHash=$hashes["$($state[$key])/$file"]}
        }
    }
}
# File moves preserve every unselected trio and keep backups on the same drive.
# Share a lock with the V6.8.2 switcher.
$lockName='Local\DragonD_682'
if($Simular){$lockName+='_Teste6@CURRENT@'}
$lock=[Threading.Mutex]::new($false,$lockName)
$held=$false
try{
    try{$held=$lock.WaitOne(0)}catch [Threading.AbandonedMutexException]{$held=$true}
    if(!$held){throw 'Outra troca em andamento.'}
    Confirm-DragonState $state
    Confirm-GameClosed
    $moved=@()
    $placed=@()
    try{
        foreach($job in $jobs){
            $rel=$job.Relative
            if((Get-DragonHash "$mods\$rel") -ne $job.OldHash){throw "Arquivo alterado durante a troca em $rel"}
            [IO.File]::Move("$mods\$rel","$backup\$rel")
            $moved+=$rel
            [IO.File]::Move("$incoming\$rel","$mods\$rel")
            $placed+=$rel
        }
        Confirm-DragonState $want
        foreach($job in $jobs){
            if((Get-DragonHash "$backup\$($job.Relative)") -ne $job.OldHash){throw "Cópia anterior inconsistente em $backup"}
        }
    }catch{
        Write-Warning "Falha na troca. Restaurando os arquivos de $backup"
        foreach($rel in $placed){[IO.File]::Move("$mods\$rel","$failed\$rel")}
        foreach($rel in $moved){[IO.File]::Move("$backup\$rel","$mods\$rel")}
        Confirm-DragonState $state
        throw
    }
}finally{
    if($held){$lock.ReleaseMutex()}
    $lock.Dispose()
}
Write-Host 'Troca conferida. Pode abrir o jogo.'
Show-DragonState $want
Write-Host "Cópia dos módulos trocados em $backup"
