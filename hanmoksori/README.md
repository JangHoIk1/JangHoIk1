# 이번 주 AI 라디오 — AI 6곳이 가장 많이 부른 가수 10팀

**배포 주소: <https://janghoik1.github.io/JangHoIk1/hanmoksori/>** · 데이터 출처: **GenRank.com API v2** (한국어 인덱스, 측정 주 **2026-12-20**) · 30초 미리듣기: Apple iTunes Search API
GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작 (참가 번호 0081)

## 0. 무엇을, 누가, 언제 여는가

**한 줄**: GenRank.com이 매주 측정한 ‘음악 아티스트’ 순위 1~10위 팀(방탄소년단·임영웅·Bad Bunny·Taylor Swift·블랙핑크 …)의 노래를 Apple iTunes 30초 미리듣기로 이어 붙인 **주간 플레이리스트**입니다. 첫 화면에서 바로 재생되고, 내가 주로 쓰는 AI를 고르면 그 AI가 더 많이 언급한 순서로 목록이 다시 정렬됩니다.

- **쓰는 사람과 순간**: 월요일 아침 출근길 이어폰을 끼고 “이번 주 뭐 듣지” 하는 직장인. AI에게 ‘노래 추천해 줘’라고 묻는 대신, 6개 AI 서비스가 실제로 가장 많이 부른 가수 10팀의 노래를 한 번에 듭니다.
- **지금 방식과 나아지는 점**: 지금은 AI 하나에 물어 나온 가수 한 명을 유튜브·음원 앱에서 다시 찾아 들어야 합니다. 이 사이트는 이번 주 측정 순위·6곳 언급 수·최근 4주 흐름을 노래 20곡과 함께 한 화면에 두고, 기록을 남기지 않아도 바로 재생되며, 매주 월요일 새 목록으로 바뀝니다.
- **이번 주 발견 (데이터에서 바로 계산, 화면과 첫 HTML에 수치·근거 링크 포함)**:
  1. **AI가 가장 많이 부른 10팀 중 6팀은 2026년 신곡이 없습니다** — GenRank.com 이번 주 순위와 Apple iTunes의 가수별 최신 발매일을 맞춰 보면 2026년 신곡을 낸 팀은 4팀(방탄소년단 2026-03-20 · Taylor Swift 2026-09-24 · 블랙핑크 2026-02-18 · 아이유 2026-09-10)이고, 신곡 없이도 10위 안에 든 팀은 6팀입니다: 임영웅(2025-08-29 · Eternal Moment) · Bad Bunny(2025-01-05 · NUEVAYoL) · The Beatles(2023-11-02 · Now And Then) · 송가인(2022-04-21 · Promise under the moon) · Shakira(2025-10-10 · Zoo) · Arijit Singh(2019-06-03 · Bekhayali (Arijit Singh Version)). 가장 최근 발매는 Taylor Swift(2026-09-24 · Patient Zero)입니다. 근거: 화면 ‘10팀의 iTunes 최신 발매일’ 표(곡별 iTunes 링크).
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
```

- `tools/build_radio.py`는 `data/latest.json`의 `content-music` 순위·6곳 언급 수·4주 흐름과 `data/playlist.json`의 30초 미리듣기를 합쳐 **단일 HTML(인라인 CSS·JS)** 홈을 만듭니다. 자바스크립트 없이도 가수 10팀·노래 20곡·발견 4개·표가 그대로 보이고, 각 ‘30초 듣기’는 미리듣기 MP3 링크입니다.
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
- **GenRank.com 원문 링크**(모든 데이터 옆에 표시): 카테고리 `https://www.genrank.com/ko-kr/c/content-music`, 아티스트 `https://www.genrank.com/ko-kr/e/{slug}` (예: `/ko-kr/e/방탄소년단`), 질문 `https://www.genrank.com/ko-kr/q/{slug}`.
- 측정 주: 홈 머리말·각 표·푸터에 **2026년 12월 20일 주차**(다음 측정 12월 27일) 표시. 응답은 `data/latest.json`에 저장해 두고, 새 주 측정이 나오면 위 스크립트로 다시 받아 페이지를 다시 빌드합니다 (`hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml`, 매주 월 09:00 KST + `workflow_dispatch`).

## 3. 화면과 동작

