# Histórico curto de implementação

## BlueChanSama · série 7 até a PC-01

[Decisões, falhas, correções e roteiro de retomada](docs/RETOMADA.md) · [Inventário dos pacotes](docs/pc-01.json)

A 7.26 NieR segue como referência aprovada em jogo. A 7.27 RC1 Base aguarda validação visual, física e em partida sem DLC. O registro abaixo preserva as etapas anteriores.

## V6.9.0 · cintura, perfil, cobertura e acabamentos

As vistas da D e as seis capturas em jogo orientaram o ajuste. A frente do espartilho passou de 19,00 para 15,22 cm entre a base do bojo e o recorte central. A cintura subiu, preservando a altura da barra da saia. A amarração ganhou intervalos regulares e os painéis laterais receberam bordados. A gola ficou com 3,28 cm de altura, antes 5,10 cm. A borda superior permaneceu no lugar e a inferior subiu 1,82 cm. A nova curva do tórax acompanha os bojos e as alças. Os pesos junto à axila e a folga local da costura permitem levantar o braço.

A pele agora continua sob os recortes da cintura. A calcinha opaca acompanha o quadril e se une às coxas. As duas camadas da saia têm forro com faces voltadas para dentro e bordas fechadas. As meias ganharam costuras traseiras e acabamento nas ligas. As botas foram alinhadas às pernas e receberam biqueira, plataforma, salto, pespontos, ilhoses e cadarços em relevo. As mãos, o rosto e os módulos de cabelo foram preservados.

A leitura dos dois modelos compilados confirmou 345.951 vértices por variante, com até quatro influências por vértice e soma 255. As verificações locais usam poses simuladas. A física, a iluminação e as combinações de movimentos ainda precisam ser vistas no jogo.

- Em 15 poses de ombro, a menor folga amostrada na lateral do bojo foi de 1,10 mm e na frente foi de 1,05 mm.
- A cobertura passou em 14.469 raios por variante, distribuídos por 13 poses. Não houve contato da peça interna com o forro nas poses testadas.
- As 20 verificações dos tornozelos, incluindo flexões a ±32°, passaram sem cruzamento da meia com a parede do cano. A menor folga amostrada foi de 5,62 mm.
- Os testes de regressão conferiram 51 poses das mãos, 990 amostras dos membros por variante e 110 verificações de compatibilidade com o cabelo. A menor distância amostrada entre mechas frontais e alças foi de 0,91 mm.

Para reproduzir com os arquivos de trabalho locais, use o Blender em segundo plano com `--python-exit-code 1` e `-P` para os scripts de malha. Gere `dragon/outfit690.py -- export` e rode no PowerShell `dragon/outfit683.ps1 -Refit690` e `dragon/outfit683_check.ps1 -Refit690`. No Blender, execute `dragon/outfit684_check.py -- --refit690`, `dragon/coverage690_check.py`, `dragon/boots690_check.py`, `dragon/compatibility690_check.py -- 689` e depois `-- 690`, `dragon/joints689_check.py -- 690` e `dragon/hands689_check.py -- --refit690 lateral`. Use `dragon/compare690.py` para as seis vistas. Consolide com `python -B dragon/approve690.py`. O gerador `python -B dragon/kit690.py` exige uma pasta de saída nova. O teste `dragon/test_kit690.ps1` usa uma instalação simulada.

## V6.8.9 · mãos, flexão e ajuste do tórax

Na roupa 6.8.4 que acompanhava o conjunto 6.8.8, 24 dos 30 pivôs dos dedos estavam fora da superfície em repouso. A maior distância era de 14,80 mm no polegar. A nova malha ajusta a palma, os nós dos dedos e as pontas ao esqueleto existente. As dez unhas acompanham as falanges distais. A manga e a extremidade do antebraço acompanham o novo alinhamento do punho.

O corpete segue a nova curva das costelas e do busto. Na seção a 128 cm, a largura passou de 23,10 para 22,15 cm. A medida de referência da Eve é 20,63 cm e o corpete conserva folga para o forro e o acabamento. Na altura de 137 cm, a projeção frontal do tórax passou de 10,62 para 13,08 cm, diante de 14,00 cm na referência. Os dois lados da gola se unem nas costas por alças cruzadas. O cordão dourado agora assenta sobre o tecido e tem ilhoses. A frente ganhou bordado e um pequeno fecho azul. A geometria da gola, saia, cauda, pernas e botas continua igual. A distribuição de pesos mudou na dobra de cada joelho e cotovelo.

As duas variantes têm 290.513 vértices e 477.269 triângulos por variante. Os esqueletos mantêm 201 e 239 ossos. Cada vértice compilado tem no máximo quatro influências com soma 255. Os testes locais usam os dados compilados e rotações impostas. A empunhadura real, as animações combinadas e a física em jogo ainda precisam de inspeção visual.

- As 27 poses de flexão e as 24 combinações de abertura, desvio e torção mantiveram os 30 pivôs internos. A pegada de referência reduziu de 1.216 para 54 as arestas que se alongam mais de 50% em um total de 72.312.
- As duas variantes passaram na conferência de 52 pivôs e marcadores e 990 amostras ao longo dos membros. Regiões sem pele modelada usam a roupa como referência de cobertura. As superfícies principais ficaram sem cruzamentos consigo mesmas nas flexões isoladas de joelhos e cotovelos até 120° e tornozelos a ±25°. Os acabamentos que já encostavam na meia e na bota e a costura embutida na axila são avaliados separadamente.
- Nas 15 poses de ombros, as áreas verificadas do corpete, gola e alças mantiveram folga. A parte interna das mangas passou em 21.480 amostras. Na flexão dos cotovelos, nenhum cruzamento da manga com a pele fora da costura da axila.
- O teste de compatibilidade preservou a transformação da cabeça e não encontrou interseções com o cabelo em 40 varreduras frontais, 69 traseiras e uma verificação estática. As folgas mínimas amostradas foram de 1,72 mm junto à clavícula e 6,95 mm nas alças das costas.

Para repetir localmente, use os arquivos de trabalho existentes do projeto e o Blender em segundo plano com `--python-exit-code 1`. Gere a malha com `dragon/outfit689.py -- export`. Execute `dragon/outfit683.ps1 -Refit689` e `dragon/outfit683_check.ps1 -Refit689`. No Blender, rode `dragon/outfit684_check.py -- --refit689 preview`, `dragon/hands689_check.py -- lateral`, `dragon/joints689_check.py -- 689` e `dragon/compatibility689_check.py -- 689`. Este último usa o relatório de referência obtido com `-- 684`. Confira os resultados com `python -B dragon/approve689.py`. O gerador `dragon/kit689.py` exige uma nova pasta de saída e preserva os kits anteriores.

## V6.8.8 · acabamento do topo e movimento das mechas laterais

O topo agora tem um só redemoinho levemente deslocado. Os fios seguem para a franja em arco, os coques e a nuca. Entre as tranças, outra camada de fios cobre a parte lisa de cada coque. A mediana do desnível na transição para a franja caiu de 4,709 para 0,114 mm nos 17 perfis centrais. Na vista vertical do Blender, o número de amostras que atingiram diretamente a base lisa caiu de 25 para zero em 504 no centro e de 1.302 para zero em 1.302 nos coques. A medição usa as superfícies da malha, antes da transparência do material.

Sete guias de cada lado distribuem as mechas em torno da base do chifre. Na altura das têmporas, a extensão entre os percentis 5 e 95 no eixo frente–trás passou de 2,38 para 5,00 cm. A distância lateral mediana ao centro cai de 7,18 cm na têmpora para 5,74 cm na ponta. A franja mantém a projeção de 11,01 cm e os 46,38% de cobertura da grade de sobrancelha.

As duas cadeias A2 de cada lado dividem a influência sobre as mesmas mechas. A raiz permanece firme. Nas pontas, a mediana do peso das articulações móveis subiu de 88,24% para 100%. Com rotação conjunta de +4° em X, o deslocamento mediano das pontas passou de 18,18 para 20,30 mm. Com as cadeias em sentido oposto, a menor separação projetada entre os dois grupos passou de −16,14 para 11,61 mm. O valor negativo indicava inversão no perfil. Para evitar contato com a gola ao voltar, as pontas mais longas sobem até 11,6 mm e avançam até 9,5 mm em relação à primeira tentativa desta versão.

