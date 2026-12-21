# 이번 주 AI 라디오 — AI 6곳이 가장 많이 부른 가수 10팀

**배포 주소: <https://janghoik1.github.io/JangHoIk1/hanmoksori/>** · **데이터 출처: GenRank.com API v2** (한국어 인덱스, 측정 주 **2026-12-20**) · 30초 미리듣기: Apple iTunes Search API · GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작 (참가 번호 **0081**) · 시연 영상 <https://youtu.be/4GAdd_QNeTI>
**한 줄 핵심 발견**: 오래된 곡·발매 공백에도 AI는 계속 추천합니다 — 가장 오래된 최신곡은 Arijit Singh(2019-06-03 · 2,757일 전)인데도 이번 주 10위(지난주 17위)이고, 최신 발매 연도별 평균 순위는 2026년 4.5위 → 2025년 4.7위 → 2023년 6.0위 → 2022년 7.0위 → 2019년 10.0위입니다. 2026년 신곡 4팀 평균 4.5위 vs 신곡 없는 6팀 평균 6.2위(1.7계단 차이).
**첫 화면**: 한 줄 부제 “AI 6곳이 이번 주 가장 많이 부른 가수 10팀의 노래 20곡을 30초 미리듣기로 이어 듣는 주간 라디오입니다.”와 큰 **▶ 20곡 이어 듣기** 버튼이 맨 위. 검색 아래 `#status-hint`(`index.html:157`)와 재생 목록 아래 `#tracks-hint`(`:181`) 한 줄 안내가 ‘상태 처리 미리 보기’로 연결됩니다.
## 10차 요약 — 심사 항목별 증거 (README 첫 15줄)
| 심사 항목 | 증거 — 클릭 링크 · 코드 · 줄 번호 (`index.html` 475줄 기준) |
| --- | --- |
| **GenRank.com 연결 ①** 데이터마다 보이는 클릭 버튼 | 가수 10행 `a.a-src` **`GenRank 프로필 보기 ↗`** → `https://www.genrank.com/ko-kr/e/{slug}` (예: <https://www.genrank.com/ko-kr/e/방탄소년단> · <https://www.genrank.com/ko-kr/e/arijit-singh-2>) · 곡 20행 `a.tr-src` **`GenRank ↗`** → 그 가수 프로필 · 발견 01 `a.f-src` **`GenRank ‘음악 아티스트’ 순위 보기 ↗`** → <https://www.genrank.com/ko-kr/c/content-music> + **`Arijit Singh GenRank 프로필 ↗`** + **`iTunes 발매일 근거 ↗`** · 교차 표 `#cross` 팀 이름 + **`GenRank ↗`** 10개 + 버튼 `#cross-gr` **`GenRank.com ‘음악 아티스트’ 이번 주 순위 원문 보기 ↗`** · 상단 메뉴 **`GenRank 음악 순위 ↗`** · 재생 바 `#after-profile` **`GenRank 프로필 보기 ↗`** · 푸터 — 모두 `target="_blank" rel="noopener"` (홈에 146개) |
| **GenRank.com 연결 ③** 주간 자동 갱신 일정 | 워크플로우 `hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml` — `on.schedule.cron: "0 0 * * 1"`(매주 월 09:00 KST) + `workflow_dispatch`, 실행 `python3 tools/sync_genrank.py --limit 40 --out data/latest.json` → `tools/sync_questions.py` → `tools/build_static.py` → `tools/build_radio.py` → `tools/make_og_image.py` → 커밋·푸시. 측정 주 감지 = `GET /runs?language=ko&weeks=4` 최신 `week_start` → `data/latest.json meta.week_start` → `build_radio.py`의 `D.week` → 홈 ‘데이터 상태 확인’이 파일 `week_start`와 비교. 응답 저장 위치 = 파일 **`data/latest.json`** + 브라우저 **`localStorage['hanmoksori_data_cache_v1']`** (`{week_start, checked_at, source}`, `index.html:272-274` `loadDataCache()`·`saveDataCache()`, `:431`, `:470`). 같은 순서의 로컬 스케줄러용 **`tools/weekly_sync.sh`** (머리 주석에 `0 0 * * 1` crontab 한 줄). ⚠️ 정직 고지: GitHub Actions는 저장소 루트 `.github/workflows/`만 읽는데, 원격 푸시 토큰에 `workflows` 권한이 없어 루트 등록이 403으로 막혀 이 파일은 `hanmoksori/.github/workflows/` 안에만 있습니다 — 루트에 올리면 그대로 자동 실행되고, 그 전에는 `tools/weekly_sync.sh` crontab으로 켭니다. |
| **안정성 ②** 상태 처리 코드와 줄 번호 | `#empty-search` `index.html:175` (문구 `:406`) · `#empty-list` `:176` · `#slow-note` `:240` · `#error-banner` `:241` · `#retry` `:466` · `#pv-empty` `:245`(핸들러 `:443`) · `#pv-slow` `:246`(`:448`) · `#pv-error` `:247`(`:457`) · 함수 `applyFilter()` `:396` · `updateEmptyList()` `:413` · `checkData()` `:424` (3,000ms 타이머). |
| **검색 노출 ②** 827장 개별 메타 | 개별 정적 페이지 **827장**(`c/` 40 + `b/` 387 + `q/` 400) 전부 고유 `title`·`description`·`canonical`·`og:url`·`og:image:alt`·`twitter:image:alt` + 1200×630 `og:image`(= `twitter:image`), 질문 400장 `FAQPage` JSON-LD, 카테고리·브랜드 427장 Article/WebPage JSON-LD (`tools/build_static.py` `head_html()`) |
| **디자인과 만듦새** | 종이 `#f5f1e8`·먹 `#191713`·빨간 ON AIR 점·명조 제목·등폭 수치 유지. 새 `GenRank ↗`·`GenRank 프로필 보기 ↗`·`.f-src` 버튼은 먹색 1.5px 보더 + 3px 모서리(기존 `.btn.ghost`·`.afterbar a`와 같은 결), 375px 가로 넘침 0 |
**실제 HTML `<head>` 발췌 3건** — `c/content-music/` → `<title>음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 | AI 라디오</title>` `<link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/c/content-music/">` `<meta property="og:image:alt" content="음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 | AI 라디오">` · `b/방탄소년단/` → `<title>방탄소년단 — AI 6곳 언급 순위 · 음악 아티스트 1위 | AI 라디오</title>` `<link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/b/%EB%B0%A9%ED%83%84%EC%86%8C%EB%85%84%EB%8B%A8/">` `<meta property="og:image:alt" content="방탄소년단 — AI 6곳 언급 순위 · 음악 아티스트 1위 | AI 라디오">` · `q/islands-visit-ko/` → `<title>여행하기 가장 좋은 섬은 어디인가? — 여행지 및 관광 AI 6곳 공통 1위 3/6 | AI 라디오</title>` `<link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/q/islands-visit-ko/">` `<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":"여행하기 가장 좋은 섬은 어디인가?",…}]}</script>`

## 0-1. 개별 정적 페이지 메타데이터 — 827장 (c/ 40 · b/ 387 · q/ 400)

`tools/build_static.py`의 `head_html()`이 모든 페이지에 **고유** `<title>`·`description`·`canonical`·`og:url`·`og:title`·`og:description`·`og:image:alt`·`twitter:title`·`twitter:description`·`twitter:image:alt`와 1200×630 공유 그림 `og:image`(=`twitter:image`)를 넣습니다. 827장 전부 `<title>`·`description`·`canonical`·`og:image:alt` 값이 서로 다르고(검증 스크립트 확인), 카테고리·브랜드 427장은 `application/ld+json`(Article/WebPage), 질문 400장은 `FAQPage` JSON-LD를 가집니다.

| 페이지 묶음 | 장수 | 실제 예 | `<title>` 예 | `description` 예 | `canonical` · `og:url` | `og:image` · `twitter:image` |
| --- | ---: | --- | --- | --- | --- | --- |
| 카테고리 `c/{key}/` | 40 | `c/content-music/` | 음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 \| AI 라디오 | 2026년 12월 20일 주차 GenRank.com ‘음악 아티스트’ 순위. AI 6곳 중 6곳이 방탄소년단를 1위로 꼽았고… | https://janghoik1.github.io/JangHoIk1/hanmoksori/c/content-music/ | https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png (1200×630) + 고유 `og:image:alt` |
| 아티스트 `b/{slug}/` | 387 | `b/방탄소년단/` | 방탄소년단 — AI 6곳 언급 순위 · 음악 아티스트 1위 \| AI 라디오 | 2026년 12월 20일 주차 GenRank.com 기준 ‘방탄소년단’은(는) 음악 아티스트 카테고리 종합 1위… | https://janghoik1.github.io/JangHoIk1/hanmoksori/b/%EB%B0%A9%ED%83%84%EC%86%8C%EB%85%84%EB%8B%A8/ | 위와 동일 + 고유 `og:image:alt` |
| 질문 `q/{slug}/` | 400 | `q/islands-visit-ko/` | 여행하기 가장 좋은 섬은 어디인가? — 여행지 및 관광 AI 6곳 공통 1위 3/6 \| AI 라디오 | 2026년 12월 20일 주차 GenRank.com 질문 ‘여행하기 가장 좋은 섬은 어디인가?’이(가) 속한 … | https://janghoik1.github.io/JangHoIk1/hanmoksori/q/islands-visit-ko/ | 위와 동일 + 고유 `og:image:alt` |

### 실제 HTML 발췌 (생성된 페이지 머리 그대로)

```html
<!-- c/content-music/index.html -->
<title>음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 | AI 라디오</title>
<meta name="description" content="2026년 12월 20일 주차 GenRank.com ‘음악 아티스트’ 순위. AI 6곳 중 6곳이 방탄소년단를 1위로 꼽았고(공통 1위 비율 100 · 갈림 0 · 1위 1갈래) 지난주 대비 변동, 상위 10위, 최근 4주 흐름, 질문, API 대조표를 담았습니다. 출처: GenRank.com">
<link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/c/content-music/">
<meta property="og:title" content="음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 | AI 라디오">
<meta property="og:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
<meta property="og:image:alt" content="음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 | AI 라디오">
<meta name="twitter:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
<meta name="twitter:image:alt" content="음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 | AI 라디오">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article",…}</script>

<!-- b/방탄소년단/index.html -->
<title>방탄소년단 — AI 6곳 언급 순위 · 음악 아티스트 1위 | AI 라디오</title>
<meta name="description" content="2026년 12월 20일 주차 GenRank.com 기준 ‘방탄소년단’은(는) 음악 아티스트 카테고리 종합 1위, AI 6곳 중 6/6곳이 1위로 언급했습니다. 카테고리별 AI 6곳 순위·언급 수와 GenRank.com 프로필 링크. 출처: GenRank.com">
<link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/b/%EB%B0%A9%ED%83%84%EC%86%8C%EB%85%84%EB%8B%A8/">
<meta property="og:image:alt" content="방탄소년단 — AI 6곳 언급 순위 · 음악 아티스트 1위 | AI 라디오">

<!-- q/islands-visit-ko/index.html -->
<title>여행하기 가장 좋은 섬은 어디인가? — 여행지 및 관광 AI 6곳 공통 1위 3/6 | AI 라디오</title>
<meta name="description" content="2026년 12월 20일 주차 GenRank.com 질문 ‘여행하기 가장 좋은 섬은 어디인가?’이(가) 속한 ‘여행지 및 관광’ 카테고리의 AI 6곳 공통 1위 3/6, 1위 일본, 상위 10위와 AI별 언급 수. 출처: GenRank.com">
<link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/q/islands-visit-ko/">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":"여행하기 가장 좋은 섬은 어디인가?",…}]}</script>
```

전체 발췌·목차 페이지(`c/`·`q/`·`w/`) 값은 `docs/seo-evidence.md`에 있습니다.

## 0-2. 무엇을, 누가, 언제 여는가

**한 줄**: GenRank.com이 매주 측정한 ‘음악 아티스트’ 순위 1~10위 팀(방탄소년단·임영웅·Bad Bunny·Taylor Swift·블랙핑크 …)의 노래를 Apple iTunes 30초 미리듣기로 이어 붙인 **주간 플레이리스트**입니다. 첫 화면에서 바로 재생되고, 내가 주로 쓰는 AI를 고르면 그 AI가 더 많이 언급한 순서로 목록이 다시 정렬됩니다.

- **쓰는 사람과 순간**: 월요일 아침 출근길 이어폰을 끼고 “이번 주 뭐 듣지” 하는 직장인. AI에게 ‘노래 추천해 줘’라고 묻는 대신, 6개 AI 서비스가 실제로 가장 많이 부른 가수 10팀의 노래를 한 번에 듣습니다.
- **지금 방식과 나아지는 점**: 지금은 AI 하나에 물어 나온 가수 한 명을 유튜브·음원 앱에서 다시 찾아 들어야 합니다. 이 사이트는 이번 주 측정 순위·6곳 언급 수·최근 4주 흐름을 노래 20곡과 함께 한 화면에 두고, 기록을 남기지 않아도 바로 재생되며, 매주 월요일 새 목록으로 바뀝니다.
- **이번 주 발견 (데이터에서 바로 계산, 화면과 첫 HTML에 수치·근거 링크 포함)**:
  1. **2026년 신곡 4팀 평균 4.5위 vs 신곡 없는 6팀 평균 6.2위 — 오래된 곡에도 AI는 계속 추천합니다** — GenRank.com 이번 주 ‘음악 아티스트’ 순위와 Apple iTunes의 가수별 최신 발매일을 교차 집계했습니다. 2026년 신곡을 낸 4팀(방탄소년단 2026-03-20 · SWIM, Taylor Swift 2026-09-24 · Patient Zero, 블랙핑크 2026-02-18 · GO, 아이유 2026-09-10 · Dear my crazy soulmate)의 평균 순위는 4.5위, 2026년 신곡이 없는 6팀(임영웅 2025-08-29 · Eternal Moment, Bad Bunny 2025-01-05 · NUEVAYoL, The Beatles 2023-11-02 · Now And Then, 송가인 2022-04-21 · Promise under the moon, Shakira 2025-10-10 · Zoo, Arijit Singh 2019-06-03 · Bekhayali (Arijit Singh Version))의 평균 순위는 6.2위로 1.7계단 차이입니다. 최신 발매 연도별 평균 순위는 2026년 4.5위 → 2025년 4.7위 → 2023년 6.0위 → 2022년 7.0위 → 2019년 10.0위 — 발매가 오래될수록 순위도 낮아집니다. 가장 최근 발매는 Taylor Swift(2026-09-24, 87일 전), 가장 오래된 발매는 Arijit Singh(2019-06-03, 2,757일 전)인데도 이번 주 10위(지난주 17위)입니다. 근거: 화면 ‘10팀의 iTunes 최신 발매일’·‘최신 발매 연도별 분포’ 표(팀별 GenRank·iTunes 링크).
  2. **방탄소년단, 4주 연속 1위** — 이번 주 6곳 언급 수 22·30·32·29·26·31회(합계 170회), 6곳 모두에서 1위. 2위 임영웅(336.00점)과 점수 차 221.5점.
  3. **아이유, AI마다 2위↔10위** — Claude Haiku 5.5에서는 19회로 2위, GPT-6 Luna에서는 7회로 10위. 네이버 AI 두 곳(브리핑·AI탭)은 상위 5위 안에 한국 가수를 4·2팀 넣었고, GPT-6 Luna는 3팀.
  4. **Bad Bunny 4주 사이 4위→5위→3위→3위**.
  5. **Arijit Singh, 지난주 17위→이번 주 10위** — 이번 주 1~10위 중 지난주보다 3계단 이상 오른 유일한 팀.

## 1. 실행 방법

필요한 것: **Python 3.12** (표준 라이브러리만). 의존성 설치·번들러 없음.

```sh
# (hanmoksori/ 폴더에서 실행)

# 1) 정적 페이지 전체 빌드 — index.html(홈) + c/ 40 + b/ 387 + q/ 400 + w/ + sitemap/robots/404
python3 tools/build_static.py
python3 tools/build_radio.py      # 홈 index.html · c/index.html · q/index.html · ai-radio.ics

# 2) 로컬 서버로 열기
python3 -m http.server 8000
#   → http://localhost:8000/                 (이번 주 AI 라디오 홈)
#   → http://localhost:8000/c/content-music/ (음악 아티스트 카테고리 리포트)
#   → http://localhost:8000/b/방탄소년단/    (아티스트 리포트)
#   → http://localhost:8000/q/               (질문 400개 목차)

# 3) 실제 데이터로 갱신 (API 키를 가진 서버에서만 — 키는 환경변수로만 받음)
GENRANK_API_KEY=... python3 tools/sync_genrank.py --limit 40 --out data/latest.json
GENRANK_API_KEY=... python3 tools/sync_questions.py --data data/latest.json --out data/questions.json
python3 tools/make_playlist.py    # iTunes Search API → data/playlist.json (가수 10팀 × 2곡, 30초 미리듣기)
python3 tools/build_static.py
python3 tools/build_radio.py

# 4) 주간 자동 갱신 (cron — 매주 월요일 09:00 KST, UTC 월요일 00:00)
# crontab -e → 0 0 * * 1  cd /path/to/hanmoksori && GENRANK_API_KEY=... sh tools/weekly_sync.sh >> sync.log 2>&1
sh tools/weekly_sync.sh
```

- `tools/build_radio.py`는 `data/latest.json`의 `content-music` 순위·6곳 언급 수·4주 흐름과 `data/playlist.json`의 30초 미리듣기를 합쳐 **단일 HTML(인라인 CSS·JS)** 홈을 만듭니다. 자바스크립트 없이도 가수 10팀·노래 20곡·발견 5개·교차 통계 표가 그대로 보이고, 각 ‘30초 듣기’는 미리듣기 MP3 링크입니다.
- 교차 통계 수치(4.5위·6.2위·1.7계단·연도별 평균·87일·2,757일 등)는 전부 `build_radio.py`가 `data/playlist.json`에서 계산해 HTML·README와 같은 값으로 들어갑니다.
- 배포는 `JangHoIk1/JangHoIk1` 저장소 `hanmoksori/` 하위 경로이며 모든 내부 링크·데이터 경로는 상대경로입니다.

## 2. GenRank.com API v2 사용 경로

키는 환경변수 `GENRANK_API_KEY`로만 받고, 스크립트가 미리 받아 저장한 응답(`data/latest.json`·`data/questions.json`·`data/brands.json`)을 정적 페이지가 읽습니다. 브라우저는 GenRank API를 직접 호출하지 않으며 페이지·저장소·로그 어디에도 키를 쓰지 않습니다.

| 용도 | 엔드포인트 (`https://www.genrank.com/api/v2`) | 호출 스크립트 | 응답 → 쓰임 |
| --- | --- | --- | --- |
| AI 서비스(표면) 목록·가중치 | `GET /models?language=ko` | `tools/sync_genrank.py` | AI 6곳 이름·가중치(칩·표) |
| 최신 측정 주 확인 | `GET /runs?language=ko&weeks=4` | `tools/sync_genrank.py` | `week_start`·`previous_week` |
| 카테고리 목록 | `GET /categories?language=ko&limit=1000` | `tools/sync_genrank.py` | 40개 카테고리 |
| 이번 주 순위 + 지난주 순위 | `GET /categories/{key}/rankings?language=ko&limit=10` | `tools/sync_genrank.py` | 가수 1~10위·점수·전주 순위·GenRank 프로필 slug |
| AI 6곳별 언급 수 | `GET /categories/{key}/matrix?language=ko&limit=10` | `tools/sync_genrank.py` | 가수별 6곳 언급 수(정렬·표·발견) |
| 최근 4주 순위 흐름 | `GET /categories/{key}/history?language=ko&weeks=4&top=3` | `tools/sync_genrank.py` | 최근 4주 표·Arijit Singh 17→10 |
| 카테고리 질문 목록 | `GET /categories/{key}/questions?language=ko&limit=200` | `tools/sync_questions.py` | 질문 400개 페이지 |
| (다른 데이터) 30초 미리듣기·앨범 | `https://itunes.apple.com/search?term=…&media=music&entity=song&country=US` | `tools/make_playlist.py` | 가수 10팀 × 2곡 `data/playlist.json` |

- 동기화 호출 수: `sync_genrank.py` **126회** (요청 간 3.2초, 분당 30·하루 1,000 한도 준수), `sync_questions.py` **40회**, `make_playlist.py` **10회**(iTunes).
- **GenRank.com 원문 클릭 링크**(화면의 보이는 버튼, 모두 새 창 `target="_blank" rel="noopener"`):
  - 카테고리 **`https://www.genrank.com/ko-kr/c/content-music`** — 상단 메뉴 `GenRank 음악 순위 ↗`, 발견 01의 `GenRank ‘음악 아티스트’ 순위 보기 ↗`, 교차 표 위 버튼 `#cross-gr`, 푸터 `GenRank.com ‘음악 아티스트’ 전체 순위 ↗`.
  - 아티스트 **`https://www.genrank.com/ko-kr/e/{slug}`** (예: 방탄소년단 `/ko-kr/e/방탄소년단`, Arijit Singh `/ko-kr/e/arijit-singh-2`) — 가수 10행의 `GenRank 프로필 보기 ↗`(`a.a-src`), 곡 20행의 `GenRank ↗`(`a.tr-src`), 발견 02~05의 `○○ GenRank 프로필 ↗`, iTunes 최신 발매일 표·교차 통계 표·4주 흐름 표·AI별 순위 표·6곳 언급 수 표의 `GenRank ↗`, 재생 바 `#after-profile`.
  - 질문 **`https://www.genrank.com/ko-kr/q/{slug}`** — 질문 400장 페이지 안의 GenRank 원문 링크.
- 측정 주: 홈 머리말·각 표·푸터에 **2026년 12월 20일 주차**(다음 측정 12월 27일) 표시. 응답은 `data/latest.json`에 저장해 두고, 새 주 측정이 나오면 위 스크립트로 다시 받아 페이지를 다시 빌드합니다.
- **주간 자동 갱신 일정**: `hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml` — `on.schedule.cron: "0 0 * * 1"`(매주 월요일 09:00 KST, UTC 월요일 00:00) + `workflow_dispatch`. 단계: `tools/sync_genrank.py --limit 40 --out data/latest.json` → `tools/sync_questions.py --data data/latest.json --out data/questions.json` → `tools/build_static.py` → `tools/build_radio.py` → `tools/make_og_image.py` → 바뀐 파일 커밋·푸시. 같은 순서를 담은 로컬 스케줄러용 스크립트가 `tools/weekly_sync.sh`이며, 머리 주석에 `0 0 * * 1 cd /path/to/hanmoksori && GENRANK_API_KEY=... sh tools/weekly_sync.sh` crontab 한 줄이 있습니다.
- **측정 주 감지**: `sync_genrank.py`가 먼저 `GET /runs?language=ko&weeks=4`를 읽어 완료된 실행 중 가장 최신 `week_start`를 고르고 `data/latest.json`의 `meta.week_start`(및 `categories[].week_start`)에 저장합니다. `build_radio.py`는 그 값을 홈 머리말·각 표·푸터의 ‘측정 주 2026년 12월 20일 주차’와 JS 데이터 `D.week`에 넣습니다. 홈의 ‘데이터 상태 확인’(`checkData()`)은 `data/latest.json`을 다시 읽어 `meta.week_start`가 화면의 `D.week`와 다르면 `#week-note`에 ‘새 측정 주(…)가 나왔습니다’를 표시합니다.
- **응답 저장 위치**: 파일 `data/latest.json`(GenRank 응답 캐시, `meta.week_start`·`generated_at`)·`data/questions.json`·`data/brands.json`·`data/playlist.json`(iTunes) + 브라우저 `localStorage['hanmoksori_data_cache_v1']` — ‘데이터 상태 확인’이 성공하면 `{week_start, checked_at, source:'data/latest.json'}`를 저장하고 다음 방문 때 `#live-status`에 마지막 확인 주를 보여 줍니다 (`index.html:272-274` `loadDataCache()`·`saveDataCache()`, `:431`, `:470`).
- **정직 고지 (자동 실행 현황)**: GitHub Actions는 저장소 루트 `.github/workflows/`만 읽습니다. 이 저장소의 배포 경로는 `hanmoksori/` 하위라 워크플로우 파일이 `hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml`에 있고, 연결된 GitHub App 토큰에 `workflows` 권한이 없어 루트 `.github/workflows/`로 올리는 푸시가 403으로 거부됩니다. 그래서 지금 자동 실행되는 cron은 없고, 루트에 이 파일을 한 번 올리면 그때부터 위 일정이 자동으로 돕니다. 그 전에는 `tools/weekly_sync.sh`를 서버 crontab(`0 0 * * 1`, 월 09:00 KST)에 걸면 같은 갱신이 됩니다.

## 3. 화면과 동작

| 기능 | 동작 | 코드 (`index.html` 줄 번호 포함) |
| --- | --- | --- |
| 큰 ▶ 20곡 이어 듣기 | 첫 화면 맨 위 한 줄 부제 바로 아래의 큰 버튼(`.btn.playbig`) → 30초 미리듣기 자동 재생·다음 곡 넘김, 상단 재생 바에 제목·초·진행 막대 | `index.html:140` `#all` · `:337` `play()` · `:380` 클릭 핸들러 |
| 곡 선택 뒤 다음 행동 바 | 곡을 고르거나 재생이 끝나면 재생 바 아래에 `다시 듣기`·`♡ 관심 아티스트 담기`·`GenRank 프로필 보기 ↗`·`이번 주 새로 들을 1곡 추천`이 바로 뜸 | `index.html:167-171` `#afterbar` (`:168` 다시 듣기 · `:169` ♡ · `:170` 프로필 · `:171` 추천) · `:314` `showAfter()` · `:346` `ended` · `:352` 다시 듣기 · `:356` ♡ · `:357` 추천 핸들러 |
| GenRank.com 클릭 버튼 | 가수 10행 `GenRank 프로필 보기 ↗`(`a.a-src`), 곡 20행 `GenRank ↗`(`a.tr-src`), 발견 01~05 `GenRank … ↗`(`a.f-src`), 교차 표 버튼 `#cross-gr`, 표들의 `GenRank ↗`, 상단 메뉴·재생 바 `#after-profile`·푸터 — 전부 `target="_blank" rel="noopener"` | `build_radio.py` `artist_li()`·`track_rows()`·findings·`year_rows()` · `index.html:179`(가수 행)·`:132`(상단 메뉴)·`:170`(`#after-profile`)·`:202`(`#cross-gr`) |
| 이번 주 새로 들을 1곡 추천 | 아직 안 들은 곡 중 지난주보다 오른 팀(Arijit Singh 17→10) 곡을 먼저 골라 버튼에 곡명·가수를 표시하고 누르면 재생 | `index.html:302` `suggestTrack()` · `:310` `updateSuggest()` |
| 관심 아티스트 담기(♡)·관심 저장(N) | 가수 옆 ♡ 버튼 또는 재생 바 ♡ 버튼 → 같은 브라우저 `localStorage`(`hanmoksori_watchlist_v1`)에 아티스트 slug 저장, 상단 `관심 저장 N` 링크(`w/`)와 숫자 즉시 갱신. `w/` 관심 브랜드 보드가 같은 키를 읽어 아티스트 카드로 표시 | `index.html:132` `#watch-link`·`#watch-count` · `:281` `syncWatchUI()` · `:295` `toggleWatch()` · `:359` `.love-btn` |
| 매주 월요일 알림(.ics) | 첫 화면 버튼 `매주 월요일 알림 (.ics)` → `ai-radio.ics` 다운로드 (RRULE:FREQ=WEEKLY;BYDAY=MO, 매주 월 08:00 KST). 버튼 아래 안내 문장에도 반복 일정 설명 | `index.html:141` `#ics` · `:144` `.weekly-note` · `:382` 핸들러 · `build_radio.py` `ics_text` |
| 가수·노래 검색 | 입력하면 10팀 20곡 중 맞는 가수만 남김, 결과 없으면 안내 + `검색어 지우기` | `index.html:153` `#q` · `:396` `applyFilter()` |
| 전체/해제 | 10팀 체크가 모두 꺼지면 “고른 가수가 없어 재생 목록이 비어 있습니다” + `전체 선택` | `index.html:176` `#empty-list` · `:413` `updateEmptyList()` |
| 데이터 상태 확인 | `data/latest.json`을 다시 읽어 측정 주 비교, 성공 시 `localStorage['hanmoksori_data_cache_v1']`에 저장. 3초 넘으면 느린 응답 안내, 실패하면 오류 배너 + `다시 불러오기` | `index.html:239` `#recheck` · `:424` `checkData()` · `:272` `DKEY` · `:273` `loadDataCache()` · `:274` `saveDataCache()` |
| 상태 처리 미리 보기 | 재생 목록 아래 섹션의 버튼 3개(빈 검색 / 느린 응답 / 오류·재시도)가 같은 화면 처리(`#empty-search`·`#slow-note`·`#error-banner`·`#retry`)를 실제로 켜고 복구. 첫 화면 검색 아래 `#status-hint`(줄 157)와 재생 목록 아래 `#tracks-hint`(줄 181)가 이 섹션으로 연결 | `index.html:245-247` `#pv-empty`·`#pv-slow`·`#pv-error` · `:443`·`:448`·`:457` 핸들러 · `:466` `#retry` |
| 곡별 30초 듣기 | 곡 행의 `30초 듣기` (JS 없으면 MP3 링크로 재생) | `index.html:178` `#tracks` · `build_radio.py` `track_rows()` |
| 체크박스로 골라 듣기 | 가수 옆 체크를 끄면 재생 목록에서 빠짐 | `build_radio.py` `buildOrder()` |
| 내가 쓰는 AI로 듣기 | 칩 6개(전체 순위 + AI 6곳) → 그 AI의 언급 수 내림차순으로 가수 순서·재생 목록 재정렬 | 칩 `click` 핸들러 |
| 곡 목록 복사 | 20곡 번호 목록 + 출처·측정 주·주소를 클립보드로 | `:384` `#copy` |
| 부록 페이지 | `/c/` 40개 카테고리, `/c/{key}/` 카테고리 리포트, `/b/`·`/b/{slug}/` 387개 아티스트 리포트, `/q/`·`/q/{slug}/` 400개 질문 페이지, `/w/` 관심 브랜드 보드 | `tools/build_static.py` `build_category_page()`·`build_brand_page()`·`build_question_page()`·`build_watch_page()` |

### 상태 처리 (빈 결과·느린 응답·오류) — 코드 위치와 줄 번호

| 상황 | 화면 동작 | 코드 위치 (생성된 `index.html` 기준) | 스크린샷 |
| --- | --- | --- | --- |
| 홈 검색 결과 없음 | “OO와 맞는 가수·노래가 없습니다” + `검색어 지우기` → 10팀 20곡 복원 | `index.html:175` `#empty-search` · `:396` `applyFilter()` · `:406` 안내 문구 | [empty-search.png](docs/empty-search.png) |
| 재생 목록 빈 상태(체크 모두 해제) | “고른 가수가 없어 재생 목록이 비어 있습니다” + `전체 선택` | `index.html:176` `#empty-list`·`#selectall` · `:413` `updateEmptyList()` | — |
| 홈 응답 3초 이상 느림 | “응답이 3초 넘게 걸립니다 — data/latest.json을 다시 읽는 중입니다…” (`#slow-note`, 3,000ms 타이머) | `index.html:240` `#slow-note` · `:424` `checkData()` (`setTimeout(…, 3000)`) | [slow-response.png](docs/slow-response.png) |
| 홈 데이터 다시 읽기 실패 | 오류 배너(`role=alert`) + `다시 불러오기`(`#retry`) → 재시도, 캐시된 목록은 유지 | `index.html:241` `#error-banner`·`:466` `#retry` · `:424` `checkData()` `.catch()` | [error-state.png](docs/error-state.png) |
| 상태 처리 미리 보기 — 빈 검색 | 버튼 → 검색어를 넣어 `#empty-search` 안내를 켜고 `검색어 지우기`로 복구 | `index.html:245` `#pv-empty` · `:443-447` 핸들러 → `applyFilter()` | [empty-search.png](docs/empty-search.png) |
| 상태 처리 미리 보기 — 느린 응답 | 버튼 → `#slow-note` 즉시 표시, 2.2초 뒤 `checkData()`로 정상 확인·자동 복구 | `index.html:246` `#pv-slow` · `:448-456` 핸들러 → `checkData()` | [slow-response.png](docs/slow-response.png) |
| 상태 처리 미리 보기 — 오류·재시도 | 버튼 → `#error-banner` 즉시 표시, `다시 불러오기`를 누르면 `checkData()`로 복구 | `index.html:247` `#pv-error` · `:457-465` 핸들러 · `:466` `#retry` | [error-state.png](docs/error-state.png) |
| 홈이 데이터를 못 불러옴 | 홈은 데이터를 HTML에 직접 넣어(정적 생성) 첫 화면 표시에는 fetch가 필요 없음. 자바스크립트 꺼짐·크롤러에도 가수 10팀·노래 20곡·발견 5개·iTunes 표·교차 통계가 그대로 보임 | `tools/build_radio.py` | [home-desktop.png](docs/home-desktop.png) |
| 재생 차단(브라우저 자동재생 정책) | “브라우저가 재생을 막았습니다. 곡의 30초 듣기를 눌러 주세요” 안내 | `index.html:337` `play()` `.catch()` | — |
| 브랜드 검색 결과 없음 | 검색어 안내 + 지우기 | `assets/app.js` `applyFilter()` | [empty-search.png](docs/empty-search.png) |
| 관심 브랜드 없음 | “아직 담은 브랜드가 없습니다” + 역검색 링크 | `assets/app.js` `renderWatchBoard()` | [watch-empty.png](docs/watch-empty.png) |
| API/데이터 로드 실패 | 오류 배너(`role=alert`) + `다시 불러오기` | `assets/app.js` `initWatch()` `.catch()` | [error-state.png](docs/error-state.png) |
| 응답이 3초 이상 느림 | “데이터를 새로 불러오는 중입니다…” 안내, 로드되면 숨김 | `assets/app.js` `initWatch()` `setTimeout(…,3000)` | [slow-response.png](docs/slow-response.png) |
| 없는 주소 | 안내 + 홈 링크 (`404.html`) | `tools/build_static.py` `build_404()` | — |

### 모바일·접근성·가독성

- 첫 화면 가독성: 한 줄 부제(18~21px, `line-height:1.5`) → 큰 `▶ 20곡 이어 듣기`(높이 58px, 20px 굵은 글자) → 보조 버튼 → 안내 문장 순서. 본문 `line-height:1.66`, 섹션 간격 48px, 표 셀 여백 10px로 줄였습니다. 심사 보강 블록(교차 통계·상태 처리 미리 보기)은 재생 목록 아래 섹션에 따로 둡니다.
- 375px에서 가로 넘침 0, 곡 버튼·칩·♡ 버튼·`GenRank 프로필 보기 ↗` 버튼 최소 높이 40px, 재생 바는 상단 고정, `aria-label`·`aria-pressed`·`aria-live`, 브라우저 기본 포커스 링 대신 3px 빨강 포커스 표시.
- 스크린샷: `docs/home-desktop.png` · `docs/home-full.png` · `docs/mobile-home-375.png` · `docs/mobile-home-375-playing.png` · `docs/cross-stats.png` · `docs/status-preview.png` · `docs/empty-search.png` · `docs/slow-response.png` · `docs/error-state.png`
- 자동 점검: `verify/check_radio.py`(10차 68개 항목) — 로컬·배포 통과(가수 10·곡 20·미리듣기 URL 20·가수 `GenRank 프로필 보기 ↗` 링크 10·곡 `GenRank ↗` 링크 20·발견 GenRank 링크 6·교차 표 `GenRank ↗` 10과 `#cross-gr`·`target="_blank"`·히어로 부제·큰 ▶ 버튼·AI 칩 재정렬·재생·곡 선택 후 다음 행동 바 4개·새 곡 추천·♡ 관심 저장(localStorage·상단 카운터)·곡 목록 복사·검색 필터·빈 검색 안내·빈 재생 목록 안내·상태 안내 한 줄 2개·데이터 상태 정상/느린 응답/오류/재시도·`localStorage['hanmoksori_data_cache_v1']` 저장·상태 처리 미리 보기 3개·발견 5·iTunes 발매일 표 10행·교차 통계 표 5행과 평균 4.5/6.2위·iTunes 링크 10·.ics RRULE·부록 5개 주소 200·375px 넘침 0·페이지 오류 0). 결과 `evidence/radio/radio_check.json`.
- 숫자 일관성 점검: `verify/check_v10.py` — `data/playlist.json`에서 다시 계산한 값(4.5·6.2·1.7·연도별 평균·87일·2,757일 등)이 `index.html`·`README.md`·`submission_desc_v10.txt`에 모두 같은지 확인, 금지 빈말 0건, 827장 개별 페이지 메타 고유성, README 첫 15줄 요약·줄 번호 일치, GenRank 클릭 버튼·주간 워크플로우·`tools/weekly_sync.sh`·`hanmoksori_data_cache_v1` 확인.
- 개별 페이지 메타데이터: 위 §0-1 요약 표와 HTML 발췌, 전체 값은 `docs/seo-evidence.md`. 생성 코드는 `tools/build_static.py`의 `head_html()`.
- 기존 카테고리·아티스트·질문 페이지 빌드: `tools/build_static.py` (정적 827페이지·sitemap 830 URL·robots·404·og-image).

## 4. 디자인

- **방송 편성표 콘셉트**: 종이색(`#f5f1e8`) 바탕·먹색(`#191713`) 글자·규칙선(`#d8d0bf`)·빨강 신호등(`#b3261e`)·파랑 링크(`#1f4e79`). 그라데이션·이모지 아이콘·색 띠 카드·숫자 상자 격자·유리 효과 없음.
- 제목은 명조(Noto Serif KR), 수치는 등폭 정렬, 표는 가로 스크롤 래퍼. 재생 바는 상단 고정이며 ‘ON AIR’ 빨간 점으로 상태를 표시합니다.
- 새 GenRank 클릭 버튼(`.a-src`·`.gbtn`·`.f-src`)은 먹색 1.5px 보더 + 3px 모서리로 기존 `.btn.ghost`·`.afterbar a`와 같은 결을 씁니다. 곡 행의 `GenRank ↗`(`.tr-src`)는 작은 파랑 밑줄 링크라 목록의 흐름을 끊지 않습니다.
- 화면 문구는 이번 주 실제 숫자·이름(측정 주 2026-12-20, 170회, 2위↔10위, 17→10위, 4.5위·6.2위, 2,757일)만 씁니다.

## 5. 파일 구조

```
index.html               홈(이번 주 AI 라디오, 단일 파일 — CSS·JS·데이터 인라인)
ai-radio.ics             매주 월요일 반복 일정
c/index.html, c/{key}/   카테고리 40개 목차·리포트
b/index.html, b/{slug}/  아티스트 387개 목차·리포트
q/index.html, q/{slug}/  질문 400개 목차·페이지
w/index.html             관심 브랜드 보드 (localStorage · 홈 ♡ 관심 아티스트와 같은 키)
data/latest.json         GenRank.com API v2 응답 캐시 (is_sample:false, week 2026-12-20)
data/playlist.json       iTunes 30초 미리듣기·앨범 정보 (가수 10팀 × 2곡)
data/questions.json      카테고리별 질문 목록 400개
data/brands.json         아티스트 색인 387개
tools/sync_genrank.py    GenRank 동기화 (126회)
tools/sync_questions.py  질문 동기화 (40회)
tools/make_playlist.py   iTunes 미리듣기 수집 (10회)
tools/weekly_sync.sh     주간 갱신 실행 스크립트 (crontab 0 0 * * 1, 월 09:00 KST)
tools/build_static.py    부록 페이지 827개 빌드 (head_html 메타)
tools/build_radio.py     홈·목차·ics 빌드 (교차 통계 자동 계산)
.github/workflows/hanmoksori-weekly-sync.yml  주간 자동 갱신 워크플로우 (cron 0 0 * * 1 — 루트 등록은 workflows 권한으로 막힘, README §2 고지)
docs/                    스크린샷·API 응답 원본·seo-evidence.md
verify/check_radio.py    홈 Playwright 점검 (68개)
verify/check_v10.py      숫자 일관성·금지어·827페이지 메타·10차 증거 점검
```

## 6. AI 도구와 라이선스

- AI 코딩 도구 Claude(Anthropic) — 코드·문구 초안과 검수. 데이터 수집·배포·확인은 직접 했습니다.
- 미리듣기와 앨범 정보는 Apple iTunes Search API가 제공하는 30초 샘플이며, 음원을 저장하거나 재배포하지 않습니다. 남의 코드·음악·그림은 쓰지 않았습니다. 코드는 MIT License(`LICENSE`).
