# 한목소리 — AI 6곳이 같은 1위를 꼽은 카테고리 (v6)

**배포 주소: <https://janghoik1.github.io/JangHoIk1/hanmoksori/>** · 데이터 출처: **GenRank.com API v2** (한국어 인덱스, 측정 주 **2026-12-20**) · 40개 카테고리 · 상위 10위 브랜드 387개 · 질문 400개

AI에게 외식·선물·여행지 같은 걸 물어보기 전에 **"어느 AI에게 물어도 같은 답이 나오는지"** 먼저 확인하려는 사람을 위한 **주간 에디토리얼 리포트** 웹 앱입니다. GenRank.com이 매주 측정한 AI 6개 서비스(GPT-6 Luna · Naver AI Briefing · Claude Haiku 5.5 · Gemini 3.5 Flash-Lite · Google AI Overviews · Naver AI Tab)의 추천 데이터를 모아, **합의도·편차 지수**와 **AI 6곳 합의 인라인 바**로 40개 카테고리의 쏠림과 갈림을 비교하고, **브랜드 역검색 → 브랜드 리포트 → 관심 브랜드 보드 → CSV·마크다운 보고서**로 이어지는 분석 흐름을 제공합니다. 6차 보완(v6)에서는 홈 최상단에 **인사이트 브리핑**(6곳 중 5곳은 같은 1위·1곳만 다른 답, 1·2위 격차 1% 미만, 만장일치 vs 0/6, 6곳 중 1곳만 동의)을 전면 배치하고, 첫 화면 안에 **10초 진단** 입력창(브랜드명·카테고리 → AI 6곳 중 몇 곳에서 밀리는지·바로 할 일 한 줄·보고서 복사)을 넣었습니다.

> 이 문서는 `JangHoIk1/JangHoIk1` 저장소 `hanmoksori/` 폴더의 전용 README입니다. (저장소 루트 `README.md` 최상단에도 같은 요약이 있습니다.)

---

## 0. 빠른 링크 — 이 작품의 개별 주소 (해시 주소 아님)

| 페이지 | 개별 주소 | 생성 방식 |
| --- | --- | --- |
| 이번 주 리포트(홈) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/> | `tools/build_static.py` → `index.html` |
| 카테고리 리포트 **40개** (예: 여행지 및 관광) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/c/places-travel/> | `c/{category_key}/index.html` |
| 브랜드 리포트 **387개** (예: 일본) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/b/%EC%9D%BC%EB%B3%B8/> | `b/{brand_slug}/index.html` |
| 질문 페이지 **400개** (예: 여행하기 가장 좋은 섬은 어디인가?) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/q/islands-visit-ko/> | `q/{question_slug}/index.html` |
| 브랜드 역검색(387개 브랜드) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/b/> | `b/index.html` |
| 관심 브랜드 보드 | <https://janghoik1.github.io/JangHoIk1/hanmoksori/w/> | `w/index.html` |
| 공유 이미지 `og:image` (1200×630) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png> | `tools/make_og_image.py` → `og-image.png` |
| 주간 자동 갱신 워크플로우 | `hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml` (저장소 루트 `.github/workflows/`에 올리면 활성화 — §8) | GitHub Actions |
| 사이트맵 · 로봇 · 404 | `sitemap.xml` · `robots.txt` · `404.html` | `tools/build_static.py` |

모든 카테고리·브랜드·질문 페이지는 고유한 `<title>`, `<meta name="description">`, `og:url`, `og:title`, `og:image`, `twitter:image`, `canonical`을 가지며, 자바스크립트 없이도 본문·표·GenRank.com 링크가 그대로 보입니다.

---

## 1. 실행 방법 — 로컬 빌드·실행 명령

필요한 것: **Python 3.12** (표준 라이브러리만으로 동기화·빌드). `og-image.png` 재생성만 Playwright(Chromium)를 씁니다. 의존성 설치·번들러 없음.

```sh
# (hanmoksori/ 폴더에서 실행)

# 1) 정적 리포트 전체 빌드 — data/latest.json + data/questions.json → index.html, c/ 40, b/ 387+1, q/ 400, w/, data/brands.json, sitemap.xml, robots.txt, 404.html
python3 tools/build_static.py

# 2) 로컬 서버로 열기
python3 -m http.server 8000
#   → http://localhost:8000/                 (홈)
#   → http://localhost:8000/c/places-travel/ (카테고리 리포트)
#   → http://localhost:8000/b/               (브랜드 역검색)
#   → http://localhost:8000/w/               (관심 브랜드 보드)

# 3) 실제 데이터로 갱신 (API 키를 가진 서버에서만 — 키는 환경변수로만 받음)
GENRANK_API_KEY=... python3 tools/sync_genrank.py --limit 40 --out data/latest.json
GENRANK_API_KEY=... python3 tools/sync_questions.py --data data/latest.json --out data/questions.json
python3 tools/make_og_image.py     # og-image.png (1200×630) 재생성 (Playwright)
python3 tools/build_static.py      # 정적 페이지 전체 다시 빌드

# 4) API 키 없이 화면만 확인하고 싶으면 (개발용 예시 데이터, meta.is_sample=true 로 표시)
python3 tools/make_sample.py       # data/sample.json
```

