# 한목소리 — AI 6곳이 같은 1위를 꼽은 카테고리

**배포 주소: <https://janghoik1.github.io/JangHoIk1/hanmoksori/>** · 데이터 출처: **GenRank.com** API v2 (한국어 인덱스) · 측정 주 **2026-12-20** · 40개 카테고리 · 상위 10위 브랜드 387개

이 서비스는 **AI에게 외식·선물·여행지 같은 걸 물어보기 전에 "어느 AI에게 물어도 같은 답이 나오는지" 먼저 확인하려는 사람**이 쓰는 웹 앱입니다. 지금은 ChatGPT 계열·Claude·Gemini·네이버 AI·구글 AI 개요에 같은 질문을 하나씩 던져 보거나, 한 곳의 답만 믿고 고르는 수밖에 없습니다. 한목소리는 GenRank.com이 매주 측정한 AI 6개 서비스의 추천 데이터를 모아 **6곳 모두가 같은 1위를 꼽은 카테고리**와 **AI마다 1위가 갈린 카테고리**를 한 화면에서 보여 주고, **브랜드 역검색**으로 특정 브랜드·장소가 40개 카테고리 중 어느 AI에서 몇 위로 언급됐는지 찾아 주며, 관심 브랜드를 담아 두면 주간 순위 변동과 보고서용 요약 문장을 모아 주는 **관심 브랜드 보드**와 결과를 **CSV**로 내보내는 기능을 제공합니다.

![한목소리 홈 화면 — 요약, 이번 주 순위 변동 하이라이트, 검색·정렬·CSV·브랜드 역검색](docs/home-desktop.png)

> 이 문서는 `JangHoIk1/JangHoIk1` 저장소 `hanmoksori/` 폴더의 전용 README입니다. (저장소 루트 `README.md` 상단에서도 이 문서로 링크합니다.)

---

## 1. 누가, 언제, 왜 쓰나요 — 타깃 사용자와 사용 시나리오

### 타깃 사용자 한눈에

| 사용자 | 쓰는 순간 | 지금의 불편 | 한목소리에서 얻는 것 |
| --- | --- | --- | --- |
| **① 브랜드 마케터** (예: 생활용품 브랜드 마케팅 담당) | 캠페인·신제품 보고서에 "AI 추천에서 우리 브랜드가 어디에 뜨는지"를 넣어야 할 때 | AI 서비스마다 같은 질문을 일일이 던져 답을 옮겨 적고, 어느 AI에서 몇 위인지 비교하기 어려움. 자사·경쟁 브랜드를 매주 다시 확인해야 함 | **브랜드 역검색**: 브랜드 이름 하나로 등장 카테고리·종합 순위·AI 6곳별 언급 순위·언급 수 확인 → **관심 브랜드 보드**에 담아 두고 이번 주 순위·전주 대비 변동·요약 문장을 복사하거나 **CSV**로 내보내 보고서에 첨부 |
| **② 소상공인·자영업자** (예: 홈 서비스·미용 서비스 사업자) | 고객이 AI에게 "추천해 줘"라고 묻기 전에 우리 업종에서 AI가 누구를 1위로 꼽는지 확인하고 싶을 때 | 한 AI의 답만 보고 "요즘은 이게 대세"라고 판단하게 됨. 업종별 변동도 모름 | 업종 카테고리의 **AI 6곳별 1위 비교**(만장일치인지, 갈렸는지)와 **이번 주 순위 변동 하이라이트**·최근 4주 흐름 확인 |
| **③ AI 추천 편향을 확인하려는 소비자** (예: 여행·선물·외식을 앞둔 직장인) | "일본이 좋을까 베트남이 좋을까", "이 선물 브랜드가 AI마다 다르게 추천될까" 궁금할 때 | ChatGPT·Claude·Gemini·네이버 AI·구글 AI 개요에 같은 질문을 하나씩 물어봐야 함 | 카테고리 카드·상세에서 **6/6 만장일치**와 **갈린 카테고리**를 구분해 보고, AI별 1위와 언급 수를 한 표에서 비교 |

### 시나리오 A — 소비자: 여행지를 묻기 전에 "AI들이 같은 곳을 꼽는지" 확인

