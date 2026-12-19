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
- A instalação foi atualizada com backup e verificação dos 12 arquivos. O jogo reabriu pela Steam. A avaliação visual da V2 está pendente.

## Para repetir o teste

1. Comparar o traje Planet Diving Suit (7th) original e o primeiro penteado no mesmo local. Fazer um registro frontal e um close no menu de equipamento.
2. Conferir cor da pele, leitura dos olhos, posição da franja, brilho dos chifres e orientação do penteado. Usar vista traseira e perfil se houver interseções.
3. Testar caminhada, corrida, esquiva e transição de traje. Observar mãos, saia, cabelo, cauda, arma e emendas do pescoço.
4. Manter a última versão testada com as capturas e registrar apenas o sintoma, a alteração e o resultado da próxima tentativa.

[Referência sobre instâncias de material](https://github.com/Stellar-Blade-Modding-Team/Stellar-Blade-Modding-Guide/wiki/Creating-A-Material-Instance)
