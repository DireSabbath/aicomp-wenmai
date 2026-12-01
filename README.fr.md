> [English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [日本語](README.ja.md) | [Português](README.pt.md) | [한국어](README.ko.md) | [العربية](README.ar.md) | [Русский](README.ru.md) | [Italiano](README.it.md)

# Wenmai : une lecture en six dimensions des danmaku sur les vidéos populaires de culture traditionnelle

Projet « IA + open source » de l'AIC 2026. Les vidéos populaires de culture traditionnelle accumulent tellement de danmaku que personne ne peut les coder à la main selon six dimensions et dix-sept catégories. Ce dépôt transforme le codebook en un processus recalculable : les règles assurent le codage interprétable, un modèle de caractères couvre les énoncés qui échappent encore aux règles, et une page hors ligne dessine les regroupements par temps, symbole et support.

Les documents du concours, le plan et la simulation se trouvent dans [`plan/`](plan/) (ancien dépôt `aicomp-wenmai-plan`, désormais fusionné ici).

```bash
python -m wenmai eval
python -m unittest wenmai.test_wenmai
python danmaku/test_crawl.py
```

Pour le crawl complet, les figures et le fine-tuning GPU, voir [wenmai/README.md](wenmai/README.md). Le rapport technique est dans [wenmai/技术报告.md](wenmai/技术报告.md). Comment lire le sujet, quel critère de notation le projet remplit, et la liste complète de l'analyse des danmaku se trouvent dans [wenmai/赛题解读与分析清单.md](wenmai/赛题解读与分析清单.md). Les règles d'échantillonnage sont dans [danmaku/SCOPE.md](danmaku/SCOPE.md).

Le texte des danmaku n'entre pas dans git. `reception/` est un pilote antérieur sur la parole publique et ne définit plus l'échantillonnage.

## Documents du concours

Depuis [aicomp.cn](https://www.aicomp.cn/), on conserve « IA + open source » du concours d'algorithmes, ainsi que le règlement, l'inscription et les supports de communication communs à l'ensemble du concours.

## Périmètre conservé

| Périmètre | Pages | Notes |
| --- | ---: | --- |
| IA + open source | 2 | Règles du sujet, plus la notification, le règlement et le plan du rapport technique |
| Documents généraux | 9 | Présentation du concours, règlement, notification de la 8e édition, inscription, virement d'entreprise, inscription des enseignants, contacts régionaux, supports de communication |

## Arborescence

- `wenmai/` : codebook, analyse, visualisation et rapports
- `danmaku/` : scripts de crawl et liste des vidéos populaires
- `data/catalog.json` : index des pages, contacts, URL des pièces jointes
- `data/markdown/` : texte du sujet
- `data/raw/` : JSON brut

Les contacts des comités d'organisation régionaux sont des images sur le site officiel ; en local :

- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_01.png`
- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_00-1.png`

Relancer `python scrape.py` crawle à nouveau toutes les pistes. Ce catalogue ne doit conserver que le périmètre ci-dessus.