1. 배포 주소에 들어가면 첫 화면에 이번 주 요약이 바로 보입니다: **40개 카테고리 · 10개 AI 6곳 만장일치 · 30개 AI마다 1위가 갈림**.
2. 검색창에 `여행`을 입력합니다 → `여행 및 교통`(1/6 동의), `여행지 및 관광`(3/6 동의) 두 카테고리가 나옵니다.
3. `여행지 및 관광` 카드를 엽니다. 상단 판정은 **3/6** — "6곳 중 3곳이 일본을 가장 많이 언급했습니다. 1위가 2갈래로 갈렸습니다." 아래 AI 6곳 카드를 보면 **GPT-6 Luna·Claude Haiku 5.5·Google AI Overviews는 일본**, **Naver AI Briefing·Gemini 3.5 Flash-Lite·Naver AI Tab은 베트남**을 1위로 꼽았습니다. 이어서 GenRank.com 상위 10개(일본 396.72점, 베트남 331.76점…)와 최근 4주 1위 흐름(일본 1·1·1·1위)이 보입니다.
4. 반대로 `게임` 카테고리는 **만장일치 6/6 — Stardew Valley**로, AI 6곳의 1위가 모두 같습니다.
5. 카드에 떠 있는 `1/6 동의`, `2/6 동의` 같은 배지는 "어느 AI에게 물어도 같은 답인지"를 한눈에 보여 주는 신호입니다. 1위가 갈린 카테고리일수록 여러 AI의 답을 함께 비교해야 한다는 뜻입니다.

### 시나리오 B — 브랜드 마케터: 자사 브랜드가 AI 6곳에서 몇 위인지 역검색

1. 상단 메뉴 **브랜드 역검색**을 누르거나 주소 뒤에 `#/b`를 붙입니다.
2. 브랜드 이름을 입력합니다. 예: `일본`을 입력하면 **여행지 및 관광** 카테고리에서의 위치가 나옵니다.
   - 종합 **1위** (지난주와 같은자리, GenRank 점수 396.72) · AI 6곳 중 **3곳이 1위**로 언급 · 6곳의 1위는 일본 3 : 베트남 3으로 갈림
   - AI별 언급 순위(최근 4주): GPT-6 Luna **1위** 21건 / Naver AI Briefing **3위** 19건(AI 1위 베트남 24건) / Claude Haiku 5.5 **1위** 22건 / Gemini 3.5 Flash-Lite **2위** 20건(AI 1위 베트남 21건) / Google AI Overviews **1위** 21건 / Naver AI Tab **3위** 15건(AI 1위 베트남 18건)
3. `서울아산병원`을 입력하면 의료 서비스 카테고리에서 **5/6 동의, 1위**이며 GPT-6 Luna만 서울대학교병원(48건)을 1위로 꼽고 나머지 5곳은 서울아산병원(최대 167건)을 1위로 꼽았다는 점이 드러납니다.
4. 홈에서 **CSV 내보내기**를 누르면 현재 검색·정렬 결과 40개 카테고리의 합의 수·공통 1위·AI별 1위·전주 대비 변동이 CSV로 저장되고, 카테고리 상세의 **이 카테고리 CSV**는 상위 10개 브랜드 점수와 AI 6곳별 언급 수를 CSV로 저장합니다.
5. 브랜드 역검색의 `＋ 관심 브랜드`(또는 상단 `관심 브랜드` → `#/w`에서 검색해 `＋ 담기`)로 자사·경쟁 브랜드를 담으면 **관심 브랜드 보드**에 카테고리별 순위·변동·AI별 위치와 함께 `- 2026-12-20 주차 · 일본: 여행지 및 관광 종합 1위 (GenRank 396.72점, 전주와 같은 순위). AI 6곳 중 3곳이 1위로 언급(공통 1위 일본).` 같은 **보고서용 요약 문장**이 만들어집니다. `요약 문장 전체 복사`·`관심 브랜드 CSV`로 꺼내 쓸 수 있고, 목록은 **브라우저 localStorage에만** 저장되며 서버로 보내지 않습니다.

### 시나리오 C — 소상공인: 업종의 AI 1위와 이번 주 변동 파악

