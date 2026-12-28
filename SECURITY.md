# PC-02 · Verificação / Verification

[Português](README.md) · [English](English.md) · [SHA-256](verification/PC-02.sha256) · [PC-01](PC-01.md)

## PT-BR

O ZIP contém apenas a pasta `SB`. Em `SB/Content/Paks/~mods/BlueChanSama`, há sete conjuntos de três arquivos (`.pak`, `.ucas`, `.utoc`). Não há instalador, EXE, DLL nem script externo. O Unreal executa a lógica de animação do mod dentro do jogo, incluindo a cauda e o atalho F8.

Os 18 arquivos da edição NieR 7.26 permaneceram idênticos. O módulo `DragonD_07_Support_P` inclui seis recursos originais da DLC NieR e dados de duas texturas. A verificação de dependências usou apenas o jogo base e os sete módulos.

Compare o SHA-256 do ZIP com a primeira linha da [lista](verification/PC-02.sha256). As outras 21 linhas identificam os arquivos extraídos. Se os valores divergirem, interrompa a instalação. A conferência detecta alterações nos arquivos e não garante que o conteúdo seja seguro.

## English

The ZIP contains only the `SB` folder. Under `SB/Content/Paks/~mods/BlueChanSama` there are seven sets of three files (`.pak`, `.ucas`, `.utoc`). There is no installer, EXE, DLL or external script. Unreal runs animation logic in the game, including the tail and F8 shortcut.

All 18 files from the NieR 7.26 edition remain unchanged. The `DragonD_07_Support_P` module includes six original NieR DLC assets and bulk data for two textures. Dependency checks used only the base game and the seven modules.

Compare the ZIP's SHA-256 with the first line of the [manifest](verification/PC-02.sha256). The remaining 21 lines identify the extracted files. Stop if hashes differ. Matching hashes verify integrity without guaranteeing safety.

## PowerShell

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\BlueChanSama-v7.26-PC-02.zip
```