- `python3 -m http.server`는 `c/{key}/index.html`을 `/c/{key}/`로 자동 서빙하므로 위 주소가 그대로 열립니다. 실제 배포는 `JangHoIk1/JangHoIk1` 저장소 `hanmoksori/` 하위 경로(<https://janghoik1.github.io/JangHoIk1/hanmoksori/>)이며 모든 내부 링크·데이터 경로는 상대경로(`../../assets/…`, `../../data/…`)입니다.
- `tools/build_static.py` 한 번으로 아래가 모두 생성됩니다: 홈 `index.html`(CSS·JS 인라인 포함 단일 파일), `/c/{key}/` 40개, `/b/index.html` + `/b/{slug}/` 387개, `/q/{slug}/` 400개, `/w/index.html`, `data/brands.json`, `sitemap.xml`, `robots.txt`, `404.html`.
- 생성된 페이지 수는 빌드 로그에 출력됩니다: `build_static(v5): home + 40 categories + 387 brands + 400 questions + watch + brands.json`.

---

## 2. GenRank.com API v2 사용 경로

키는 환경변수 `GENRANK_API_KEY`로만 받고, 스크립트가 미리 받아 저장한 응답(`data/latest.json`·`data/questions.json`·`data/brands.json`)을 정적 페이지가 읽습니다. 브라우저는 GenRank API를 직접 호출하지 않고(키·CORS 문제 방지) 페이지·저장소·로그 어디에도 키를 쓰지 않습니다.

| 용도 | 엔드포인트 (`https://www.genrank.com/api/v2`) | 호출 스크립트 | 응답 → 쓰임 |
| --- | --- | --- | --- |
| AI 서비스(표면) 목록·가중치 | `GET /models?language=ko` | `tools/sync_genrank.py` | 측정 패널(홈 02)·가중치 |
| 최신 측정 주 확인 | `GET /runs?language=ko&weeks=4` | `tools/sync_genrank.py` | `meta.week_start`·`previous_week` |
| 카테고리 목록·질문/브랜드 수 | `GET /categories?language=ko&limit=1000` | `tools/sync_genrank.py` | 대상 40개 선정(level≥2), 질문/브랜드 수 |
| 카테고리 이번 주 순위 + 지난주 순위 | `GET /categories/{key}/rankings?language=ko&limit=10` | `tools/sync_genrank.py` | 상위 10위·점수·전주 변동·1·2위 격차 |
| AI 서비스별 언급 수(최근 4주 window) | `GET /categories/{key}/matrix?language=ko&limit=10` | `tools/sync_genrank.py` | AI 6곳 합의·편차·인라인 바·브랜드 리포트 |
| 최근 4주 순위 흐름 | `GET /categories/{key}/history?language=ko&weeks=4&top=3` | `tools/sync_genrank.py` | 최근 4주 1위 흐름 표 |
| 카테고리 질문 목록 | `GET /categories/{key}/questions?language=ko&limit=200` | `tools/sync_questions.py` | 질문 400개 페이지·질문별 GenRank 링크 |

- 동기화 호출 수: `sync_genrank.py` **126회** (모델·런·카테고리 + 40개×(rankings+matrix+history), 요청 간 3.2초 — 대회 키 한도 분당 30/하루 1,000/한 달 10,000 준수), `sync_questions.py` **40회** (40개 카테고리 × 1회). 429/503은 `Retry-After`만큼 대기 후 재시도, 일부 카테고리 실패 시 `meta.errors`에 남기고 계속 진행.
- **GenRank.com 공개 페이지 URL 패턴**(브라우저로 확인, 모든 데이터 옆에 링크):
  - 카테고리: `https://www.genrank.com/ko-kr/c/{category_key}` (예: <https://www.genrank.com/ko-kr/c/places-travel>)
  - 브랜드(엔티티): `https://www.genrank.com/ko-kr/e/{brand_slug}` (예: <https://www.genrank.com/ko-kr/e/%EC%84%9C%EC%9A%B8%EC%95%84%EC%82%B0%EB%B3%91%EC%9B%90> — API 응답의 `slug`를 그대로 경로에 사용)
  - 질문: `https://www.genrank.com/ko-kr/q/{question_slug}` (예: <https://www.genrank.com/ko-kr/q/islands-visit-ko>)
- 화면에서의 연결: 홈 표 40/40 카테고리 `GenRank ↗` 링크, 카테고리 리포트의 AI 6곳 1위 브랜드·상위 10위 브랜드마다 `GenRank ↗` 프로필 링크 + 카테고리 전체 순위 링크, 브랜드 리포트마다 프로필·카테고리 링크, 질문마다 질문 결과 링크, 모든 페이지 푸터에 데이터 출처·측정 주.

---

## 3. 6차 보완 — 5차 심사평의 남은 감점 요인 대응

5차 `45d0828`의 AI 심사평(42.4/80 · 13위)에서 남은 감점은 **독창성 0 · 데이터의 새 쓰임 2.5 · 사용자와 문제 3.2 · 핵심 기능 4.5 · 디자인과 만듦새 5.3 · GenRank.com 연결 8.4**였습니다. 6차 보완(v6)은 이 다섯 곳을 겨냥했습니다.

| 5차 심사평 | 6차 보완 (v6) | 확인 방법 |
| --- | --- | --- |
| **GenRank.com 연결 8.4/10** — "브랜드·질문 데이터 옆 개별 원문 링크 확인되지 않음"(5/6명) | 홈 표 **40/40 행의 공통 1위 브랜드 옆에 `GenRank ↗` 브랜드 프로필 링크**(`/ko-kr/e/{slug}`) 추가(왼쪽 브랜드명은 이 사이트 브랜드 리포트, 맨 오른쪽 카테고리 열은 `/ko-kr/c/{key}`). 인사이트 브리핑의 각 행에도 카테고리·브랜드 프로필 원문 링크. | Playwright: "40 category rows carry GenRank brand profile (/ko-kr/e/) link next to top brand" · "first row brand GenRank link is /ko-kr/e/<slug> (리안헤어)" |
| **독창성 0/10 · 데이터의 새 쓰임 2.5/10** — "이 서비스가 아니면 알 수 없는 고유 발견이 두드러지지 않음" | 홈 최상단 **인사이트 브리핑 4발견**: ① 6곳 중 5곳은 같은 1위, **1곳만 다른 답** — 4개 카테고리(의료 서비스 GPT-6 Luna→서울대학교병원, 패션 및 의류 Naver AI Tab→나이키, 반려동물 용품 Naver AI Tab→바잇미, TV 및 스트리밍 Naver AI Briefing→런닝맨) ② **1·2위 점수 격차 1% 미만** — 2개(보안 및 개인정보 후후 287.75 vs Bitwarden 287.50 = 0.09%, 이커머스 및 쇼핑 Cafe24 429.81 vs 쿠팡 429.19 = 0.14%) ③ **만장일치 10개 vs 공통 1위 없음 0/6 1개**(뷰티 및 미용 서비스: 포쉬네일 2·블루클럽 2·네이버 예약 2, 리안헤어는 어느 AI도 1위 아님) ④ **6곳 중 1곳만 공통 1위에 동의** — 6개 카테고리와 AI별 1위 분포. 머리글에 '만든 사람의 관점'(온라인 판매 개인사업자·IT 운영) 명시 | Playwright: "4 insight items", "lone-dissenter rows = 4 … single-agree rows = 6, unanimous = 10", "insight briefing mentions …" 16개 토큰 |
| **사용자와 문제 3.2 · 핵심 기능 4.5** — "첫 화면이 특정 상황 행동으로 이어지지 않고 다음 행동 장치가 분명하지 않음" | **10초 진단**을 첫 화면 오른쪽(모바일은 히어로 바로 아래)에 배치: 브랜드명·카테고리 입력(또는 빠른 예 5개 버튼) → ① **AI 6곳 중 몇 곳에서 밀리는지**(AI 6행 개별 선택) ② **바로 할 일 한 줄** ③ **보고서 복사**(마크다운 요약). 387개 브랜드+40개 카테고리(427개 datalist), 정확·부분 검색, 여러 개면 선택 버튼, 없으면 안내. 자바스크립트가 없어도 정적 예시(서울아산병원)가 보임 | Playwright "diag:" 10항목(서울아산병원·다이렉트 결혼준비·Stardew Valley·쿠팡·뷰티 및 미용 서비스·여행지 및 관광·부분검색·없음·복사) |
| **디자인과 만듦새 5.3/10** — "세심한 시각 설계·모바일 완성도 두드러지지 않음" | 히어로를 좌(제목·브리핑·만든 사람 관점·발견 바로가기) / 우(10초 진단) 2단 편집 레이아웃으로 재구성, 인사이트 브리핑은 번호(01~04)와 활자 위계로 정리. 375px에서 1열로 떨어지고 진단 결과·인사이트 모두 가로 넘침 0 | Playwright 375px: home·diagnose·insight·category·brand·brands·watchlist 7화면 "no horizontal overflow" |
| **안정성 9.5 · 검색 노출 9.0** (유지) | 빈 진단 결과·여러 개 일치·복사 안내 추가, 상태 처리표·스크린샷 갱신 | Playwright "diag: unknown query → empty state with guidance" 등 |

---

## 3-1. 5차 보완(이력) — 새 80점 기준 8항목 대응

| 기준(항목) | 이전(4차 `ef16afe`) | 5차 보완 (`repo/` v5) | 확인 방법 |
| --- | --- | --- | --- |
| **GenRank.com 연결** (+5) | 첫 화면 링크만 | 홈·카테고리·브랜드·질문·푸터 모든 데이터 옆에 `/ko-kr/c/{key}`·`/ko-kr/e/{slug}`·`/ko-kr/q/{slug}` 직접 링크. 측정 주 표시 유지 | `grep -c 'genrank.com/ko-kr' index.html c/places-travel/index.html` · Playwright "40 GenRank.com category links" |
| **검색 노출** — `og:image`(+3) | 공유 그림 없음 | `og-image.png`(1200×630) 생성, 모든 페이지에 `og:image`·`og:image:width/height/alt`·`twitter:image`·`twitter:card=summary_large_image` | `verify_site.py`: "og-image.png 200 image/png 1200x630", "og:image meta" |
| **검색 노출** — 항목별 개별 주소(+3) | 해시(`#/c/…`)만 | 실제 정적 HTML 827개: `/c/{key}/` 40 · `/b/{slug}/` 387 · `/q/{slug}/` 400 + `/b/`·`/w/`·홈. 각자 고유 `title`·`description`·`og:url`·`canonical`·본문·API 대조표. `sitemap.xml`(830 URL)·`robots.txt`·`404.html` | Playwright 40개 고유 title, 브랜드·질문 전수 200 |
| **디자인과 만듦새** (+4.2) | 요약 숫자 상자 격자 + 반복 카테고리 카드 격자 | KPI 상자(`.summary`/`.stat`)·카드 격자(`.card`/`.cards`) **삭제**. 상단 **한 줄 브리핑 헤더** + 좌측 **빠른 카테고리 인덱스** + **시그니처 데이터 표**(40행: 6칸 합의 막대·합의도/편차·1위 분산·1·2위 격차·질문/브랜드·GenRank) + **AI 6곳 인라인 바**(측정 패널·카테고리 리포트) + 급등락 3단 리포트. 375px 가로 넘침 0 | Playwright "no old KPI stat boxes", "each row has 6-seg inline agreement bar", "no horizontal overflow" ×6 |
| **안정성** — README 실행·API 경로 (+3) | 루트 README만 개인 소개 | 이 문서 §1 실행 방법·§2 API 경로 + 루트 `README.md` 최상단 요약(같은 내용) | README |
| **안정성** — 상태 처리 증거 (+2) | 코드 증거 부족 | 빈 검색·빈 브랜드 검색·빈 관심 목록·로드 실패(오류 배너+다시 불러오기)·3초 느린 응답(`#slow-note`)·JS 꺼짐(정적 HTML)·10일 경과 안내(`checkStale`)·404 — **코드 위치·스크린샷·Playwright 통과 결과**를 §4에 정리 | §4 표 · `docs/*.png` · `verify_local.json` |
| **주간 자동 갱신** (+1.7) | 없음 | `.github/workflows/hanmoksori-weekly-sync.yml` 작성: 매주 월 09:00 KST(`cron "0 0 * * 1"`) + `workflow_dispatch`, Secrets `GENRANK_API_KEY` 참조만, 동기화 → 빌드 → `og-image.png` → 변경 시 커밋·푸시. 파일은 `hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml`에 있고, 저장소 루트 `.github/workflows/`로의 푸시는 연결 토큰의 `workflows` 권한 부재로 거부되어 **저장소 루트 등록만 남은 상태**(§8). 페이지에는 `checkStale()`(10일 경과 안내) 적용 | §8 · 워크플로우 파일 |
| **데이터의 새 쓰임** (+3.3) | 정렬·표시 위주 | ① **합의도·편차 지수** 계산·정렬(정의 화면 명시) ② **주간 급등락·신규 진입 리포트** ③ **브랜드 역검색 → 브랜드 리포트** ④ **관심 브랜드 보드**(localStorage) ⑤ **CSV·마크다운 보고서 복사**를 "발견 → 검증 → 추적 → 내보내기" 한 흐름으로 연결 | 홈 01~04 섹션 · Playwright "analysis flow 4 steps" |

---

## 4. 상태 처리 — 코드 위치 · 스크린샷 · Playwright 검증 결과

### 4-1. 상황별 처리

| 상황 | 화면 동작 | 코드 위치 (공개 저장소 `hanmoksori/`) | 스크린샷 | Playwright 점검(통과) |
| --- | --- | --- | --- | --- |
| 홈 카테고리 검색 결과 없음 | 입력한 검색어를 그대로 보여 주는 `#empty-row` 안내 + `검색어 지우기` 버튼 → 누르면 40행 복원 | `assets/app.js` `initHome()` 안 `applyFilter()`(225~244행), `index.html`에도 같은 JS 인라인(단일 파일) | [docs/empty-search.png](docs/empty-search.png) · [docs/mobile-empty-375.png](docs/mobile-empty-375.png) | "desktop home: empty search state visible with keyword" · "desktop home: clear search restores 40 rows" |
| 진단 결과 없음(모르는 브랜드·카테고리) | `#diag-result`에 "찾지 못했습니다" + 브랜드 역검색 링크 안내 | `assets/app.js` `renderEmpty()`(852~858행) | — | "diag: unknown query → empty state with guidance" |
| 진단 검색어가 여러 항목과 일치 | "여러 개가 맞았습니다" + 항목 선택 버튼(`.diag-pick`) | `assets/app.js` `renderMulti()`(842~849행), `run()`(860~887행) | — | "diag: partial '여행' → 2 choices" · "diag: picking a choice renders category diagnosis" |
| 진단: 자바스크립트 꺼짐 | 정적 예시 결과(서울아산병원)와 `<noscript>` 안내 표시 | `tools/build_static.py` `_diagnose_example_html()`(817행) | [docs/static-nojs.png](docs/static-nojs.png) | "no-JS home: 4 insights + 40 brand profile links + example diagnosis visible" |
| 브랜드 역검색 결과 없음 | 검색어 + "상위 10위 안 브랜드만 찾을 수 있습니다" + `검색어 지우기` | `assets/app.js` `initBrands()`(412~445행), `b/index.html` `#brand-empty` | (같은 페이지) | "brands: empty state visible" · "brands: clear restores 387" |
| 관심 브랜드가 없음 | "아직 담은 브랜드가 없습니다" + 브랜드 역검색 링크 | `assets/app.js` `renderWatchBoard()`(536~548행) | [docs/watch-empty.png](docs/watch-empty.png) | "watch: empty list state + link to brand lookup" |
| 데이터 로드 실패 (`data/brands.json` fetch 실패) | 오류 배너(`.error-state`, role=alert) + `다시 불러오기` 버튼(`.retry`) + 브랜드 역검색 안내. 누르면 재시도 | `assets/app.js` `initWatch()` `.catch(...)`(588~597행) · 이벤트 `t.closest('.retry')`(609행) | [docs/error-state.png](docs/error-state.png) | "error state: banner visible + retry button" · "error state: retry recovers to empty state" |
| 응답이 **3초 이상** 느림 | `#slow-note`("데이터를 새로 불러오는 중입니다. 응답이 느리면 잠시만 기다려 주세요.") 표시, 로드가 끝나면 숨김. 그동안 "관심 브랜드 보드를 불러오는 중…" 유지 | `assets/app.js` `initWatch()` `setTimeout(…, 3000)`(573~576행), `w/index.html` `#slow-note` | [docs/slow-response.png](docs/slow-response.png) | "slow state: loading text shown before data arrives" · "slow state: 3s notice visible" · "slow state: notice hidden after load" |
| 자바스크립트 꺼짐 · 크롤러 | 모든 페이지가 정적 HTML로 본문·표·GenRank 링크를 그대로 표시(홈 40행 표·브리핑, 카테고리 AI 6곳 표·API 대조표, 브랜드 요약 문장). `w/`는 `<noscript>` 안내 | `tools/build_static.py`가 정적 HTML 생성, `w/index.html` `<noscript>` | [docs/static-nojs.png](docs/static-nojs.png) | "no-JS home: 40 category rows + 40 GenRank links visible without JS" · "no-JS category…" · "no-JS brand…" |
| 오래된 데이터(만료 확인) | 동기화 후 10일이 지나면 모든 페이지의 `#stale-note`에 경과 일수·주간 자동 갱신 안내 표시 | `assets/app.js` `checkStale()`(142~159행), 각 페이지 `#stale-note` | — (Playwright에서 시간 이동으로 확인) | "desktop home: stale check (11 days later → notice shown)" · "(now → hidden)" |
| 없는 주소 | GitHub Pages 커스텀 404 안내 + 홈·브랜드 역검색·관심 브랜드 링크 | `404.html` (`tools/build_static.py` `build_404()`) | — | "404.html 200 with guidance" |
| 모바일 375px | 표는 `.table-scroll` 안에서만 가로 스크롤, 빠른 인덱스는 접힘, 카드 격자 없음 → 페이지 가로 넘침 0 | `assets/styles.css` `@media (max-width: 520px)`·`.table-scroll`, `assets/app.js` `initHome()` 인덱스 접기 | [docs/mobile-home-375.png](docs/mobile-home-375.png) · [docs/mobile-category-375.png](docs/mobile-category-375.png) · [docs/mobile-brand-375.png](docs/mobile-brand-375.png) · [docs/mobile-brands-375.png](docs/mobile-brands-375.png) · [docs/mobile-watch-375.png](docs/mobile-watch-375.png) | "mobile: no horizontal overflow (home/category/brand/brands index/watchlist)" · "mobile: quick index folded by JS" |
| 런타임 오류 없음 | — | — | — | "desktop: no console/page errors" · "mobile: no page errors" |

### 4-2. Playwright 자동 점검 결과

점검 스크립트: `verify/verify_site.py` (작업 기록 폴더 `work/contests/genrank-2027/verify/`) — headless Chromium으로 **로컬 하위 경로 서버**(`/JangHoIk1/hanmoksori/`, GitHub Pages 하위 경로와 동일)와 **배포 URL**(<https://janghoik1.github.io/JangHoIk1/hanmoksori/>)을 각각 실제 조작해 점검합니다.

- **로컬: 219/219 항목 통과** (`evidence/verification/verify_local.json`)
- **배포 URL: 같은 219개 항목 전부 통과** (`evidence/verification/verify_deployed.json`) — 홈·`c/places-travel/`·`b/일본/`·`b/`·`w/`·`q/islands-visit-ko/`·`og-image.png`·`sitemap.xml`·`404.html` + 40개 카테고리 페이지 전수(200·고유 title·og:url·og:image·GenRank 링크·API 대조표) + 브랜드·질문 표본
- 주요 점검(v6 추가): 정적 HTML 원문의 인사이트 브리핑 4발견·10초 진단 폼·`diag-data` JSON(40 카테고리·387 브랜드·6 표면)·datalist 427·홈 표 40/40 브랜드 프로필 링크·DOM 순서(진단→인사이트→리포트), 데스크톱 인사이트 브리핑 4항목(1곳만 다른 답 4행·1% 미만 2행·1곳만 동의 6행·만장일치 10)·16개 수치 토큰·카테고리/GenRank 링크, 10초 진단 10항목(서울아산병원·빠른 예 다이렉트 결혼준비·Stardew Valley·쿠팡·뷰티 및 미용 서비스·여행지 및 관광·부분 검색 선택·없는 검색어·보고서 복사·6행 AI 목록), 375px 모바일 7화면(진단·인사이트 포함), 기존 점검: 정적 HTML 원문(og:image·twitter:image·og:url·canonical·40행·40 GenRank 링크·API 키 접두사 0건), 데스크톱(브리핑 40/10/30·40행·6칸 막대 240개·검색 `여행` 2행·빈 검색→지우기·정렬 3종·CSV 41줄·마크다운 복사·checkStale), 카테고리(3/6·6칸 막대·AI 6행·가중치 25·21건·상위 10행·일본 396.72·4주 흐름·질문 10개·API 대조표 7종 토큰·CSV 11줄·`21,19,22,20,21,15`), 브랜드(요약 문장·6 AI행·토글 localStorage·복사), 브랜드 역검색(387행·검색 1행·빈 결과·복원), 관심 브랜드 보드(2개·요약·마크다운·CSV 3줄·삭제·새로고침 유지·빈 목록), 질문 페이지, JS 꺼짐(홈·카테고리·브랜드), 오류 상태·재시도 회복, 3초 느린 응답, 375px 모바일 5화면, 콘솔/페이지 오류 0.
- 점검 산출 CSV: `evidence/verification/hanmoksori_categories_2026-12-20.csv`, `hanmoksori_places-travel_2026-12-20.csv`, `hanmoksori_watchlist_2026-12-20.csv`
- 화면 스크린샷(`hanmoksori/docs/`): `home-desktop.png`, `home-full.png`, `insight-briefing.png`, `diagnose-result.png`, `category-places-travel.png`, `category-api-compare.png`, `brand-japan.png`, `brands-index.png`, `watchlist.png`, `watch-empty.png`, `question-islands.png`, `empty-search.png`, `error-state.png`, `slow-response.png`, `static-nojs.png`, 모바일 375px 7장(`mobile-home/diagnose/insight/category/brand/brands/watch-375.png`)

---

## 5. API 응답 ↔ 화면 수치 1:1 대조

`data/latest.json`은 `tools/sync_genrank.py`가 받은 응답을 그대로 옮긴 캐시이고, 모든 카테고리 페이지 하단에 **그 카테고리 전용 "API 응답 ↔ 화면 수치 대조표"**(`table.api-compare`)가 정적으로 렌더됩니다. 아래는 `places-travel`(여행지 및 관광) 예시이며 원본 응답은 [docs/api-sample/](docs/api-sample/)에 있습니다(`places-travel-rankings.json`, `-matrix.json`, `-history.json`, `-questions.json`).

호출:

```sh
curl -H "Authorization: Bearer $GENRANK_API_KEY" "https://www.genrank.com/api/v2/categories/places-travel/rankings?language=ko&limit=10"
curl -H "Authorization: Bearer $GENRANK_API_KEY" "https://www.genrank.com/api/v2/categories/places-travel/matrix?language=ko&limit=10"
curl -H "Authorization: Bearer $GENRANK_API_KEY" "https://www.genrank.com/api/v2/categories/places-travel/history?language=ko&weeks=4&top=3"
curl -H "Authorization: Bearer $GENRANK_API_KEY" "https://www.genrank.com/api/v2/categories/places-travel/questions?language=ko&limit=200"
```

### 5-1. `/rankings` → 카테고리 리포트 순위표·결론

| API 응답 (`places-travel-rankings.json`) | 값 | 화면 표시 |
| --- | --- | --- |
| `week_start` / `previous_week` | `2026-12-20` / `2026-12-13` | `측정 주 2026년 12월 20일 주차`, `지난주 대비(지난주 12/13 주차)` |
| `rankings[0].name` / `.rank` / `.score` / `.previous_rank` | `일본` / `1` / `396.7174` / `1` | 1위 `일본` · `396.72` · `–` |
| `rankings[1].name` / `.score` / `.previous_rank` | `베트남` / `331.761` / `2` | 2위 `베트남` · `331.76` · `–` · 1·2위 격차 `16.4%` = (396.7174−331.761)÷396.7174×100 |
| `total` | `1843` | `브랜드 1,843개` |

### 5-2. `/matrix` → AI 6곳 합의·편차·인라인 바·브랜드 리포트

`surfaces[]` 순서(가중치): GPT-6 Luna(25) · Naver AI Briefing(23) · Claude Haiku 5.5(19) · Gemini 3.5 Flash-Lite(16) · Google AI Overviews(9) · Naver AI Tab(8). `rows[].cells[].mentions`(최근 4주 window `2026-11-29`~`2026-12-20`):

| `/matrix` `rows` | GPT-6 | Naver Briefing | Claude | Gemini | Google AIO | Naver Tab | `total` | 화면에서 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `rank 1` **일본** | **21** | 19 | **22** | 20 | **21** | 15 | 118 | GPT-6 Luna 1위 일본 21건 / Naver AI Briefing 1위 베트남 24건 / Claude 1위 일본 22건 / Gemini 1위 베트남 21건 / Google AIO 1위 일본 21건 / Naver AI Tab 1위 베트남 18건 → **3/6**, 1위 2갈래 |
| `rank 2` **베트남** | 11 | **24** | 22 | **21** | 21 | **18** | 117 | 위와 대비되어 베트남이 3곳의 1위 |
| `rank 3` 태국 | 9 | 20 | 19 | 13 | 15 | 16 | 92 | (브랜드 페이지·표본) |

- **합의도** = 공통 1위(GenRank 1위 브랜드)를 1위로 꼽은 AI 수 ÷ 6 × 100 (정수 반올림) → 3/6 = **50**. **편차 지수** = 100 − 합의도 → **50**. **1위 분산** = AI 6곳이 꼽은 서로 다른 1위 브랜드 수 → **2갈래**.
- **1위 판정**: 각 표면 `cells[].mentions`가 가장 큰 row(동률이면 `rank` 앞선 row)의 `name`을 그 AI의 1위로 봅니다 → GPT-6 Luna·Claude Haiku 5.5·Google AI Overviews = 일본, Naver AI Briefing·Gemini 3.5 Flash-Lite·Naver AI Tab = 베트남.
- **브랜드 리포트 `일본`의 AI별 순위**: 그 카테고리 상위 10개 rows 안에서 표면별 `mentions` 내림차순(공동 순위) → GPT-6 Luna 1위 21건 / Naver AI Briefing 3위 19건(AI 1위 베트남 24건) / Claude 1위 22건 / Gemini 2위 20건(AI 1위 베트남 21건) / Google AIO 1위 21건 / Naver AI Tab 3위 15건(AI 1위 베트남 18건).

### 5-3. `/history` → 최근 4주 1위 흐름

`weeks = 2026-11-29, 2026-12-06, 2026-12-13, 2026-12-20` / `entities[0].name = 일본`, `points[].rank = [1,1,1,1]` → 표 머리글 `11/29 · 12/6 · 12/13 · 12/20`, 행 `일본 1위 1위 1위 1위`, `베트남 [2,2,2,2]`, `태국 [4,3,3,3]`, `몰디브 [3,4,4,4]`.

### 5-4. `/questions` → 질문 페이지 400개

`GET /categories/{key}/questions?language=ko&limit=200` → `total`(하위 카테고리 포함), `questions[].slug`·`.text`·`.rank.score`. `tools/sync_questions.py`가 카테고리별 상위 10개(질문 랭킹 점수 순)를 `data/questions.json`에 저장 → 카테고리 리포트 "이 카테고리의 질문" 10개 + `q/{slug}/index.html` 400개 페이지 + GenRank.com 질문 링크(`/ko-kr/q/{slug}`).

### 5-5. 전체 메타 (`data/latest.json`·`data/questions.json`의 `meta`)

`source GenRank.com` · `api v2` · `language ko` · `is_sample false` · `week_start 2026-12-20` · `previous_week 2026-12-13` · `window 2026-11-29~2026-12-20` · `category_count 40` · `api_calls 126` · `errors []` · `questions.json`: 40개 카테고리 × 10개 = 400질문, 40회 호출, 오류 0 · 합의 분포 6곳 10개(만장일치) · 5곳 4 · 4곳 7 · 3곳 4 · 2곳 8 · 1곳 6 · 0곳 1 → **만장일치 10 / 갈림 30**.

---

## 6. 페이지 구성 — 하나의 분석 흐름 (발견 → 검증 → 추적 → 내보내기)

1. **홈 — 이번 주 합의·편차 리포트** (`index.html`)
   - 상단 **한 줄 브리핑** 헤더(40개 중 10개 만장일치·30개 갈림, 가장 크게 갈린 곳, 질문 최다 만장일치, 최대 상승 브랜드) + 측정 주·동기화 시각·API 호출·방법론
   - 좌측 **빠른 카테고리 인덱스**(편차 지수 순, 각 `/c/{key}/` 링크, 모바일에서는 접힘)
   - **01 합의·편차 리포트**: 40행 시그니처 표 — 카테고리(리포트 링크) · 6칸 합의 막대(`.agbar`, 초록=공통 1위 동의/주황=다른 선택) · 합의도/편차 · 공통 1위(브랜드 페이지 링크)+전주 대비 · 1·2위 격차 · 질문/브랜드 · `GenRank ↗` 카테고리 링크. 검색·정렬(편차 큰 순/합의 높은 순/순위 변동 큰 순/이름순)·CSV 내보내기·**마크다운 리포트 복사**
   - **02 측정 패널**: AI 6곳 가중치와 "공통 1위와 같은 선택" 비율 인라인 바 (GPT-6 Luna 32/40 80% … Naver AI Tab 23/40 58%)
   - **03 주간 급등락·신규 진입 리포트**: 상위 10위 안 변동 186건(상승/하락) 중 급등·급락 상위 + 신규 진입(이번 주 0건, 400개 자리 전부 지난주에도 순위)
   - **04 분석 흐름**: 발견 → 검증 → 추적(브랜드 역검색·관심 브랜드 보드) → 내보내기(CSV·마크다운)
2. **카테고리 리포트 `/c/{key}/` (40개)** — 결론(3/6)·6칸 합의 막대·범례, AI 6곳 표(가중치·1위 브랜드 + 브랜드/GenRank 링크·최근 4주 언급 수 인라인 바·공통 1위 여부), GenRank 상위 10위(브랜드/GenRank 링크·전주 대비·점수·6곳 합산 언급), 최근 4주 1위 흐름, 이 카테고리의 질문 10개(질문 페이지·GenRank 링크), **API 응답↔화면 대조표**, 원본 링크·다른 카테고리. `이 카테고리 CSV`·`리포트 마크다운 복사`
3. **브랜드 리포트 `/b/{slug}/` (387개)** — 요약 문장 마크다운(`#brand-md`), 카테고리별 종합 순위·전주 변동·합의도/편차·AI 6곳별 언급 수와 상위 10위 안 순위·판정(AI 1위 vs 다른 AI 1위), `＋ 관심 브랜드에 담기`(localStorage), GenRank.com 프로필·카테고리 링크
4. **질문 페이지 `/q/{slug}/` (400개)** — 질문 문장·질문 랭킹 점수·GenRank.com 질문 결과 링크, 질문이 속한 카테고리의 AI 6곳 합의·상위 10위, 같은 카테고리의 다른 질문
5. **브랜드 역검색 `/b/`** — 387개 브랜드 표(이름 검색·등장 카테고리/순위·최고 순위·AI 1위 x/y·GenRank 프로필). 검색·빈 결과·지우기
6. **관심 브랜드 보드 `/w/`** — localStorage에 담은 브랜드의 주간 순위·전주 변동·AI 6곳별 위치·보고서용 요약 문장, `요약 문장 전체 복사`·`마크다운 리포트 복사`·`관심 브랜드 CSV`, 빼기, 빈 목록·로드 실패·3초 느린 응답 처리

---

## 7. 타깃 사용자와 시나리오

| 사용자 | 쓰는 순간 | 지금의 불편 | 한목소리에서 |
| --- | --- | --- | --- |
| **① 브랜드 마케터** | 캠페인·신제품 보고서에 "AI 추천에서 우리 브랜드가 어디에 뜨는지"를 넣어야 할 때 | AI 서비스마다 같은 질문을 던져 옮겨 적고, 어느 AI에서 몇 위인지 비교하기 어려움 | **브랜드 역검색 `/b/`** → **브랜드 리포트 `/b/{slug}/`** → 관심 브랜드에 담기 → **관심 브랜드 보드 `/w/`**의 주간 요약 문장·CSV를 보고서에 첨부 |
| **② 소상공인·자영업자** | 고객이 AI에게 "추천해 줘"라고 묻기 전에 업종별 AI 1위와 변동을 확인하고 싶을 때 | 한 AI의 답만 보고 판단하게 됨. 업종별 변동도 모름 | 홈 **주간 급등락·신규 진입 리포트**와 **합의·편차 표** → 업종 **카테고리 리포트 `/c/{key}/`**에서 AI 6곳 1위 비교·4주 흐름 |
| **③ AI 추천 편향이 궁금한 소비자** | "일본이 좋을까 베트남이 좋을까", "이 선물 브랜드가 AI마다 다르게 추천될까" 궁금할 때 | ChatGPT·Claude·Gemini·네이버 AI·구글 AI 개요에 같은 질문을 하나씩 물어봐야 함 | 홈에서 **편차 지수** 큰 카테고리 발견 → 카테고리 리포트의 6칸 막대·AI별 1위·언급 수 비교 |

- **시나리오 A(소비자)**: 홈 첫 화면 한 줄 브리핑 "40개 중 10개 만장일치, 30개 갈림" → 검색창 `여행` → `여행지 및 관광` 카테고리 리포트 `/c/places-travel/` → `3/6`, 일본 3곳·베트남 3곳, 상위 10위(일본 396.72·베트남 331.76)·4주 흐름(일본 1·1·1·1) → `게임` `/c/content-gaming/`은 6/6 Stardew Valley.
- **시나리오 B(브랜드 마케터)**: `/b/`에서 `서울아산병원` 검색 → `/b/서울아산병원/`에서 5/6 동의·AI별 순위 확인 → `＋ 관심 브랜드에 담기` → `/w/`에서 요약 문장 `- 2026-12-20 주차 · 서울아산병원: 의료 서비스 종합 1위 (GenRank 1482.49점, 전주와 같은 순위). AI 6곳 중 5곳이 1위로 언급(공통 1위 서울아산병원).` 복사·CSV.
- **시나리오 C(소상공인)**: 홈 `03 주간 급등락·신규 진입 리포트`에서 `웨딩 및 이벤트 서비스 · 다이렉트 결혼준비 19위→1위 ▲18`, `전자기기 및 가젯 · 갤럭시탭 S10 FE 27위→10위 ▲17` 확인 → 업종 카테고리에서 AI 6곳 1위와 4주 흐름 확인.

---

## 8. 주간 자동 갱신 — GitHub Actions

- **워크플로우 파일**: `hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml` (이 폴더 안에 있음). GitHub: <https://github.com/JangHoIk1/JangHoIk1/blob/main/hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml>
- **트리거**: `schedule: cron "0 0 * * 1"` — 매주 **월요일 09:00 KST**(00:00 UTC, GenRank 주간 측정이 일요일 `week_start` 기준으로 월요일에 확정됨) + 수동 `workflow_dispatch`.
- **단계**: `actions/checkout` → `actions/setup-python` 3.12 → `python3 tools/sync_genrank.py --limit 40 --out data/latest.json` + `python3 tools/sync_questions.py --data data/latest.json --out data/questions.json` → `python3 tools/build_static.py` → `tools/make_og_image.py`(og-image 재생성) → 산출물 점검(API 키 접두사 검색 0건, 필수 페이지 존재) → 변경이 있으면 `한목소리 주간 자동 갱신: {날짜} 측정 주` 커밋·푸시.
- **Secrets**: 저장소 **Settings → Secrets and variables → Actions → New repository secret**에 이름 `GENRANK_API_KEY`로 저장. 워크플로우는 `env: GENRANK_API_KEY: ${{ secrets.GENRANK_API_KEY }}`로 **Secret만 참조**하며, 키 값은 워크플로우·로그·저장소·화면 어디에도 쓰지 않습니다(로컬 빌드도 환경변수로만 받습니다).
- **저장소 루트 등록 상태(중요)**: GitHub Actions는 저장소 루트의 `.github/workflows/`에 있는 워크플로우만 실행합니다. 이 저장소에 연결된 GitHub App 토큰에는 `workflows` 권한이 없어 루트 워크플로우 파일 푸시가 `refusing to allow a GitHub App to create or update workflow .github/workflows/hanmoksori-weekly-sync.yml without workflows permission`으로 거부되었습니다(2026-12-21). 그래서 워크플로우 파일은 프로젝트 폴더(`hanmoksori/.github/workflows/`)에만 있고 **아직 루트로 활성 등록되지 않았습니다**. 활성화하려면 다음 중 하나가 필요합니다:
  1. GitHub 웹 화면에서 저장소 루트에 `Add file → Create new file` → 파일 이름 `.github/workflows/hanmoksori-weekly-sync.yml` → `hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml` 내용을 그대로 붙여 넣고 커밋, 또는
  2. `workflows` 권한(또는 `repo`+`workflow` 스코프)이 있는 토큰으로 같은 파일을 저장소 루트 `.github/workflows/`에 push, 또는
  3. 저장소 Settings → Actions → Workflow permissions를 "Read and write permissions"로 두고 Secret `GENRANK_API_KEY` 추가.
- **만료 확인(페이지 쪽, 지금 동작)**: `assets/app.js`의 `checkStale()`이 `data-generated-iso`가 10일을 넘기면 모든 페이지의 `#stale-note`에 경과 일수와 자동 갱신 안내를 띄웁니다(Playwright "stale check" 통과).

---

## 9. 파일 구조

```
hanmoksori/
├─ index.html                     홈 — 에디토리얼 리포트(CSS·JS 인라인 포함 단일 파일, JS 없이도 40행 표·링크 보임)
├─ c/{category_key}/index.html    카테고리 리포트 40개 (AI 6곳 합의·편차·상위 10위·4주 흐름·질문·API 대조표)
├─ b/index.html                   브랜드 역검색 (387개 브랜드 표·검색)
├─ b/{brand_slug}/index.html      브랜드 리포트 387개 (AI 6곳별 순위·요약 문장·관심 브랜드 담기)
├─ q/{question_slug}/index.html   질문 페이지 400개 (질문이 속한 카테고리의 합의·상위 10위)
├─ w/index.html                   관심 브랜드 보드 (localStorage · data/brands.json 로드)
├─ og-image.png                   공유 이미지 1200×630 (tools/make_og_image.py)
├─ 404.html · sitemap.xml · robots.txt · favicon.svg
├─ assets/app.js                  화면 동작 원본(검색·정렬·CSV·마크다운 복사·관심 브랜드·상태 처리)
├─ assets/styles.css              에디토리얼 리포트 스타일(반응형, 375px 검증)
├─ data/latest.json               GenRank API v2 캐시(40개 카테고리, 응답 그대로)
├─ data/questions.json            카테고리별 질문 상위 10개(400개)
├─ data/brands.json               브랜드 색인(387개, 브랜드 역검색·관심 브랜드 보드용)
├─ data/sample.json               개발용 예시 데이터(is_sample=true)
├─ tools/sync_genrank.py          GenRank API v2 → data/latest.json (3.2초 간격·429/503 재시도)
├─ tools/sync_questions.py        GenRank API v2 → data/questions.json
├─ tools/build_static.py          data/*.json → 정적 페이지 전체 생성 (이 디렉터리의 모든 html·sitemap·brands.json)
├─ tools/make_og_image.py         data/latest.json → og-image.png (1200×630, Playwright)
├─ tools/make_sample.py           예시 데이터 생성
├─ .github/workflows/hanmoksori-weekly-sync.yml   주간 자동 동기화·빌드 워크플로우 (저장소 루트 등록은 §8 참고)
├─ docs/                          스크린샷 19장 + docs/api-sample/ (places-travel /rankings·/matrix·/history·/questions)
├─ README.md                      이 문서
└─ LICENSE (MIT)
```

---

## 10. AI 코딩 도구 사용 명시

- 사용 도구: **Claude (Anthropic)** — AI 코딩 도구.
- 사용 범위: HTML/CSS/JS 화면 코드, Python 동기화·정적 빌드 스크립트, og-image 템플릿, README·안내 문구의 초안 작성과 검수. 코드 구조 결정, 실제 데이터 동기화·배포·동작 확인은 참가자가 직접 수행했습니다.
- GenRank API 응답의 문구·브랜드명 등 자료 자체를 AI가 생성한 것은 아닙니다.

## 11. 출처 및 라이선스

- 데이터: [GenRank.com](https://www.genrank.com) — 화면에 `출처: GenRank.com` 표시. 측정 주 2026-12-20, 방법론 v7.2.
- 코드: MIT License (`LICENSE`).
- 이 작품은 GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작입니다.