1. 홈 상단 **이번 주 주목할 순위 변동**에서 지난주 대비 크게 움직인 브랜드를 봅니다. 이번 주(12/13 → 12/20)에는 `웨딩 및 이벤트 서비스 · 다이렉트 결혼준비 19위 → 1위 ▲18`, `전자기기 및 가젯 · 갤럭시탭 S10 FE 27위 → 10위 ▲17`이 눈에 띕니다.
2. 검색창에 `홈 서비스`·`뷰티`·`반려동물`처럼 업종을 입력해 카테고리를 열고, AI 6곳이 각각 어떤 브랜드를 1위로 꼽았는지, 최근 4주 순위가 어떻게 움직였는지 확인합니다. 예: `홈 서비스`는 6/6 만장일치로 숨고, `뷰티 및 미용 서비스`는 0/6(6곳의 1위가 3갈래로 갈림)입니다.
3. `순위 변동 큰 순`으로 정렬하면 이번 주 변화가 큰 카테고리를 먼저 볼 수 있습니다.

---

## 2. 무엇을 보여 주나요 (기능)

- **홈 요약**: 이번 주 조사한 카테고리 수(40), AI 6곳 만장일치(10), 1위가 갈린 카테고리(30). 측정 주 `2026년 12월 20일 주차`와 `출처: GenRank.com` 표시.
- **이번 주 주목할 순위 변동**: 상위 10위 안에서 지난주(`2026-12-13`) 대비 변동이 큰 4건을 `이전 순위 → 현재 순위`와 ▲/▼로 보여 주고, 누르면 해당 카테고리로 이동합니다.
- **카테고리 검색·정렬**: 카테고리 이름·키·상위 5개 브랜드 이름으로 검색. `갈린 순`(기본) / `만장일치 순` / `순위 변동 큰 순` 정렬.
- **카테고리 카드**: 1위 브랜드, 지난주 대비 변동(▲▼/–/NEW), 6개 AI 서비스가 각각 같은 1위를 꼽았는지 점 6개로 표시.
- **카테고리 상세**:
  - AI 6곳이 **가장 많이 언급한 브랜드**와 동의 정도(예: 3/6), AI별 최근 4주 언급 수
  - 이번 주 GenRank 순위 상위 10개(점수·지난주 대비 변동), 최근 4주 1위 흐름
  - 브랜드 이름을 누르면 그 브랜드의 **역검색**으로 이동, `GenRank.com에서 전체 순위 보기` 원문 링크
- **브랜드 역검색 (차별 기능)**: 40개 카테고리 상위 10위 안에 든 **387개 브랜드**를 이름으로 찾아, 어느 카테고리·어느 AI에서 몇 위로 언급됐는지(언급 수 포함) 한눈에 보여 줍니다. 카테고리별 `AI별 몇 위`는 그 카테고리 상위 10개 브랜드 안에서 AI별 최근 4주 언급 수 내림차순 순위(공동 순위 포함)로 계산하며, 화면에 계산 기준을 적습니다.
- **관심 브랜드 보드 (차별 기능)**: 자주 보는 브랜드·경쟁 브랜드를 담아 두면(브라우저 `localStorage`, 최대 제한 없음) 각 브랜드의 이번 주 순위·전주 대비 변동·AI 6곳별 언급 순위를 모아 보여 주고, 보고서에 바로 붙일 **요약 문장**을 만들어 `요약 문장 전체 복사`·`관심 브랜드 CSV`로 내보냅니다. 이번 주 상위 10위 밖으로 밀린 관심 브랜드는 `이번 주 40개 카테고리 상위 10위 안에 없습니다`로 알려 줍니다.
- **CSV 내보내기 (차별 기능)**: 홈에서 현재 검색·정렬 결과를 카테고리 CSV로, 상세에서 상위 10개 브랜드×AI별 언급 수 CSV로, 관심 브랜드 보드에서 관심 브랜드×카테고리×AI별 순위·언급 수 CSV로 저장합니다. UTF-8 BOM을 붙여 Excel에서 한글이 깨지지 않습니다.
- **정적 스냅샷 내장**: 자바스크립트가 없거나 데이터를 불러오기 전에도 `index.html` 자체에 40개 카테고리 요약(40·10·30, 주요 카테고리, 40개 전체 표, 측정 주·출처·원본 링크)이 들어 있어 내용이 바로 보입니다. 핵심 레이아웃과 모바일(375px) 대응 CSS도 `index.html`의 `<style>`에 직접 들어 있어 외부 스타일 파일을 읽지 못하는 환경에서도 배치가 유지됩니다. 화면 동작 코드(`assets/app.js`)도 `index.html`의 `<script>`에 그대로 인라인되어 있어 **`index.html` 한 파일만 읽어도** 검색·정렬·상세·브랜드 역검색·CSV 내보내기·빈 결과/오류/느린 응답 처리 코드를 확인할 수 있습니다. 자바스크립트가 데이터를 불러오면 인터랙티브 화면으로 자연스럽게 바뀝니다.
- **빈 결과·오류·느린 응답 안내**: 검색 결과가 없을 때 검색어와 지우기 버튼, 없는 카테고리 주소, 데이터 로드 실패 시 오류 배너 + `다시 불러오기` + 내장 스냅샷 유지, 3초 이상 응답이 느릴 때 `데이터를 새로 불러오는 중입니다…` 안내(스냅샷은 계속 표시).
- 화면 곳곳에 측정 주와 `출처: GenRank.com`을 표시합니다. 순위는 **AI 추천 빈도**이며 품질·판매 순위가 아니고, GenRank 점수는 같은 카테고리·같은 주 안에서만 비교할 수 있다는 설명도 함께 적습니다.

