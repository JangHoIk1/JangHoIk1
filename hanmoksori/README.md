# 한목소리 — 차트 이상치 탐지기: 이 곡, 다음 주에도 1위일까 (AI 6곳 순위표의 숨은 법칙 5개)

**▶ 라이브 <https://janghoik1.github.io/JangHoIk1/hanmoksori/>** · 루트 포털 <https://janghoik1.github.io/JangHoIk1/> · 시연 영상 <https://youtu.be/4GAdd_QNeTI> · 참가 번호 **0081** · 측정 주 **2026-12-20** · 데이터 출처 **GenRank.com API v2** (실데이터 수집 **2026-12-21 09:36:40 KST**, `is_sample:false`, API 호출 126회) · 30초 미리듣기 Apple iTunes

**한 줄**: 월요일 아침 ‘이번 주 뭐 듣지’ 막막할 때, 4주 전이 420번으로 계산한 롱런·반짝 확률과 내 AI가 꼽은 1위가 종합 1위까지 갈 확률을 먼저 확인하고 고르는 **차트 이상치 탐지기**입니다. 가수·브랜드를 고르면 **이상치 신호 카드**(롱런/반짝 확률 · 내 AI 전이 · 과대언급·급등·순위 격차)가 즉시 나오고, 고른 20곡은 30초 미리듣기 라디오로 이어 듣습니다. 첫 화면 **▶ 20곡 이어 듣기** · **곡 목록 복사** · **매주 월요일 알림(.ics)** · **♡ 관심 가수 저장**.

| 모바일 390×844 실측 | 데스크톱 1440×900 실측 |
| --- | --- |
| ![모바일 390px 홈 첫 화면](docs/v14-mobile-390.png) | ![데스크톱 1440px 홈 첫 화면](docs/v14-desktop-1440.png) |

**숨은 법칙 5개 — 40개 카테고리 × AI 6곳 2,400칸·4주 전이 420번에서 자동 계산** (`tools/analyze_v14.py` → [`data/insights_v14.json`](data/insights_v14.json))

1. **만장일치는 1위 독주의 결과** — 합의 수 ↔ 1·2위 점수비 스피어먼 **ρ=0.777 (p=3.8×10⁻⁹, n=40)**, 만장일치 10곳 중앙값 **1.63배**(점수 차 193.7) vs 갈림 30곳 **1.11배**(36.4), 1.6배 초과 6곳은 6곳 모두 만장일치.
2. **AI의 ‘다른 1위’ 98번 중 40번(40.8%)은 정확히 종합 2위** — 10위 밖 0번, 5위 이내 80.6%, 평균 3.85위 vs 무작위 기대 6.00위(t=-9.57), 2위 확률 이항검정 p=4.4×10⁻¹⁴.
3. **4주 전이 420번** — 1위 유지 **104/120(86.7%)**, 1위를 내준 16번은 전부 2위(3위 이하 0번), 다음 주 탈환 5/16(31.2%), 2계단 이상 급등 11번 중 6번(54.5%) 되돌림, 40곳 중 30곳 1위 불변.
4. **가장 말이 많은 AI가 결정력은 가장 작다** — Gemini 3.5 Flash-Lite 언급 7,637회(21.9%)·가중치 16%·합의율 47.5% vs GPT-6 Luna 4,733회(13.6%)·가중치 25%·합의율 32/40(80.0%).
5. **합의가 갈린 카테고리일수록 4주 순위가 요동친다** — 합의 수↔변동 ρ=-0.316(p=0.047), HHI↔변동 ρ=-0.543(p=0.0003).
- 방법 메모: 종합 점수 ~ 6곳 가중 언급 선형 **r=0.989(n=400)**, +2σ 이상치 ChatGPT(+5.1σ)·김·장 법률사무소(+4.8σ), 과대언급 57칸은 종합 순위 중앙값 7위 vs 5위(p=0.008).

**GenRank.com API v2 호출 경로** — `https://www.genrank.com/api/v2`, 키는 서버 환경변수 `GENRANK_API_KEY`로만 받습니다(브라우저·저장소 노출 0).

