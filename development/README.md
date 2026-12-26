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

---

## Desenvolvimento · Development

[Memória técnica e próximos testes](docs/RETOMADA.md) · [Maintenance notes](docs/HANDOVER.md) · [Inventário / File hashes](docs/pc-01.json)

<details>
<summary>Histórico do projeto · Project history</summary>

# Stellar Blade · personagem D

Projeto pessoal e privado. A direção aprovada combina 70% de C e 30% de B. O objetivo é preservar a identidade do rosto, os chifres de cristal, os coques, a silhueta do vestido e a cauda de dragão com a iluminação do jogo.

[Conceito aprovado](concepts/D-Hybrid-70C-30B.png) · [Rosto](concepts/D-face.png) · [Vistas](concepts/D-turnaround.png) · [Ângulos](concepts/D-angles.png) · [Histórico de testes](HISTORICO.md)

## V6.9.0 · cintura, forro e botas

Use **Planet Diving Suit (7th)** e **Noble Elegance**. Com o jogo fechado, abra `build/Teste-V6.9.0/Escolher.cmd`. A opção 1 ativa a V6.9.0 e a opção 4 restaura a V6.8.9. Só o módulo 02 muda. Mantenha as pastas `dados` e `copias` junto ao seletor. Restaure a V6.8.9 antes de usar o seletor anterior.

As comparações locais do Blender em `build/Outfit690` mostram a V6.8.9 à esquerda e a V6.9.0 à direita. Veja `Conjunto.png`, `Frente.png`, `Perfil.png`, `Costas.png`, `Meias.png` e `Botas.png`. No jogo, confira a curva das alças ao levantar os braços e a gola ao virar a cabeça. Ao correr e agachar, observe o encaixe entre o espartilho e a saia, o forro visto de baixo e o cano das botas.

## V6.8.9 · mãos, articulações e corpete

Use **Planet Diving Suit (7th)** e **Noble Elegance**. Com o jogo fechado, abra `build/Teste-V6.8.9/Escolher.cmd`. A opção 1 ativa o corpo e a roupa novos. A opção 4 restaura a V6.8.8 aprovada. O seletor troca apenas o módulo 02 e conserva os dois módulos de cabelo, o rosto e os materiais. Mantenha `dados` e `copias` junto ao seletor. Para voltar a usar o seletor antigo, restaure antes a V6.8.8.

As comparações locais mostram o conjunto anterior à esquerda e o novo à direita. As vistas em `build/Hands689` mostram repouso, palma e pegada. As de `build/Outfit689` mostram frente, perfil e costas. São imagens do Blender. No jogo, observe a base do polegar ao segurar a arma, o tecido no cotovelo dobrado, o joelho ao agachar e as alças na altura das clavículas ao girar o tronco.

## V6.8.8 · topo e mechas laterais

Use **Noble Elegance** com **Planet Diving Suit (7th)**. Com o jogo fechado, abra `build/Teste-V6.8.8/Escolher.cmd`. A opção 1 ativa a V6.8.8 e a 4 restaura a V6.8.7. O seletor confere os cinco módulos e troca apenas o 05. Preserve `dados` e `copias`. Antes de usar o seletor anterior, volte à V6.8.7 por este menu.

- De cima, confira se o redemoinho se mistura à franja sem um degrau e se os fios cobrem o centro dos coques.
- De perfil, observe a mecha em volta da base do chifre e a abertura da orelha. Ao virar a cabeça e frear, acompanhe as pontas junto ao maxilar e à gola.

As cinco comparações em `build/Front688` mostram a V6.8.7 à esquerda e a V6.8.8 à direita. A vista `Vertical` olha diretamente para o topo, com a franja na parte inferior da imagem. A vista `Topo` mostra a transição para a frente. Os materiais neutros e o molde de rosto servem apenas para inspeção no Blender. A malha e a simulação das três camadas longas continuam iguais às da V6.8.7.

## V6.8.7 · arco da franja e queda ao lado da cauda