---

## 3. 화면과 스크린샷

| 브랜드 역검색 — `일본` | 카테고리 상세 — 여행지 및 관광 (3/6) |
| --- | --- |
| ![브랜드 역검색](docs/brand-lookup.png) | ![여행지 및 관광 상세](docs/detail-places-travel.png) |

| 빈 검색 결과 안내 | 데이터 로드 실패 안내 (내장 스냅샷 유지) |
| --- | --- |
| ![빈 검색 결과](docs/empty-search.png) | ![데이터 로드 실패](docs/error-state.png) |

| 관심 브랜드 보드 — 담은 브랜드의 주간 요약·AI별 순위 | 자바스크립트 꺼짐 — HTML 내장 정적 스냅샷 |
| --- | --- |
| ![관심 브랜드 보드](docs/watchlist.png) | ![정적 스냅샷](docs/static-nojs.png) |

**모바일 375px 레이아웃** (375×812, 가로 스크롤 없음)

| 홈 | 카테고리 상세 | 브랜드 역검색 | 관심 브랜드 보드 | 빈 검색 결과 |
| --- | --- | --- | --- | --- |
| ![모바일 홈](docs/mobile-home-375.png) | ![모바일 상세](docs/mobile-detail-375.png) | ![모바일 브랜드 역검색](docs/mobile-brand-375.png) | ![모바일 관심 브랜드](docs/mobile-watch-375.png) | ![모바일 빈 검색](docs/mobile-empty-375.png) |

---

## 4. GenRank.com API 응답 ↔ 화면 수치 1:1 대조

`data/latest.json`은 `tools/sync_genrank.py`가 GenRank.com API v2에서 받은 응답을 그대로 옮긴 캐시입니다. 아래는 **2026-12-20 주차 `places-travel`(여행지 및 관광)**의 실제 API 응답과 화면 표시 값을 1:1로 맞춘 예시입니다. 날아온 원본 응답 그대로를 [docs/api-sample/](docs/api-sample/)에 함께 두었습니다(`places-travel-rankings.json`, `places-travel-matrix.json`, `places-travel-history.json`).

호출:

```sh
curl -H "Authorization: Bearer $GENRANK_API_KEY" "https://www.genrank.com/api/v2/categories/places-travel/rankings?language=ko&limit=10"
curl -H "Authorization: Bearer $GENRANK_API_KEY" "https://www.genrank.com/api/v2/categories/places-travel/matrix?language=ko&limit=10"
curl -H "Authorization: Bearer $GENRANK_API_KEY" "https://www.genrank.com/api/v2/categories/places-travel/history?language=ko&weeks=4&top=3"
```

### 4-1. `/rankings` → 카드·상세 순위표

| API 응답 필드 (`places-travel-rankings.json`) | 값 | 화면 표시 |
| --- | --- | --- |
| `week_start` / `previous_week` | `2026-12-20` / `2026-12-13` | `측정 주 2026년 12월 20일 주차`, `지난주(12/13 주차) 대비` |
| `rankings[0].name` / `.rank` | `일본` / `1` | 카드·상세 1위 `일본`, 순위 `1` |
| `rankings[0].score` | `396.7174` | `GenRank 점수 396.72` (소수 둘째 자리 반올림) |
| `rankings[0].previous_rank` | `1` | 지난주 대비 `–` |
| `rankings[1].name` / `.score` / `.previous_rank` | `베트남` / `331.761` / `2` | 2위 `베트남` · `331.76` · `–` |
| `total` | `1843` | `브랜드 1843개` (카테고리 목록의 `brands` 값과 동일) |

