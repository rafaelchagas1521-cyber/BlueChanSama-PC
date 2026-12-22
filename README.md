# BlueChanSama · Stellar Blade

**PC / Steam** · [Português](#pt-br) · [English](#english) · [Releases](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC)

| Edição / Edition | Download | SHA-256 |
| --- | --- | --- |
| Jogo base · Base game **7.27 RC1** | [Baixar ZIP · 193 MB](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC) | [Base](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC) |
| NieR:Automata **7.26** | [Baixar ZIP · 193 MB](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC) | [NieR](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC) |

## PT-BR

BlueChanSama reúne o vestido, a cauda animada com colisão, o cabelo azul-marinho, os chifres de cristal, as orelhas e os ajustes de rosto e cílios. **Instale apenas uma edição.** Cada ZIP contém o mod completo.

### Qual edição baixar?

- **[Jogo base · 7.27 RC1](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC)** para quem tem o jogo base ou apenas o DLC NIKKE. O cabelo usa o controlador de movimento e o material de fios disponíveis no jogo base. A leitura isolada passou sem DLCs pagos ou outros mods. O movimento, o contato com os braços e a aparência dos fios ainda precisam de teste em partida sem DLC.
- **[NieR · 7.26](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC)** para quem tem o DLC **NieR:Automata instalado** e quer o cabelo da versão testada em partida. Ela usa o esqueleto, o controlador e o material de cabelo do NieR. Os 18 arquivos coincidem com os da instalação testada. A leitura isolada passou com o jogo base e NieR, sem o pacote pago NIKKE. O ZIP não inclui o DLC.

Os dois testes usaram a versão Steam `26123051`. A diferença entre as edições está nos módulos de cabelo 04 e 05. Roupa, cauda, rosto e cílios permanecem iguais. Não é preciso usar o salão para começar.

### Instalação manual

1. Feche o jogo. Baixe o **ZIP da sua edição** na tabela acima. Os arquivos automáticos *Source code* do GitHub contêm apenas a documentação da versão. Extraia o ZIP em uma pasta vazia e examine a pasta com seu antivírus.
2. Na Biblioteca Steam, clique com o botão direito em **Stellar Blade → Gerenciar → Explorar arquivos locais**.
3. Abra `SB\Content\Paks` e crie a pasta `~mods` se ela ainda não existir. Copie apenas a pasta **BlueChanSama** extraída para dentro de `~mods`.
4. Confira se há **18 arquivos** diretamente em `~mods\BlueChanSama`. Preserve os nomes internos `DragonD_*`. Um dos arquivos deve estar neste caminho

   ```text
   SB\Content\Paks\~mods\BlueChanSama\DragonD_04_Hair_P.utoc
   ```

5. Abra o jogo normalmente. Use o **penteado inicial** e o traje **Planet Diving Suit (7th)**. Com o traje equipado, pressione e solte **F8** para alternar os cílios. Eles começam pretos. O mod respeita os itens equipados no save e também muda o Noble Elegance se ele estiver disponível. Nenhum item é desbloqueado.

**Para trocar de edição ou remover**, feche o jogo e mova apenas `BlueChanSama` para fora de `Paks`. Guarde também fora de `Paks` as versões anteriores, incluindo `DragonD`, `DragonD_Experimental`, `DragonD_Noble_Experimental` e `DragonD_Lash_Experimental`, se existirem. Depois, copie a nova edição, se desejar. Preserve os demais mods.

**Compatibilidade.** O módulo 04 substitui as tabelas `ItemTable` e `EquipmentTable` por inteiro. Evite outros mods dessas tabelas ou dos mesmos slots de traje, cabelo e rosto. Confira a compatibilidade após atualizações do jogo.

### Segurança e verificação

- Cada ZIP contém seis conjuntos `.pak`, `.utoc` e `.ucas`, além dos textos `LEIA-ME.txt`, `README.txt`, `CONTENTS.txt` e `SHA256SUMS.txt`. Não há EXE, DLL, instalador ou scripts externos. O Blueprint de animação do Unreal roda dentro do jogo para controlar a cauda, a colisão e o atalho F8.
- Em 22 de dezembro de 2026, o Microsoft Defender não detectou ameaças nos dois ZIPs nem nas duas pastas extraídas. O resultado se refere a essa verificação. Recomendamos examinar sua cópia também.
- **O arquivo `.sha256.txt` é opcional.** Ele contém o código que identifica o ZIP e fica fora do jogo. No PowerShell, abra a pasta do download e execute a linha da sua edição. Compare os 64 caracteres de `Hash` com o código publicado. Maiúsculas e minúsculas são equivalentes. Se houver diferença, descarte o arquivo e baixe novamente. O SHA-256 verifica integridade e não substitui o antivírus. [Documentação da Microsoft](https://learn.microsoft.com/pt-br/powershell/module/microsoft.powershell.utility/get-filehash)

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath ".\BlueChanSama-v7.27-rc1-Base-PC.zip"
Get-FileHash -Algorithm SHA256 -LiteralPath ".\BlueChanSama-v7.26-NieR-PC.zip"
```

| ZIP | SHA-256 |
| --- | --- |
| Jogo base | `3cd7cf78e05e338eda00c9e3a1a8e7fc3533998004eb457fcf6a18d10eaa80a0` |
| NieR | `c5dbd85180560d24d6de226285f29d0c59d2384f0512ede0868244615e9e7dd0` |

[Consultar o código disponível no projeto](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC). Os arquivos publicados para instalação não incluem o ambiente de desenvolvimento. Projeto de fã, privado e não oficial. A autorização para redistribuir publicamente recursos derivados do jogo ainda precisa ser confirmada.

---

## English

BlueChanSama includes a dress, a moving dragon tail with collision, navy hair, crystal horns, pointed ears, face details and switchable eyelashes. **Install one edition only.** Each ZIP contains the full mod.

### Choose your download

- **[Base game · 7.27 RC1](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC)** for the base game or the NIKKE DLC alone. This build uses a hair controller and strand material available in the base game. The offline check passed without paid DLC packs or other mods. Hair movement, arm contact and shading still need a base-only playtest.
- **[NieR · 7.26](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC)** requires the **NieR:Automata DLC** to be installed. All 18 mod files match the setup tested in game, including the references to the NieR hair skeleton, controller and material. The offline check passed with the base game and NieR, excluding the paid NIKKE pack. The DLC is not bundled.

Both checks used Steam build `26123051`. Only hair modules 04 and 05 differ. The outfit, tail, face and lashes are identical. You can start with the default hairstyle without visiting the salon.

### Manual installation

1. Close the game. Download the **ZIP for your edition** above. GitHub's automatic *Source code* archives contain only the release documentation. Extract the ZIP into an empty folder and scan the folder with your antivirus.
2. In your Steam Library, right-click **Stellar Blade → Manage → Browse local files**.
3. Open `SB\Content\Paks`. Create `~mods` if missing. Copy only the extracted **BlueChanSama** folder into `~mods`.
4. Check for **18 files** directly inside `~mods\BlueChanSama`. Keep the internal `DragonD_*` names unchanged. One file should be at this path

   ```text
   SB\Content\Paks\~mods\BlueChanSama\DragonD_04_Hair_P.utoc
   ```

5. Launch the game normally. Use the **starting hairstyle** and **Planet Diving Suit (7th)**. With the suit equipped, press and release **F8** to switch eyelash colors. Lashes start black. Saves keep their equipped items. Noble Elegance also changes if available. No items are unlocked.

**To switch editions or uninstall**, close the game and move only `BlueChanSama` outside `Paks`. Keep older `DragonD`, `DragonD_Experimental`, `DragonD_Noble_Experimental` and `DragonD_Lash_Experimental` folders outside `Paks` as well. If switching, copy the new edition next. Leave other mods in place.

**Compatibility.** Module 04 replaces `ItemTable` and `EquipmentTable` in full. Avoid mods that override either table or the same outfit, face or hairstyles. Check compatibility after game updates.

### Safety and integrity

- Each ZIP includes six sets of `.pak`, `.utoc` and `.ucas` files and four text files with both guides, an inventory and individual hashes. No EXE, DLL, installer or external scripts are included. An Unreal animation Blueprint runs in game to control the tail, collision and F8 shortcut.
- Microsoft Defender detected no threats in either archive or the two extracted folders on December 22, 2026. This result applies to that scan. Scan your own copy as well.
- **The `.sha256.txt` download is optional.** It identifies the ZIP and stays outside the game. Open PowerShell in your download folder and run the line for your edition. Compare the 64 characters of `Hash` with the published value, ignoring case. Discard the archive and download it again if they differ. An integrity check does not replace antivirus scanning. [Microsoft instructions](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/get-filehash)

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath ".\BlueChanSama-v7.27-rc1-Base-PC.zip"
Get-FileHash -Algorithm SHA256 -LiteralPath ".\BlueChanSama-v7.26-NieR-PC.zip"
```

| ZIP | SHA-256 |
| --- | --- |
| Base game | [`3cd7cf78e05e338eda00c9e3a1a8e7fc3533998004eb457fcf6a18d10eaa80a0`](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC) |
| NieR | [`c5dbd85180560d24d6de226285f29d0c59d2384f0512ede0868244615e9e7dd0`](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC) |

[Browse the code currently in the project](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC). The setup files omit the development environment. Private, unofficial fan project. Public redistribution permissions for game-derived assets have not been confirmed.
