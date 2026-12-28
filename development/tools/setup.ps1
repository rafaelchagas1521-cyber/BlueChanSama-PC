# Restore the exact tool versions used by this study outside the Git index.
param([switch]$PortableSdk)
$ErrorActionPreference='Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    New-Item -Type Directory -Force .local,SB/Content,build | Out-Null
    if ($PortableSdk -and !(Test-Path .local/sdk/dotnet.exe)) {
        $sdkArchive='.local/dotnet.zip'
        if (!(Test-Path -LiteralPath $sdkArchive)) {
            Invoke-WebRequest 'https://builds.dotnet.microsoft.com/dotnet/Sdk/10.0.405/dotnet-sdk-10.0.405-win-x64.zip' -OutFile $sdkArchive
        }
        if ((Get-FileHash -LiteralPath $sdkArchive -Algorithm SHA512).Hash -ne '0F6F74B00A3A610520F722AE54EF00FDD5039DF797EAE23F42ED705A0D7D156759CA4AEDBF888F5039D60D75E9A547E330E03E3F73A567A06C519FB09237C282') {throw 'Unexpected SDK archive'}
        Expand-Archive -LiteralPath $sdkArchive -DestinationPath .local/sdk
    }
    function Install-LocalArchive($Url,$Hash,$Target,$File) {
        $zip=".local/$File"
        if (!(Test-Path $zip)) { Invoke-WebRequest "https://github.com/$Url" -OutFile $zip }
        if ((Get-FileHash -LiteralPath $zip).Hash -ne $Hash) {throw "Unexpected hash for $File"}
        if (!(Test-Path $Target)) { Expand-Archive -LiteralPath $zip -DestinationPath $Target }
    }
    Install-LocalArchive '4sval/FModel/releases/download/nov-2026/FModel.zip' '209BEF15402DD58010CDB6BAD03A799471F2100D671F8D5A52C1E613549B7DE1' '.local/FModel' 'FModel.zip'
    Install-LocalArchive 'h4lfheart/UEFormat/releases/download/v10/ueformat-blender.zip' '41D464DA5278E5079311BD1BE22EF9358CC7B280F07B81C648E298BE9FAE3CEE' '.local/UEFormat' 'ueformat-blender.zip'
    Install-LocalArchive 'VelouriasMoon/KawaiiPhysics-SB/releases/download/1.11.0-SB/KawaiiPhysics-SB.zip' '6E4F51C8643B063B6C8B7BE38A64B31382B6223A3769C1C6598ACE6E1300C2CB' 'SB/Plugins' 'kawaii.zip'
    Install-LocalArchive 'Stellar-Blade-Modding-Team/Stellar-Blade-Modding-Guide/releases/download/Mapping-File-Full-Game-v.1.5.0/4.26.2-0%2B%2B%2BUE4%2BRelease-4.26-SB-v1.5.0.zip' '63DAB0ACF1EDBD2B40C2CF46492131AF1E78851AE9ECDE390D5FFC4F79151A00' '.local/Stellar-Blade-Modding-Guide' '4.26.2-0+++UE4+Release-4.26-SB-v1.5.0.zip'
    $revision='b00e6c83a0f6b5c19a3aa702bdd80ab5f5cdbdd1'
    if (!(Test-Path .local/FBX)) {
        git clone https://github.com/AzurieWolf/Stellar-Blade-FBX-Exporter.git .local/FBX
        if ($LASTEXITCODE) {throw 'FBX clone failed'}
        git -C .local/FBX checkout --detach $revision
    }
    if ((git -C .local/FBX rev-parse HEAD) -ne $revision) {throw 'Check FBX version'}
} finally { Pop-Location }