Use **Noble Elegance** com **Planet Diving Suit (7th)**. Com o jogo fechado, abra `build/Teste-V6.8.7/Escolher.cmd`. A opção 1 ativa a V6.8.7 e a 4 restaura a V6.8.6. O seletor confere os cinco módulos e troca apenas o 05. Preserve `dados` e `copias`. Antes de usar um seletor mais antigo, volte à V6.8.6 por este menu.

- No salão, acompanhe a borda externa de uma mecha lateral até a outra, passando pelo topo da franja. De perfil, observe o cabelo puxado para trás entre a mecha e o coque.
- Em movimento, confira a queda abaixo da cintura ao frear ou fazer uma curva. Visto de costas, o cabelo passa pela direita da base da cauda. A trajetória considera a forma em repouso. Ainda é preciso observar o que acontece quando a cauda muda de lado.

Os comparativos de estúdio ficam em `build/Front687` e `build/Rear687`. A V6.8.7 aparece à direita. A frente usa um molde de rosto e materiais de inspeção. O [histórico](HISTORICO.md) descreve o ensaio de inclinação e os limites da simulação.

## V6.8.6 · franja, nuca e queda do comprimento

Use **Noble Elegance** com **Planet Diving Suit (7th)**. Com o jogo fechado, abra `build/Teste-V6.8.6/Escolher.cmd`. A opção 1 ativa a V6.8.6 e a 4 restaura o cabelo da V6.8.5. O seletor troca apenas o módulo 05. Mantém o rosto da V6.8.5, a roupa da V6.8.4, o cabelo base e os materiais. Preserve `dados` e `copias`. Volte à V6.8.5 antes de usar o seletor anterior.

- No salão, confira se a franja cobre mais a testa e se o relevo acompanha as duas laterais do rosto. O centro forma um arco contínuo. O Poppin' Twin Tails serviu de referência visual.
- De costas, a camada longa passa por cima das pontas curtas da nuca. Observe a junção ao virar a cabeça e o espaço para a cauda ao parar de correr.
- O esqueleto e o controlador continuam os da YoRHa A2. As três camadas físicas da D têm mais liberdade perto do quadril. As pontas ainda passam da saia. Confira o balanço ao frear, virar e correr com o cotovelo para trás.

As comparações locais ficam em `build/Front686` e `build/Flux686`. A versão anterior aparece à esquerda. São prévias de estúdio com materiais aproximados. As vistas de trás usam a posição simulada sob gravidade com a cabeça parada. Consulte o [histórico](HISTORICO.md) para ver os testes e seus limites.

## V6.8.5 · franja, comprimento abaixo do quadril e rosto

Escolha **Noble Elegance** com **Planet Diving Suit (7th)**. O seletor `build/Teste-V6.8.5/Escolher.cmd` troca rosto e cabelo juntos com o jogo fechado. A opção 1 aplica a dupla e a opção 4 restaura o estado da V6.8.4. Isso inclui o rosto da V6.7 que estava ativo naquele teste. Preserve as pastas `dados` e `copias`. Volte à V6.8.4 antes de usar o seletor antigo.

- O penteado é da D. Usa o esqueleto, o controle de movimento e o material local do A2. A frente foi modelada seguindo a foto do Poppin' Twin Tails, com mechas mais contínuas no topo e nas têmporas. Os dois penteados originais continuam disponíveis.
- A franja e os coques compartilham a cor e a resposta à luz do comprimento. Os chifres e a abertura das orelhas foram mantidos. Na pose inicial as pontas desceram 35,8 cm e a largura máxima passou de 39,9 para 50,6 cm.
- O módulo 03 ajusta cor, relevo e materiais do rosto compartilhado pela EVE. O efeito aparece com outras roupas e penteados. Preservei os contornos geométricos e as expressões originais. A roupa e as mãos continuam na V6.8.4.

Para avaliar, observe o brilho entre o coque e a nuca sob uma mesma luz, a altura da franja ao virar a cabeça e a queda das pontas ao correr, frear e mudar de direção. Confira o contato com cotovelos e cauda. Em modo foto, compare as escamas em três quartos e os lábios durante um sorriso.