As 19 poses impostas à malha compilada deixaram livres 252 raios sobre os olhos por pose e passaram sem interseção com orelhas, tronco, braços e corpete. Uma varredura adicional de 0° a 5° em X com passos de 0,25° também ficou livre. As três camadas traseiras mantêm a geometria, os pesos, os vínculos e a física NvCloth da V6.8.7. A comparação ignora identificadores gerados e posições de armazenamento. Os dois corpos passaram pelas 60 flexões controladas. Os ensaios não reproduzem a dinâmica do jogo em tempo real.

Para reproduzir com os arquivos locais da V6.8.7, use PowerShell na raiz do projeto. A última linha monta um kit novo e recusa sobrescrever um kit existente.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
./dragon/flux682.ps1 -Locks
& $blender -b --factory-startup --python-exit-code 1 -P dragon/front688_check.py -- --overhead --profile --angle --preview --top
& $blender -b --factory-startup --python-exit-code 1 -P dragon/rear688_check.py -- --self-test
& $blender -b --factory-startup --python-exit-code 1 -P dragon/rear688_check.py
./dragon/test_kit688.ps1
python -B dragon/kit688.py
```

Os comparativos, `front.json` e `rear.json` ficam em `build/Front688`. O kit exige relatórios compatíveis com os arquivos compilados. O seletor troca apenas o módulo 05 e preserva a V6.8.7 para restauração.

## V6.8.7 · franja em arco e mais liberdade nas pontas

O contorno da frente sobe pela borda externa de uma mecha, cruza o topo e desce pela outra. A camada por baixo recua em direção aos coques. O perfil avançava 12,20 cm a partir da referência local e agora avança 11,01 cm. A cobertura projetada das sobrancelhas passou de 46,64% para 46,38%. O centro continua fechado. As quatro cadeias da franja e as quatro laterais foram preservadas. Os 252 raios de cada uma das 13 poses com rotações impostas ficaram livres na região dos olhos.

A visão lateral da V6.8.6 mostrava um vão acima da cauda ao inclinar a cabeça. A nova trajetória das 224 mechas passa pelo lado oposto à curva da cauda, com desvio gradual abaixo de Z de 128 cm. O apoio físico entre Z de 122 e 86 cm segue o flanco da base. Abaixo de 86 cm, esse apoio desaparece. O limite de deslocamento relativo às guias aumenta progressivamente em até 14 cm entre Z de 106 e 76 cm. As três camadas NvCloth mantêm o controlador A2, a gravidade e o amortecimento. A camada interna ganhou 1,15 cm de folga na curva e espessura de colisão de 1,43 cm junto aos braços.

O ensaio usa o NvCloth do UE 4.26 a 60 Hz durante dois segundos. O pivô fica fixo e a cabeça inclina 15° em meio segundo, mantendo o ângulo até o fim. A ponta mais baixa terminou 10,73 cm abaixo da versão anterior, de Z de 74,63 para 63,90 cm. Com a cabeça parada, a diferença foi de 4,07 cm, de 62,25 para 58,18 cm. Em ambas as simulações a cauda ficou fixa. Não houve cruzamento com a malha da cauda nos 121 quadros de cada ensaio. O ensaio inclinado também verificou a saia fixa, sem cruzamentos.

A tabela mede a mediana do deslocamento máximo de cada partícula em relação à guia animada, em centímetros. As pontas abrangem os últimos 10 cm de cada mecha e o meio inclui a faixa de Z de 120 a 130 cm na pose inicial. A medida indica liberdade de movimento. Ela não mede diretamente a rigidez do material.

| Camada | Meio V6.8.6 | Pontas V6.8.6 | Meio V6.8.7 | Pontas V6.8.7 |
| --- | ---: | ---: | ---: | ---: |
| Externa | 5,55 | 11,47 | 6,35 | 24,41 |
| Intermediária | 3,63 | 7,77 | 4,73 | 16,84 |
| Interna | 6,16 | 6,55 | 5,97 | 14,50 |

Nos 18 ensaios dos braços, o controle com proteção desligada registrou 9.569 amostras de penetração. O deslocamento lateral permite que o braço mais distante passe livre em algumas aberturas. Por isso o controle exige contato dos dois braços em cada camada na menor abertura, de 5,5 cm, e de pelo menos um braço por caso nas demais. Com proteção, ambos foram verificados em todos os casos. Não houve penetração de partículas ou triângulos. Os nove ensaios separados de corrida aplicaram rotações sem braços nem cauda. Nenhuma ponta média ultrapassou o pivô. Falta avaliar a combinação em jogo, pois o apoio do cabelo não acompanha a animação da cauda.

Para reproduzir, mantenha as entradas locais, o kit V6.8.6, as cenas e os resultados físicos anteriores, inclusive o simulador de `Collision686`. Na raiz do projeto, execute em PowerShell com as ferramentas locais. O último comando cria o seletor uma única vez e mantém a instalação atual até que se escolha uma opção.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
$py = 'C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe'
./dragon/flux682.ps1 -Arc
./dragon/elbow684.ps1 -Arc
& $blender -b --factory-startup --python-exit-code 1 -P dragon/settle685.py -- Flux687
& $py -B dragon/run685.py --arc
& $blender -b --factory-startup --python-exit-code 1 -P dragon/pitch687.py
& $blender -b --factory-startup --python-exit-code 1 -P dragon/front687_check.py -- --preview --angle --top --profile
& $blender -b --factory-startup --python-exit-code 1 -P dragon/rear687.py
& $blender -b --factory-startup --python-exit-code 1 -P dragon/rear687.py -- --pitch
./dragon/test_kit687.ps1
python -B dragon/kit687.py
```

## V6.8.6 · contorno lateral, nuca contínua e movimento do comprimento

A comparação no salão mostrou que a franja anterior deixava uma faixa grande de testa à mostra. Na nova frente o arco sai do alto da cabeça e acompanha a borda das mechas em cada têmpora. O centro é contínuo. A referência visual foi o Poppin' Twin Tails. As pontas no centro desceram 8,4 mm e a projeção aumentou em 16,05 mm. As quatro cadeias da franja e as quatro laterais foram mantidas. Nos 13 ensaios com rotações impostas, nenhuma das 252 amostras por pose indicou obstrução dos olhos.

A comparação do catálogo local identificou o Standard Long como `EVE_HR_Nikke_03` e o YoRHa A2 como `EVE_HR_Nier_03`. Nas mechas longas, o Standard usa 26 controles KawaiiPhysics em 13 cadeias. O A2 combina seis controles longos com três camadas NvCloth. A D usa o esqueleto e o controlador do A2 com suas próprias 224 mechas físicas. O corte chega a Z de 69,7 cm, abaixo do limite de 99,5 cm do A2. A influência dos ossos longos sobre as guias cai para 21% no trecho mais comprido. O simulador ainda move as pontas em relação às guias. Essa redução contém a subida das pontas quando a cabeça se inclina.

- **Nuca.** Ajustei a profundidade de 94 mechas da nuca e 51 da camada curta. Elas passam para dentro do volume simulado antes de terminar. A 149 cm de altura projetada, a camada longa mais externa passou de 40 para 151 dos 161 raios de trás. A medição usa a geometria opaca e ignora a transparência do material. As posições simuladas nos 121 quadros de queda foram idênticas antes e depois do ajuste da nuca e do contorno frontal.
- **Queda.** O limite de separação atua na curva da cauda entre Z de 87 e 118 cm. A superfície mais plana e a menor torção das fitas reduzem o empurrão lateral. A restrição unilateral de curso da versão anterior foi removida. Depois de dois segundos de gravidade, a largura entre os percentis 5 e 95 das três camadas, a 85 ± 3 cm de altura, caiu de 55,49 para 17,75 cm. Não houve cruzamento com a cauda fixa nos quadros medidos.
- **Movimento.** Em cada simulação acompanhei as mesmas partículas da faixa inferior, selecionadas entre Z de 80 e 96 cm na pose inicial. A tabela mostra a mediana da largura entre os percentis 5 e 95 durante o último segundo, em centímetros, da V6.8.5 para a V6.8.6.