### 4-2. `/matrix` → AI 6곳 카드·동의 정도·브랜드 역검색 AI별 순위

`surfaces[]` 순서(가중치): GPT-6 Luna(25) · Naver AI Briefing(23) · Claude Haiku 5.5(19) · Gemini 3.5 Flash-Lite(16) · Google AI Overviews(9) · Naver AI Tab(8). `rows[].cells[].mentions`(최근 4주 window `2026-11-29`~`2026-12-20`, 표면별 trials 136):

| `/matrix` `rows` | GPT-6 Luna | Naver AI Briefing | Claude Haiku 5.5 | Gemini 3.5 Flash-Lite | Google AI Overviews | Naver AI Tab | `total.mentions` | 화면에서 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `rank 1` **일본** | **21** | 19 | **22** | 20 | **21** | 15 | 118 | GPT-6 Luna 1위 일본 21건 / Naver AI Briefing 1위 베트남 24건 / Claude 1위 일본 22건 / Gemini 1위 베트남 21건 / Google AI Overviews 1위 일본 21건 / Naver AI Tab 1위 베트남 18건 → **3/6 동의**, 1위 2갈래 |
| `rank 2` **베트남** | 11 | **24** | 22 | **21** | 21 | **18** | 117 | 위와 대비되어 베트남이 3곳의 1위 |
| `rank 3` 태국 | 9 | 20 | 19 | 13 | 15 | 16 | 92 | — (브랜드 역검색 `서울` 예시 등에 사용) |

- **동의 정도 계산**: 6개 표면 각각에서 `cells[].mentions`가 가장 큰 row(동률이면 `rank`가 앞선 row)의 `name`을 그 AI의 1위로 보고, 1위가 `일본`(종합 1위)과 같은 표면 수를 셉니다 → GPT-6 Luna·Claude Haiku 5.5·Google AI Overviews = **3/6**.
- **브랜드 역검색 `일본`의 AI별 순위 계산**: 그 카테고리 상위 10개 `rows` 안에서 표면별 `mentions` 내림차순으로 센 순위입니다(공동 순위 포함).
  - GPT-6 Luna: 21(일본) > 19(제주) > 11(베트남)… → **1위**
  - Naver AI Briefing: 24(베트남) > 20(태국) > 19(일본) → **3위** (AI 1위 베트남 24건)
  - Gemini 3.5 Flash-Lite: 21(베트남) = 21(대만) > 20(일본) = 20(몰디브) → **2위** (AI 1위 베트남 21건)
  - Naver AI Tab: 18(베트남) > 16(태국) > 15(일본) → **3위** (AI 1위 베트남 18건)
- `total.trials` 816(=136×6)과 `total.mentions` 118은 `data/latest.json`의 `matrix.rows[0].total`에 그대로 저장되고, 상세의 `최근 4주 21건 언급`·`최근 4주 22건 언급` 문구가 `cells[].mentions`와 일치합니다.

### 4-3. `/history` → 최근 4주 1위 흐름 표

| API 응답 필드 (`places-travel-history.json`) | 값 | 화면 표시 |
| --- | --- | --- |
| `weeks[].week_start` | `2026-11-29`, `2026-12-06`, `2026-12-13`, `2026-12-20` | 표 머리글 `11/29 · 12/6 · 12/13 · 12/20` |
| `entities[0].name` / `.current_rank` | `일본` / `1` | 행 `일본` |
| `points` (일본, 각 주 `rank`) | `1, 1, 1, 1` | `1위 · 1위 · 1위 · 1위` |
| `points` (베트남) / (태국) / (몰디브) | `[2,2,2,2]` / `[4,3,3,3]` / `[3,4,4,4]` | 각 행 그대로 표시 |

### 4-4. 전체 40개 카테고리 동기화 메타 (`data/latest.json`의 `meta`)