As comparações locais ficam em `build/Front685`, `build/Face685` e `build/Flux685/Comprimento-684-685.png`. As prévias de cabelo usam materiais de estúdio. O comparativo de costas mostra a pose inicial, antes da gravidade. Consulte [as verificações e os limites](HISTORICO.md) para reproduzir os ensaios.

## V6.8.4 · topo, laterais, cotovelos e proporções da D

Use **Noble Elegance** com **Planet Diving Suit (7th)** para testar o contato com os braços. O YoRHa Type A No.2 continua original. A D usa o material e o controle de movimento do A2 como dependências locais. A malha é própria. Mantive a altura das pontas na cintura, os coques, os chifres e as orelhas.

Compare no Blender a V6.8.3 à esquerda e a V6.8.4 à direita. A iluminação e os materiais são de prévia. O oval claro substitui a cabeça nas imagens de cabelo.

[Topo](build/Flux684/Topo-683-684.png) · [Abertura da orelha](build/Flux684/Lateral-683-684.png) · [Dorso das mãos](build/Hands684/Dorso-683-684.png) · [Palmas](build/Hands684/Palma-683-684.png) · [Roupa de frente](build/Outfit684/Roupa-0.png) · [Costas](build/Outfit684/Roupa-145.png)

Com o jogo fechado, abra o [seletor V6.8.4](build/Teste-V6.8.4/Escolher.cmd). Cada opção define os dois módulos. O seletor verifica os arquivos e guarda uma cópia dos módulos trocados. Use a opção 4 antes de reutilizar o seletor anterior.

| Opção | Noble | Roupa |
| --- | --- | --- |
| 1 · Testar os dois | V6.8.4 | V6.8.4 |
| 2 · Só cabelo | V6.8.4 | V6.8.3 |
| 3 · Só roupa | V6.8.3 | V6.8.4 |
| 4 · Voltar à V6.8.3 | V6.8.3 | V6.8.3 |

Na corrida, observe o cotovelo de cada lado ao acelerar, frear e virar. O [teste local do NvCloth](build/Collision684/elbow684.json) simula o contato com os braços. A resposta depende de o jogo enviar os volumes de colisão ao cabelo. Confira também a raiz atrás de cada coque e a costura interna da manga na axila, que ainda pode ter um pequeno recorte com o braço levantado.

## V6.8.3 · Noble até a cintura e ajuste do vestido

Selecione **Noble Elegance** e **Planet Diving Suit (7th)**. Para comparar a queda do cabelo, troque para o **YoRHa Type A No.2** original na mesma iluminação. Os dois penteados precisam estar disponíveis no jogo.

Com o jogo fechado, abra o [seletor V6.8.3](build/Teste-V6.8.3/Escolher.cmd).

| Opção | Noble | Roupa |
| --- | --- | --- |
| 1 · Testar os dois | V6.8.3 | V6.8.3 |
| 2 · Só cabelo | V6.8.3 | V6.8 |
| 3 · Só roupa | V6.8.2 | V6.8.3 |
| 4 · Voltar à V6.8.2 | V6.8.2 | V6.8 |

O seletor verifica os arquivos, guarda uma cópia de cada módulo trocado e preserva os materiais, o rosto e o cabelo base. Antes de reutilizar o seletor V6.8.2, escolha 4 aqui.

O [ensaio de corrida](build/Sprint683/perfil.svg) compara o movimento dos ossos. Os pontos dourados indicam o limite de deslocamento de cada ponta. O movimento real depende da simulação no jogo. Confira a queda ao acelerar e ao frear, a cor da franja em relação aos coques e o contato das pontas com a cauda. Compare a lateral do vestido ao movimentar o braço [antes](build/Outfit683/Roupa-Frente-Antes.png) e [depois](build/Outfit683/Roupa-Frente-Ajuste.png). A prévia da roupa mostra o encaixe interno. O jogo completa o pescoço com a cabeça nativa.