| 기능 | 동작 | 코드 |
| --- | --- | --- |
| 가수·노래 검색 | 입력하면 10팀 20곡 중 맞는 가수만 남김, 결과 없으면 안내 + `검색어 지우기` | `tools/build_radio.py` 인라인 JS `applyFilter()` |
| 전체/해제 | 10팀 체크가 모두 꺼지면 “고른 가수가 없어 재생 목록이 비어 있습니다” + `전체 선택` | `updateEmptyList()` · `#selectall` |
| 데이터 상태 확인 | `data/latest.json`을 다시 읽어 측정 주 비교. 3초 넘으면 느린 응답 안내, 실패하면 오류 배너 + `다시 불러오기` | `checkData()` · `#slow-note` · `#error-banner` · `#retry` |
| 20곡 이어 듣기 | `▶ 20곡 이어 듣기` → 30초 미리듣기 자동 재생·다음 곡 넘김, 상단 재생 바에 제목·초·진행 막대 | `tools/build_radio.py` 인라인 JS `play()/next()` |
| 곡별 30초 듣기 | 곡 행의 `30초 듣기` (JS 없으면 MP3 링크로 재생) | `track_rows()` |
| 체크박스로 골라 듣기 | 가수 옆 체크를 끄면 재생 목록에서 빠짐 | `buildOrder()` |
| 내가 쓰는 AI로 듣기 | 칩 6개(전체 순위 + AI 6곳) → 그 AI의 언급 수 내림차순으로 가수 순서·재생 목록 재정렬 | 칩 `click` 핸들러 |
| 곡 목록 복사 | 20곡 번호 목록 + 출처·측정 주·주소를 클립보드로 | `#copy` |
| 캘린더에 매주 월요일 추가 | `ai-radio.ics` 다운로드 (RRULE:FREQ=WEEKLY;BYDAY=MO, 매주 월 08:00 KST) | `tools/build_radio.py` `ics_text` |
| 부록 페이지 | `/c/` 40개 카테고리, `/c/{key}/` 카테고리 리포트, `/b/`·`/b/{slug}/` 387개 아티스트 리포트, `/q/`·`/q/{slug}/` 400개 질문 페이지, `/w/` 관심 브랜드 보드 | `tools/build_static.py` |

### 상태 처리 (빈 결과·느린 응답·오류)

| 상황 | 화면 동작 | 코드 위치 | 스크린샷 |
| --- | --- | --- | --- |
| 홈 검색 결과 없음 | “OO와 맞는 가수·노래가 없습니다” + `검색어 지우기` → 10팀 20곡 복원 | `build_radio.py` 인라인 JS `applyFilter()` | [empty-search.png](docs/empty-search.png) |
| 재생 목록 빈 상태(체크 모두 해제) | “고른 가수가 없어 재생 목록이 비어 있습니다” + `전체 선택` | `build_radio.py` `updateEmptyList()` | — |
| 홈 응답 3초 이상 느림 | “응답이 3초 넘게 걸립니다 — data/latest.json을 다시 읽는 중입니다…” (`#slow-note`, 3,000ms 타이머) | `build_radio.py` `checkData()` | [slow-response.png](docs/slow-response.png) |
| 홈 데이터 다시 읽기 실패 | 오류 배너(`role=alert`) + `다시 불러오기`(`#retry`) → 재시도, 캐시된 목록은 유지 | `build_radio.py` `checkData()` `.catch()` | [error-state.png](docs/error-state.png) |
| 홈이 데이터를 못 불러옴 | 홈은 데이터를 HTML에 직접 넣어(정적 생성) 첫 화면 표시에는 fetch가 필요 없음. 자바스크립트 꺼짐·크롤러에도 가수 10팀·노래 20곡·발견 5개·iTunes 표가 그대로 보임 | `tools/build_radio.py` | [home-desktop.png](docs/home-desktop.png) |
| 재생 차단(브라우저 자동재생 정책) | “브라우저가 재생을 막았습니다. 곡의 30초 듣기를 눌러 주세요” 안내 | `build_radio.py` 인라인 JS `play()` | — |
| 브랜드 검색 결과 없음 | 검색어 안내 + 지우기 | `assets/app.js` `applyFilter()` | [empty-search.png](docs/empty-search.png) |
| 관심 브랜드 없음 | “아직 담은 브랜드가 없습니다” + 역검색 링크 | `assets/app.js` `renderWatchBoard()` | [watch-empty.png](docs/watch-empty.png) |
| API/데이터 로드 실패 | 오류 배너(`role=alert`) + `다시 불러오기` | `assets/app.js` `initWatch()` `.catch()` | [error-state.png](docs/error-state.png) |
| 응답이 3초 이상 느림 | “데이터를 새로 불러오는 중입니다…” 안내, 로드되면 숨김 | `assets/app.js` `initWatch()` `setTimeout(…,3000)` | [slow-response.png](docs/slow-response.png) |
| 없는 주소 | 안내 + 홈 링크 (`404.html`) | `tools/build_static.py` `build_404()` | — |

