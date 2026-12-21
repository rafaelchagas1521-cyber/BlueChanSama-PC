# Stellar Blade · personagem D

Projeto pessoal e privado. A direção aprovada combina 70% de C e 30% de B. O objetivo é preservar a identidade do rosto, os chifres de cristal, os coques, a silhueta do vestido e a cauda de dragão com a iluminação do jogo.

[Conceito aprovado](concepts/D-Hybrid-70C-30B.png) · [Rosto](concepts/D-face.png) · [Vistas](concepts/D-turnaround.png) · [Ângulos](concepts/D-angles.png) · [Histórico de testes](HISTORICO.md)

## V6.8 · teste independente

Abra o [comparativo](build/Teste-V6.8/Comparar.html) e, com o jogo fechado, o [seletor local](build/Teste-V6.8/Escolher.cmd). Os atalhos numerados também funcionam diretamente na pasta `build/Teste-V6.8`. O kit parte da V6.7 com Noble instalado. Ele verifica cada conjunto de três arquivos e conserva as pastas substituídas em `copias`, fora de Paks.

| Opção | Efeito |
| --- | --- |
| 1 ou 2 | Alterna só o módulo 02 entre o estudo proporcional e o corpo anterior. |
| 3 | Atualiza as sobrancelhas e a pele no módulo 03 e as orelhas dos penteados 04 e 05. |
| 4 ou 5 | Ativa ou retira o cabelo da D em **YoRHa Type A No.2 Style** no salão. O módulo 06 inclui as orelhas novas e requer o penteado do DLC. |
| 6 | Reúne as mudanças da V6.8. Tanto Noble quanto A2 continuam selecionáveis. |
| 7 | Restaura os 15 arquivos da V6.7, incluindo o Noble anterior, e retira o módulo 06. |

O [vídeo comparativo](build/Teste-V6.8/previas/Comparar.mp4) usa rotações de teste nos esqueletos compilados. O movimento no jogo depende da física de cada penteado. A roupa nova usa as proporções do estudo a 100% e conserva o encaixe do pescoço. Os ZIPs de corpo e de cabelo ficam separados em `Pacotes-manuais`.

### Reproduzir o teste local

Com o arquivo `build/BodyStudy67/D-estudo.blend` e a instalação de desenvolvimento, execute os comandos abaixo na raiz do projeto. Para usar o corpo anterior na compilação, omita `-StudyBody`.

```powershell
./dragon/pipeline.ps1 Face -StudyBody
./dragon/motion.ps1
./dragon/noble.ps1
./dragon/noble.ps1 -A2 -Preview
python dragon/kit68.py
```

O último comando reúne a variante com o corpo de estudo. Ele requer o histórico local da V6.7, as vistas de `build/BodyStudy67` e `build/Ears68/compare`, o vídeo do Noble e uma pasta de destino livre. Preserve qualquer kit anterior em outra pasta fora do jogo. Para testar todas as trocas em uma cópia temporária, use `./dragon/test_kit68.ps1`. O modelo HTML recebe as prévias durante a montagem.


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