## V6.8.2 · Noble com três camadas e corpo proporcional

No salão, escolha **Noble Elegance**. Para conferir o corpo, use **Planet Diving Suit (7th)**. O YoRHa Type A No.2 continua original. A variante do Noble usa os recursos locais do A2 como dependências e exige ambos os penteados. O pacote 05 contém a malha da D no Noble, cinco instâncias de material e dois mapas da orelha. O módulo de edição em C++ fica fora do jogo.

O [seletor da V6.8.2](build/Teste-V6.8.2/Escolher.cmd) funciona com o jogo fechado. A opção 1 ativa o corpo proporcional e os dois cabelos atualizados. As opções 2 e 3 alternam só o corpo, 4 e 5 alternam só os cabelos e as orelhas. A opção 6 restaura o corpo V6.7 e os penteados V6.8.1. Use essa opção antes de voltar ao seletor da V6.8.1. As trocas preservam os módulos 01 e 03.

A [vista de perfil no Blender](build/Ears682/V6.8.2-perfil.png) mostra o novo encaixe. Confira no jogo o lóbulo dos dois lados e a abertura da franja acima dos olhos. Ao correr, frear e virar, observe a altura da nuca e a folga das pontas em relação à cauda.

Para reproduzir a partir da cena V6.8 local e do Unreal 4.26 com ferramentas de C++, execute `./dragon/flux682.ps1`. Para conferir a compilação atual sem reimportar, use `./dragon/flux682.ps1 -CheckOnly`. O teste do seletor em arquivos isolados usa `./dragon/test_kit682.ps1`. A montagem por `python -B dragon/kit682.py` exige uma pasta de saída livre e o kit V6.8.1 intacto.

## V6.8.1 · Noble e orelhas

O **Noble Elegance** usa as mechas da D com a queda inspirada no YoRHa Type A No.2 Style. A vaga do YoRHa permanece original. Os cabelos base e Noble têm material próprio para as orelhas, com cor e relevo de 1024 × 1024.

Abra o [comparativo](build/Teste-V6.8.1/Comparar.html) ou o [vídeo do Noble](build/Teste-V6.8.1/previas/Comparar.mp4). O vídeo compara a V6.7 e a V6.8.1 no mesmo giro artificial. O jogo determina a resposta à corrida e à frenagem. A aba de rosto compara as opções de maquiagem, independentemente da opção de cabelo.

Com o jogo fechado, use o [seletor local](build/Teste-V6.8.1/Escolher.cmd). As pastas substituídas ficam em `copias`. O kit anterior foi guardado em `build/history/v6.8/kit-anterior`.

| Opção | Efeito |
| --- | --- |
| 1 ou 2 | Troca apenas o módulo 02 entre o estudo proporcional e o corpo anterior. |
| 3 | Seleciona o rosto V6.8 preservando a modalidade de cabelo. |
| 4 | Aplica só 04 e 05 com orelhas detalhadas e movimento novo no Noble. |
| 5 | Recupera os dois penteados anteriores correspondentes à versão do rosto. |
| 6 | Ativa corpo e rosto V6.8 com cabelos V6.8.1. |
| 7 | Restaura os 15 arquivos da V6.7. |

### Compilação local

Com a cena V6.8 de `build/face6` pronta, execute a sequência abaixo. Para reconstruir a cena de partida, use primeiro `./dragon/pipeline.ps1 Face -StudyBody` com o estudo local. A etapa do Noble produz também os mapas usados no cabelo base.

```powershell
./dragon/noble.ps1 -Flow -Preview
./dragon/motion.ps1
python dragon/kit68.py
./dragon/test_kit68.ps1
```

O kit reúne os arquivos locais preservados de V6.7 e V6.8, a variante nova, o estudo de corpo, as vistas de `build/Ears681` e os dois vídeos do Noble. A montagem requer uma pasta de destino livre. Preserve os kits anteriores e as cópias de segurança fora do jogo. O teste automatizado usa uma cópia isolada.


