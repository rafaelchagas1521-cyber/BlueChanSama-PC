# BlueChanSama · Arquivo de desenvolvimento

[Instalação](../README.md) · [English](../English.md) · [Development Journey](../JORNADA.md) · [Verificação](../SECURITY.md)

**Para jogar, use o ZIP da edição escolhida.** Os scripts desta pasta podem baixar dependências, compilar recursos e alterar a instalação local. Não é preciso executá-los para instalar o mod.

## O que foi preservado

A migração manteve a sequência de 27 commits da linha principal e dois registros independentes de distribuição, marcados como `archive/v7.27-rc1` e `archive/pc-01`. A autoria usa o nome artístico Takumi e o endereço protegido do GitHub. As datas foram normalizadas para UTC. Os identificadores dos commits mudaram. Os documentos antigos podem mencionar downloads e diretórios indisponíveis.

| Área | Conteúdo |
| --- | --- |
| [dragon](dragon/) | Código de modelagem, animação, materiais, empacotamento e testes históricos até 6.9.0 |
| [tools](tools/) · [SB](SB/) · [project.ps1](project.ps1) | Ferramentas de desenvolvimento e configuração do Unreal 4.26 |
| [concepts](concepts/) · [models](models/) | Direção visual e prévias de modelagem |
| [Histórico](HISTORICO.md) · [Retomada](docs/RETOMADA.md) | Decisões, problemas e evidências até a PC-01 |

Os caminhos em `C:\GameDev` são exemplos. Revise as configurações e dependências antes de experimentar o código. Os arquivos Blender com caminhos pessoais, os pacotes de jogo e as ferramentas locais recentes ficaram fora da migração. A versão distribuída não pode ser reproduzida integralmente com este arquivo histórico.

## English

This archive preserves 27 mainline commits and two independent release records. Historical scripts may download dependencies, build assets or change an installation. Players only need the manual release ZIP. Source coverage ends at 6.9.0, with [maintenance notes](docs/HANDOVER.md) through PC-01. Local paths are examples. Private Blender files, game packages and later local tools are excluded. This archive cannot reproduce the complete PC-01 build.