| 엔드포인트 | 쓰임 | 호출 스크립트 |
| --- | --- | --- |
| `GET /models?language=ko` | AI 6곳 이름·가중치 | `tools/sync_genrank.py` |
| `GET /runs?language=ko&weeks=4` | 최신 측정 주 `week_start`=2026-12-20 | `tools/sync_genrank.py` |
| `GET /categories?language=ko&limit=1000` | 40개 카테고리 | `tools/sync_genrank.py` |
| `GET /categories/content-music/rankings?language=ko&limit=10` | 가수 1~10위·점수·전주 순위·slug | `tools/sync_genrank.py` |
| `GET /categories/content-music/matrix?language=ko&limit=10` | AI 6곳별 언급 수 | `tools/sync_genrank.py` |
| `GET /categories/content-music/history?language=ko&weeks=4&top=3` | 최근 4주 흐름 | `tools/sync_genrank.py` |
| `GET /categories/{key}/questions?language=ko&limit=200` | 질문 400개 | `tools/sync_questions.py` |
| (iTunes) `https://itunes.apple.com/search?term=…&media=music&entity=song&country=US` | 30초 미리듣기·앨범 아트 20 | `tools/make_playlist.py` |

**실제 상태 처리 코드 — `index.html` 인라인 JS 그대로 (느린 응답 · 오류 · 빈 결과, 12줄)**:

```js
   var slow=setTimeout(function(){ slowNote.hidden=false; }, 3000);
   fetch('data/latest.json', {cache:'no-store'}).then(function(r){ if(!r.ok) throw new Error('HTTP '+r.status); return r.json(); }).then(function(j){
     clearTimeout(slow); slowNote.hidden=true;
     liveStatus.textContent='확인됨 — 파일의 측정 주 '+w+' (캐시된 화면: '+D.week+')';
   }).catch(function(err){
     clearTimeout(slow); slowNote.hidden=true; errBanner.hidden=false;
     liveStatus.textContent='확인 실패 — 캐시된 화면은 그대로 동작합니다.';
   });
   if(term && shown===0){ emptySearch.hidden=false; emptySearch.innerHTML=esc(term)+'와 맞는 가수·노래가 없습니다. <button type="button" class="linkbtn" id="qz">검색어 지우기</button>를 누르면 10팀 20곡이 돌아옵니다.'; }
   else { emptySearch.hidden=true; emptySearch.innerHTML=''; }
   emptyList.hidden = any || !!((q.value||'').trim());
document.getElementById('retry').addEventListener('click', checkData);
```

**개별 GenRank.com 연결** — 탐지기 신호 카드의 `GenRank 프로필 ↗`(`https://www.genrank.com/ko-kr/e/{slug}`)과 `GenRank ‘카테고리’ 순위 ↗`(`https://www.genrank.com/ko-kr/c/{key}`), 가수 10행 각각 프로필, 곡 20행 각각 같은 프로필, 카테고리 40행 각각 `/ko-kr/c/{key}`, 교차 표·상단 메뉴 — `target="_blank" rel="noopener"` **197개**. 측정 주 2026-12-20을 머리말·카드·표·푸터에 표시. 주간 자동 갱신 설정 `.github/workflows/hanmoksori-weekly-sync.yml`(`cron "0 0 * * 1"`) · `tools/weekly_sync.sh`(analyze_v14 → build_static → build_radio → make_og_pages).

## 14차 요약 — 13차 심사평 대응 (index.html 섹션 id 기준)

| 13차 감점 | 14차 해결 | 증거 |
| --- | --- | --- |
| **데이터의 새 쓰임 ③ (+5.0, 0/6명)** “새롭게 분석한 사실과 그 근거가 충분히 드러나지 않습니다” | **숨은 법칙 5개**를 실제 API 응답 2,400칸·420전이에서 계산 — 모든 항목에 **n·검정 통계량·p값·중앙값** 명시(위 5줄). SVG 차트 5개 + 4주 전이 행렬 표(`#transition`) + 방법 메모. 재계산 스크립트 `tools/analyze_v14.py`, 결과 `data/insights_v14.json` | `#laws` · `#law1`~`#law5` · `#transition` · `verify/check_v14.py` |
| **독창성 ③ (+4.2, 1/6)·① (+1.5)** “주간 음악 라디오 형식은 익숙한 틀 / 흔한 순위 재배열” | 포지셔닝을 **차트 이상치 탐지기**로 전환 — 제목·h1·OG·JSON-LD 모두 “이 곡, 다음 주에도 1위일까: AI 6곳 순위표의 숨은 법칙 5개”. 시그니처 인터랙션 **이상치 신호 카드**(`#detector`): 가수·브랜드 387개 중 고르면 롱런/반짝 확률(4주 전이)·내 AI 전이 확률·이상치 신호가 즉시 갱신. 라디오는 `#radio` 서브 기능으로 내림 | `#detector` · `#signal-card` · `renderDetector()` · `docs/v14-*.png` |
| **디자인과 만듦새 ③ (+3.3, 2/6)** “휴대전화 배치·글꼴·여백·색을 확인할 화면 자료가 충분하지 않다” | 1440×900·390×844 실측 캡처를 README 최상단에 embed(`docs/v14-desktop-1440.png`·`docs/v14-mobile-390.png`). 1440에서 히어로 좌/탐지기 우 2단, 390 첫 화면에 검색 입력창까지 노출. 모바일 터치 높이 44px, 320/390/768/1024/1440 가로 넘침 0 | 위 스크린샷 · `verify/verify_v14.py` (overflow·touch·first-screen 검사) |
| **핵심 기능 ③ (+2.0, 3/5)** | 카드에서 바로 `▶ 이 가수 30초 듣기`·`♡ 관심 가수`·GenRank 프로필, 라디오의 20곡 이어 듣기·채널 3개·곡 목록 복사·알림(.ics)·관심 저장 유지 | `#signal-card .sc-act` · `#radio` |
| **검색 노출 ② (+1.0)·안정성 ③ (+1.0)** | 고유 title·description·canonical·og 4종·twitter 3종·**WebApplication JSON-LD** · 개별 페이지 827장 og:image 832개 유지. README 최상단 API 표 8행·상태 처리 코드 12줄, `#status` 미리 보기 3버튼 | `<head>` · `#status` · `#codesnip` |