## V6.7 · cabelo, orelhas e maquiagem

O [comparativo local](models/cabeca-v67.html) reúne a curva da nuca, o balanço das pontas, a cobertura das têmporas, as orelhas e o batom em três expressões. Os testes de movimento usam ângulos definidos no Blender. O resultado na corrida depende da física do jogo.

A V6.7 mantém a malha e os movimentos faciais da EVE. O módulo 03 usa uma máscara de fios com dois grupos e uma sombra suave nas sobrancelhas. A cor malva se dissolve mais cedo nos cantos da boca. O queixo, o nariz, o filtro labial, os olhos e as escamas mantêm o acabamento anterior. Os dois penteados receberam a nova extensão da orelha e os fios sobre as têmporas.

O [estudo de corpo vestido](build/BodyStudy67/D-estudo.blend) é independente dos pacotes. O controle **Estudo** vai de 0, com o corpo atual, a 1, com a proposta proporcional guiada pelas medidas da EVE. As prévias usam a cabeça anterior. Para refazer as medidas, o arquivo e as três vistas, execute `./dragon/BodyStudy67.ps1 -Render`.

## Testar o cabelo no salão

O [comparativo de proporções](models/proporcoes-v66.html) usa as capturas originais da V6.6 e a referência em `tests/local/V6.6`. A vista frontal alinha as pupilas e oferece guias para a boca e o queixo. A leitura é aproximada. O estudo preserva o rosto da EVE, inclusive as sobrancelhas.

O [vídeo de teste](build/Noble67/Movimento-D.mp4) mostra as mechas D com os pesos lidos do pacote final e rotações simuladas no Blender. A amplitude real depende da animação do jogo. O módulo opcional 05 usa o espaço do **Noble Elegance** no salão. O primeiro penteado continua disponível para comparar o movimento.

1. Com o jogo fechado, mantenha os 12 arquivos da V6.7 Motion na pasta `DragonD_Experimental`. O cabelo novo usa os materiais dos módulos 01 e 04.
2. Extraia [D-Noble-Experimental.zip](build/Noble67/D-Noble-Experimental.zip) em `SB/Content/Paks/~mods`. Confira se a pasta separada `DragonD_Noble_Experimental` contém os três arquivos `DragonD_05_Noble_P`. Evite usar outro mod do mesmo penteado ao mesmo tempo.
3. No salão, escolha **Noble Elegance**. Confira o movimento na nuca e nas pontas ao virar, correr e parar. Observe o contato com a gola, os ombros e a cauda. A física e os materiais desse espaço ainda precisam ser confirmados no jogo.
4. Para voltar ao Noble original, feche o jogo e mova apenas `DragonD_Noble_Experimental` para fora de `Paks`.

Para gerar o adicional a partir dos arquivos locais da V6.7, use `./dragon/noble.ps1`. A opção `-CheckOnly` relê o pacote existente, testa os pesos e recria o ZIP. Acrescente `-Preview` para renderizar a prévia de 60 quadros com Blender e FFmpeg. O script escreve somente no projeto. Para instalar o módulo 05 com o jogo fechado, use `./dragon/install_noble.ps1` na primeira instalação ou `./dragon/install_noble.ps1 -Update` para trocar uma versão existente. O instalador guarda a anterior em `build/history`.

## V6.6 · contorno, nariz e lábios

O [comparativo local](models/rosto.html) abre com o conceito D e os estudos das versões 6.5 e 6.6 na mesma pose e luz. Em **Luz lateral**, alterne a versão à direita para ver as duas cristas que ligam a base do nariz ao arco do lábio superior. Em **Contorno**, compare a transição da mandíbula para o queixo. **Comparar expressões** mantém a câmera fixa e mostra o sorriso simulado.

A V6.6 ajusta a cor e o relevo do nariz, do filtro labial, dos lábios e da mandíbula. O batom mantém a base malva. A malha da EVE conserva a silhueta, as expressões e os movimentos originais. As 19 escamas de cada lado, os olhos e as sobrancelhas permanecem como na V6.5.