| Inclinação e flexão | Camada externa | Camada intermediária | Camada interna |
| --- | --- | --- | --- |
| 25° e 0° | 75,68 → 35,67 | 72,11 → 34,74 | 65,54 → 30,70 |
| 30° e 15° | 80,42 → 44,78 | 75,35 → 43,71 | 63,67 → 39,56 |
| 35° e 30° | 82,04 → 54,25 | 77,80 → 51,06 | 63,48 → 48,78 |

No caso extremo, 8 de 224 mechas voltaram mais de 5 cm sobre o próprio ponto mais baixo, ante 43 na versão anterior. A volta máxima foi de 11,09 cm. Nenhuma ponta média passou acima do pivô. Os 18 ensaios separados de contato com os braços registraram 7.209 amostras em penetração com a proteção desligada e zero com a proteção ligada. O teste de corrida usa rotações impostas sem os braços nem a cauda. Falta confirmar o movimento combinado durante a partida.

Para reproduzir, mantenha as entradas locais das versões 6.8.4 e 6.8.5, inclusive os modelos, os resultados de assentamento e o simulador da V6.8.5. Na raiz do projeto use PowerShell, o editor Unreal 4.26, o SDK .NET e o Blender configurados no ambiente local.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
$py = 'C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe'
./dragon/flux682.ps1 -Drape
./dragon/standard686.ps1
./dragon/elbow684.ps1 -Drape
& $blender -b --factory-startup --python-exit-code 1 -P dragon/settle685.py -- Flux686
& $py -B dragon/run685.py --baseline
& $py -B dragon/run685.py --drape
& $py -B dragon/nape686_check.py
& $blender -b --factory-startup --python-exit-code 1 -P dragon/front686_check.py -- --preview --angle --top
& $blender -b --factory-startup --python-exit-code 1 -P dragon/rear685.py -- --drape
& $blender -b --factory-startup --python-exit-code 1 -P dragon/rear685.py -- --nape
./dragon/test_kit686.ps1
```

Use `-Drape -CheckOnly` para verificar uma compilação existente. `python -B dragon/kit686.py` confere os relatórios e monta um kit novo se a pasta ainda não existir. Os binários e as prévias ficam no ambiente local.

## V6.8.5 · frente da D, comprimento abaixo do quadril e rosto

O teste é conjunto. O módulo 03 substitui o rosto anterior e o 05 substitui o Noble. Os módulos 01, 02 e 04 ficam inalterados. O kit inclui a referência local dos hashes anteriores e impede aplicar só uma metade desta versão.

- O estudo do Poppin' Twin Tails identificou cinco controles frontais e dois laterais de KawaiiPhysics. A D usa quatro cadeias frontais e quatro laterais do esqueleto A2. A maior influência móvel na área da sobrancelha subiu de 15,69% para 89,41%. Esses valores medem pesos, sem prever a amplitude dentro do jogo.
- O comparativo visual do rosto usou o conceito aprovado. O mapa de cor passou de 2048 para 4096 pixels de lado. Cor BC7 e normais BC5 têm mipmaps. O relevo e a pigmentação das 19 escamas de cada lado foram ajustados junto com sobrancelhas, íris, nariz, lábios e queixo. A malha facial original foi preservada. O ensaio conferiu 5.434 pontos em cada base e 191.520 verificações de triângulos das bochechas durante o sorriso simulado.
- As 224 mechas das costas usam três camadas físicas com 21.242 partículas. Abaixo da cintura, as pontas têm mais curso. Perto da cauda há limites de separação ao longo das normais e uma restrição local ao deslizamento lateral. A margem de colisão com os braços é de 1,2 cm nas três camadas.
- Com o movimento adicional herdado dos últimos ossos, a combinação de 35° de inclinação e 30° de flexão chegou a levantar pontas acima do pivô. A curva de pesos agora reduz esse efeito nas guias das camadas simuladas. As mechas curtas mantêm seus pesos. Nas três corridas sintéticas de 120 quadros a 60 Hz, nenhuma ponta média de mecha passou acima do pivô. A distância mínima foi de 4,23 cm abaixo dele. No caso extremo, 43 das 224 mechas tiveram as pontas mais de 5 cm acima da parte mais baixa da própria mecha em algum instante. A maior volta foi de 20,83 cm.
- As três camadas passaram em 18 ensaios separados contra os braços. Com as cápsulas desativadas o simulador contou 14.470 amostras dentro dos braços. Com as cápsulas ativas não houve penetração de partícula nem de triângulo físico nos volumes medidos. No ensaio de dois segundos sob gravidade, com a cabeça parada, não houve cruzamento dos triângulos físicos com a cauda fixa.
- A validação da frente aplica 13 poses a 25.284 vértices móveis e testa 42 raios de visão por pose. A validação de costas usa as roupas 6.8.3 e 6.8.4 com sete poses, dois impulsos e 60 quadros de flexão por roupa.
Para reproduzir localmente, use os estudos e arquivos intermediários das versões anteriores, o editor 4.26 configurado no projeto, Blender 5.2 e os ambientes Python e .NET locais. Na raiz do projeto, execute em PowerShell 7 com o jogo fechado.

```powershell
./dragon/poppin685.ps1
./dragon/face685.ps1 -Mode All
./dragon/flux682.ps1 -Hip
./dragon/elbow684.ps1 -Hip
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P dragon/settle685.py -- Flux685
& 'C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe' -B dragon/run685.py
& $blender -b --factory-startup --python-exit-code 1 -P dragon/front685_check.py -- --preview --angle
& $blender -b --factory-startup --python-exit-code 1 -P dragon/rear685.py
./dragon/test_kit685.ps1
```

Para validar pacotes existentes, use `./dragon/face685.ps1 -Mode Check` e `./dragon/flux682.ps1 -Hip -CheckOnly` no lugar das duas compilações. Depois dos ensaios, `python -B dragon/kit685.py` monta a pasta de teste se ela ainda não existir. Os arquivos gerados permanecem locais. Os ensaios isolam fatores diferentes. A corrida, a influência da animação real, o movimento da cauda e o tom sob a iluminação do jogo ainda exigem observação em Stellar Blade.

## V6.8.4 · cobertura do cabelo, contato com os braços e ajustes do corpo

- O Noble tem malha própria. As larguras e profundidades por altura do YoRHa A2 orientam o topo. As raízes das 224 mechas longas entram sob a cobertura. O topo ganhou 192 mechas e a ligação com os coques ganhou 54. As laterais e a nuca receberam mais 198, das quais 94 acompanham o movimento abaixo das orelhas. O material e o controle de movimento do A2 são referências locais. A opção YoRHa permanece intacta.
- No ângulo de 68° da prévia, o centro de 57 raízes ficava exposto na V6.8.3. Na nova malha, as duas bordas e o centro de todas as 224 raízes ficaram cobertos em cinco vistas. Na geometria do pacote, foram testadas 1.568 amostras atrás das orelhas e 400 nas têmporas por cabeça em cinco ângulos. Nas duas variantes de cabeça, nenhuma ficou exposta. O cabelo não interceptou as orelhas. Esses testes geométricos ignoram a transparência do material.
- Os módulos 02 e 05 incluem, respectivamente, referências à física do corpo e pedidos de colisão com o componente pai nas três camadas. O teste do NvCloth usou seis trajetórias sintéticas de 121 quadros com a cabeça parada, 11.736 partículas e 11.288 triângulos. Sem cápsulas, 16.981 amostras de partículas ficaram dentro dos braços. Com as cápsulas, nenhuma partícula ou triângulo físico atravessou o limite nos 18 casos. O teste injeta os volumes no simulador. Só o jogo permite verificar a entrega desses volumes e o resultado na animação de corrida. As camadas longas também passaram em sete poses, dois impulsos e 60 quadros de flexão com as duas versões da roupa.
- A D usa seu próprio corpo, adaptado ao esqueleto e a medidas da EVE. As mãos estavam fora do estudo anterior. As novas mãos têm 30 articulações e dez unhas. As sete poses mantiveram os punhos encaixados e os dedos sem interseções com o tecido ou entre si.
- A largura medida nos ombros passou de 33,12 a 30,24 cm, e a do busto vestido de 27,25 a 23,73 cm. O perfil das costas mudou junto com o vestido. Gola, pingente, botas e cauda foram preservados. Em 15 poses, as interseções na costura interna da manga caíram de 281 para 10 amostras, espalhadas por quatro poses. Resta conferir a axila em movimento.

### Reprodução local

Use a cena, os dados de comparação e o kit da V6.8.3 no ambiente local com Blender 5.2, Unreal 4.26, C++ e .NET. Execute na raiz do projeto. A última linha cria o kit apenas se o destino estiver livre. Preserve o kit existente e seus backups.

```powershell
$blender='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $blender -b --factory-startup -t 6 --python-exit-code 1 -P dragon/outfit684.py -- export
./dragon/outfit683.ps1 -Refit684
./dragon/outfit683_check.ps1 -Refit684
& $blender -b --factory-startup -t 6 --python-exit-code 1 -P dragon/outfit684_check.py -- preview
& $blender -b --factory-startup -t 6 --python-exit-code 1 -P dragon/hands684_check.py -- preview
./dragon/flux682.ps1 -Sides
./dragon/elbow684.ps1
& $blender -b --factory-startup -t 6 --python-exit-code 1 -P dragon/side_studio684.py
& $blender -b --factory-startup -t 6 --python-exit-code 1 -P dragon/side_studio684.py -- --crown
./dragon/test_kit683.ps1 -Refit684
python -B dragon/kit683.py --refit684
```

## V6.8.3 · queda até a cintura e ajuste da roupa

- Nas capturas da V6.8.2, o comprimento ultrapassava o último controle de movimento e se projetava para trás. O Noble agora tem 224 mechas longas, distribuídas em grupos de 106, 78 e 40. As 11.736 partículas físicas incluem 2.574 fixas e 9.162 móveis. As 275 mechas curtas da nuca acompanham os controles laterais. O cabelo termina acima da cauda. A franja e o comprimento receberam um violeta mais escuro com menos dispersão de luz.
- A comparação do esqueleto usa nove combinações de inclinação e flexão com 121 quadros por combinação. Com 35° de inclinação e 30° de flexão, 167 das 174 pontas anteriores subiam mais de 5 cm depois do ponto mais baixo da mecha. Na V6.8.3 esse movimento não ocorreu em nenhuma das 224. O ensaio não calcula as forças do NvCloth no jogo. As duas roupas passaram nas verificações de contato com o cabelo em sete poses, dois impulsos e um ciclo de 60 quadros.
- O corpo da V6.8 ficou intacto. A abertura superior da gola passou de 10,46 para 8,37 cm e a altura diminuiu 8 mm. O ajuste de 14.612 vértices da roupa inclui as alças, o recorte da cava e o movimento da copa em relação ao braço. As amostras de tecido, alças e renda ficaram fora da pele nas oito poses avaliadas.
- O kit altera apenas os módulos 02 e 05. A versão original do YoRHa permanece como referência local. Os mapas das orelhas são idênticos aos do cabelo base V6.8.2. A corrida, a cor e a folga da gola com a cabeça nativa aguardam avaliação em partida.

### Reprodução local

A partir da cena da V6.8, na raiz do projeto com PowerShell, use o Blender 5.2, o Unreal 4.26 e as ferramentas locais de C++. Os testes usam a saída da V6.8.2 e o kit anterior. A montagem do novo kit exige uma pasta de destino livre.

```powershell
$blender='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P dragon/outfit683.py -- export preview
./dragon/outfit683.ps1
./dragon/outfit683_check.ps1
& $blender -b --factory-startup --python-exit-code 1 -P dragon/outfit683_check.py -- preview forward
./dragon/flux682.ps1 -Waist
& 'C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe' -B dragon/sprint_profile.py Flux682 Flux683
./dragon/test_kit683.ps1
python -B dragon/kit683.py
```

## V6.8.2 · simulação do comprimento no Noble

- A malha da D recebeu 174 faixas nas costas, com 85, 68 e 21 nas três camadas. São 10.690 partículas, das quais 2.181 ficam presas e 8.509 se movem. A franja e as três camadas herdam os mapas nativos do A2, com cores próprias. A malha aponta para o esqueleto e o controlador do A2 pelo pós-processamento. A folga é menor perto da cauda.
- Na primeira compilação com NvCloth, o editor salvou os três simuladores sem o vínculo das seções. A ferramenta agora registra cada vínculo antes da reconstrução da malha. O leitor confere os índices renderizados, os ossos, os pesos, a liberdade das pontas e as raízes após o empacotamento.
- Testes de deformação nos dois corpos passaram em repouso, seis inclinações, dois impulsos de corrida e 60 poses de giro. No giro artificial, a média dos deslocamentos medianos na nuca foi de 2,63 para 6,17 mm e nas pontas de 59,40 para 79,48 mm. Esses testes avaliam os ossos. O jogo ainda precisa confirmar a resposta do cabelo, a luz e as colisões em movimento.
- A extensão cobre o lóbulo nos 134 pontos conferidos de cada lado em seis ângulos com expressão neutra e sorriso. A face visível usa cerca de 1.004 das 1.024 colunas dos mapas. As orelhas dos dois penteados usam os mesmos dados de cor e normal.
- O conjunto de teste usa corpo V6.8, materiais e rosto V6.7 e penteados V6.8.2. O seletor confere as versões e guarda apenas os arquivos substituídos em cada troca.

## Direção visual e primeiro estudo

- As duas referências do usuário definiram o traje e o rosto. A direção D combinou 70% de C com 30% de B. As vistas laterais e de costas são interpretações.
- O primeiro manequim serviu para definir escala, silhueta e articulações. A exportação e a reimportação de FBX foram testadas antes da integração com o jogo.
- A etapa seguinte criou o vestido em camadas, as botas, as escamas, a cauda, o rosto com textura projetada, as orelhas, os chifres e o cabelo. A leitura local do jogo forneceu os nomes, a hierarquia e as transformações de referência para cinco malhas.

## V1 · primeira abertura no jogo

O traje, as botas, a cauda, os chifres e as orelhas apareceram no jogo. Seis capturas preservadas em `tests/local/V1` documentam o teste. O pacote e os arquivos de diagnóstico estão em `build/history/v1`.

| Evidência ou erro | Correção e prevenção |
| --- | --- |
| A expressão parecia contraída ao abrir o Blender. | Inicializar as chaves de expressão em zero e testar a expressão neutra. |
| A Unreal avisou sobre matrizes divergentes durante a importação e recriou a pose. | Comparar vértices compilados com os de origem em repouso. Examinar os movimentos em jogo separadamente. |
| A personagem ficou cinza e o close revelou o xadrez do material padrão. | Usar instâncias vinculadas aos materiais que o jogo reconhece. Conferir os parâmetros no pacote compilado. |
| A franja do jogo atravessava o rosto nos cinco primeiros registros. | Confirmar também o penteado equipado. A sexta captura, com o primeiro penteado, isolou um segundo problema. |
| As mechas longas apareciam sobre o rosto com o cabelo base. | Inverter o eixo frontal do cabelo na exportação local da cabeça e ajustar a validação do retorno. |
| A cauda encostava no piso. | Subir a curva em até 5 cm na região inferior e compartilhar o mesmo traçado entre malha e controles. |

## V2 · materiais e orientação

- O pacote comum passou a usar instâncias de pele, tecido e brilho com texturas privadas do projeto. O pacote 8240 contém referências temporárias para o editor e fica sempre fora do ZIP.
- O método de atribuição de textura da Unreal 4.26 pode devolver falso mesmo após gravar. Verificar o conteúdo serializado da instância em vez de usar o retorno como prova de falha.
- O teste verificou 18 instâncias, 40 texturas, cinco malhas e 316.018 posições. Nenhuma ultrapassou 0,01 cm até o vértice mais próximo da malha de origem. Esse limite mede o processo de exportação. Ele não mede semelhança com a arte nem garante o encaixe durante a animação.
- A instalação foi atualizada com backup e verificação dos 12 arquivos. O jogo reabriu pela Steam. Cinco capturas em `tests/local/V2` confirmaram que o jogo exibiu a roupa, a textura do rosto, os coques e o cabelo longo na orientação correta.
- O perfil revelou projeção da textura perto das orelhas e um nariz mais pontudo que o conceito. A vista lateral mostrou a perna passando pela saia. O acessório da arma e alguns fios originais ainda aparecem atrás da cabeça.

## V3 · personagem, sem mudanças na cauda

- Suavizar o nariz, o queixo e a mandíbula. Ajustar as orelhas, a franja e os coques. Usar uma textura própria dos chifres com transição de cor e reflexos menores.
- A primeira correção da projeção eliminou as listras perto da orelha, mas deixou uma linha na mandíbula. Para evitar esse corte, o Blender agora gera uma textura de 1024 × 1024 a partir de 8.284 faces, com transição gradual para o tom da pele.
- Adicionar pálpebras e cílios móveis às duas malhas faciais. Verificar a expressão neutra, a deformação e a presença dos nomes no pacote. Os conjuntos Jali3 e 003 têm 28 e 17 movimentos parciais, respectivamente.
- Alinhar as palmas aos punhos e à base dos dedos. Refazer renda, bordados, amarrações e ferragens. Usar duas camadas principais na saia com forro próprio.
- O primeiro teste de passada de 38° mostrou interseções da perna com a saia. Depois do primeiro ajuste, o teste arredondado parecia limpo, mas a precisão dos pesos de exportação ainda deixava dois contatos no forro. A revisão final considera a quantização dos pesos. As dez poses locais passaram sem interseções entre a pele da coxa e as superfícies de tecido verificadas. Testes extras a 41° ainda mostraram contato no forro. Validar as animações reais.
- A compilação validou 19 instâncias e 43 texturas. Os 12 arquivos instalados conferem com o ZIP, e a V2 foi guardada. A cena de estúdio foi reaberta com 40 mapas incorporados. Quatro capturas recebidas em `tests/local/V3` mostraram olhos muito estreitos, franja em blocos, mãos pouco visíveis junto à saia e o acessório original atrás da cabeça.
- A revisão usa o mesmo traje e penteado da V2. O jogador inicia o jogo pela Steam e envia os registros. O processo de instalação não abre o jogo.

## V4 · comparação com o conceito D

- Separar a superfície dos olhos das pálpebras. Usar textura própria nas íris, cílios que acompanham as pálpebras e escamas em relevo. Afinar a franja e separar mechas laterais. Modelar o fecho da gola, a renda, os ramos bordados e o solado das botas.
- Unir a pele na transição entre pescoço e ombros e refazer as mãos. Os polegares atravessavam as pregas laterais em uma versão intermediária. Ajustar a folga e verificar o contato com saia, pernas, corpete e cabelo.
- A reimportação do FBX manteve cetim nos 3.360 triângulos das íris de cada rosto, mesmo com o material correto no pacote comum. Importar em projeto vazio e testar a seção realmente desenhada. O teste rejeitou o pacote antigo.
- O corte das pontas das escamas passou despercebido quando a comparação ia apenas do pacote para o Blender. A verificação inversa mostrou perda de até 0,48 mm. Afunilar a inclinação junto com a largura e conferir cada material nos dois sentidos.
- A importação perdeu 612 triângulos de Raven e 682 de Nightfall em mechas e tranças. Triangular somente a cópia do cabelo para FBX preservou os 287.434 triângulos do cabelo sem alterar a malha editável. Verificar também se cada índice aponta para a seção correta.
- A validação da compilação final conferiu 27 instâncias, 66 texturas e 808.218 posições das cinco malhas. A maior diferença entre pontos correspondentes por material foi inferior a 0,00003 cm em repouso. A conferência da cauda encontrou os mesmos vértices, pesos, UVs, controles e 11 mapas da V3.
- As dez poses locais até 38° passaram no teste da saia. As mãos ficaram livres de contatos nas duas poses verificadas. Cada olho expôs 187, 77 e 0 amostras antes, no meio e no fim da piscada. O olhar tem direção fixa. A Unreal recriou a pose de importação. Confirmar o comportamento dentro do jogo.
- O ZIP da V4 confere com os 12 arquivos instalados. A V3 foi guardada em `build/history/installed-20261220-013024-724`. O ZIP, os relatórios e os hashes da V4 ficaram em `build/history/v4`. O instalador preservou os outros 156 arquivos de mods. O jogo ficou fechado durante a instalação.
- [Comparação local](models/comparar.html) com o conceito, as capturas originais e os renders. O jogador abre a Steam e envia novas capturas. A cauda permanece para a última etapa.

## V5 · rosto, franja e mangas de tule

- A V4 no jogo mostrava olhos muito abertos, franja compacta, escamas espessas e uma segunda mecha junto ao acessório. As cinco capturas originais estão em `tests/local/V4`. Usei o estudo D para as proporções do rosto e o conceito 70C/30B para o conjunto.
- O rosto ganhou pálpebras amendoadas, sombra sob a franja, íris com fibras radiais, cílios, orelhas com relevo e escamas em três tons. A projeção da franja no rosto deixava fios impressos nas pálpebras ao fechar os olhos. Limitar a projeção e fazer o delineado acompanhar a pálpebra, inclusive no canto externo.
- Isolei em `dragon/hair.py` as mechas com pontas de comprimentos variados, as laterais, a trança dos coques e o filete dourado. As 298.910 faces triangulares do penteado acompanham a cabeça. Verificar o rabo de cavalo nativo desligado antes de mexer nas mechas do mod.
- Havia um braço sob o tecido opaco das meias. Agora o braço tem perfil próprio e a manga usa `Veil`, com 17.920 triângulos nas duas cascas de tule, trama em relevo, punhos franzidos e folhagens. A instância nativa translúcida recebe 0,518 no centro e 0,814 no contorno. São parâmetros de entrada. Medir a aparência no jogo, principalmente o brilho visto de lado.
- A primeira pose não revelava 95 interseções na axila ao abaixar os braços. Recortar a parte interna da cava e distribuir a dobra do cotovelo sobre a pele e o tecido com a mesma faixa de pesos. O teste final em seis poses, até 90°, deu zero contatos. A folga medida na faixa central do antebraço foi de 1,15 a 2,82 cm. Os testes não simulam colisão dinâmica.
- A importação da primeira tentativa perdeu um vértice na ponta de uma folha em cada manga, com erro máximo de 0,026 cm no material Guipure. Preservar o traçado dos triângulos no FBX das mangas e da face, mantendo a malha editável em quadriláteros. Conferir os índices dos vértices antes de aplicar os pesos e as expressões.
- A piscada passou com 202, 86 e 0 amostras visíveis por olho em abertura normal, meia piscada e fechamento. As mãos passaram em duas poses e a saia em dez. Geometria, UVs, materiais, pesos, controles e os 11 mapas da cauda conferem com a V4.
- O pacote final preservou 31 instâncias de material e 73 texturas. A comparação bilateral das cinco malhas verificou 923.505 posições no pacote. O erro máximo em repouso ficou abaixo de 0,00003 cm. Os triângulos do rosto, cabelo e tule conferem com a fonte. Por variante de traje a importação descartou 45 triângulos de Guipure, 49 de Scutes e 15 de Silk dentro da tolerância, sem perda de posições detectável. A Unreal refez a pose de importação e registrou avisos de normais. Verificar deformação, costuras e reflexos no jogo.
- A V4 instalada foi conferida contra o ZIP anterior e preservada em `build/history/installed-20261220-123034-731`. Os 12 arquivos instalados conferem com o ZIP da V5. Os 156 arquivos dos outros mods mantiveram caminho, tamanho e data de alteração. Guardei cópias dos arquivos e relatórios em `build/history/v5`. O jogo ficou fechado.
- Para as próximas personagens, separar escultura e expressão, cabelo, vestuário e materiais. Fazer uma integração em um único modelo, teste de dobra com a pele por baixo e verificação dos arquivos após a importação. Reservar o teste do jogo para o jogador. Registrar o nome do penteado, o estado do rabo de cavalo e o ângulo de cada captura.
- [Comparação visual](models/comparar.html) com sete vistas. Conferir principalmente o brilho dos olhos, a franja, o perfil e a transparência da manga em luz lateral. A validação visual da V5 no jogo segue pendente.

## V6.1 · reinício do rosto com a cabeça do jogo

- Os quatro registros da V5 estão em `tests/local/V5`. Os olhos da escultura ficavam cerca de 3 cm acima das pálpebras da base. A íris fixa, as peças de bochecha, a textura projetada e a união entre o maxilar e o pescoço davam aparência de máscara. A prioridade agora é validar a face em repouso e em expressão.
- Os arquivos `CH_P_EVE_Face_Jali3` e `CH_P_EVE_Face_003` saíram do pacote. O jogo fornece as duas malhas, a mandíbula, os cílios, as pálpebras, a pele e seus 169 e 53 alvos de expressão. Essas contagens vêm dos dados locais. O funcionamento em cena ainda depende de teste no jogo.
- A instância `MI_EyeRefractive1` herda o material nativo `MI_EyeRefractive1_Cin`. O leitor confirmou que eles compartilham a textura da íris, a esclera, o mapa de normais, o tamanho da pupila e a refração. A V6 ajusta a cor para violeta rosado, compensa diferenças de reflexo entre as variantes e zera a cor de emissão. Cenas com outro material podem usar a cor normal. A ideia de separar a alteração dos olhos aparece em [Eye Colors and Makeup Compendium](https://www.nexusmods.com/stellarblade/mods/390) e [Colored Contacts for Eve](https://www.nexusmods.com/stellarblade/articles/163). Apenas as descrições públicas serviram de referência.
- As 19 escamas próprias de cada lado usam quatro variações de madrepérola. As fileiras têm relevo, borda curva e pontas afinadas. O encaixe usa medições de distância na instalação do usuário. O penteado recebeu os chifres e as extensões das orelhas. A orientação de repouso considera a transformação do encaixe da cabeça. Recuou-se a parte interna do pescoço acima de 147,1 cm, sob a gola. A comparação com a cena da V5 confirmou as posições abaixo desse limite, as UVs e os índices das demais peças.
- A primeira V6 foi arquivada em `build/history/v6`. O exportador do traje corrige a orientação de repouso do osso da cabeça. O desvio de até 1,28 mm nas escamas exigiu a V6.1. A correção é exclusiva do encaixe das escamas, em ambas as variantes do traje. O teste de retorno usa o esqueleto lido do pacote final.
- A importação refez poses e emitiu avisos de normais. As perdas de 45, 49 e 15 triângulos em Guipure, Scutes e Silk por traje já ocorriam na V5. O pacote manteve os 9.120 triângulos das escamas em cada variante do traje e todos os triângulos do penteado e dos acessórios. O teste comparou 832.158 posições de geometria nos dois sentidos, com erro máximo inferior a 0,000053 cm depois da compensação.
- As 83.828 amostras de cada face incluem os dois trajes, os vértices, os meios das arestas e os centros dos triângulos do pacote. Folga medida no eixo frontal de 0,14 a 0,91 mm em Jali3 e de 0,21 a 1,11 mm em 003. Em repouso, as peças de bochecha não se atravessam, as pontas das orelhas não cruzam o cabelo e a franja deixa livres os 42 raios no espaço dos olhos. As escamas seguem apenas `Bip001-Head`. O movimento das bochechas durante um sorriso ainda pode ocultar ou afastar uma borda.
- Os 12 arquivos instalados correspondem a `build/history/v6.1/D-Experimental.zip`. O módulo 01 manteve os mesmos hashes. O caminho, o tamanho e a data dos outros 156 arquivos permaneceram iguais. A instalação anterior da V5 está em `build/history/installed-20261220-173156-705`, e a da V6 em `build/history/installed-20261220-173610-543`. O jogo ficou fechado.

## V6.2 · olhos e escamas sobre a base da EVE

- Os três originais em `tests/local/V6.1` mostram boa aproximação do contorno facial e da cor dos olhos. As escamas ficam quase pretas de frente e de perfil, com reflexos verdes em três quartos. A captura de perfil aparece espelhada apenas na comparação.
- O material dos olhos preserva o deslocamento de matiz em 0,84 e a emissão desativada. O brilho da íris passou de 5 para 6,35 e o multiplicador RGB de (1,08, 0,22, 0,98) para (1,15, 0,255, 0,98). Pupila, refração, pálpebras, cílios e texturas nativas continuam iguais.
- As 38 escamas agora apontam para o mesmo `MI_Prism` dos chifres. Cada escama recebe uma faceta do cristal. As bordas acompanham a curvatura e a fileira inferior usa as regiões mais claras da textura. O módulo 03 contém apenas a instância do material dos olhos. As coordenadas das escamas ficam nas duas variantes do módulo 02.
- A leitura do pacote recuperou as coordenadas de textura de todos os 5.434 vértices das bochechas por traje. No mapa BC1, as médias por faixa de cima para baixo foram `#2B40F8`, `#346CFD`, `#65B7FF` e `#91F5FF` dos dois lados. Esses valores antecedem a iluminação do jogo. O teste de contato repetiu 83.828 amostras por face em repouso e encontrou as mesmas folgas da V6.1.
- A comparação com a V6.1 confirmou posições, índices, esqueletos e coordenadas de textura fora das bochechas idênticos. O importador refez as poses de referência e registrou avisos de normais já observados na V6.1. Todas as 9.120 faces triangulares das escamas por traje continuam presentes. Os módulos 01 e 04 conservam os arquivos exatos da V6.1. Para isso, a montagem final usou o módulo 04 da compilação anterior e repetiu `CheckFace`.
- Os 12 arquivos instalados correspondem a `build/history/v6.2/D-Experimental.zip`. O backup da V6.1 está em `build/history/installed-20261220-180130-469`. Os outros 156 arquivos de mods conservaram caminho, tamanho e data de modificação.

