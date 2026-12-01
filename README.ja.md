> [English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [日本語](README.ja.md) | [Português](README.pt.md) | [한국어](README.ko.md) | [العربية](README.ar.md) | [Русский](README.ru.md) | [Italiano](README.it.md)

# 文脈（Wenmai）：伝統文化の人気動画におけるコメント（弾幕）の六次元読解

2026 AIC「AI＋オープンソース」作品。伝統文化の人気動画にはコメント（弾幕）が大量に付き、六次元十七分類で人手により符号化するのは追いつきません。本リポジトリは符号表を再計算可能なパイプラインにします。規則が解釈可能な符号化を担い、文字モデルが規則でまだ捉えられない表現を補い、オフラインページが時間・記号・担い手ごとの分類を描画します。

課題資料・方針・シミュレーションは [`plan/`](plan/) にあります（旧 `aicomp-wenmai-plan` リポジトリ、本リポジトリに統合済み）。

```bash
python -m wenmai eval
python -m unittest wenmai.test_wenmai
python danmaku/test_crawl.py
```

全件収集・図の生成・GPU ファインチューニングは [wenmai/README.md](wenmai/README.md) を参照。技術報告は [wenmai/技术报告.md](wenmai/技术报告.md)。課題の読み方、作品がどの評価項目に対応するか、現在のコメント分析の完全な一覧は [wenmai/赛题解读与分析清单.md](wenmai/赛题解读与分析清单.md)。選定規則は [danmaku/SCOPE.md](danmaku/SCOPE.md)。

コメント本文は git に入れません。`reception/` は以前の民意パイロットであり、現在は選定を定義しません。

## 課題資料

[aicomp.cn](https://www.aicomp.cn/) から、アルゴリズム主題戦の「AI＋オープンソース」、および大会共通の規約・参加登録・広報資料を保持しています。

## 保持範囲

| 範囲 | ページ | 説明 |
| --- | ---: | --- |
| AI＋オープンソース | 2 | 課題規則、および通知・競技規則・技術報告の概要 |
| 共通資料 | 9 | 大会概要、競技規約、第8回開催通知、参加登録、法人振込、教員登録、地区連絡先、広報資料 |

## ディレクトリ

- `wenmai/`：符号表、分析、可視化、報告
- `danmaku/`：収集スクリプトと人気動画一覧
- `data/catalog.json`：ページ目録、連絡先、添付 URL
- `data/markdown/`：課題本文
- `data/raw/`：生 JSON

地区組織委員会の連絡先は公式サイトでは画像です。ローカルでは次のファイルです。

- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_01.png`
- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_00-1.png`

`python scrape.py` を再実行すると全トラックを再取得します。この目録は上記の範囲のみを保持すべきです。