**Ver captura do jogo** mostra as fotos da V6.5 Motion e, para os sorrisos, as da V6.4. As abas de cabelo incluem vistas isoladas do Blender. **Comprimento** traz links para as referências do salão. As capturas e os estudos estão disponíveis somente no computador de teste.

O penteado usa o material de cabelo do jogo, duas cores de mecha e mapas próprios de 2.048 × 2.048. A franja e o comprimento têm camadas recortadas e fios soltos. Os coques recebem arcos sobre as tranças. Uma máscara atua na cauda auxiliar de **EVE_HR_01, cor A**. Qualquer peça que use essa mesma instância poderá perder a cauda. A espada permanece visível. A variante Motion liga a franja e as laterais às seis cadeias nativas. Na versão fixa, todo o cabelo acompanha a cabeça. O comprimento das costas não tem física independente em nenhuma das duas.

**Teste no jogo** · Use o Planet Diving Suit (7th) e o primeiro penteado na cor A. No modo foto, oculte a interface com H. Compare repouso, sorriso leve e sorriso aberto sem mudar o enquadramento. Olhe a ponta do nariz e o arco dos lábios sob luz difusa e depois com a luz vindo de lado. Em três quartos, confira se o relevo acompanha a boca sem formar vincos escuros.

### V6.7 Motion

A variante Motion reutiliza os módulos 01 a 03 da V6.7 fixa. Apenas o módulo 04 muda. A opção depende do controlador de animação do primeiro penteado. Compare o movimento das laterais ao virar a cabeça, a folga ao redor dos olhos e o comportamento em cenas de diálogo.

Com o jogo fechado, use apenas uma das duas variantes. O comando de atualização guarda a anterior.

| Objetivo | Comando na raiz do projeto |
| --- | --- |
| Gerar a opção com movimento após compilar a V6.7 fixa | `./dragon/motion.ps1` |
| Repetir os testes da variante Motion | `./dragon/motion.ps1 -CheckOnly` |
| Conferir os arquivos sem instalar | `./dragon/release.ps1 CheckVariant -NativeFace -Motion` |
| Ativar a variante Motion | `./dragon/release.ps1 Update -NativeFace -Motion` |
| Atualizar apenas 03 e 04 na instalação Motion já compatível com 01 e 02 | `./dragon/release.ps1 Update -NativeFace -Motion -HeadOnly` |
| Voltar à V6.7 fixa | `./dragon/release.ps1 Update -NativeFace` |

O ZIP de Motion fica em `build/Motion65/D-Experimental-Motion.zip` e a versão fixa em `build/D-Experimental.zip`. Cada ZIP já contém os 12 arquivos.

## Arquivo da V5

[Comparar o conceito aprovado, os registros da V4 e a prévia da V5](models/comparar.html). Abra o HTML localmente para alternar entre rosto, três quartos, perfil, traje, manga, corpo inteiro e piscada. As cinco primeiras vistas incluem as capturas da V4 quando disponíveis no computador de teste. As imagens se abrem na íntegra com um clique.

[Modelo editável do Blender](models/D-sculpt.blend) · [Frente](models/previews/front.png) · [Três quartos](models/previews/three.png) · [Costas](models/previews/back.png) · [Rosto](models/previews/face.png) · [Rosto em três quartos](models/previews/angle.png)

<img src="models/previews/studio.png" width="350" alt="Personagem D no estúdio do Blender"> <img src="models/previews/studio-face.png" width="380" alt="Detalhes do rosto e da franja no Blender">

[Rosto em estúdio](models/previews/studio-face.png) · [Três quartos](models/previews/studio-angle.png) · [Perfil em estúdio](models/previews/studio-profile.png) · [Manga de tule](models/previews/studio-sleeve.png) · [Detalhe do traje](models/previews/studio-dress.png) · [Teste de pálpebras](models/previews/blink.png) · [Rosto de perfil](models/previews/profile.png)