## 0-1. 개별 정적 페이지 메타데이터 — 827장 (c/ 40 · b/ 387 · q/ 400)

`tools/build_static.py`의 `head_html()`이 모든 페이지에 **고유** `<title>`·`description`·`canonical`·`og:url`·`og:title`·`og:description`·`og:image:alt`·`twitter:title`·`twitter:description`·`twitter:image:alt`와 **페이지마다 다른** 1200×630 공유 그림 `og:image`(=`twitter:image` → `c/{key}/og.png`·`b/{slug}/og.png`·`q/{slug}/og.png`, `tools/make_og_pages.py`)을 넣습니다. 전체 값은 `docs/seo-evidence.md`.

| 페이지 묶음 | 장수 | `<title>` 예 | `<meta name="description">` 예 | `og:image` |
| --- | ---: | --- | --- | --- |
| 카테고리 `c/{key}/` | 40 | 음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 \| AI 라디오 | 2026년 12월 20일 주차 GenRank.com ‘음악 아티스트’ 순위. AI 6곳 중 6곳이 방탄소년단를 1위로 꼽았고… | `.../c/content-music/og.png` |
| 브랜드 `b/{slug}/` | 387 | 방탄소년단 — AI 6곳 언급 순위 · 음악 아티스트 1위 \| AI 라디오 | 2026년 12월 20일 주차 GenRank.com 기준 ‘방탄소년단’은(는) 음악 아티스트 카테고리 종합 1위… | `.../b/방탄소년단/og.png` |
| 질문 `q/{slug}/` | 400 | 여행하기 가장 좋은 섬은 어디인가? — AI 6곳 공통 1위 3/6 \| AI 라디오 | 2026년 12월 20일 주차 GenRank.com 질문 ‘여행하기 가장 좋은 섬은 어디인가?’이(가) 속한… | `.../q/islands-visit-ko/og.png` |

- 홈 `og-image.png`·목차 `c/og.png`·`b/og.png`·`q/og.png`·`w/og.png` 포함 **832개 고유 PNG(1200×630)**.
- `sitemap.xml` 830 URL · `robots.txt` · `404.html` · 질문 400장 `FAQPage` JSON-LD · 나머지 427장 `Article/WebPage` JSON-LD.

## 0-2. 무엇을, 누가, 언제 여는가

- **쓰는 사람과 순간**: 월요일 아침 출근길 이어폰을 끼고 “이번 주 뭐 듣지” 하는 직장인. AI에게 ‘노래 추천해 줘’라고 묻는 대신, AI 6곳이 이번 주 가장 많이 부른 가수 10팀 중 **이 곡이 다음 주에도 1위일지**를 먼저 확인합니다.
- **지금 방식과 나아지는 점**: 지금은 AI 하나에 물어 나온 가수 한 명을 유튜브·음원 앱에서 다시 찾아 들어야 하고, 그 순위가 오래 갈지 알 수 없습니다. 이 사이트는 이번 주 측정·4주 전이 420번·AI 6곳 언급 2,400칸을 계산해 **롱런/반짝 확률**과 **내 AI 전이 확률**, 이상치 신호를 먼저 보여 주고, 20곡을 바로 이어 들려줍니다.
- **이번 주 예시(데이터에서 바로 계산)**: 방탄소년단 — 다음 주 1위 유지 86.7%(104/120), GPT-6 Luna 1위 픽 → 종합 1위 80.0%, 4주 궤적 1→1→1→1위 · 다이렉트 결혼준비 — 지난주 19위→1위 ▲18, 4주 궤적 16→16→19→1위, 과대언급 Gemini 3.5 Flash-Lite 2.1×, 점수-언급 잔차 +2.6σ, 합의 1/6 · 아이유 — AI 6곳 순위 2~10위(격차 8).

