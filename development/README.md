# Stellar Blade · personagem D

Projeto pessoal e privado. A direção aprovada combina 70% de C e 30% de B. O objetivo é preservar a identidade do rosto, os chifres de cristal, os coques, a silhueta do vestido e a cauda de dragão com a iluminação do jogo.

[Conceito aprovado](concepts/D-Hybrid-70C-30B.png) · [Rosto](concepts/D-face.png) · [Vistas](concepts/D-turnaround.png) · [Ângulos](concepts/D-angles.png) · [Histórico de testes](HISTORICO.md)

## Modelo e prévias

[Comparar o conceito aprovado, os registros da V3 e a prévia da V4](models/comparar.html). Abra o HTML localmente para alternar entre rosto, três quartos, traje e corpo inteiro. As três primeiras vistas incluem os registros da V3 quando os arquivos de teste estão disponíveis.

[Modelo editável do Blender](models/D-sculpt.blend) · [Frente](models/previews/front.png) · [Três quartos](models/previews/three.png) · [Costas](models/previews/back.png) · [Rosto](models/previews/face.png) · [Rosto em três quartos](models/previews/angle.png)

<img src="models/previews/studio.png" width="350" alt="Personagem D no estúdio do Blender"> <img src="models/previews/studio-face.png" width="380" alt="Detalhes do rosto e da franja no Blender">

[Detalhe do traje](models/previews/studio-dress.png) · [Teste de pálpebras](models/previews/blink.png) · [Rosto de perfil](models/previews/profile.png)

As prévias mostram a geometria em estúdio no Blender. As imagens de conceito e as capturas de jogo são referências de comparação separadas. A cena editável inclui roupa, rosto, cabelo, cauda, materiais, luzes e câmera. A pele do rosto usa a referência D. As íris, pálpebras, cílios e escamas têm geometria própria. A cena editável inclui as texturas do rosto e dos olhos. Os desenhos de referência foram mantidos em [references](references).

## Testar no PC

A versão experimental usa o traje **Planet Diving Suit (7th)** original e o **primeiro penteado**. Escolha os dois para comparar a silhueta inteira. O rosto afeta outros trajes que usam as mesmas malhas. Acessórios e a arma podem continuar aparecendo.

| Módulo | Conteúdo |
| --- | --- |
| 01 Materials | Instâncias e texturas comuns. Mantenha este módulo junto com as partes escolhidas. |
| 02 Outfit | Corpo, vestido, meias, botas e cauda, incluindo a variante NoHair. |
| 03 Face | Duas malhas de rosto com orelhas, chifres e expressões parciais. |
| 04 Hair | Primeiro penteado, com franja, coques e mechas longas. |

Cada módulo tem três arquivos correspondentes, com as extensões `.pak`, `.ucas` e `.utoc`. O instalador gerencia o conjunto completo em `SB/Content/Paks/~mods/DragonD_Experimental`. A montagem parcial exige selecionar os trios manualmente. Preserve o módulo 01 e mantenha os demais mods separados. Feche o jogo antes de trocar a instalação.

| Objetivo | Comando no PowerShell, na raiz do projeto |
| --- | --- |
| Instalar pela primeira vez | `./dragon/release.ps1 Install` |
| Atualizar a instalação completa e guardar a anterior | `./dragon/release.ps1 Update` |
| Desativar o conjunto completo | `./dragon/release.ps1 Disable` |
| Restaurar o conjunto desativado | `./dragon/release.ps1 Enable` |

O script interrompe a troca se encontrar conteúdo estranho na pasta da instalação. Update usa o mesmo volume do jogo e guarda cópias em `build/history`. Disable move a pasta do mod para `build/D-disabled`. Os saves e os arquivos originais do jogo ficam fora desse procedimento.

## Reproduzir a compilação

Ambiente usado no Windows com PowerShell 7, Python 3, Blender 5.2, Unreal Engine 4.26.2, ferramentas C++ MSVC v142, SDK do Windows 10, Git e .NET SDK 10. A variável de caminho para a Unreal tem valor padrão `C:\GameDev\Unreal\UE_4.26`. O jogo fica em `C:\GameDev\SteamLibrary\steamapps\common\StellarBlade`. Os parâmetros `-Game`, `-Blender` e `-Engine` permitem definir outros caminhos no script principal.

```powershell
./tools/setup.ps1 -PortableSdk
./project.ps1 Check
./dragon/pipeline.ps1 All
```

Omitir `-PortableSdk` usa um SDK já disponível. A primeira compilação restaura CUE4Parse via NuGet. A compatibilidade depende do mapeamento da versão instalada. Guarde alterações manuais fora de `build`, pois a geração substitui as saídas anteriores.

1. `Fit` lê metadados da instalação local, cria as malhas em centímetros e renderiza a cena. A cena com controles fica em `build/dragon/D-rig.blend`. O quadro 1 é a pose de ajuste e o quadro 2 mostra a silhueta.
2. `Export` acrescenta a exportação dos cinco FBX. O script utiliza o exportador com os complementos carregados somente durante a sessão.
3. `All` executa as etapas anteriores, gera os mapas de superfície e cria um projeto limpo em `build/DragonProject/<data-hora>/SB` para cada importação. `LastImport.txt` aponta para a última importação bem-sucedida. Isso evita reutilizar um material de outro FBX. O editor usa Python apenas na importação.
4. `Check` relê os pacotes, compara a hierarquia e os caminhos dos esqueletos, confere as expressões, os materiais, os parâmetros e a geometria. Compara os vértices por material nos dois sentidos entre a fonte e o pacote. Também testa o retorno à pose inicial, o fechamento das pálpebras, o espaço para as mãos em duas poses e o contato da coxa com o tecido em dez poses. A saída para instalação é `build/D-Experimental.zip`. A compilação mantém a instalação da Steam intacta até executar Install ou Update.
5. `./dragon/pipeline.ps1 Studio` cria uma cena local em `build/dragon/D-studio.blend` com os mapas de cor, acabamento e relevo da compilação. As três prévias de estúdio usam a luz do Blender. O jogo aplica a própria iluminação e os materiais nativos.

Os comandos de estudo em `project.ps1` e `tools/test_ue.ps1` pertencem à etapa inicial do projeto. O desenvolvimento atual usa `dragon/pipeline.ps1`.

## Limites atuais

O olhar ainda tem direção fixa. A boca, as pálpebras e as sobrancelhas têm movimentos parciais. A cauda segue igual à da V3 e tem 16 controles locais no Blender e segue a pelve no jogo. O cabelo acompanha a cabeça. A saia acompanha a pelve e as coxas. Movimento independente, colisões e expressões completas continuam pendentes. A Unreal recriou a pose de importação de algumas peças. Os testes geométricos verificam posições em repouso e deixam a aparência em movimento para validação visual.

A instalação do jogo, as cópias de testes, os arquivos de compatibilidade, a cena com esqueleto, as capturas, as ferramentas externas e os pacotes compilados permanecem locais. Antes de qualquer distribuição, confirme as permissões aplicáveis às referências e aos arquivos.

[Guia de materiais](https://github.com/Stellar-Blade-Modding-Team/Stellar-Blade-Modding-Guide/wiki/Materials) · [CUE4Parse](https://github.com/FabianFG/CUE4Parse) · [Exportador FBX](https://github.com/AzurieWolf/Stellar-Blade-FBX-Exporter) · [UEFormat](https://github.com/h4lfheart/UEFormat)