As prévias mostram a geometria em estúdio no Blender. As imagens de conceito e as capturas de jogo são referências de comparação separadas. A cena editável inclui roupa, rosto, cabelo, cauda, materiais, luzes e câmera. A pele do rosto usa a referência D. As íris, pálpebras, cílios e escamas têm geometria própria. O arquivo editável inclui as texturas do rosto, dos olhos e do tule. As mangas usam uma camada externa de tecido com bordados e um braço de pele por dentro. O estúdio aproxima a transparência com um canal alfa. No jogo, o material nativo usa opacidade conforme o ângulo de visão e um mapa de normais para o relevo da trama. Os desenhos de referência foram mantidos em [references](references).

## Instalação da V6.7

As mudanças na pele, nos olhos e nas sobrancelhas também podem aparecer em outros trajes que compartilhem esses recursos da EVE. Outros mods de rosto que alterem os mesmos mapas podem entrar em conflito. O penteado controla os chifres e as extensões das orelhas.

| Módulo | Conteúdo |
| --- | --- |
| 01 Materials | Instâncias e texturas comuns preservadas da V5. |
| 02 Outfit | As duas variantes do traje com as peças rígidas das bochechas removidas. |
| 03 Face | Mapas locais de cor e relevo com escamas, nariz, filtro labial, lábios e queixo. Instâncias da íris e das sobrancelhas e máscara própria dos fios. |
| 04 Hair | Penteado, materiais de fios, máscara da cauda A, chifres e pontas das orelhas. |

Cada módulo tem três arquivos correspondentes, com as extensões `.pak`, `.ucas` e `.utoc`. O instalador gerencia o conjunto completo em `SB/Content/Paks/~mods/DragonD_Experimental`. O módulo 02 depende de 01. O módulo 03 usa os materiais de pele e olhos do jogo. Os chifres em 04 conservam o cristal de 01. Mantenha os demais mods separados. Feche o jogo antes de trocar a instalação.

| Objetivo | Comando no PowerShell, na raiz do projeto |
| --- | --- |
| Instalar pela primeira vez | `./dragon/release.ps1 Install -NativeFace` |
| Atualizar a instalação completa e guardar a anterior | `./dragon/release.ps1 Update -NativeFace` |
| Desativar o conjunto completo | `./dragon/release.ps1 Disable` |
| Restaurar o conjunto desativado | `./dragon/release.ps1 Enable` |

O script interrompe a troca se encontrar conteúdo estranho na pasta da instalação. Update usa o mesmo volume do jogo e guarda cópias em `build/history`. Disable move a pasta do mod para `build/D-disabled`. Os saves e os arquivos originais do jogo ficam fora desse procedimento.

## Reproduzir a compilação

Ambiente usado no Windows com PowerShell 7, Python 3 com Pillow 13 para leitura de BC5 e BC7, Blender 5.2, Unreal Engine 4.26.2, ferramentas C++ MSVC v142, SDK do Windows 10, Git e .NET SDK 10. A variável de caminho para a Unreal tem valor padrão `C:\GameDev\Unreal\UE_4.26`. O jogo fica em `C:\GameDev\SteamLibrary\steamapps\common\StellarBlade`. Os parâmetros `-Game`, `-Blender` e `-Engine` permitem definir outros caminhos no script principal.

```powershell
./tools/setup.ps1 -PortableSdk
./project.ps1 Check
./dragon/pipeline.ps1 All
./dragon/pipeline.ps1 Face
```

Omitir `-PortableSdk` usa um SDK já disponível. A primeira compilação restaura CUE4Parse via NuGet. A compatibilidade depende do mapeamento da versão instalada. Guarde alterações manuais fora de `build`, pois a geração substitui as saídas anteriores.

A primeira execução de `All` cria a base compartilhada da V5 e as medidas da pose de importação. Com essa base presente, execute somente `./dragon/pipeline.ps1 Face` para reconstruir a V6.7. `CheckFace` confere a compilação e prepara o ZIP sem instalar. Os comandos antigos `All` e `Check` também preparam um ZIP no mesmo destino, com o rosto antigo. Termine com `Face` ou `CheckFace` antes de atualizar o jogo.

