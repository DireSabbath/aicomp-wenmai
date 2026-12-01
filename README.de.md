> [English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [日本語](README.ja.md) | [Português](README.pt.md) | [한국어](README.ko.md) | [العربية](README.ar.md) | [Русский](README.ru.md) | [Italiano](README.it.md)

# Wenmai: Danmaku in sechs Dimensionen auf populären Videos zur traditionellen Kultur

Beitrag „KI + Open Source“ der AIC 2026. Unter populären Videos zur traditionellen Kultur sammeln sich so viele Danmaku, dass niemand sie von Hand nach sechs Dimensionen und siebzehn Kategorien codieren kann. Dieses Repository macht das Codebuch zu einer nachrechenbaren Pipeline: Regeln übernehmen die interpretierbare Codierung, ein Zeichenmodell deckt die Aussagen ab, die den Regeln noch entgehen, und eine Offline-Seite zeichnet die Gruppierungen nach Zeit, Symbol und Träger.

Wettbewerbsunterlagen, Plan und Simulation liegen in [`plan/`](plan/) (früher das Repository `aicomp-wenmai-plan`, inzwischen hier eingegliedert).

```bash
python -m wenmai eval
python -m unittest wenmai.test_wenmai
python danmaku/test_crawl.py
```

Vollständiger Crawl, Abbildungen und GPU-Feintuning: siehe [wenmai/README.md](wenmai/README.md). Der technische Bericht steht in [wenmai/技术报告.md](wenmai/技术报告.md). Wie die Aufgabenstellung zu lesen ist, welches Bewertungskriterium der Beitrag erfüllt und die vollständige Checkliste der Danmaku-Analyse stehen in [wenmai/赛题解读与分析清单.md](wenmai/赛题解读与分析清单.md). Die Auswahlregeln stehen in [danmaku/SCOPE.md](danmaku/SCOPE.md).

Danmaku-Texte kommen nicht in git. `reception/` ist ein früherer Pilot zu öffentlicher Meinung und bestimmt die Auswahl nicht mehr.

## Wettbewerbsunterlagen

Von [aicomp.cn](https://www.aicomp.cn/) bleiben „KI + Open Source“ aus dem Algorithmus-Wettbewerb sowie Satzung, Anmeldung und Werbematerial des gesamten Wettbewerbs erhalten.

## Beibehaltener Umfang

| Umfang | Seiten | Hinweise |
| --- | ---: | --- |
| KI + Open Source | 2 | Aufgabenregeln sowie Mitteilung, Wettbewerbsregeln, Gliederung des technischen Berichts |
| Allgemeine Unterlagen | 9 | Wettbewerbsüberblick, Satzung, Mitteilung zur achten Ausgabe, Anmeldung, Firmenüberweisung, Lehrkräfte-Registrierung, regionale Kontakte, Werbematerial |

## Aufbau

- `wenmai/`: Codebuch, Analyse, Visualisierung und Berichte
- `danmaku/`: Crawl-Skripte und Liste der populären Videos
- `data/catalog.json`: Seitenverzeichnis, Kontakte, Anhang-URLs
- `data/markdown/`: Text der Aufgabenstellung
- `data/raw/`: Roh-JSON

Die Kontakte der regionalen Organisationskomitees sind auf der offiziellen Seite Bilder; lokal liegen sie als:

- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_01.png`
- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_00-1.png`

Ein erneutes `python scrape.py` crawlt wieder alle Spuren. Dieser Katalog sollte nur den obigen Umfang behalten.
