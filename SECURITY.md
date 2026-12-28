# BlueChanSama · Verificação / Verification

`BlueChanSama-Base.zip` · SHA-256

```text
03b0d26f6d8301fe740562d05906eee7e35a2ec2802a56b00c1ed1d2b620ede4
```

## PT-BR

O ZIP contém apenas a pasta `SB`. Os 18 arquivos em `SB/Content/Paks/~mods/BlueChanSama` são idênticos aos da edição pública 7.27 RC1. Cada um dos seis módulos contém um arquivo `.pak`, um `.ucas` e um `.utoc`. [Inventário de recursos](verification/Base-contents.txt).

O mod executa lógica de animação dentro do jogo para a cauda e o atalho F8. O hash verifica a integridade do arquivo e não garante segurança. Se o resultado for diferente, interrompa a instalação.

## English

The ZIP contains only the `SB` folder. The 18 files in `SB/Content/Paks/~mods/BlueChanSama` match the public 7.27 RC1 edition byte for byte. Each of six modules includes one `.pak`, one `.ucas` and one `.utoc`. [Asset inventory](verification/Base-contents.txt).

The mod runs in-game animation logic for the tail and F8 shortcut. A matching hash confirms file integrity without guaranteeing safety. Stop if the hash differs.

## PowerShell

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\BlueChanSama-Base.zip
```

[Histórico / Archive](PC-01.md)
