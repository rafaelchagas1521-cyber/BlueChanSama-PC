# V6.9.0 changes only the three files in the outfit module.
[CmdletBinding()]
param(
    [ValidateSet('Menu','Estado','Teste','Voltar')]
    [string]$Modo='Menu',
    [switch]$Simular
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
# An unexpanded template or fixture must never point at the game.
if('@FIXTURE@' -ne 'no'){$Simular=$true}
$game='C:\GameDev\SteamLibrary\steamapps\common\StellarBlade'
$mods=if($Simular){"$PSScriptRoot\simulacao"}else{"$game\SB\Content\Paks\~mods"}
$folder='DragonD_Experimental'
$main="$mods\$folder"
$noble="$mods\DragonD_Noble_Experimental"
$packs="$PSScriptRoot\dados"
$fixed=[ordered]@{'01_Materials'='67';'03_Face'='85';'04_Hair'='82';'05_Noble'='88'}
$extensions='pak','ucas','utoc'
$files=foreach($ext in $extensions){"DragonD_02_Outfit_P.$ext"}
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
function Get-OutfitVersion {
    foreach($path in $main,$noble){
        Confirm-DragonPath $path
        $count=if($path -eq $main){12}else{3}
        if(@(Get-ChildItem -Force -LiteralPath $path).Count -ne $count){throw "Conteúdo inesperado em $path"}
    }
    foreach($key in $fixed.Keys){
        $source=if($key -eq '05_Noble'){$noble}else{$main}
        foreach($ext in $extensions){
            $file="DragonD_$($key)_P.$ext"
            if((Get-DragonHash "$source\$file") -ne $hashes["$($fixed[$key])/$file"]){
                throw "Módulo $key diferente do conjunto V6.8.9. Troca bloqueada."
            }
        }
    }
    $known=@('89','90')
    foreach($file in $files){
        $hash=Get-DragonHash "$main\$file"
        $known=@($known | Where-Object {$hash -eq $hashes["$_/$file"]})
    }
    if($known.Count -ne 1){throw 'Módulo 02_Outfit desconhecido ou incompleto. Troca bloqueada.'}
    return $known[0]
}
function Show-DragonState([string]$Current){
    $labels=@{'67'='V6.7';'82'='V6.8.2';'85'='V6.8.5';'88'='V6.8.8';'89'='V6.8.9';'90'='V6.9.0'}
    foreach($key in '01_Materials','02_Outfit','03_Face','04_Hair','05_Noble'){
        $version=if($key -eq '02_Outfit'){$Current}else{$fixed[$key]}
        Write-Host ('  {0,-14} {1}' -f $key,$labels[$version])
    }
}
Confirm-DragonPath $PSScriptRoot
Confirm-DragonPath $packs
if(!$Simular){
    if(!(Test-Path -LiteralPath "$game\SB\Binaries\Win64\SB-Win64-Shipping.exe" -PathType Leaf)){throw 'Jogo não localizado.'}
    if($PSScriptRoot -eq $game -or $PSScriptRoot.StartsWith("$game\",[StringComparison]::OrdinalIgnoreCase)){throw 'Mantenha o kit fora da pasta do jogo.'}
}
if([IO.Path]::GetPathRoot($mods) -ne [IO.Path]::GetPathRoot($PSScriptRoot)){throw 'Use o kit na unidade do jogo.'}
if((Get-DragonHash "$packs\hashes.csv") -ne '@DIGEST@'){throw 'Lista de verificação inválida.'}
$hashes=@{}
foreach($row in Import-Csv -LiteralPath "$packs\hashes.csv"){$hashes[$row.Id]=$row.Hash}
$state=Get-OutfitVersion
Write-Host 'D | Estado atual'
Show-DragonState $state
if($Modo -eq 'Menu'){
    Write-Host @"
1   Testar corpo e roupa V6.9.0
4   Voltar ao corpo e à roupa V6.8.9
0   Sair sem mudar nada
"@
    $choice=Read-Host 'Escolha'
    if($choice -notin '1','4'){return}
    $Modo=if($choice -eq '1'){'Teste'}else{'Voltar'}
}
if($Modo -eq 'Estado'){return}
$want=if($Modo -eq 'Teste'){'90'}else{'89'}
if($state -eq $want){Write-Host 'A seleção já está ativa.';return}
Confirm-GameClosed
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$run=if($Simular){"$PSScriptRoot\ensaio\$stamp-$Modo"}else{"$PSScriptRoot\copias\$stamp-$Modo"}
$incoming="$run\entrada\$folder"
$backup="$run\anterior\$folder"
$failed="$run\rejeitado\$folder"
# Share the lock with previous selectors and recheck after a menu wait.
$lockName=if($Simular){'Local\DragonD_682_Teste690'}else{'Local\DragonD_682'}
$lock=[Threading.Mutex]::new($false,$lockName)
$held=$false
try{
    try{$held=$lock.WaitOne(0)}catch [Threading.AbandonedMutexException]{$held=$true}
    if(!$held){throw 'Outra troca em andamento.'}
    Confirm-DragonPath $run
    Confirm-DragonPath "$packs\$want"
    if(Test-Path -LiteralPath $run){throw 'Já existe uma cópia com este nome.'}
    foreach($dir in $incoming,$backup,$failed){[void][IO.Directory]::CreateDirectory($dir)}
    foreach($file in $files){
        $source="$packs\$want\$file"
        if((Get-DragonHash $source) -ne $hashes["$want/$file"]){throw "Arquivo inválido em $source"}
        [IO.File]::Copy($source,"$incoming\$file")
        if((Get-DragonHash "$incoming\$file") -ne $hashes["$want/$file"]){throw "Cópia incorreta de $file"}
    }
    if((Get-OutfitVersion) -ne $state){throw 'Estado alterado durante a troca.'}
    Confirm-GameClosed
    $moved=@()
    $placed=@()
    try{
        foreach($file in $files){
            if((Get-DragonHash "$main\$file") -ne $hashes["$state/$file"]){throw "Arquivo alterado durante a troca em $file"}
            [IO.File]::Move("$main\$file","$backup\$file")
            $moved+=$file
            [IO.File]::Move("$incoming\$file","$main\$file")
            $placed+=$file
        }
        if((Get-OutfitVersion) -ne $want){throw 'Versão inesperada após a troca.'}
        foreach($file in $files){
            if((Get-DragonHash "$backup\$file") -ne $hashes["$state/$file"]){throw "Cópia anterior inconsistente em $backup"}
        }
    }catch{
        Write-Warning "Falha na troca. Restaurando os arquivos de $backup"
        foreach($file in $placed){[IO.File]::Move("$main\$file","$failed\$file")}
        foreach($file in $moved){[IO.File]::Move("$backup\$file","$main\$file")}
        if((Get-OutfitVersion) -ne $state){throw "Confira a restauração em $backup"}
        throw
    }
}finally{
    if($held){$lock.ReleaseMutex()}
    $lock.Dispose()
}
Write-Host 'Troca conferida. Pode abrir o jogo.'
Show-DragonState $want
Write-Host "Cópia do corpo e da roupa anteriores em $backup"