| 항목 | 값 |
| --- | --- |
| `source` / `api` / `language` | `GenRank.com` / `v2` / `ko` |
| `is_sample` | `false` (실측 데이터) |
| `generated_at` | `2026-12-21T09:36:40+09:00` |
| `week_start` / `previous_week` | `2026-12-20` / `2026-12-13` |
| `window` | `2026-11-29` ~ `2026-12-20` |
| `category_count` | `40` |
| `api_calls` / `errors` | `126` / `[]` (오류 0) |
| 합의 분포 (6곳 중 같은 1위를 꼽은 수) | 6곳 10개 · 5곳 4개 · 4곳 7개 · 3곳 4개 · 2곳 8개 · 1곳 6개 · 0곳 1개 → **만장일치 10 / 갈림 30** |

원본 캐시는 [data/latest.json](data/latest.json), 동기화 스크립트는 [tools/sync_genrank.py](tools/sync_genrank.py)이며 저장소·화면·데이터 어디에도 API 키가 없음을 접두사 검색으로 확인했습니다.

---

## 5. 빈 결과·오류·모바일·비JS 처리

| 상황 | 화면 동작 | 스크린샷 |
| --- | --- | --- |
| 카테고리 검색 결과 없음 | 입력한 검색어를 그대로 보여 주는 안내 + 검색 팁 + `검색어 지우기` 버튼(누르면 40개 카드 복원) | [docs/empty-search.png](docs/empty-search.png), [docs/mobile-empty-375.png](docs/mobile-empty-375.png) |
| 브랜드 역검색 결과 없음 | 검색어와 함께 "상위 10위 안 브랜드만 찾을 수 있습니다" 안내 + `검색어 지우기` | — (`#brand-results .empty`) |
| 관심 브랜드가 이번 주 상위 10위 밖 | 보드에 `이번 주 40개 카테고리 상위 10위 안에 없습니다` 안내와 `삭제` 버튼 | — |
| 없는 카테고리 주소(`#/c/…`) | "이 카테고리는 이번 동기화에 들어 있지 않습니다. 목록에서 다른 카테고리를 골라 주세요." + `← 목록으로` | — |
| `data/latest.json`·`sample.json` 로드 실패 | 오류 배너(`데이터를 불러오지 못했습니다…다시 불러오기`) + **HTML에 내장된 정적 스냅샷을 그대로 유지**해 데이터는 계속 보임 | [docs/error-state.png](docs/error-state.png) |
| 응답이 3초 이상 느림 | 상단에 `데이터를 새로 불러오는 중입니다. 응답이 느리면 잠시만 기다려 주세요.` 안내를 띄우고 내장 스냅샷을 계속 보여 줌(로드가 끝나면 안내 제거) | [docs/slow-response.png](docs/slow-response.png) |
| 자바스크립트 꺼짐 / 크롤러 | `index.html`에 미리 렌더된 **정적 스냅샷**(요약 40·10·30, 주요 카테고리, 40개 전체 표, 측정 주·출처·원본 링크)이 그대로 보이고 `<noscript>` 안내 표시 | [docs/static-nojs.png](docs/static-nojs.png) |
| 모바일 375px | 카드 1열, 요약 3칸, 변동 하이라이트 1열, AI별 카드 2열, 넓은 표는 가로 스크롤 컨테이너 안에서만 스크롤 → **페이지 가로 스크롤 없음**(`scrollWidth == 375`) | [docs/mobile-home-375.png](docs/mobile-home-375.png), [docs/mobile-detail-375.png](docs/mobile-detail-375.png), [docs/mobile-brand-375.png](docs/mobile-brand-375.png) |

### 실제 브라우저 자동 점검 결과

Playwright(headless Chromium)로 로컬 하위 경로 서버(`/JangHoIk1/hanmoksori/`)와 배포 URL을 실제 조작해 **79개 항목 전부 통과**했습니다.