## V6.3 · integração das escamas à bochecha

- As capturas da V6.2 em `tests/local/V6.2` confirmaram que o material de cristal corrigiu o preto e o verde da etapa anterior. No rosto, o ciano das pontas e o reflexo concentrado da vista em três quartos destacavam as peças da pele.
- O acabamento das bochechas agora herda de `MI_Prism` a máscara de detalhe com alfa zero. Os mapas próprios de cor, relevo e acabamento têm 1024 × 1024 pixels e uma região independente por escama. A rugosidade média lida nos vértices é 0,437. A intensidade do reflexo HDR caiu de 0,25 para 0,075 na instância das bochechas. As médias sRGB nas quatro faixas, antes da iluminação, foram `#585C94`, `#586BA3`, `#6083B0` e `#8999AC`.
- As duas bochechas mantêm 38 escamas e 9.120 triângulos ao todo por traje. A soma das áreas dos triângulos caiu de 13,75 para 10,05 cm². Os dois rostos passaram no teste de 83.828 pontos em repouso por variante. A folga mediana caiu de 0,67 para 0,41 mm em Jali3 e de 0,81 para 0,56 mm em 003. A menor folga em repouso foi 0,062 mm. Um sorriso ainda pode encobrir as bordas.
- A íris conserva matiz 0,84, pupila, refração e emissão desativada. O brilho passou de 6,35 para 6,78. As sobrancelhas receberam um castanho mais frio com leve violeta. O pacote referencia o material base e a máscara de fios da instalação. A forma do rosto e as texturas da pele permanecem nativas.
- As posições, os índices e as coordenadas de textura fora das escamas, assim como os esqueletos, coincidem com os da V6.2. A importação repetiu os avisos de pose e de normais das etapas anteriores. O módulo 04 foi reaproveitado da compilação anterior antes de repetir `CheckFace`. Só os módulos 02 e 03 mudaram.
- Os 12 arquivos em uso correspondem a `build/history/v6.3/D-Experimental.zip`. A instalação anterior está em `build/history/installed-20261220-224043-544`. Os outros 156 arquivos de mods conservaram caminho, tamanho e data de modificação.

