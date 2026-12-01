> [English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [日本語](README.ja.md) | [Português](README.pt.md) | [한국어](README.ko.md) | [العربية](README.ar.md) | [Русский](README.ru.md) | [Italiano](README.it.md)

# Wenmai: a six-dimensional reading of danmaku under popular traditional-culture videos

2026 AIC "AI + Open Source" entry. Popular traditional-culture videos carry far more danmaku than anyone can hand-code against six dimensions and seventeen categories. This repository turns the codebook into a recomputable pipeline: rules do the interpretable coding, a character model covers the statements the rules still miss, and an offline page plots the groupings by time, symbol and carrier.

Competition material, the plan and the simulation live in [`plan/`](plan/) (formerly the `aicomp-wenmai-plan` repository, now merged in).

```bash
python -m wenmai eval
python -m unittest wenmai.test_wenmai
python danmaku/test_crawl.py
```

For the full crawl, figure generation and GPU fine-tuning see [wenmai/README.md](wenmai/README.md). The technical report is in [wenmai/技术报告.md](wenmai/技术报告.md). How to read the brief, which scoring item the entry matches, and the complete danmaku analysis checklist are in [wenmai/赛题解读与分析清单.md](wenmai/赛题解读与分析清单.md). The sampling rules are in [danmaku/SCOPE.md](danmaku/SCOPE.md).

Danmaku text is not committed to git. `reception/` is an earlier public-voice pilot and no longer defines sampling.

## Competition material

From [aicomp.cn](https://www.aicomp.cn/) we keep AI + Open Source from the algorithm track, plus the charter, registration and publicity material shared by the whole competition.

## Retained scope

| Scope | Pages | Notes |
| --- | ---: | --- |
| AI + Open Source | 2 | Track rules, plus the notice, competition rules and technical report outline |
| General material | 9 | Competition overview, charter, 8th edition organising notice, registration, corporate transfer, teacher registration, regional contacts, publicity material |

## Layout

- `wenmai/`: codebook, analysis, visualisation and reports
- `danmaku/`: crawl scripts and the popular-video list
- `data/catalog.json`: page index, contacts, attachment URLs
- `data/markdown/`: competition brief text
- `data/raw/`: raw JSON

The regional organising-committee contacts are images on the official site; locally they are:

- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_01.png`
- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_00-1.png`

Re-running `python scrape.py` crawls every track again. This catalogue should only retain the scope above.
