# Development Journey · BlueChanSama

[Português](JORNADA.md) · [English](JOURNEY.md) · [Instalação](README.md)

As primeiras imagens mostram conceitos e estudos de modelagem. As duas últimas são capturas reais da Steam. Os links levam aos commits migrados.

## 1 · A silhueta

D começou com três direções visuais. A proporção escolhida foi 70% de C e 30% de B. Nos estudos de perfil, os chifres tinham de continuar legíveis acima dos coques e a cauda precisava acompanhar a linha do vestido.

<img src="development/concepts/D-turnaround.png" alt="Conceito aprovado · vistas" width="760">

*Conceito aprovado · vistas* · [D](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/d2f862e5f9663e6286a81b2d209a68015ca5ac25)

## 2 · Quando Eve sorria, as escamas sumiam

As escamas pareciam encaixadas com o rosto parado. No sorriso, a pele avançava além delas. Na 6.4 o desenho foi projetado nas coordenadas de textura da pele. A expressão virou parte do teste de cada alteração facial.

<img src="development/models/previews/scale-angulo.png" alt="Estudo 3D das escamas" width="320">

*Estudo 3D das escamas* · [6.4](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/5db7c5ddd996107669673f7a2e0466434930a1b5)

## 3 · O peso do cabelo

A 6.8.2 dividiu as 174 faixas traseiras em três camadas. Os testes seguintes trataram do contato com os braços, da abertura nas pontas e do movimento das mechas ao virar. A câmera de costas revelou problemas que a vista frontal escondia.

<img src="development/models/previews/back.png" alt="Estudo de costas no Blender" width="320">

*Estudo de costas no Blender* · [6.8.2](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/e987a47ffe12637a190dbe7905a83cb8c1f3fcc5)

## 4 · Do vestido à cauda

Depois dos ajustes de mãos, botas e cintura da 6.9.0, o foco passou para o movimento. A cauda ganhou ventre segmentado, dorso azul-marinho e ponta ciano. Na 7.24, consultas por segmento permitiram reagir ao cenário. Quinas e giros bruscos continuam sendo bons testes.

<img src="images/bluechansama-outfit.jpg" alt="Captura da Steam · 7.25" width="760">

*Captura da Steam · 7.25* · [6.9.0](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/64284aaef014c111378c054d615164813dae5285)

## 5 · O penteado inicial

Na 7.25, copiar a malha deixou a trança da espada visível e alterou a física. Na 7.26, o ajuste das tabelas de itens e equipamentos corrigiu o acessório e o controlador de animação. A edição NieR virou a referência em jogo.

<img src="images/bluechansama-portrait.jpg" alt="Captura da Steam anterior à correção · 7.25" width="760">

*Captura da Steam anterior à correção · 7.25* · [PC-01](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/8cc4986c49dbe9d6acd1dceb399414dcc3d661de)

## 6 · Base 7.27 RC1

Para retirar a dependência de NieR, a Base usa recursos presentes no jogo padrão. O cabelo mantém 239.095 vértices por penteado. Quatro dos 18 arquivos instalados mudam. O teste sem DLC revelou uma dobra no comprimento do cabelo. A correção e a validação do movimento seguem pendentes.

[Base RC1](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/cd547f93eacbd6b8e4b765078bf7b1c3bd689120) · [PC-01](https://github.com/shokunin-karasu/BlueChanSama-PC/commit/064594aabc31cba591d63ee3c2467c58911755e7) · [SHA-256](verification/pc-01.json)

[Histórico técnico](development/HISTORICO.md) · [Decisões e testes pendentes](development/docs/RETOMADA.md)

## Versão final para o jogo base

A versão final mantém os 18 arquivos da 7.26 e acrescenta um módulo de suporte ao cabelo. O teste em jogo sem DLC confirmou o movimento e a colisão com os braços. [Guia de instalação](README.md)