- **JS 없음(raw HTML)**: 초기 마크업에 `데이터를 불러오는 중` 문구 없음 · 40개 카테고리 행(`<tr>` 41개=머리글+40) · `40/10/30`·`2026-12-20`·`게임`·`Stardew Valley`·`여행지 및 관광`·`GenRank.com` 포함 · `index.html` 안에 브랜드 역검색·CSV 코드(`renderBrandLookup`·`exportHomeCSV`·`exportDetailCSV`·`renderWatchlist`·`exportWatchCSV`) 포함 · API 키 접두사 0건
- **데스크톱 1440×900**: 요약 `40/10/30`, 카드 40개, 변동 하이라이트 4개, `여행` 검색 2건, 빈 검색 안내→지우기 복원, `만장일치 순` 정렬, 콘솔 오류 0
- **상세(여행지 및 관광)**: `3/6`, `GPT-6 Luna 일본 최근 4주 21건 언급 · 한목소리`, `Naver AI Briefing 베트남 24건`, 순위표 10행(`일본 396.72`), 4주 흐름 4주
- **브랜드 역검색(`일본`)**: 6개 AI 셀 — GPT-6 Luna 1위 21건(이 AI의 1위) / Naver AI Briefing 3위 19건(AI 1위 베트남 24건) / Claude Haiku 5.5 1위 22건 / Gemini 3.5 Flash-Lite 2위 20건 / Google AI Overviews 1위 21건 / Naver AI Tab 3위 15건. 딥링크 `#/b/서울아산병원`, 비공통 브랜드 `베트남`(공통 1위: 일본) 확인
- **CSV**: 홈 CSV `hanmoksori_categories_2026-12-20.csv` 41줄(머리글+40), 상세 CSV `hanmoksori_places-travel_2026-12-20.csv` 11줄(머리글+10)에 `GPT-6 Luna_mentions` 열과 일본 행 `,21,19,22,20,21,15,` 확인
- **관심 브랜드 보드**: 브랜드 역검색에서 `일본` 담기 → `localStorage`(`hanmoksori_watchlist_v1`) 저장 확인, `#/w`에서 요약 문장(`2026-12-20 주차 · 일본: 여행지 및 관광 종합 1위 … AI 6곳 중 3곳이 1위로 언급(공통 1위 일본)`) 확인, 검색으로 `서울아산병원` 추가(2개), `요약 문장 전체 복사` 피드백, `hanmoksori_watchlist_2026-12-20.csv` 3줄(머리글+2) 확인, 삭제 후 새로고침에도 1개 유지
- **오류·느린 응답·비JS·모바일**: 로드 실패 시 오류 배너+내장 스냅샷 표시, fetch를 4초 지연했을 때 3초 뒤 느린 응답 안내 표시 후 로드 완료 시 제거, 자바스크립트 꺼짐에서 요약·주요 카테고리·전체 표 표시, 375px 홈·상세·브랜드 역검색·관심 브랜드 보드·빈 검색 모두 가로 넘침 없음, 페이지 오류 0

---

## 6. GenRank.com API를 어떻게 쓰나요

브라우저는 GenRank API를 직접 호출할 수 없고(CORS 헤더 없음), API 키도 페이지에 두면 공개됩니다. 그래서 **키는 서버 쪽 동기화 스크립트에만 두고**, 스크립트가 미리 받아 저장한 응답을 정적 페이지가 읽습니다.

`tools/sync_genrank.py`가 호출하는 엔드포인트(`https://www.genrank.com/api/v2`):

| 용도 | 엔드포인트 |
| --- | --- |
| AI 서비스(표면) 목록·가중치 | `GET /models?language=ko` |
| 최신 측정 주 확인 | `GET /runs?language=ko&weeks=4` |
| 카테고리 목록·질문/브랜드 수 | `GET /categories?language=ko&limit=1000` |
| 카테고리 이번 주 순위 + 지난주 순위 | `GET /categories/{key}/rankings?language=ko&limit=10` |
| AI 서비스별 언급 수(최근 4주 window) | `GET /categories/{key}/matrix?language=ko&limit=10` |
| 최근 4주 순위 흐름 | `GET /categories/{key}/history?language=ko&weeks=4&top=3` |

- 대회 참가 키 한도(분당 30건 / 하루 1,000건 / 한 달 10,000건)를 지키도록 요청 사이에 기본 3.2초(분당 약 18건)를 쉽니다. 카테고리 1개당 3번 호출, 40개 카테고리면 약 120회 호출(약 6~7분, 이번 동기화 126회)입니다.
- 카테고리는 최상위 묶음(제품·서비스 같은 level 1)은 세부 값이 합산돼 `/matrix`가 비어 오므로 빼고, 질문·브랜드가 충분한 **하위 카테고리(level 2 이상) 40개**를 질문 수 순으로 고릅니다.
- 받은 응답은 `data/latest.json`에 캐시해 두고, 페이지는 이 파일만 읽습니다. **브랜드 역검색·변동 하이라이트·CSV는 모두 이 캐시 안의 `ranking`·`matrix`·`surfaces`·`history`로 계산**하므로 추가 API 호출이 없습니다.
- 매주 동기화를 다시 돌린 뒤 `python3 tools/build_static.py`를 실행하면 `index.html` 내장 스냅샷도 새 측정 주로 갱신됩니다.
- 429/503 응답은 `Retry-After`를 보고 기다렸다 다시 시도하고, 일부 카테고리가 실패해도 나머지로 계속 진행합니다.
- API 키는 환경변수 `GENRANK_API_KEY`로만 받으며 저장소·화면·로그 어디에도 남기지 않습니다.