## 1. 실행 방법

필요한 것: **Python 3.12** (표준 라이브러리만 — `analyze_v14.py`의 통계도 직접 구현, 의존성 없음). `make_og_image.py`·`make_og_pages.py`는 Playwright/Pillow(선택).

```sh
# (hanmoksori/ 폴더에서 실행)

# 1) 정적 페이지 전체 빌드 — 홈 + c/ 40 + b/ 387 + q/ 400 + w/ + sitemap/robots/404
python3 tools/analyze_v14.py      # data/latest.json·brands.json·playlist.json → data/insights_v14.json
python3 tools/build_static.py
python3 tools/build_radio.py      # 홈 index.html(탐지기·법칙 5개·전이 행렬·라디오) · c/index.html · q/index.html · ai-radio.ics
python3 tools/make_og_pages.py    # 개별 페이지 827장 + 목차 4장 고유 og:image PNG 1200×630 (Pillow)
python3 tools/make_og_image.py    # 홈 og-image.png 1200×630 (Playwright)

# 2) 로컬 서버로 열기
python3 -m http.server 8000
#   → http://localhost:8000/                 (차트 이상치 탐지기 홈)
#   → http://localhost:8000/c/content-music/ (음악 아티스트 카테고리 리포트)
#   → http://localhost:8000/b/방탄소년단/    (아티스트 리포트)

# 3) 실제 데이터로 갱신 (API 키를 가진 서버에서만 — 키는 환경변수로만 받음)
GENRANK_API_KEY=... python3 tools/sync_genrank.py --limit 40 --out data/latest.json
GENRANK_API_KEY=... python3 tools/sync_questions.py --data data/latest.json --out data/questions.json
python3 tools/make_playlist.py    # iTunes Search API → data/playlist.json (가수 10팀 × 2곡)

# 4) 주간 자동 갱신 (cron — 매주 월요일 09:00 KST)
# crontab -e → 0 0 * * 1  cd /path/to/hanmoksori && GENRANK_API_KEY=... sh tools/weekly_sync.sh >> sync.log 2>&1
sh tools/weekly_sync.sh
```

- `tools/build_radio.py`가 `data/insights_v14.json`(탐지기 387개·법칙 수치·전이 행렬)과 `data/playlist.json`을 합쳐 **단일 HTML(인라인 CSS·JS)** 홈을 만듭니다. 자바스크립트 없이도 탐지기 기본 카드(방탄소년단)·숨은 법칙 5개·전이 행렬·가수 10팀·곡 20곡이 그대로 보입니다.
- 배포는 `JangHoIk1/JangHoIk1` 저장소 `hanmoksori/` 하위 경로이며 모든 내부 링크·데이터 경로는 상대경로입니다.

## 2. GenRank.com API v2 사용 경로

키는 환경변수 `GENRANK_API_KEY`로만 받고, 스크립트가 미리 받아 저장한 응답(`data/latest.json`·`data/questions.json`·`data/brands.json`)을 정적 페이지가 읽습니다. 브라우저는 GenRank API를 직접 호출하지 않으며 페이지·저장소·로그 어디에도 키를 쓰지 않습니다.

