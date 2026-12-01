> [English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [日本語](README.ja.md) | [Português](README.pt.md) | [한국어](README.ko.md) | [العربية](README.ar.md) | [Русский](README.ru.md) | [Italiano](README.it.md)

# Wenmai: uma leitura em seis dimensões dos danmaku em vídeos populares de cultura tradicional

Trabalho «IA + código aberto» da AIC 2026. Os vídeos populares de cultura tradicional acumulam tantos danmaku que ninguém consegue codificá-los à mão segundo seis dimensões e dezessete categorias. Este repositório transforma o livro de códigos num processo recalculável: as regras fazem a codificação interpretável, um modelo de caracteres cobre os enunciados que as regras ainda não alcançam, e uma página offline desenha os agrupamentos por tempo, símbolo e suporte.

O material do concurso, o plano e a simulação estão em [`plan/`](plan/) (antigo repositório `aicomp-wenmai-plan`, já incorporado aqui).

```bash
python -m wenmai eval
python -m unittest wenmai.test_wenmai
python danmaku/test_crawl.py
```

Para a coleta completa, as figuras e o ajuste fino em GPU veja [wenmai/README.md](wenmai/README.md). O relatório técnico está em [wenmai/技术报告.md](wenmai/技术报告.md). Como ler o enunciado, a qual critério de pontuação o trabalho responde e a lista completa da análise de danmaku estão em [wenmai/赛题解读与分析清单.md](wenmai/赛题解读与分析清单.md). As regras de amostragem estão em [danmaku/SCOPE.md](danmaku/SCOPE.md).

O texto dos danmaku não vai para o git. `reception/` é um piloto anterior de opinião pública e já não define a amostragem.

## Material do concurso

Do [aicomp.cn](https://www.aicomp.cn/) mantém-se «IA + código aberto» da competição de algoritmos, além do regulamento, da inscrição e do material de divulgação comuns a todo o certame.

## Escopo mantido

| Escopo | Páginas | Notas |
| --- | ---: | --- |
| IA + código aberto | 2 | Regras da prova, mais aviso, regulamento e estrutura do relatório técnico |
| Material geral | 9 | Visão geral do certame, regulamento, aviso da 8.ª edição, inscrição, transferência empresarial, registo de professores, contactos regionais, material de divulgação |

## Estrutura

- `wenmai/`: livro de códigos, análise, visualização e relatórios
- `danmaku/`: scripts de coleta e lista de vídeos populares
- `data/catalog.json`: índice de páginas, contactos, URLs de anexos
- `data/markdown/`: texto do enunciado
- `data/raw/`: JSON bruto

Os contactos dos comitês organizadores regionais são imagens no site oficial; localmente são:

- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_01.png`
- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_00-1.png`

Executar novamente `python scrape.py` volta a coletar todas as trilhas. Este catálogo deve manter apenas o escopo acima.