---

## 7. 로컬에서 실행하기

배포 주소: <https://janghoik1.github.io/JangHoIk1/hanmoksori/> (GitHub Pages, 공개 저장소 `JangHoIk1/JangHoIk1`의 `hanmoksori/` 하위 경로)

> 저장소 안의 모든 링크·데이터 경로는 상대경로(`assets/…`, `data/…`, `docs/…`)라서 `/JangHoIk1/hanmoksori/` 하위 경로에서도 그대로 동작합니다.

별도 빌드 도구가 필요 없습니다(정적 HTML/CSS/JS + Python 표준 라이브러리).

```sh
# 1) 저장소를 받은 뒤
python3 -m http.server 8000
# 브라우저에서 http://localhost:8000 열기

# 2) 실제 데이터로 갱신 (API 키를 가진 서버에서)
GENRANK_API_KEY=... python3 tools/sync_genrank.py --limit 40 --out data/latest.json
python3 tools/build_static.py    # index.html 정적 스냅샷 + assets/app.js 인라인 갱신

# 3) API 키 없이 화면만 확인하고 싶으면
python3 tools/make_sample.py   # data/sample.json (예시 데이터, meta.is_sample=true 로 표시)
```

- `data/latest.json`이 있으면 그 파일을 읽고, 없으면 `data/sample.json`을 읽습니다. 예시 데이터를 읽을 때는 화면 위에 "예시 데이터" 안내가 뜹니다.
- `tools/build_static.py`는 `data/latest.json`을 읽어 `index.html`의 `<!-- STATIC_START -->`~`<!-- STATIC_END -->` 사이에 정적 스냅샷을 다시 렌더하고, `assets/app.js` 원본을 `<!-- SCRIPT_START -->`~`<!-- SCRIPT_END -->` 사이에 인라인합니다.

## 파일 구조

```
index.html                     단일 파일 화면: 내장 정적 스냅샷 + 핵심·모바일 CSS 인라인 + app.js 인라인(JS 없이도 데이터가 보임)
assets/app.js                  화면 렌더링·검색·정렬·상세·브랜드 역검색·관심 브랜드 보드(localStorage)·CSV 원본 (의존성 없는 바닐라 JS; build_static가 index.html에 인라인)
assets/styles.css              반응형 스타일 원본 (모바일 우선, 375px 검증; 핵심 규칙은 index.html에도 인라인)
data/latest.json               실제 동기화 결과 (GenRank API v2 캐시, 40개 카테고리)
data/sample.json               개발용 예시 데이터 (실제 값 아님, is_sample=true)
tools/sync_genrank.py          GenRank API v2 → data/latest.json 동기화 스크립트
tools/build_static.py          data/latest.json 스냅샷 렌더 + assets/app.js 인라인 → index.html 빌드
tools/make_sample.py           예시 데이터 생성
docs/                          스크린샷(데스크톱·모바일·빈 결과·오류·느린 응답·비JS·관심 브랜드)과 API 응답 샘플
docs/api-sample/               places-travel /rankings·/matrix·/history 실제 응답 원본
```

## AI 코딩 도구 사용 명시

- 사용 도구: **Claude (Anthropic)** — AI 코딩 도구.
- 사용 범위: HTML/CSS/JS 화면 코드, Python 동기화·정적 스냅샷 스크립트, README·안내 문구의 초안 작성과 검수. 코드 구조 결정, 실제 데이터 동기화·배포·동작 확인은 참가자가 직접 수행했습니다.
- GenRank API 응답의 문구·브랜드명 등 자료 자체를 AI가 생성한 것은 아닙니다.

## 출처 및 라이선스

- 데이터: [GenRank.com](https://www.genrank.com) — 화면에 `출처: GenRank.com` 표기. 측정 주 2026-12-20.
- 코드: MIT License (`LICENSE` 참고).
- 이 작품은 GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작입니다.