## V6.4 · integração à pele e sorriso

- As cinco capturas da V6.3 em `tests/local/V6.3` mostram o desaparecimento das escamas com o sorriso. Em Jali3, uma simulação com cinco controles moveu a pele de 1,56 a 5,66 mm na região do desenho. O avanço frontal médio foi de 1,10 mm, acima da folga mediana de 0,41 mm da V6.3. Essa combinação de controles é uma aproximação de teste.
- As 38 escamas foram projetadas em UV0 com 5.434 amostras. A diferença máxima de posição na textura entre Jali3 e 003 foi de 4,25 pixels em 2.048. Os 9.120 triângulos das peças rígidas saíram de cada traje. As posições, índices, UVs e esqueletos restantes coincidem com os da V6.3. A compilação local usa o módulo 04 exato da V6.3 e o módulo 01 original.
- A cor em BC7 a 2.048² e o relevo em BC5 a 4.096² usam os caminhos nativos do rosto. O batom malva acompanha a pigmentação da boca e clareia no centro do lábio inferior. O contorno da ponta do nariz foi ajustado por cor e normais. A malha e as expressões continuam nativas. O desenho das escamas pode aparecer em outros trajes da EVE.
- A íris manteve matiz 0,84, com brilho de 6,78 para 7,18 e pupila de 0,861905 para 0,817. A sobrancelha permanece como na V6.3. Os materiais compilados e os 38 centros do desenho passaram na validação. Dos 169 controles em Jali3 e 53 em 003, 90 e 41 moveram pontos das bochechas, respectivamente.
- Cinco testes negativos rejeitaram cor verde, perda de uma amostra, bochecha imóvel, relevo plano e cor de batom incorreta. Os 12 arquivos instalados conferem com `build/history/v6.4/D-Experimental.zip`. A instalação da V6.3 ficou em `build/history/installed-20261220-232654-874`. Os 156 outros arquivos de mods preservaram caminho, tamanho e data de modificação.

