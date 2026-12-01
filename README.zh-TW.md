> [English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [日本語](README.ja.md) | [Português](README.pt.md) | [한국어](README.ko.md) | [العربية](README.ar.md) | [Русский](README.ru.md) | [Italiano](README.it.md)

# 文脈：傳統文化熱門視頻的彈幕六維讀法

2026 AIC「AI+開源」作品。熱門傳統文化視頻下的彈幕很多，人工按六維十七類來編碼看不過來。這個倉庫把碼表做成可複算的流程：規則負責可解釋的編碼，字元模型對照規則還蓋不住的說法，離線頁面把時間、符號和載體分組畫出來。

賽題資料、方案與模擬放在 [`plan/`](plan/)（原 `aicomp-wenmai-plan` 倉庫，已合併進來）。

```bash
python -m wenmai eval
python -m unittest wenmai.test_wenmai
python danmaku/test_crawl.py
```

拉全量、出圖和 GPU 微調見 [wenmai/README.md](wenmai/README.md)。技術報告在 [wenmai/技术报告.md](wenmai/技术报告.md)。賽題怎麼讀、作品對上哪一項評分、當前彈幕分析的完整清單在 [wenmai/赛题解读与分析清单.md](wenmai/赛题解读与分析清单.md)。選材規則在 [danmaku/SCOPE.md](danmaku/SCOPE.md)。

彈幕正文不進 git。`reception/` 是更早的民聲試點，不再定義選材。

## 賽題資料

從 [aicomp.cn](https://www.aicomp.cn/) 保留算法主題賽中的 AI+開源，以及全大賽共用的章程、報名和宣傳資料。

## 保留範圍

| 範圍 | 頁面 | 說明 |
| --- | ---: | --- |
| AI+開源 | 2 | 賽題規則，以及通知、競賽規則、技術報告大綱 |
| 通用資料 | 9 | 大賽概況、競賽章程、第八屆辦賽通知、報名、對公轉帳、教師註冊、賽區聯絡方式、宣傳資料 |

## 目錄

- `wenmai/`：碼表、分析、視覺化和報告
- `danmaku/`：爬取腳本和熱門視頻清單
- `data/catalog.json`：頁面目錄、聯絡方式、附件 URL
- `data/markdown/`：賽題正文
- `data/raw/`：原始 JSON

賽區組委會聯絡方式在官網是圖片，本地檔案為：

- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_01.png`
- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_00-1.png`

重新執行 `python scrape.py` 會再次抓取全部賽道。當前這份目錄只應保留上述範圍。