### 모바일·접근성

- 375px에서 가로 넘침 0, 곡 버튼·칩 최소 높이 40px, 재생 바는 상단 고정, `aria-label`·`aria-pressed`·`aria-live`, 브라우저 기본 포커스 링 대신 3px 빨강 포커스 표시.
- 스크린샷: `docs/home-desktop.png` · `docs/home-full.png` · `docs/mobile-home-375.png` · `docs/mobile-home-375-playing.png`
- 자동 점검: `verify/check_radio.py` — 로컬 36/36 통과(가수 10·곡 20·미리듣기 URL 20·GenRank 링크 10·AI 칩 재정렬·재생·복사·검색 필터·빈 검색 안내·빈 재생 목록 안내·데이터 상태 정상/느린 응답/오류/재시도·발견 5·iTunes 발매일 표 10행·.ics RRULE·부록 5개 주소 200·375px 넘침 0·페이지 오류 0). 결과 `evidence/radio/radio_check.json`.
- 개별 페이지 메타데이터 증거: `docs/seo-evidence.md` — 실제 생성된 `c/content-music/`, `b/방탄소년단/`, `q/islands-visit-ko/` 등의 `<title>`·`description`·`canonical`·`og:image`·`twitter:image` 발췌. 생성 코드는 `tools/build_static.py`의 `head_html()`이고 827개 페이지가 각각 고유 값을 가집니다.
- 기존 카테고리·아티스트·질문 페이지 점검: `verify/verify_site.py` (정적 827페이지·og-image·sitemap·키 미노출).

## 4. 디자인

- **방송 편성표 콘셉트**: 종이색(`#f5f1e8`) 바탕·먹색(`#191713`) 글자·규칙선(`#d8d0bf`)·빨강 신호등(`#b3261e`)·파랑 링크(`#1f4e79`). 그라데이션·이모지 아이콘·색 띠 카드·숫자 상자 격자·유리 효과 없음.
- 제목은 명조(Noto Serif KR), 수치는 등폭 정렬, 표는 가로 스크롤 래퍼. 재생 바는 상단 고정이며 ‘ON AIR’ 빨간 점으로 상태를 표시합니다.
- 화면 문구는 이번 주 실제 숫자·이름(측정 주 2026-12-20, 170회, 2위↔10위, 17→10위)만 씁니다.

## 5. 파일 구조

```
index.html               홈(이번 주 AI 라디오, 단일 파일 — CSS·JS·데이터 인라인)
ai-radio.ics             매주 월요일 반복 일정
c/index.html, c/{key}/   카테고리 40개 목차·리포트
b/index.html, b/{slug}/  아티스트 387개 목차·리포트
q/index.html, q/{slug}/  질문 400개 목차·페이지
w/index.html             관심 브랜드 보드 (localStorage)
data/latest.json         GenRank.com API v2 응답 캐시 (is_sample:false, week 2026-12-20)
data/playlist.json       iTunes 30초 미리듣기·앨범 정보 (가수 10팀 × 2곡)
data/questions.json      카테고리별 질문 목록 400개
data/brands.json         아티스트 색인 387개
tools/sync_genrank.py    GenRank 동기화 (126회)
tools/sync_questions.py  질문 동기화 (40회)
tools/make_playlist.py   iTunes 미리듣기 수집 (10회)
tools/build_static.py    부록 페이지 827개 빌드
tools/build_radio.py     홈·목차·ics 빌드
docs/                    스크린샷·API 응답 원본
verify/check_radio.py    홈 Playwright 점검
```

## 6. AI 도구와 라이선스

- AI 코딩 도구 Claude(Anthropic) — 코드·문구 초안과 검수. 데이터 수집·배포·확인은 직접 했습니다.
- 미리듣기와 앨범 정보는 Apple iTunes Search API가 제공하는 30초 샘플이며, 음원을 저장하거나 재배포하지 않습니다. 남의 코드·음악·그림은 쓰지 않았습니다. 코드는 MIT License(`LICENSE`).