## V6.5 · pigmento, sorriso e penteado

- Cinco capturas da V6.4 em `tests/local/V6.4` mostram as escamas visíveis no sorriso, reflexos lilases fortes nos lábios e fios castanhos sob os coques. Os estudos de pele da V6.4 permanecem em `build/history/v6.4`.
- A V6.5 conserva as 5.434 amostras das bochechas. Reforcei as bordas e a variação perolada sobre o azul, reduzi a saturação do malva e aumentei o brilho da íris de 7,18 para 7,63 com pigmento mais rosado. A pupila permaneceu em 0,817.
- O material local MA_CH_Hair usa MSM_Hair, recorte de opacidade e duas faces. O cabelo de D usa instâncias próprias que herdam a variante do primeiro penteado. Os mapas originais de D têm oito faixas e 732 trajetórias reutilizadas nas mechas. A franja e as laterais usam 82 guias, o comprimento usa 141 e as tranças têm 936 pequenos arcos de acabamento.
- A máscara transparente ocupa apenas MI_EVE_HR_01_Tail_TypeA. Quatro malhas auxiliares de cabelo comprido e curto da instalação apontam para esse material. Outras variantes e a arma permanecem intactas. O cabelo de D continua preso ao osso Root.
- Uma primeira passada atingiu o canto de um olho. Afastei o fio lateral. A interpolação das mechas também alterou o aro dourado. Separei a transformação dos adornos e conferi seus 2.970 polígonos contra a V6.4.
- Os testes verificam as escamas em 21 posições do sorriso, a separação das oito faixas de textura e os 362.320 triângulos com material de fios. A Unreal recria a pose de referência do FBX e registra avisos de normais durante a importação, como na V6.4. A checagem bidirecional compara a geometria final por material.

