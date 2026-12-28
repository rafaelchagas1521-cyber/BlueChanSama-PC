# PC-01 · Verificação / Verification

[Guia em português](README.md) · [English guide](English.md) · [Hashes dos ZIPs e módulos](verification/pc-01.json)

| Edição / Edition | Todos os arquivos / All 22 files | 199 pacotes Unreal / Unreal packages |
| --- | --- | --- |
| Base 7.27 RC1 | [SHA-256](verification/Base.sha256) | [Conteúdo / Contents](verification/Base-contents.txt) |
| NieR 7.26 | [SHA-256](verification/NieR.sha256) | [Conteúdo / Contents](verification/NieR-contents.txt) |

## PT-BR

**Revisão de 28/12/2026.** O Microsoft Defender Antivirus não detectou ameaças na verificação personalizada dos dois ZIPs e das cópias extraídas. Motor 1.1.26110.12, inteligência de segurança 1.469.4.0. O resultado vale para os arquivos identificados nesta revisão e tem limitações. Mantenha a proteção ativa e examine sua cópia.

- Os hashes dos ZIPs coincidiram com a release privada original. Todos os hashes internos conferiram. As listas externas também incluem o arquivo de verificação interno. Não foram encontrados caminhos duplicados, entradas que escapam da pasta de extração, links simbólicos, entradas criptografadas ou cabeçalhos de executáveis Windows no início dos arquivos.
- Cada ZIP contém quatro textos na raiz e 18 arquivos de jogo em `BlueChanSama`. Entre os arquivos instalados, apenas os `.ucas` e `.utoc` dos módulos 04 e 05 variam entre as edições.
- **Durante o jogo**, o traje usa o Blueprint compilado `ABP_Combo724`. Ele consulta o movimento da personagem e o contato com o cenário para animar a cauda. Também verifica F8 dentro do jogo para trocar o material dos cílios. O cabelo inicial substitui duas tabelas completas. Conflitos podem afetar outros equipamentos.
- **Limites.** A revisão cobriu estrutura, hashes, inventários e parte da lógica de animação. A pasta [development](development/) contém scripts históricos fora dos ZIPs. Esses scripts não são necessários para jogar e não foram cobertos pela verificação dos ZIPs. A compilação integral e a auditoria completa em execução ficam fora desse escopo. Um hash idêntico por si só não garante segurança nem autoria.

**Se houver divergência**, interrompa a instalação, mantenha o ZIP fora do jogo e registre nome, SHA-256 e alerta exato do antivírus. Use o canal privado de vulnerabilidades do GitHub se disponível. Evite publicar saves, credenciais ou caminhos pessoais. Nenhuma etapa pede para desativar o antivírus ou conceder acesso de administrador a um instalador do mod.

## English

**Review on 2026-12-28.** Microsoft Defender Antivirus reported no threats during a custom scan of both ZIPs and their extracted copies. Engine 1.1.26110.12, security intelligence 1.469.4.0. This is a dated local result for the listed hashes. It cannot rule out every risk. Keep protection enabled and scan your own copy.

- Both ZIP hashes matched the original private release. All internal checksums matched. The external manifests above cover the internal checksum file too. Inspection found no duplicate paths, traversal entries, symbolic links, encrypted entries or Windows executable headers at the start of the files.
- Each ZIP has four text files at its root and 18 game files under `BlueChanSama`. Only the `.ucas` and `.utoc` files for modules 04 and 05 differ between editions among the installed files.
- **Runtime behavior.** The outfit includes the compiled animation Blueprint `ABP_Combo724`. It uses character motion and sphere traces for the tail and checks F8 in game to change eyelash materials. The starter hair module replaces two complete data tables. Conflicts may affect equipment beyond the hairstyle.
- **Scope.** The review covered archive structure, hashes, asset inventories and selected animation logic. The [development](development/) archive contains historical scripts outside the ZIPs. Players do not need them. They were outside the ZIP scan. It does not provide a reproducible build or a comprehensive runtime audit. A matching checksum alone cannot establish safety or author identity.

**If anything differs**, stop, keep the ZIP out of the game and record the filename, SHA-256 and exact antivirus detection. Use GitHub private vulnerability reporting if available. Avoid posting saves, credentials or personal paths. No installation step requires disabling antivirus or granting a mod installer administrator access.

## Conferência por arquivo / File check

[Microsoft Get-FileHash](https://learn.microsoft.com/powershell/module/microsoft.powershell.utility/get-filehash) · [Microsoft Defender scan options](https://learn.microsoft.com/defender-endpoint/command-line-arguments-microsoft-defender-antivirus)

Execute na pasta extraída, ao lado de `LEIA-ME.txt`. Compare o resultado com a lista externa da edição no topo desta página. Este comando opcional apenas lista os arquivos e calcula os hashes.

Run in the extracted folder beside `LEIA-ME.txt`. Compare the output to the matching external manifest above. This optional command only lists files and calculates hashes.

```powershell
$root = (Get-Location).Path
Get-ChildItem -LiteralPath $root -File -Recurse -Force | ForEach-Object {
    $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    $name = $_.FullName.Substring($root.Length + 1).Replace('\','/')
    "$hash  $name"
} | Sort-Object { $_.Substring(66) } -CaseSensitive
```
