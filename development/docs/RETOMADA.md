# BlueChanSama · memória de desenvolvimento

[Instalação e downloads](../README.md) · [Histórico até 6.9.0](../HISTORICO.md) · [Inventário verificado](pc-01.json) · [English](HANDOVER.md)

## Ponto de retomada · PC-01

A **7.26 NieR** é a referência visual e de movimento aprovada em partida pelo autor. A **7.27 RC1 Base** é a candidata para o jogo padrão. A prioridade é validar a Base no mesmo enquadramento da referência e depois em uma instalação sem DLC. Preserve as duas edições durante essa avaliação.

| Verificação | Resultado registrado |
| --- | --- |
| Steam para PC, build 26123051 | Base usada nas verificações. Revalidar depois de atualizações. |
| NieR 7.26 | O autor aprovou o resultado geral em jogo após a correção do penteado inicial. |
| Base 7.27 RC1 | Montagem isolada com os contêineres oficiais do jogo base e o mod. Conferência de dependências, malhas, tabelas e conteúdo dos ZIPs concluída. |
| Troca local | Ida e volta verificadas em cópia. Na ativação para teste, os 18 arquivos instalados corresponderam à Base. A máquina tinha DLCs e outros mods. |
| Pendente | Avaliação visual e dinâmica da RC1 e partida real em instalação sem DLC. Conservar o rótulo RC até registrar os resultados. |

