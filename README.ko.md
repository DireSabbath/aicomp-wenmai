> [English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [日本語](README.ja.md) | [Português](README.pt.md) | [한국어](README.ko.md) | [العربية](README.ar.md) | [Русский](README.ru.md) | [Italiano](README.it.md)

# 원맥(Wenmai): 전통문화 인기 영상의 탄막을 읽는 여섯 차원

2026 AIC 「AI+오픈소스」 출품작. 전통문화 인기 영상에는 탄막이 너무 많아 여섯 차원 열일곱 범주로 사람이 직접 코딩할 수 없습니다. 이 저장소는 코드북을 재계산 가능한 흐름으로 만듭니다. 규칙이 해석 가능한 코딩을 맡고, 문자 모델이 규칙으로 아직 잡지 못하는 표현을 보완하며, 오프라인 페이지가 시간·기호·매체별 묶음을 그려 냅니다.

과제 자료와 방안, 시뮬레이션은 [`plan/`](plan/)에 있습니다(기존 `aicomp-wenmai-plan` 저장소, 이미 통합됨).

```bash
python -m wenmai eval
python -m unittest wenmai.test_wenmai
python danmaku/test_crawl.py
```

전체 수집, 그림 생성, GPU 파인튜닝은 [wenmai/README.md](wenmai/README.md)를 보세요. 기술 보고서는 [wenmai/技术报告.md](wenmai/技术报告.md)에 있습니다. 과제를 어떻게 읽는지, 작품이 어느 평가 항목에 대응하는지, 현재 탄막 분석의 전체 목록은 [wenmai/赛题解读与分析清单.md](wenmai/赛题解读与分析清单.md)에 있습니다. 선정 규칙은 [danmaku/SCOPE.md](danmaku/SCOPE.md)에 있습니다.

탄막 본문은 git에 넣지 않습니다. `reception/`은 이전의 여론 시험이며 더 이상 선정을 정의하지 않습니다.

## 과제 자료

[aicomp.cn](https://www.aicomp.cn/)에서 알고리즘 주제전의 「AI+오픈소스」와, 대회 전체가 공유하는 규약·참가 신청·홍보 자료를 보관합니다.

## 보관 범위

| 범위 | 페이지 | 설명 |
| --- | ---: | --- |
| AI+오픈소스 | 2 | 과제 규칙, 그리고 공지·경기 규칙·기술 보고서 개요 |
| 공통 자료 | 9 | 대회 개요, 경기 규약, 제8회 개최 공지, 참가 신청, 법인 이체, 교사 등록, 지역 연락처, 홍보 자료 |

## 디렉터리

- `wenmai/`: 코드북, 분석, 시각화, 보고서
- `danmaku/`: 수집 스크립트와 인기 영상 목록
- `data/catalog.json`: 페이지 목록, 연락처, 첨부 URL
- `data/markdown/`: 과제 본문
- `data/raw/`: 원본 JSON

지역 조직위원회 연락처는 공식 사이트에서 이미지이며, 로컬 파일은 다음과 같습니다.

- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_01.png`
- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_00-1.png`

`python scrape.py`를 다시 실행하면 모든 트랙을 다시 수집합니다. 이 목록은 위 범위만 유지해야 합니다.