Durante a compilação, `Skin.cs` projeta os pontos das escamas em UV0 da EVE e prepara os dois mapas modificados a partir da instalação local. `Features.cs` modela o relevo e verifica 22 pontos durante o sorriso. `Study.cs` gera 20 estudos em `build/face6/study-*.bmp` para a comparação. As imagens correspondentes da pele anterior ficam em `build/history/v6.5/comparativo`. A validação relê o pacote da Unreal, confere os parâmetros dos olhos, verifica os 38 centros de escama e compara os mapas BC7 e BC5 com os arquivos de entrada. `Fibres.cs` gera os mapas lineares de cobertura, altura, variação por fio e raiz. `groom.py` distribui as mechas nas guias. A validação testa a máscara vazia da cauda, a cobertura de cada faixa e as coordenadas dos triângulos. `hair_studio.py` gera três vistas em `build/face6/studio-*.png`. Os estudos e os mapas ficam no computador de teste.

A cena local `build/face6/D-attachments.blend` contém as peças próprias e deixa livre a área da cabeça. A face original aparece no jogo. A compilação usa os diretórios `build/NativeFace` e `build/FaceStage`. O instalador anterior permanece compatível com a estrutura de 12 arquivos.

### Etapas de base da V5

1. `Fit` lê metadados da instalação local, cria as malhas em centímetros e renderiza a cena. A cena com controles fica em `build/dragon/D-rig.blend`. O quadro 1 é a pose de ajuste e o quadro 2 mostra a silhueta.
2. `Export` acrescenta a exportação dos cinco FBX. O script utiliza o exportador com os complementos carregados somente durante a sessão.
3. `All` executa as etapas anteriores, gera os mapas de superfície e cria um projeto limpo em `build/DragonProject/<data-hora>/SB` para cada importação. `LastImport.txt` aponta para a última importação bem-sucedida. Isso evita reutilizar um material de outro FBX. O editor usa Python apenas na importação.
4. `Check` relê os pacotes, compara a hierarquia e os caminhos dos esqueletos, confere as expressões, os materiais, os parâmetros e a geometria. Compara os vértices por material nos dois sentidos entre a fonte e o pacote. Também testa o retorno à pose inicial, o fechamento das pálpebras, o espaço para as mãos em duas poses, a separação entre pele e tule em seis poses até 90° e o contato da coxa com o tecido em dez poses. A saída para instalação é `build/D-Experimental.zip`. A compilação mantém a instalação da Steam intacta até executar Install ou Update.
5. `./dragon/pipeline.ps1 Studio` cria uma cena local em `build/dragon/D-studio.blend` com os mapas de cor, acabamento e relevo da compilação. As seis prévias de estúdio usam a luz do Blender. O jogo aplica a própria iluminação e os materiais nativos.

Os comandos de estudo em `project.ps1` e `tools/test_ue.ps1` pertencem à etapa inicial do projeto. O desenvolvimento atual usa `dragon/pipeline.ps1`.

## Limites atuais

A iluminação da cena afeta o batom e a íris. As escamas seguem a deformação da pele e podem se alongar com expressões intensas. O relevo vem do mapa de normais e não altera a silhueta. A V6.8 oferece uma alternativa de corpo e vestido. A cauda permanece como na V5.

A instalação do jogo, as cópias de testes, os arquivos de compatibilidade, a cena com esqueleto, as capturas, as ferramentas externas e os pacotes compilados permanecem locais. Antes de qualquer distribuição, confirme as permissões aplicáveis às referências e aos arquivos.

[Guia de materiais](https://github.com/Stellar-Blade-Modding-Team/Stellar-Blade-Modding-Guide/wiki/Materials) · [CUE4Parse](https://github.com/FabianFG/CUE4Parse) · [Exportador FBX](https://github.com/AzurieWolf/Stellar-Blade-FBX-Exporter) · [UEFormat](https://github.com/h4lfheart/UEFormat)


</details>