## V6.5 Motion · movimento da franja e das laterais

- A V6.5 fixa conserva os módulos 01 e 02 da instalação V6.4 byte a byte. O ZIP e os estudos ficaram em `build/history/v6.5`. A instalação V6.4 ficou em `build/history/installed-20261221-035441-412`.
- A variante Motion usa as quatro cadeias frontais e duas laterais do primeiro penteado. A leitura do pacote encontrou 28.945 vértices móveis e pesos normalizados. Os controles da EVE determinam o movimento final. Os coques, os metais, os chifres, as orelhas e o comprimento posterior continuam presos à cabeça.
- Em seis poses de teste com rotações de ±3° por articulação nos três eixos, o deslocamento máximo ficou em 9,94 mm. A posição de repouso voltou ao ponto inicial. Os raios de teste sobre os olhos e a comparação das superfícies das orelhas passaram nas seis poses. Essas simulações não cobrem todos os movimentos do jogo.
- Os oito testes negativos rejeitaram escama verde, batom fora de faixa, sorriso imóvel, perda de amostra, relevo plano, máscara da cauda visível, cabelo inteiramente opaco e raízes invertidas. As nove vistas do comparativo local passaram nos testes de navegação.
- Instalação ativa verificada contra os 12 arquivos em `build/history/v6.5-motion/D-Experimental-Motion.zip`. Somente os três arquivos de 04 Hair diferem da V6.5 fixa, guardada em `build/history/installed-20261221-040135-153`. Os outros 156 arquivos de mods preservaram caminho, tamanho e data de modificação.

## V6.6 · nariz, filtro labial, boca e contorno

- As oito capturas da V6.5 Motion foram guardadas em `tests/local/V6.5`. A franja e os coques mostram mais fios. A parte longa ainda parece rígida. As duas vistas de Noble Elegance e a vista de Planet Diving Tail ficam como referências para rever a queda do cabelo.
- O conceito D tem o arco do lábio e a passagem da ponta do nariz para as narinas mais definidos. O primeiro teste deixou os picos agudos no sorriso. A segunda versão arredondou os picos e distribuiu o relevo entre as duas cristas do filtro e o sulco central. A cor e o relevo também suavizam a passagem da mandíbula para o queixo. A silhueta geométrica da EVE foi preservada.
- Os 20 estudos de cada versão usam o mesmo cálculo de luz a partir das coordenadas da pele, com uma vista sob luz lateral. Os renders mostram apenas o material da pele. As capturas de sorriso continuam sendo as da V6.4.
- As 38 escamas preservaram cor e relevo nas áreas comparadas antes e depois da compressão, nas duas variantes. Os 5.434 pontos em repouso e no sorriso coincidem com a V6.5. A conferência de 22 pontos de referência durante 21 poses de sorriso verificou o movimento dos cantos da boca e a ordem dos pontos do nariz até o queixo. As quatro verificações negativas detectaram cor antiga, relevo antigo, amostra ausente e sorriso imóvel.
- A leitura da Unreal confirmou os mapas de 2.048 e 4.096 pixels e os parâmetros anteriores da íris, das sobrancelhas e do cabelo. As variantes fixa e Motion passaram nos testes de geometria. O teste da Motion incluiu as seis poses de movimento e o retorno ao repouso.
- Apenas os três arquivos de 03 Face mudaram em relação à V6.5 de cada variante. Os ZIPs locais ficam em `build/history/v6.6` e `build/history/v6.6-motion`. A instalação anterior da V6.5 Motion ficou em `build/history/installed-20261221-094319-595`. Os 12 arquivos ativos correspondem à V6.6 Motion. Os outros 156 arquivos de mods mantiveram caminho, tamanho e data de modificação.

## V6.6 · verificação de proporções

A [leitura frontal](models/proporcoes-v66.html) usa as distâncias em pixels das duas imagens enviadas, com a distância entre pupilas igual a 100. No conceito e na V6.6, respectivamente, a boca mede cerca de 58 e 71, o intervalo da boca ao queixo 49 e 52, e a largura aparente do rosto na linha da boca 138 e 126. Os cantos dos lábios são mais nítidos no conceito. A expressão, o ângulo, a lente e a franja limitam a comparação. Preservamos o rosto em uso. Para uma revisão posterior, avaliar primeiro os cantos do batom e a definição do arco das sobrancelhas.

## Noble · módulo opcional 05 em teste local

