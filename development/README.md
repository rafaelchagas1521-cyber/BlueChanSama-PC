# Stellar Blade · personagem D

Projeto pessoal e privado. A direção aprovada combina 70% de C e 30% de B. O objetivo é preservar a identidade do rosto, os chifres de cristal, os coques, a silhueta do vestido e a cauda de dragão com a iluminação do jogo.

[Conceito aprovado](concepts/D-Hybrid-70C-30B.png) · [Rosto](concepts/D-face.png) · [Vistas](concepts/D-turnaround.png) · [Ângulos](concepts/D-angles.png) · [Histórico de testes](HISTORICO.md)

## V6.3 · acabamento das escamas e olhar

O [comparativo do rosto](models/rosto.html) reúne o conceito aprovado, os três prints locais da V6.2 e as vistas da V6.3 em [frente](models/previews/scale-frente.png), [três quartos](models/previews/scale-angulo.png) e [perfil](models/previews/scale-perfil.png). Use **Comparar escamas sob a mesma luz** para alternar entre a captura do jogo e a prévia anterior do Blender. A comparação em estúdio usa as mesmas câmeras e luzes nas duas versões.

As 19 escamas de cada bochecha têm bordas mais finas e acabamento acetinado. O azul clareia até um tom perolado nas pontas. A cor da íris e das sobrancelhas foi ajustada com as texturas originais do jogo. A cabeça, a pele, a mandíbula, os cílios, as pálpebras e as expressões continuam sendo os da EVE.

**Teste no jogo** · Use o Planet Diving Suit (7th) original e o primeiro penteado. No modo foto, oculte a interface com H. Compare de frente, a 45° e de perfil na luz da V6.2. Confira a intensidade do reflexo na bochecha, a leitura da íris sob a franja e as bordas das escamas em repouso e num sorriso leve. A confirmação visual no jogo está pendente.

## Arquivo da V5

[Comparar o conceito aprovado, os registros da V4 e a prévia da V5](models/comparar.html). Abra o HTML localmente para alternar entre rosto, três quartos, perfil, traje, manga, corpo inteiro e piscada. As cinco primeiras vistas incluem as capturas da V4 quando disponíveis no computador de teste. As imagens se abrem na íntegra com um clique.

[Modelo editável do Blender](models/D-sculpt.blend) · [Frente](models/previews/front.png) · [Três quartos](models/previews/three.png) · [Costas](models/previews/back.png) · [Rosto](models/previews/face.png) · [Rosto em três quartos](models/previews/angle.png)

<img src="models/previews/studio.png" width="350" alt="Personagem D no estúdio do Blender"> <img src="models/previews/studio-face.png" width="380" alt="Detalhes do rosto e da franja no Blender">

[Rosto em estúdio](models/previews/studio-face.png) · [Três quartos](models/previews/studio-angle.png) · [Perfil em estúdio](models/previews/studio-profile.png) · [Manga de tule](models/previews/studio-sleeve.png) · [Detalhe do traje](models/previews/studio-dress.png) · [Teste de pálpebras](models/previews/blink.png) · [Rosto de perfil](models/previews/profile.png)

As prévias mostram a geometria em estúdio no Blender. As imagens de conceito e as capturas de jogo são referências de comparação separadas. A cena editável inclui roupa, rosto, cabelo, cauda, materiais, luzes e câmera. A pele do rosto usa a referência D. As íris, pálpebras, cílios e escamas têm geometria própria. O arquivo editável inclui as texturas do rosto, dos olhos e do tule. As mangas usam uma camada externa de tecido com bordados e um braço de pele por dentro. O estúdio aproxima a transparência com um canal alfa. No jogo, o material nativo usa opacidade conforme o ângulo de visão e um mapa de normais para o relevo da trama. Os desenhos de referência foram mantidos em [references](references).

## Instalação da V6.3

Os ajustes das íris e sobrancelhas também podem aparecer em outros trajes que usam esses materiais. O traje controla as escamas e o penteado controla os chifres e as extensões das orelhas.

| Módulo | Conteúdo |
| --- | --- |
| 01 Materials | Instâncias e texturas comuns preservadas da V5. |
| 02 Outfit | Duas variantes do traje com as escamas ligadas à cabeça. As áreas de cada escama ficam em um mapa próprio. |
| 03 Face | Acabamento das escamas, ajuste da íris e tom das sobrancelhas. |
| 04 Hair | Penteado, chifres e pontas das orelhas. |

Cada módulo tem três arquivos correspondentes, com as extensões `.pak`, `.ucas` e `.utoc`. O instalador gerencia o conjunto completo em `SB/Content/Paks/~mods/DragonD_Experimental`. O módulo 02 depende de 01 e 03. O módulo 03 herda a máscara do cristal de 01. Os chifres em 04 conservam o cristal de 01. Mantenha os demais mods separados. Feche o jogo antes de trocar a instalação.

| Objetivo | Comando no PowerShell, na raiz do projeto |
| --- | --- |
| Instalar pela primeira vez | `./dragon/release.ps1 Install -NativeFace` |
| Atualizar a instalação completa e guardar a anterior | `./dragon/release.ps1 Update -NativeFace` |
| Desativar o conjunto completo | `./dragon/release.ps1 Disable` |
| Restaurar o conjunto desativado | `./dragon/release.ps1 Enable` |

