> [English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [日本語](README.ja.md) | [Português](README.pt.md) | [한국어](README.ko.md) | [العربية](README.ar.md) | [Русский](README.ru.md) | [Italiano](README.it.md)

# Wenmai: una lettura in sei dimensioni dei danmaku nei video popolari di cultura tradizionale

Lavoro «IA + open source» dell'AIC 2026. I video popolari di cultura tradizionale raccolgono così tanti danmaku che nessuno può codificarli a mano secondo sei dimensioni e diciassette categorie. Questo repository trasforma il codebook in un processo ricalcolabile: le regole svolgono la codifica interpretabile, un modello di caratteri copre gli enunciati che le regole ancora non raggiungono, e una pagina offline disegna i raggruppamenti per tempo, simbolo e supporto.

Il materiale del concorso, il piano e la simulazione sono in [`plan/`](plan/) (ex repository `aicomp-wenmai-plan`, ormai incorporato qui).

```bash
python -m wenmai eval
python -m unittest wenmai.test_wenmai
python danmaku/test_crawl.py
```

Per la raccolta completa, le figure e il fine-tuning su GPU vedi [wenmai/README.md](wenmai/README.md). Il rapporto tecnico è in [wenmai/技术报告.md](wenmai/技术报告.md). Come leggere il bando, a quale criterio di punteggio risponde il lavoro e l'elenco completo dell'analisi dei danmaku sono in [wenmai/赛题解读与分析清单.md](wenmai/赛题解读与分析清单.md). Le regole di campionamento sono in [danmaku/SCOPE.md](danmaku/SCOPE.md).

Il testo dei danmaku non entra in git. `reception/` è un precedente pilota sull'opinione pubblica e non definisce più il campionamento.

## Materiale del concorso

Da [aicomp.cn](https://www.aicomp.cn/) si conservano «IA + open source» del concorso algoritmico, oltre allo statuto, all'iscrizione e al materiale promozionale comuni all'intera competizione.

## Ambito conservato

| Ambito | Pagine | Note |
| --- | ---: | --- |
| IA + open source | 2 | Regole del bando, più avviso, regolamento e schema del rapporto tecnico |
| Materiale generale | 9 | Panoramica della competizione, statuto, avviso dell'ottava edizione, iscrizione, bonifico aziendale, registrazione docenti, contatti regionali, materiale promozionale |

## Struttura

- `wenmai/`: codebook, analisi, visualizzazione e rapporti
- `danmaku/`: script di raccolta ed elenco dei video popolari
- `data/catalog.json`: indice delle pagine, contatti, URL degli allegati
- `data/markdown/`: testo del bando
- `data/raw/`: JSON grezzo

I contatti dei comitati organizzatori regionali sono immagini sul sito ufficiale; in locale sono:

- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_01.png`
- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_00-1.png`

Rieseguire `python scrape.py` raccoglie di nuovo tutte le tracce. Questo catalogo dovrebbe mantenere solo l'ambito sopra.