A [release PC-01](https://github.com/rafaelchagas1521-cyber/BlueChanSama-PC) contém os pacotes instaláveis. A pasta `dragon/` reúne código histórico. O conteúdo de `main` por si só é insuficiente para reconstruir a PC-01. Os arquivos de trabalho mais recentes, os recursos do jogo e o ambiente de preparação são locais.

## Onde investigar um defeito

Cada módulo usa um trio com o mesmo nome e extensões `.pak`, `.utoc` e `.ucas`. Para jogar, mantenha os seis trios de uma única edição.

| Módulo | Responsabilidade | Primeiro teste |
| --- | --- | --- |
| 01 Materials | Recursos visuais compartilhados | Conferir referências e materiais sob luz neutra. |
| 02 Outfit | Planet Diving Suit (7th), corpo, cauda, lógica de contato e F8 | Conferir o traje e comparar parado, em corrida e ao frear. |
| 03 Face | Rosto e detalhes faciais | Comparar frente, perfil, piscar e expressões. |
| 04 Hair | Penteado inicial e tabelas de equipamento e itens | Guardar a espada, observar o coque direito e movimentar os braços. |
| 05 Noble | Noble Elegance, quando disponível | Comparar com o inicial sob a mesma luz. |
| 06 Lash | Recursos dos cílios | Com o traje equipado, pressionar e soltar F8 duas vezes. A cor inicial é preta. |

**Uma instalação que parece antiga** pede primeiro uma conferência da edição ativa, do penteado equipado e de cópias duplicadas em `Paks`. Verifique inclusive subpastas e versões com nomes antigos. A presença dos chifres sozinha não identifica a versão. Compare os arquivos com [os hashes de cada módulo](pc-01.json). Reabra o jogo após cada troca. Se um acessório persistir, volte ao título e recarregue a partida ou reequipe o cabelo, quando possível.

## Decisões que evitaram regressões

### Corpo, tecido e rosto

- **Versões iniciais a 6.9.0.** A cabeça do jogo serviu de base para preservar expressões. Conferir as variações faciais 003 e Jali3, principalmente a folga das escamas nas bochechas. A inspeção em repouso deixava passar problemas nos polegares e nas pregas da roupa. Incluir mãos fechadas, braço elevado, giro e agachamento. O [histórico original](../HISTORICO.md) traz medições por versão.
- **7.1–7.5.1.** Copiar a configuração de saia de outros trajes esbarrava em ossos ausentes no traje 09. O estudo usou uma guia invisível de simulação com NvCloth. Na pele, a trama acima da liga e a faixa do colo resistiram à troca de cor. O material ainda usava `Use_ML_Stocking` e os mapas continham a própria trama. Separar pele e meia, preservar o alfa de Eve e conferir cor e relevo em conjunto. Rever pescoço, axila, coxa e joelho após mudar pesos.
- **7.6–7.19.** Refinamentos de rosto, chifres, franja, coques e olhos foram avaliados em conjunto com o penteado. Na 7.19 os coques diminuíram 4% em cada dimensão. Para alterar a íris, conferir também a pálpebra durante o piscar. Preservar o degradê ciano na base dos chifres ao ajustar o azul do cabelo.
- **7.24.** A orelha foi encurtada em cerca de 10%, com cavidade mais funda e menos volume atrás do lóbulo. O estudo final mediu 8,63 cm de comprimento e até 1,69 mm de ajuste posterior. A checagem geométrica não encontrou novos contatos. Revisar de perfil e por trás com o cabelo em movimento.

### Cauda e animação

| Sintoma observado | Mudança que vale preservar |
| --- | --- |
| Longo trecho imóvel junto ao corpo | Na 7.21 a mudança de lado começou mais perto da raiz. Manter a fixação no quadril e distribuir a curva nos segmentos seguintes. |
| Escamas semelhantes em toda a volta | A 7.22 separou o ventre em placas mais claras. A 7.23 escureceu o dorso, destacou a ponta ciano, encurtou a cauda e engrossou levemente a base. Conferir a orientação na curva. |
| Direção quase constante andando ou correndo | Na 7.23 a variação lateral passou a acompanhar a locomoção. Observar pelo menos 20 s andando e 20 s correndo, depois frear e inverter o sentido. |
| Interseção com piso e parede | A 7.24 acrescentou consultas de esfera por segmento com `SphereTraceSingle`, ignorando o próprio personagem. A normal do impacto orienta a correção. Conferir também a recuperação quando a personagem se afasta. |

O contato depende da colisão que o cenário oferece ao canal consultado. Quinas estreitas, superfícies sem resposta e movimentos bruscos ainda podem produzir interseções. Testar uma parede de costas, uma rampa e um giro junto à quina antes de ajustar raios. Manter separado o diagnóstico de contato do cabelo com os braços.

### Penteado inicial e espada

Na **7.25** a transferência da malha trouxe o visual, mas o jogo ainda equipava o acessório da trança. Também houve perda de movimento e de contato com os braços. A **7.26** corrigiu a seleção do conjunto pelo jogo.

1. Em `ItemTable`, conferir `Hair_000.EquipmentAlias2`. A referência a `Hair_Default_Part2` virou `None`. Os arquivos da espada de combate foram preservados.
2. Em `EquipmentTable`, conferir `Hair_Default_Part1`. Usar `Hair_Nikke_02_Part1` como referência de `AnimAssetPath` e verificar `bUseHidePonytail` e `bLongHair`.
3. Conferir o controlador, o esqueleto, os pesos das mechas, as três camadas simuladas e a colisão com o componente pai. Sacar e guardar a espada e comparar os dois penteados.

**Risco em atualizações** — o módulo 04 substitui as duas tabelas inteiras. Depois de um patch, comparar os originais novos, reaplicar apenas as mudanças semânticas e reler as linhas alteradas e as vizinhas. Evitar reaproveitar deslocamentos binários antigos. Outro mod das mesmas tabelas pode sobrescrever essas mudanças mesmo que o nome do arquivo seja diferente.

### O que mudou ao retirar a dependência de NieR

A 7.26 referencia seis recursos da A2 exclusivos do pacote pago de NieR, entre eles esqueleto, animação, materiais e texturas. A RC1 usa recursos específicos com nomes NIKKE que já acompanham o jogo padrão. O penteado inicial permanece disponível sem desbloquear Noble Elegance. Manter os recursos externos como referências e verificar permissões antes de qualquer redistribuição pública.

- **Geometria.** Cada penteado mantém 239.095 vértices, 304.180 triângulos, 14 seções e 144 ossos. As diferenças entre os 18 arquivos das edições estão nos `.ucas` e `.utoc` de 04 e 05. Os outros 14 são idênticos.
- **Material.** Trocar apenas a textura alterava a distribuição dos fios. Para o material NIKKE 06, a RC1 remapeou somente U nas seções 2, 3, 4, 5 e 7, preservando V e as demais seções. Conferir as coordenadas depois da conversão para meia precisão, sem cruzar faixas, inverter triângulos ou criar áreas nulas.
- **Movimento.** A RC1 adaptou nomes de ossos para o esqueleto e o controlador auxiliar NIKKE 03. Validar a hierarquia e a presença de controles com cápsulas. A correspondência das contagens deixa em aberto como a simulação se comporta ao correr.
- **Cor.** O topo melhorou antes das mechas laterais e das costas. Luz quente direta e contraluz foram reveladoras. Começar por cor e material, mantendo o corte estável. Conferir a instância serializada depois de gravar no Unreal 4.26.

| Cobertura estimada da máscara | NieR | Base |
| --- | ---: | ---: |
| Franja avaliada | 53,7% | 53,5% |
| Costas, três camadas | 53,6 / 57,3 / 56,0% | 54,3 / 57,8 / 56,6% |
| Topo | 42,7% | 45,2% |

A estimativa usa 65.536 amostras por seção, ponderadas pela área, com limiar de 1/3 no canal vermelho. A diferença máxima de 2,5 pontos percentuais descreve a máscara. Brilho, transparência percebida, tonalidade e movimento precisam de comparação em jogo.

## Como continuar o trabalho

Os caminhos abaixo são relativos à pasta local de trabalho das versões recentes. Servem para localizar as fontes e as evidências, inclusive fora do Git. Preservar as pastas originais com suas dependências.

| Área | Arquivos locais de referência |
| --- | --- |
| Forma e movimento | `Combo723/sculpt.py`, `Combo723/atlas.py`, `Combo723/motionqa.py` |
| Contato e orelhas | `Combo724/contacts.inc`, `Combo724/MotionTest.py`, `Combo724/Ears/refit724.py`, `Combo724/Ears/qa724.json` |
| Transferência e tabelas | `Combo725/Hair/After/build/Hair717/`, `Combo726/equipment.py`, `Combo726/Compatibility/transitive-report.json` |
| Materiais e pacote Base | `Combo726/StudyMaterials/quantized.json`, `DragonD-Release/Build/base_edition.py`, `DragonD-Release/Build/hair-study.json` |
| Conferência | `DragonD-Release/Build/Audit/final.json`, `DragonD-Release/NieR/Audit/final.json`, `DragonD-Release/Build/blue_package.py` |

No kit de desenvolvimento, com o jogo fechado, `DragonD/Escolher.cmd` usa **14** para NieR e **15** para Base. `Verificar-versao.cmd` confere os arquivos. Esses atalhos são exclusivos do kit local. Para os ZIPs use o [guia manual](../README.md). Nunca instalar um ZIP sobre as pastas experimentais.

### Roteiro de validação antes de promover a Base

- [ ] Registrar build da Steam, versão, DLCs presentes, outros mods, penteado e traje. Alternar uma edição por vez, reiniciando o jogo. Manter local, hora, iluminação, enquadramento e configurações iguais.
- [ ] Capturar frente, topo, perfil e costas no salão e ao sol. Comparar franja, áreas transparentes, cor atrás dos coques e mechas na sombra.
- [ ] Filmar caminhada, corrida, frenagem, giro e espada. Verificar braços, coque direito, saia, cauda e cílios. Repetir com Noble se já estiver disponível.
- [ ] Testar a Base em instalação sem DLC pago e sem outros mods com o penteado inicial e Planet Diving Suit (7th). Registrar carregamento, troca de equipamento e retorno ao jogo após reiniciar.
- [ ] Comparar os registros com a 7.26. Documentar cada falha com passos, resultado esperado, resultado observado e evidência. Se houver regressão, isolar o módulo antes de alterar a referência.
- [ ] Para outra release, testar o ZIP extraído em pasta vazia, conferir os seis trios e verificar os vínculos com o jogo base em montagem isolada. Gerar o inventário e o SHA-256 do ZIP final. Manter a PC-01 disponível para retorno e atualizar os dois guias.

**Modelo de registro** — copiar uma linha por cenário e preencher apenas o que foi observado.

| Data e build | Edição, DLC e mods | Traje e cabelo | Cenário e passos | Esperado | Observado e evidência | Decisão |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | Pendente |