O script interrompe a troca se encontrar conteúdo estranho na pasta da instalação. Update usa o mesmo volume do jogo e guarda cópias em `build/history`. Disable move a pasta do mod para `build/D-disabled`. Os saves e os arquivos originais do jogo ficam fora desse procedimento.

## Reproduzir a compilação

Ambiente usado no Windows com PowerShell 7, Python 3 com Pillow para leitura da textura BC1, Blender 5.2, Unreal Engine 4.26.2, ferramentas C++ MSVC v142, SDK do Windows 10, Git e .NET SDK 10. A variável de caminho para a Unreal tem valor padrão `C:\GameDev\Unreal\UE_4.26`. O jogo fica em `C:\GameDev\SteamLibrary\steamapps\common\StellarBlade`. Os parâmetros `-Game`, `-Blender` e `-Engine` permitem definir outros caminhos no script principal.

```powershell
./tools/setup.ps1 -PortableSdk
./project.ps1 Check
./dragon/pipeline.ps1 All
./dragon/pipeline.ps1 Face
```

Omitir `-PortableSdk` usa um SDK já disponível. A primeira compilação restaura CUE4Parse via NuGet. A compatibilidade depende do mapeamento da versão instalada. Guarde alterações manuais fora de `build`, pois a geração substitui as saídas anteriores.

A primeira execução de `All` cria a base compartilhada da V5 e as medidas da pose de importação. Com essa base presente, execute somente `./dragon/pipeline.ps1 Face` para reconstruir a V6.3. `CheckFace` confere a compilação e prepara o ZIP sem instalar. Os comandos antigos `All` e `Check` também preparam um ZIP no mesmo destino, com o rosto antigo. Termine com `Face` ou `CheckFace` antes de atualizar o jogo.

Após a montagem, `dragon/preview_scales.py` pode ser executado no Blender em modo de fundo. Ele lê os mapas de `build/face6/surfaces` e grava três vistas em `build/face6`. A validação do pacote lê separadamente a textura comprimida e as coordenadas de cada escama diretamente dos arquivos compilados. O resultado mede cor antes da iluminação.

A cena local `build/face6/D-attachments.blend` contém as peças próprias e deixa livre a área da cabeça. A face original aparece no jogo. A compilação usa os diretórios `build/NativeFace` e `build/FaceStage`. O instalador anterior permanece compatível com a estrutura de 12 arquivos.

### Etapas de base da V5

1. `Fit` lê metadados da instalação local, cria as malhas em centímetros e renderiza a cena. A cena com controles fica em `build/dragon/D-rig.blend`. O quadro 1 é a pose de ajuste e o quadro 2 mostra a silhueta.
2. `Export` acrescenta a exportação dos cinco FBX. O script utiliza o exportador com os complementos carregados somente durante a sessão.
3. `All` executa as etapas anteriores, gera os mapas de superfície e cria um projeto limpo em `build/DragonProject/<data-hora>/SB` para cada importação. `LastImport.txt` aponta para a última importação bem-sucedida. Isso evita reutilizar um material de outro FBX. O editor usa Python apenas na importação.
4. `Check` relê os pacotes, compara a hierarquia e os caminhos dos esqueletos, confere as expressões, os materiais, os parâmetros e a geometria. Compara os vértices por material nos dois sentidos entre a fonte e o pacote. Também testa o retorno à pose inicial, o fechamento das pálpebras, o espaço para as mãos em duas poses, a separação entre pele e tule em seis poses até 90° e o contato da coxa com o tecido em dez poses. A saída para instalação é `build/D-Experimental.zip`. A compilação mantém a instalação da Steam intacta até executar Install ou Update.
5. `./dragon/pipeline.ps1 Studio` cria uma cena local em `build/dragon/D-studio.blend` com os mapas de cor, acabamento e relevo da compilação. As seis prévias de estúdio usam a luz do Blender. O jogo aplica a própria iluminação e os materiais nativos.

Os comandos de estudo em `project.ps1` e `tools/test_ue.ps1` pertencem à etapa inicial do projeto. O desenvolvimento atual usa `dragon/pipeline.ps1`.

## Limites atuais

A cor final dos olhos depende do material, da iluminação e da cena. As escamas acompanham a rotação da cabeça. Um sorriso pode mover a pele por baixo, pois as peças ainda não seguem a deformação individual das bochechas. A verificação de encaixe usa a expressão neutra. O corpo abaixo do pescoço, o vestido e a cauda permanecem como na V5. Busto e coxas serão revistos separadamente após a aprovação da face.

A instalação do jogo, as cópias de testes, os arquivos de compatibilidade, a cena com esqueleto, as capturas, as ferramentas externas e os pacotes compilados permanecem locais. Antes de qualquer distribuição, confirme as permissões aplicáveis às referências e aos arquivos.

[Guia de materiais](https://github.com/Stellar-Blade-Modding-Team/Stellar-Blade-Modding-Guide/wiki/Materials) · [CUE4Parse](https://github.com/FabianFG/CUE4Parse) · [Exportador FBX](https://github.com/AzurieWolf/Stellar-Blade-FBX-Exporter) · [UEFormat](https://github.com/h4lfheart/UEFormat)
