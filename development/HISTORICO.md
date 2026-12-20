# Histórico curto de implementação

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

## Para repetir o teste

1. Usar o Planet Diving Suit (7th) original e o primeiro penteado. Registrar em luz clara o rosto de frente e a 45°, o vestido de frente com as mãos visíveis e uma passada de perfil. Manter a cauda para a última etapa.
2. Conferir cor da pele, leitura dos olhos, posição da franja, brilho dos chifres e orientação do penteado. Usar vista traseira e perfil se houver interseções.
3. Testar caminhada, corrida, esquiva e transição de traje. Observar mãos, saia, cabelo, cauda, arma e emendas do pescoço.
4. Manter a última versão testada com as capturas e registrar apenas o sintoma, a alteração e o resultado da próxima tentativa.

[Referência sobre instâncias de material](https://github.com/Stellar-Blade-Modding-Team/Stellar-Blade-Modding-Guide/wiki/Creating-A-Material-Instance)