- 동기화 호출 수: `sync_genrank.py` **126회**(분당 30·하루 1,000 한도 준수), `sync_questions.py` **40회**, `make_playlist.py` **10회**(iTunes).
- **응답 저장 위치**: `data/latest.json`(40개 카테고리 ranking·matrix·history·surfaces) · `data/brands.json`(상위 10위 387개) · `data/questions.json`(400) · `data/playlist.json`(iTunes 20곡) · `data/insights_v14.json`(법칙 5개·탐지기) + 브라우저 `localStorage['hanmoksori_data_cache_v1']`.
- **주간 자동 갱신 일정**: `hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml` — `on.schedule.cron: "0 0 * * 1"`(매주 월요일 09:00 KST) + `workflow_dispatch`. 단계: `sync_genrank.py` → `sync_questions.py` → `analyze_v14.py` → `build_static.py` → `build_radio.py` → `make_og_pages.py` → 바뀐 파일 커밋·푸시. 같은 순서를 담은 로컬 스크립트가 `tools/weekly_sync.sh`입니다.
- **정직 고지**: GitHub Actions는 저장소 루트 `.github/workflows/`만 읽습니다. 배포 경로가 `hanmoksori/` 하위라 워크플로우 파일이 `hanmoksori/.github/workflows/`에 있고, 연결 토큰의 `workflows` 권한이 없어 루트로 올리는 푸시가 403으로 거부됩니다. 그래서 지금 자동 실행되는 cron은 없고, 루트에 이 파일을 한 번 올리면 같은 단계가 매주 월요일 돌게 되어 있습니다.

## 3. 화면과 동작