- O cabelo longo da V6.6 acompanha a cabeça. A análise local do penteado Noble encontrou dez cadeias longas. O adicional associa 1.083 faixas traseiras da D a essas cadeias com pesos progressivos, reservando a raiz para a parte fixa. O pacote usa o esqueleto e o controlador já instalados no jogo.
- A malha exportada tem 225 ossos e nove materiais. A validação releu as posições e os pesos da Unreal. Foram encontrados 98.064 vértices com influência das cadeias traseiras e 28.604 móveis na frente e nas laterais. Nenhum vértice abaixo da altura de 130 cm no sistema de coordenadas do modelo ficou preso à raiz.
- A primeira curva cruzava a gola, os braços e a cauda. O ajuste de folga resolveu os contatos nas poses de teste. Um ponto do olho ficou coberto em um movimento intermediário e as pontas externas da franja ganharam folga. Testamos o repouso, seis poses de flexão e um ciclo de 60 quadros. Nos dois testes laterais, as medianas de deslocamento ficaram próximas de 4 mm na nuca, 43 mm no meio e 95 mm nas pontas. O relatório fica em `build/Noble67/check.json`.
- O ZIP contém apenas a malha do espaço Noble no pacote 8245. A instalação da V6.6 Motion foi conferida pelos 12 hashes registrados. A prévia é uma simulação do Blender. Falta validar o comportamento do cabelo durante o jogo.


## V6.7 · têmporas e movimento do Noble

No primeiro teste no jogo, o cabelo deixou de atravessar o corpo, mas fez uma dobra quase horizontal na nuca durante a corrida. A vista lateral mostrou uma faixa de pele exposta sob o coque. Guardamos as quatro capturas em `tests/local/V6.7`. O [comparativo local](models/cabeca-v67.html) abre com uma simulação em perfil que isola a alteração da curva.

- O leitor mede a participação dos ossos posteriores do Noble em faixas de 2 cm. Na altura de 150 cm, a D passou de cerca de 4% de influência da cabeça para 58%. A transição usa três ossos móveis e a raiz no alto. Abaixo da nuca, os quatro pesos acompanham duas cadeias vizinhas. As camadas externas se aproximam das costas com folga para a gola.
- O teste em Blender com o mesmo impulso inicial de 30° elevou a faixa de 144 cm em 37 mm no primeiro teste e em 23 mm na revisão. A malha exportada passou em repouso, seis poses, dois impulsos e um ciclo lateral de 60 quadros, sem contato detectado com o traje. No impulso extremo de 42°, algumas arestas ainda se alongam bastante. Verificar as mudanças rápidas de direção no jogo.
- Foram acrescentadas 32 faixas de cabelo em cada têmpora. A extensão da orelha acompanha o lóbulo original e ganhou uma borda com dobras internas. O encaixe foi conferido nas duas cabeças em repouso e com o sorriso simulado.
- A maquiagem preserva a silhueta da EVE. A máscara das sobrancelhas foi conferida após a compressão BC7 em 512 × 512. O batom malva ganhou cantos mais leves. Na comparação dos mapas de autoria, não houve alterações no queixo, nariz ou escamas.
- O estudo de corpo ajusta o vestido junto com o tronco e as pernas e continua exclusivamente no Blender. Os módulos 01 e 02 instalados ficaram idênticos aos da V6.6 Motion.

A instalação usou `release.ps1 Update -NativeFace -Motion -HeadOnly` e `install_noble.ps1 -Update`. Os 15 arquivos conferem com os registros de `build/history/v6.7-motion` e `build/history/v6.7-noble`. O primeiro conjunto anterior está em `build/history/installed-20261221-105457-686` e o adicional anterior em `build/history/noble-20261221-105458-603/previous`. Para restaurar o teste anterior, com o jogo fechado, guarde as duas pastas ativas fora de Paks e copie as anteriores para `DragonD_Experimental` e `DragonD_Noble_Experimental`, respectivamente.

## V6.8 · preparação isolada para o jogo

As vistas da V6.7 estão em `tests/local/V6.7/teste`. Os 15 arquivos anteriores foram conferidos por SHA-256 e preservados em `build/history/v6.7-preserved` antes de montar o kit. A preparação e o ensaio de troca mantiveram a V6.7 ativa.

- **Corpo**. O módulo 02 recebeu o estudo de proporção do traje. Na seção a 116 cm, a largura do espartilho passou de 23,27 para 21,15 cm. A 80 cm, as coxas juntas passaram de 39,91 para 36,32 cm. As medidas são larguras de seção. O corpo e o vestido mudam juntos. Cauda, botas, mãos e junção do pescoço foram preservados.
- **Pele e expressão**. O módulo 03 usa dois grupos de fios afinados e um fundo violeta sob o arco, com leve rubor nas maçãs. Dos 13 mapas de autoria, mudaram a máscara das sobrancelhas e o albedo da cabeça. A diferença do albedo ficou restrita às duas regiões de trabalho. O relevo, o batom e o queixo continuam iguais aos da V6.7.
- **Orelhas**. A nova forma nos três penteados alonga a ponta em 1,74 cm de cada lado e acentua a linha do rebordo e a dobra interna. O comparativo do Blender mantém câmera e luz para as duas versões.
- **Cabelo**. O módulo 05 conserva a distribuição do Noble. O 06 utiliza o espaço `EVE_HR_Nier_03` e o controlador da instalação local. A leitura confirmou 144 ossos, 20 controles, seis cadeias longas e duas ramificações. O penteado da D usa 1.083 mechas traseiras nos dois espaços. A variante nova distribui o movimento dos dez níveis de cada cadeia por todo o comprimento, deixa a nuca acompanhar o giro mais cedo e reserva folga para a cauda. O pacote contém só a malha da D nesse espaço. O controlador e o arquivo `_Cloth` continuam no jogo.
- **Validação**. Em 60 poses de giro, a média das medianas de deslocamento nas pontas foi de 59,38 mm no Noble e 73,90 mm no A2. O A2 passou pela pose neutra, seis inclinações, dois impulsos e o ciclo de giro sobre os dois corpos. A verificação de contato considera a roupa, as orelhas e a cauda nas poses avaliadas. O movimento real depende da simulação do jogo.
- **Troca**. Em uma instalação simulada, o menu passou pelas trocas independentes, ativação completa e retorno ao conjunto original. Uma pasta de teste com arquivo inesperado bloqueou a troca. Os arquivos de jogo e capturas ficam locais.

## V6.8.1 · aplicar as medidas da A2 no Noble

- A instalação continuava na V6.7. O pacote opcional 06 proposto na V6.8 ficou fora do jogo. O seletor atualizado não lê nem grava a vaga do YoRHa. A consulta aos índices dos mods após a troca encontrou a substituição do Noble e nenhuma do A2.
- A leitura de `EVE_HR_Nier_03` fornece medidas de queda, largura e soltura. O pacote 05 continua no espaço `EVE_HR_Nikke_02` com seu esqueleto de 225 ossos e dez cadeias longas. As 1.083 mechas posteriores variam ligeiramente em profundidade, comprimento e instante de flexão. O topo permanece preso. A altura de transição foi compensada para o primeiro pivô do Noble.
- A 150 cm, o peso fixo médio caiu de 57,85% para 36,96%. Em 60 poses, o deslocamento mediano médio da faixa alta mudou de 2,10 para 2,63 mm. O das pontas ficou perto de 59,4 mm em ambos os testes. O ajuste preserva a amplitude sem garantir o comportamento no jogo. Os testes incluíram duas poses de impulso, seis inclinações e um giro contínuo nos dois corpos.
- A orelha da V6.7 usava cor de 256 × 256 e ruído no mapa de normais. A captura não permite determinar se houve falha de carregamento. A nova malha usa as dobras do estudo V6.8. A cor em BC7 e o relevo em BC5 seguem as coordenadas da orelha, em 1024 × 1024. Os dois módulos usam os mesmos dados, em caminhos distintos, preservando o material compartilhado. As prévias usam iluminação do Blender.
- A atualização ativou apenas 04 e 05. Os nove arquivos de 01 a 03 permaneceram idênticos aos da V6.7. A restauração foi testada em cópia e os 15 arquivos anteriores foram conferidos em `build/Teste-V6.8.1/copias/20261221-121126-356-Fluxo/anterior`. O registro da compilação fica em `build/history/v6.8.1`.

## Próxima revisão visual

Selecionar Noble Elegance, correr de perfil e frear. Conferir a nuca e a proximidade das pontas com a cauda. Em primeiro plano, comparar as dobras internas na sombra e ao sol. O YoRHa deve continuar original.


[Referência sobre instâncias de material](https://github.com/Stellar-Blade-Modding-Team/Stellar-Blade-Modding-Guide/wiki/Creating-A-Material-Instance)
