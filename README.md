# BlueChanSama
**Stellar Blade  /  PC · Steam**　 [Português](README.md) · [English](English.md) · [Verificação](SECURITY.md) · [Versões](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC/releases)

[![BAIXAR MOD — Jogo base  ·  7.27 RC1](images/pt-base.svg)](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC/releases/download/bluechansama-pc-01/BlueChanSama-v7.27-rc1-Base-PC.zip) [![BAIXAR NIER — Requer DLC  ·  7.26](images/pt-nier.svg)](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC/releases/download/bluechansama-pc-01/BlueChanSama-v7.26-NieR-PC.zip)

**Escolha apenas uma edição** · ZIP de 193 MB · [Verificar arquivos](SECURITY.md#pt-br)

Um visual de dragão para Eve com cabelo azul-marinho, chifres de cristal, orelhas pontudas, vestido e cauda animada com colisão.

> **Aviso da 7.27 RC1** — Em partida sem DLC, o cabelo apresentou uma dobra acentuada nas costas. A causa está em investigação. A 7.26 requer o DLC NieR:Automata.

| ![Rosto e chifres](images/bluechansama-portrait.jpg) | ![Traje e cauda](images/bluechansama-outfit.jpg) |
|:---:|:---:|
| Rosto e chifres | Traje e cauda |

Capturas originais da Steam da versão 7.25, antes da correção da trança e do movimento do cabelo inicial. A aparência dos fios pode variar na Base. Clique para ampliar.

## Antes de instalar

Escolha **uma edição**. As duas usam instalação manual, sem instalador, EXE, DLL ou script externo. O mod inclui lógica de animação executada pelo Unreal dentro do jogo.

| Edição | Compatibilidade | Inspecionar |
| --- | --- | --- |
| **Base 7.27 RC1** | Jogo base, com ou sem NIKKE. Defeito visual no cabelo relatado sem DLC. | [Arquivos](verification/Base.sha256) · [Recursos](verification/Base-contents.txt) |
| **NieR 7.26** | Requer NieR:Automata. Testada em jogo pelo autor. | [Arquivos](verification/NieR.sha256) · [Recursos](verification/NieR-contents.txt) |

Verificações feitas na build Steam **26123051**. O módulo de cabelo substitui as tabelas inteiras `ItemTable` e `EquipmentTable`. Evite mods das mesmas tabelas, rosto, roupas ou penteados. Confira a compatibilidade após atualizações.

<a name="instalação-manual"></a>

## Instalação simplificada

Copie e cole a pasta `BlueChanSama` dentro do diretório `C:\Program Files (x86)\Steam\steamapps\common\StellarBlade\SB\Content\Paks\~mods`.

## Instalação detalhada

O caminho acima considera a instalação padrão da Steam. Se o jogo estiver em outro disco ou biblioteca, use o passo 3 para localizar a pasta correta.

[**▶ Baixar o vídeo de instalação** · MP4 · 1080p · 29 s](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC/releases/download/bluechansama-pc-01/BlueChanSama-Instalacao.mp4)

[![Tutorial animado de instalação da BlueChanSama no Windows](images/instalacao.gif)](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC/releases/download/bluechansama-pc-01/BlueChanSama-Instalacao.mp4)

A simulação começa com o ZIP já extraído. Se a pasta `~mods` já existir, abra-a diretamente.

1. Feche o jogo. Confira o nome e o SHA-256 do ZIP abaixo. Examine o arquivo com seu antivírus e extraia em uma pasta vazia.
2. Confira os quatro textos e a pasta `BlueChanSama`. Dentro dela devem existir exatamente seis arquivos de cada extensão `.pak`, `.utoc` e `.ucas`. Se houver arquivos extras ou o hash divergir, interrompa a instalação.
3. Na Steam, abra **Stellar Blade → Gerenciar → Explorar arquivos locais**. Entre em `SB\Content\Paks` e crie `~mods` se necessário.
4. Mova versões anteriores de BlueChanSama ou DragonD para fora de `Paks`. Copie apenas a pasta `BlueChanSama` extraída para `~mods`. Confira o caminho abaixo.
5. Abra o jogo com **Planet Diving Suit (7th)** e o **penteado inicial**. Noble Elegance também muda quando disponível. O mod preserva os requisitos de desbloqueio. Com o traje equipado, pressione e solte **F8** para alternar os cílios.

```text
SB\Content\Paks\~mods\BlueChanSama\DragonD_04_Hair_P.utoc
```

## Desinstalação

1. Feche Stellar Blade. Na Steam, abra **Gerenciar → Explorar arquivos locais** e entre em `SB\Content\Paks\~mods`.
2. Mova a pasta **BlueChanSama** para fora da pasta do jogo. Guarde-a se quiser reinstalar depois.
3. Se os arquivos estiverem soltos em `~mods`, mova apenas os 18 arquivos da lista abaixo para uma pasta de backup fora do jogo. Preserve os outros mods, os arquivos `global` e `pakchunk` e os saves.
4. Abra o jogo e confira o traje e o cabelo originais. Para trocar de edição, feche o jogo e instale apenas uma cópia.

<details>
<summary>Como identificar os 18 arquivos soltos</summary>

Cada nome abaixo aparece com três extensões, `.pak`, `.ucas` e `.utoc`.

```text
DragonD_01_Materials_P
DragonD_02_Outfit_P
DragonD_03_Face_P
DragonD_04_Hair_P
DragonD_05_Noble_P
DragonD_06_Lash_P
```

</details>

## Como o mod foi criado

[Development Journey](JORNADA.md) · [Código histórico](development/) · [Verificação dos arquivos](SECURITY.md#pt-br)

Os scripts em `development/` são ferramentas de criação. Para jogar, use somente a pasta `BlueChanSama` do ZIP da edição escolhida.

## SHA-256 · PC-01

Abra o PowerShell na pasta do ZIP e execute a linha da sua edição. Compare todos os 64 caracteres de `Hash`. A correspondência confirma a integridade do arquivo. [Veja a revisão e seus limites](SECURITY.md#pt-br).

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath ".\BlueChanSama-v7.27-rc1-Base-PC.zip"
Get-FileHash -Algorithm SHA256 -LiteralPath ".\BlueChanSama-v7.26-NieR-PC.zip"
```

**BlueChanSama-v7.27-rc1-Base-PC.zip** · 192.986.804 bytes

```text
3cd7cf78e05e338eda00c9e3a1a8e7fc3533998004eb457fcf6a18d10eaa80a0
```

**BlueChanSama-v7.26-NieR-PC.zip** · 192.985.141 bytes

```text
c5dbd85180560d24d6de226285f29d0c59d2384f0512ede0868244615e9e7dd0
```

---

Projeto de fã independente. Sem vínculo oficial com os criadores ou distribuidores de Stellar Blade.