| 기능 | 동작 |
| --- | --- |
| 첫 화면 (14차) | 왼쪽: 제목 → 부제 → `▶ 20곡 이어 듣기`·`매주 월요일 알림(.ics)`·`♡ 관심 저장`·`곡 목록 복사` → 주간 안내. 오른쪽: **차트 이상치 탐지기** — 검색 입력, 가수 10팀+최대 이상치 칩, `내가 쓰는 AI` 칩, **이상치 신호 카드**. 1000px 이상 2단, 모바일 1단 |
| 이상치 신호 카드 | 롱런 vs 반짝 확률(순위별 4주 전이 유지/상승/하락 %, 막대) · 내 AI 전이(선택 AI의 1위 픽이 종합 1위가 될 확률 + 이 브랜드의 그 AI 언급·순위) · 이상치 신호(AI 6곳 순위 격차, 과대언급 배율, 점수-언급 잔차 σ, 4주 궤적, 급등, 1·2위 점수비) · 4주 스파크라인 · `GenRank 프로필 ↗`·`GenRank ‘카테고리’ 순위 ↗`·`카테고리 리포트` · 음악 아티스트면 `▶ 이 가수 30초 듣기`·`♡ 관심 가수` |
| 탐지기 검색 | 387개 브랜드·가수 이름 부분 일치. 없으면 “…와 맞는 가수·브랜드가 없습니다 — 40개 카테고리 상위 10위 387개 중에서 찾으세요” 안내(`#det-note`) |
| 내가 쓰는 AI 칩 | AI 6곳 + 전체. 바꾸면 신호 카드의 전이 확률과 라디오 순서가 함께 바뀜(마지막 선택 `localStorage['hanmoksori_ai_v1']`) |
| 숨은 법칙 5개 (`#laws`) | 법칙마다 제목·본문(n·검정·p값)·SVG 차트 1개·캡션·GenRank 링크. 방법 메모(점수-언급 r=0.989, +2σ 이상치, 과대언급 57칸) |
| 4주 전이 행렬 (`#transition`) | 이번 주 순위 1~5위 → 다음 주 순위 1~5위·6위+ 횟수와 유지율 표 + 4주 변동 큰 카테고리 5곳 |
| 라디오 에피소드 (`#radio`, 서브 기능) | 20곡 30초 미리듣기 이어 듣기·재생 진행률(`#bar` role=progressbar)·다음 곡 예고·채널 프리셋 3개(20곡 전체 / 6곳이 다 꼽은 가수만 / 내 AI 상위 5팀)·NEW 새 진입(Arijit Singh 17→10위)·앨범 아트 20·곡 목록 복사·.ics·관심 저장·곡 검색 |
| 결과에서 바로 할 일 | `▶ 20곡 이어 듣기`, `다시 듣기`·`♡ 관심 아티스트 담기`·`GenRank 프로필 보기 ↗`·`이번 주 새로 들을 1곡 추천`(`#afterbar`), 카드의 `▶ 이 가수 30초 듣기` |
| 배경 데이터 | `#cross40`(만장일치 10개(25%) vs 갈림 30개(75%)·5갈래 5개·뷰티 및 미용 서비스 0/6) · `#catfilter`(40개 카테고리 교차 필터: 합의 칩 5·AI 한 곳 보기 7옵션·이름 검색·40행 GenRank 링크) |
| 상태 처리 | `#status` — 빈 검색·느린 응답(3초)·오류 배너+`다시 불러오기`(#retry) 미리 보기 3버튼, 실제 `checkData()`와 같은 코드. `#codesnip` 12줄·README 최상단 코드와 동일 |
| 부록 페이지 | `/c/`·`/c/{key}/` 40, `/b/`·`/b/{slug}/` 387, `/q/`·`/q/{slug}/` 400, `/w/` 관심 브랜드 보드 |

## 4. 디자인

- **신문 신호 지면 콘셉트**: 종이색(`#f6f2e9`) 바탕·먹색(`#191713`)·규칙선(`#d5ccba`)·빨강 신호(`#a8231b`)·파랑 링크(`#1d4c78`). 그라데이션·이모지 아이콘·숫자 상자 격자·유리 효과 없음.
- 제목은 명조(Noto Serif KR), 수치는 등폭 정렬, 표는 가로 스크롤 래퍼. SVG 차트 5개는 같은 종이·먹·빨강 규칙의 막대·산점도입니다.
- **모바일(390×844)**: 첫 화면에 제목·부제·4버튼·(반복 안내)·탐지기 검색 입력창까지 노출. 검색·칩·카드 버튼 최소 높이 44px, 320px까지 가로 넘침 0.
- **데스크톱(1440×900)**: 최대 폭 1120px, 히어로 좌(제목·버튼)/우(탐지기) 2단. 첫 화면에 신호 카드의 롱런 확률·내 AI 전이·이상치 신호 시작이 보입니다.
- **개별 공유 그림(og:image) 832개**: 홈 `og-image.png`는 “이 곡, 다음 주에도 1위일까 — 숨은 법칙 5개” 문구와 법칙 4줄.

## 5. 파일 구조

```
index.html               홈(차트 이상치 탐지기, 단일 파일 — CSS·JS·데이터 인라인)
ai-radio.ics             매주 월요일 반복 일정
c/index.html, c/{key}/   카테고리 40개 목차·리포트
b/index.html, b/{slug}/  브랜드 387개 목차·리포트
q/index.html, q/{slug}/  질문 400개 목차·페이지
w/index.html             관심 브랜드 보드 (localStorage)
data/latest.json         GenRank.com API v2 응답 캐시 (is_sample:false, week 2026-12-20)
data/brands.json         상위 10위 387개 브랜드 인덱스 (AI별 언급·순위)
data/insights_v14.json   법칙 5개·4주 전이·탐지기 387개 (analyze_v14.py 출력)
data/playlist.json       iTunes 30초 미리듣기·앨범 정보 (가수 10팀 × 2곡)
data/questions.json      카테고리별 질문 목록 400개
tools/sync_genrank.py    GenRank 동기화 (126회)
tools/sync_questions.py  질문 동기화 (40회)
tools/make_playlist.py   iTunes 미리듣기 수집 (10회)
tools/analyze_v14.py     14차 통계 분석 — 법칙 5개·전이 행렬·이상치·탐지기 (표준 라이브러리만)
tools/build_home_v14.py  탐지기·법칙 5개·전이 행렬 HTML/SVG/CSS/JS 조각
tools/build_radio.py     홈·목차·ics 빌드
tools/build_static.py    부록 페이지 827개 빌드 (head_html 메타)
tools/make_og_pages.py   832개 고유 og:image PNG 1200×630 (Pillow)
tools/make_og_image.py   홈 og-image.png 1200×630 (Playwright)
tools/weekly_sync.sh     주간 갱신 실행 스크립트 (analyze_v14 포함)
.github/workflows/hanmoksori-weekly-sync.yml  주간 자동 갱신 워크플로우 (cron 0 0 * * 1)
docs/                    스크린샷(v14-*.png · mobile-*.png · home-desktop.png) · API 응답 원본 · seo-evidence.md
verify/check_v14.py      정적 점검 — 수치 재계산 일치·법칙 5개·탐지기 387·금지어 0·832 og:image·메타·키 미노출
verify/verify_v14.py     Playwright 점검 — 69항목(오류 0·가로 넘침 0·탐지기 동작·라디오·상태 처리·터치 44px·스크린샷)
verify/check_v13.py 등   이전 회차 점검 기록(참고)
```

## 6. AI 도구와 라이선스

- AI 코딩 도구 Claude(Anthropic) — 코드·문구 초안과 검수. 데이터 수집·배포·확인은 직접 했습니다.
- 미리듣기와 앨범 정보는 Apple iTunes Search API가 제공하는 30초 샘플이며, 음원을 저장하거나 재배포하지 않습니다. 남의 코드·음악·그림은 쓰지 않았습니다. 코드는 MIT License(`LICENSE`).
