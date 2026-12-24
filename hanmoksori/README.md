# 한목소리 — 이번 주 AI 라디오: AI 6곳의 숨은 법칙으로 듣는 10팀 20곡

**▶ 라이브 <https://janghoik1.github.io/JangHoIk1/hanmoksori/>** · 루트 포털 <https://janghoik1.github.io/JangHoIk1/> · 시연 영상 <https://youtu.be/4GAdd_QNeTI> · 참가 번호 **0081** · 측정 주 **2026-12-20** · 데이터 출처 **GenRank.com API v2** (실데이터 수집 **2026-12-21 09:36:40 KST**, `is_sample:false`, API 호출 126회) · 30초 미리듣기 Apple iTunes

**한 줄**: 월요일 아침 ‘이번 주 뭐 듣지’ 막막할 때, AI 6곳이 가장 많이 부른 가수 10팀의 노래 20곡을 첫 화면에서 누르면 바로 이어 듣는 **주간 라디오**입니다. 곡마다 4주 전이 420번에서 계산한 롱런 확률 배지가 붙고, 왜 이 순서인지 알려 주는 숨은 법칙 5개와 4주 전이 행렬은 접이식 카드로 봅니다. 첫 화면 **▶ 20곡 이어 듣기** · **월요일 알림(.ics)** · **♡ 관심 저장** · **곡 목록 복사** · **Top 10 앨범 아트 그리드**.

| 모바일 390×844 실측 | 데스크톱 1440×900 실측 |
| --- | --- |
| ![모바일 390px 홈 첫 화면](docs/v15-mobile-390.png) | ![데스크톱 1440px 홈 첫 화면](docs/v15-desktop-1440.png) |

![재생 중 — 곡마다 롱런 확률 배지](docs/v15-playing.png)

**15차 핵심 — 13차의 라디오 첫 화면 복구 + 14차의 실데이터 자산 유지** (13차 `d8472da` 59.4 → 14차 `ebcc56c` 53.5: 독창성 0 · 사용자와 문제 5.8 · 디자인 4.8)
- **첫 화면(390×844·1440×900)**: 긴 설명문·칩 나열 없이 제목 한 줄·부제 한 문단·`▶ 20곡 이어 듣기`·**이번 주 Top 10 앨범 아트 그리드**(데스크톱 5×2, 모바일 2열)만. 카드를 누르면 그 가수의 첫 곡이 즉시 재생되고(`#artgrid .artcard` → `play()`), `#nowbar`에 현재 곡과 배지가 붙습니다. 390×844 첫 화면에 h1·재생 버튼·앨범 아트 첫 줄(카드 2장 전체)까지 들어옵니다.
- **곡마다 한 줄 배지 — 라디오 청취 경험 안의 데이터**: 방탄소년단 `만장일치 6/6 · 롱런 확률 86.7% (1위 유지 104/120)` · 임영웅 `4주 연속 2위 · 롱런 확률 75.0% (2위 유지 90/120)` · Bad Bunny `4주 궤적 4→5→3→3 · 롱런 확률 73.3% (88/120)` · Taylor Swift `4주 궤적 5→3→4→4 · 롱런 확률 33.3% (13/39)` · 블랙핑크 `4주 궤적 3→4→5→5 · 롱런 확률 25.0% (4/16)` · The Beatles `AI별 3위↔9위 · 견해차 6계단` · 송가인 `6위↔9위 · 3계단` · 아이유 `2위↔10위 · 가장 갈린 픽 8계단` · Shakira `5위↔10위 · 5계단` · Arijit Singh `지난주 17위→10위 ▲7 새 진입`. 앨범 카드(`.arttag`·`.artstat`)·가수 행(`.a-badge`)·재생 바(`#nowbadge`)에 같은 배지가 붙고, 값은 모두 `data/insights_v14.json`에서 계산합니다(`tools/build_home_v15.py → music_badges()`).
- **왜 이 순서일까? — 접이식 카드(`#laws`, `#transition`)**: 14차의 숨은 법칙 5개(수치·n·p값·SVG 5개)와 4주 전이 행렬을 `<details>` 카드 6장 + 방법 메모로 유지. 라디오 플레이어 아래에 접혀 있어 첫 화면 길이를 늘리지 않습니다. 첫 카드(01)만 열려 있고 나머지는 클릭·앵커(`#law2`…`#transition`)로 펼칩니다.
- **롱런 확률 조회(`#forecast`)**: 14차 신호 카드를 명칭 전환 — 387개 가수·브랜드를 고르면 롱런/반짝 확률·내 AI 전이·과대언급·잔차가 즉시. 14차의 제목·헤더는 걷어냈습니다.
- **디자인**: 종이(`#f5f1e8`)·먹(`#191713`)·빨강 신호(`#b3261e`) 지면 + 앨범 아트 카드의 그림자·라운드·호버, 390/1440 실측 캡처 재촬영(`docs/v15-*.png`).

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

![숨은 법칙 5개 — 접이식 카드](docs/v15-laws.png)

![4주 전이 행렬 — 접이식 카드](docs/v15-transition.png)

**개별 GenRank.com 연결** — 라디오 가수 10행 각각 `GenRank 프로필 보기 ↗`(`https://www.genrank.com/ko-kr/e/{slug}`), 곡 20행 각각 같은 프로필, 롱런 확률 카드의 `GenRank 프로필 ↗`·`GenRank ‘카테고리’ 순위 ↗`(`https://www.genrank.com/ko-kr/c/{key}`), 카테고리 40행 각각 `/ko-kr/c/{key}`, 교차 표·상단 메뉴 — `target="_blank" rel="noopener"` **197개**. 측정 주 2026-12-20을 머리말·카드·표·푸터에 표시. 주간 자동 갱신 설정 `.github/workflows/hanmoksori-weekly-sync.yml`(`cron "0 0 * * 1"`) · `tools/weekly_sync.sh`(analyze_v14 → build_static → build_radio → make_og_pages).

## 15차 요약 — 14차 심사평 대응 (index.html 섹션 id 기준)

| 14차 감점 | 15차 해결 | 증거 |
| --- | --- | --- |
| **독창성 0 (6명 중 0/0/0)** “핵심이 AI 6곳의 순위·언급 비교와 1위 확률 화면이라 흔한 형식” | **라디오 정체성 복구** — 제목·h1·OG·JSON-LD를 `이번 주 AI 라디오 — AI 6곳의 숨은 법칙으로 듣는 10팀 20곡`으로. 14차의 제목·헤더(순위 분석 중심)를 걷어내고, 그 카드는 라디오 아래 ‘롱런 확률 조회’로 내림. **곡마다 롱런 확률 배지**로 통계를 청취 경험 안에 녹임 | `#artgrid` · `.artcard` · `#nowbadge` · `#laws` |
| **사용자와 문제 5.8 (③ 0.8/5, 1명)** “첫 화면이 설명과 칩 목록으로 길게 시작해 바로 행동하기보다 읽어야 함” | **첫 화면 = 원클릭 재생 + 앨범 아트 그리드** — 제목 한 줄·부제 한 문단·`▶ 20곡 이어 듣기`·앨범 아트 10장. 칩(채널 3·AI 7)·검색은 라디오 섹션으로 내림. 390×844 첫 화면에 h1·재생 버튼·앨범 아트 첫 줄까지 | `docs/v15-mobile-390.png` · `docs/v15-desktop-1440.png` · `verify/verify_v15.py` (첫 화면 검사) |
| **디자인과 만듦새 4.8 (③ 0.8/5, 1명)** “모바일 배치·글꼴·여백을 확인할 근거 부족” | 390×844·1440×900 실측 캡처를 README 최상단에 embed(`docs/v15-desktop-1440.png`·`docs/v15-mobile-390.png`·`docs/v15-playing.png`). 앨범 아트 카드 그림자·라운드·호버, 배지 타이포, 320/390/768/1024/1440 가로 넘침 0, 터치 44px | 위 스크린샷 · `docs/v15-*.png` |
| **데이터의 새 쓰임 8.2 유지 (③ 4.2/5, 5명)** “숨은 법칙 5개는 근거가 있으나 뚜렷이 눈에 띄지 않음” | **접이식 카드「왜 이 순서일까? — AI 6곳이 들려준 숨은 법칙 5개」** + 4주 전이 행렬을 그대로 보존(수치·n·p값·SVG 5개·방법 메모). 곡 배지·등장 링크(`#law2` 등)로 라디오와 연결 | `#laws` · `#law1`~`#law5` · `#transition` |
| **핵심 기능 7.5 (③ 2.5/5) · 검색 9.5 · GenRank 연결 9.2 · 안정성 8.5 유지** | 30초 듣기·이어 듣기·채널 3·AI 칩·곡 검색·NEW 표시·복사·.ics·관심 저장 유지. 827장 메타 고유·832개 og:image·`target="_blank"` 197개·측정 주·상태 처리(빈 검색·느린 응답·오류) 유지. README 최상단 API 표 8행·코드 12줄 | `<head>` · `#radio` · `#status` · `#codesnip` |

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

- **쓰는 사람과 순간**: 월요일 아침 출근길 이어폰을 끼고 “이번 주 뭐 듣지” 하는 직장인. AI에게 ‘노래 추천해 줘’라고 묻는 대신, AI 6곳이 이번 주 가장 많이 부른 가수 10팀의 노래 20곡을 **누르면 바로** 이어 듣고, 곡마다 붙은 롱런 확률 배지(방탄소년단 `만장일치 6/6 · 롱런 확률 86.7%`)로 “이 곡이 오래 갈지”를 같이 봅니다.
- **지금 방식과 나아지는 점**: 지금은 AI 하나에 물어 나온 가수 한 명을 유튜브·음원 앱에서 다시 찾아 들어야 하고, 그 순위가 오래 갈지 알 수 없습니다. 이 사이트는 첫 화면 앨범 아트 10장을 누르면 30초 미리듣기가 바로 재생되고, 4주 전이 420번에서 계산한 롱런 확률·4주 궤적·AI별 격차를 배지로 보여 주며, 왜 그 순서인지는 접이식 「숨은 법칙 5개」 카드로 확인합니다.
- **이번 주 예시(데이터에서 바로 계산)**: 방탄소년단 — 만장일치 6/6, 다음 주 1위 유지 86.7%(104/120), 4주 궤적 1→1→1→1위 · 임영웅 — 4주 연속 2위, 2위 유지 75.0%(90/120) · 아이유 — AI 6곳 순위 2~10위(격차 8), 가장 갈린 픽 · Arijit Singh — 지난주 17위→10위 ▲7 새 진입 · 다이렉트 결혼준비 — 지난주 19위→1위 ▲18(4주 궤적 16→16→19→1위).

## 1. 실행 방법

필요한 것: **Python 3.12** (표준 라이브러리만 — `analyze_v14.py`의 통계도 직접 구현, 의존성 없음). `make_og_image.py`·`make_og_pages.py`는 Playwright/Pillow(선택).

```sh
# (hanmoksori/ 폴더에서 실행)

# 1) 정적 페이지 전체 빌드 — 홈 + c/ 40 + b/ 387 + q/ 400 + w/ + sitemap/robots/404
python3 tools/analyze_v14.py      # data/latest.json·brands.json·playlist.json → data/insights_v14.json
python3 tools/build_static.py
python3 tools/build_radio.py      # 홈 index.html(라디오 첫 화면·앨범 아트 그리드·곡 배지·접이식 법칙 5개·전이 행렬·롱런 확률 조회) · c/index.html · q/index.html · ai-radio.ics
python3 tools/make_og_pages.py    # 개별 페이지 827장 + 목차 4장 고유 og:image PNG 1200×630 (Pillow)
python3 tools/make_og_image.py    # 홈 og-image.png 1200×630 (Playwright)

# 2) 로컬 서버로 열기
python3 -m http.server 8000
#   → http://localhost:8000/                 (이번 주 AI 라디오 홈)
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

- `tools/build_radio.py`가 `data/insights_v14.json`(법칙 수치·전이 행렬·롱런 확률 조회 387개)과 `data/playlist.json`을 합쳐 **단일 HTML(인라인 CSS·JS)** 홈을 만듭니다. 자바스크립트 없이도 앨범 아트 10장·가수 10팀·곡 20곡·배지·숨은 법칙 5개(접힌 `<details>` 안)·전이 행렬·롱런 확률 카드가 그대로 들어 있습니다.
- 배포는 `JangHoIk1/JangHoIk1` 저장소 `hanmoksori/` 하위 경로이며 모든 내부 링크·데이터 경로는 상대경로입니다.

## 2. GenRank.com API v2 사용 경로

키는 환경변수 `GENRANK_API_KEY`로만 받고, 스크립트가 미리 받아 저장한 응답(`data/latest.json`·`data/questions.json`·`data/brands.json`)을 정적 페이지가 읽습니다. 브라우저는 GenRank API를 직접 호출하지 않으며 페이지·저장소·로그 어디에도 키를 쓰지 않습니다.

- 동기화 호출 수: `sync_genrank.py` **126회**(분당 30·하루 1,000 한도 준수), `sync_questions.py` **40회**, `make_playlist.py` **10회**(iTunes).
- **응답 저장 위치**: `data/latest.json`(40개 카테고리 ranking·matrix·history·surfaces) · `data/brands.json`(상위 10위 387개) · `data/questions.json`(400) · `data/playlist.json`(iTunes 20곡) · `data/insights_v14.json`(법칙 5개·롱런 확률) + 브라우저 `localStorage['hanmoksori_data_cache_v1']`.
- **주간 자동 갱신 일정**: `hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml` — `on.schedule.cron: "0 0 * * 1"`(매주 월요일 09:00 KST) + `workflow_dispatch`. 단계: `sync_genrank.py` → `sync_questions.py` → `analyze_v14.py` → `build_static.py` → `build_radio.py` → `make_og_pages.py` → 바뀐 파일 커밋·푸시. 같은 순서를 담은 로컬 스크립트가 `tools/weekly_sync.sh`입니다.
- **정직 고지**: GitHub Actions는 저장소 루트 `.github/workflows/`만 읽습니다. 배포 경로가 `hanmoksori/` 하위라 워크플로우 파일이 `hanmoksori/.github/workflows/`에 있고, 연결 토큰의 `workflows` 권한이 없어 루트로 올리는 푸시가 403으로 거부됩니다. 그래서 지금 자동 실행되는 cron은 없고, 루트에 이 파일을 한 번 올리면 같은 단계가 매주 월요일 돌게 되어 있습니다.

## 3. 화면과 동작

| 기능 | 동작 |
| --- | --- |
| 첫 화면 (15차) | 왼쪽: 제목 한 줄(`이번 주 AI 라디오 — AI 6곳의 숨은 법칙으로 듣는 10팀 20곡`) → 부제 한 문단 → `▶ 20곡 이어 듣기`·`월요일 알림 (.ics)`·`♡ 관심 저장`·`곡 목록 복사` → 주간 안내(다음 갱신 카운트다운·지난주 변동). 오른쪽: **이번 주 Top 10 앨범 아트 그리드**(5×2) — 카드마다 순위·가수·배지 2줄(`만장일치 6/6` / `롱런 확률 86.7%`). 1000px 이상 2단, 모바일 1단(2열 그리드) |
| 앨범 아트 카드 → 바로 재생 | `.artcard` 클릭 → 그 가수의 첫 곡이 즉시 재생, 카드 `.is-playing`·`aria-pressed` 갱신, `#nowbar`에 곡 제목·`#nowbadge`(한 줄 배지)·`1 / 20`·진행률·`#afterbar`(다시 듣기·♡·GenRank 프로필·1곡 추천) |
| 곡 배지 | 가수 행 `.a-badge`·앨범 카드 `.arttag`/`.artstat`·재생 바 `#nowbadge` — `만장일치 6/6 · 롱런 확률 86.7% (1위 유지 104/120)` 처럼 4주 전이·4주 궤적·AI별 격차·새 진입에서 계산 |
| 라디오 채널 3개 | `1채널 · 20곡 전체` · `2채널 · 6곳이 다 꼽은 가수만 (방탄소년단 2곡)` · `3채널 · 내 AI 채널 — GPT-6 Luna 상위 5팀 10곡`. 누르면 해당 가수만 체크하고 첫 곡부터 즉시 재생 |
| 내가 쓰는 AI 칩 · 검색 | AI 6곳 + 전체. 바꾸면 그 AI 언급 순으로 목록 재정렬 + `#forecast`의 ‘내 AI 전이’ 갱신(마지막 선택 `localStorage['hanmoksori_ai_v1']`). `가수·노래 찾기` 입력으로 필터, 빈 결과 안내(`#empty-search`)와 `검색어 지우기` |
| 재생 목록 | 가수 10팀 × 2곡 = 20곡 30초 미리듣기. 재생 진행률(`#bar` role=progressbar)·다음 곡 예고(`#nextup`)·연속 재생·NEW 새 진입(Arijit Singh 17→10위)·앨범 아트 20·곡 목록 복사·.ics·관심 저장 |
| 왜 이 순서일까? (`#laws`) | 접이식 카드 5장 — 01 만장일치는 1위 독주(ρ=0.777·p=3.8×10⁻⁹·n=40) 02 AI의 반전 픽 98번 중 40번(40.8%)은 정확히 종합 2위 03 4주 전이 420번 1위 유지 104/120(86.7%) 04 말 많은 AI가 결정력은 작다 05 합의가 갈릴수록 요동. 각 카드에 수치·n·p값·SVG 차트 1개. 첫 카드만 열림, 나머지는 클릭·앵커로 펼침 |
| 4주 전이 행렬 (`#transition`) | 접이식 카드 — 이번 주 순위 1~5위 → 다음 주 순위 1~5위·6위+ 횟수와 유지율 표 + 4주 변동 큰 카테고리 5곳 |
| 롱런 확률 조회 (`#forecast`) | 387개 가수·브랜드 검색(부분 일치)·칩 11개(음악 10팀+최대 이상치 다이렉트 결혼준비 ▲18). 기본 카드 방탄소년단 — 다음 주 1위 유지 86.7%·GPT-6 Luna 1위 픽 → 종합 1위 80.0%·4주 궤적 1→1→1→1위·4주 스파크라인·`▶ 이 가수 30초 듣기`·`♡ 관심 가수` |
| 배경 데이터 | `#cross40`(만장일치 10개(25%) vs 갈림 30개(75%)·5갈래 5개·뷰티 및 미용 서비스 0/6) · `#catfilter`(40개 카테고리 교차 필터: 합의 칩 5·AI 한 곳 보기 7옵션·이름 검색·40행 GenRank 링크) |
| 상태 처리 | `#status` — 빈 검색·느린 응답(3초)·오류 배너+`다시 불러오기`(#retry) 미리 보기 3버튼, 실제 `checkData()`와 같은 코드. `#codesnip` 12줄·README 최상단 코드와 동일 |
| 부록 페이지 | `/c/`·`/c/{key}/` 40, `/b/`·`/b/{slug}/` 387, `/q/`·`/q/{slug}/` 400, `/w/` 관심 브랜드 보드 |

## 4. 디자인

- **신문 신호 지면 콘셉트**: 종이색(`#f5f1e8`) 바탕·먹색(`#191713`)·규칙선(`#d8d0bf`)·빨강 신호(`#b3261e`)·파랑 링크(`#1f4e79`). 그라데이션·이모지 아이콘·숫자 상자 격자·유리 효과 없음.
- 제목은 명조(Noto Serif KR), 수치는 등폭 정렬, 표는 가로 스크롤 래퍼. SVG 차트 5개는 같은 종이·먹·빨강 규칙의 막대·산점도입니다.
- **앨범 아트 그리드**: 카드 테두리 1.5px 먹색·라운드 4px·그림자, 순위 배지(1위는 빨강)·재생 원형 버튼·호버 시 살짝 떠오름, 재생 중 카드는 빨간 테두리와 빨간 재생 버튼.
- **모바일(390×844)**: 첫 화면에 제목·부제·재생 버튼·앨범 아트 첫 줄(2장 전체)까지 노출. 보조 버튼 3개는 한 줄, 터치 최소 44px, 320px까지 가로 넘침 0.
- **데스크톱(1440×900)**: 최대 폭 1120px, 히어로 좌(제목·버튼)/우(앨범 아트 5×2) 2단, 첫 화면에 재생 바(`#nowbar`)까지 들어옵니다.
- **개별 공유 그림(og:image) 832개**: 홈 `og-image.png`는 “이번 주 AI 라디오 — AI 6곳의 숨은 법칙으로 듣는 10팀 20곡” 문구와 법칙 4줄.

## 5. 파일 구조

```
index.html               홈(이번 주 AI 라디오, 단일 파일 — CSS·JS·데이터 인라인)
ai-radio.ics             매주 월요일 반복 일정
c/index.html, c/{key}/   카테고리 40개 목차·리포트
b/index.html, b/{slug}/  브랜드 387개 목차·리포트
q/index.html, q/{slug}/  질문 400개 목차·페이지
w/index.html             관심 브랜드 보드 (localStorage)
data/latest.json         GenRank.com API v2 응답 캐시 (is_sample:false, week 2026-12-20)
data/brands.json         상위 10위 387개 브랜드 인덱스 (AI별 언급·순위)
data/insights_v14.json   법칙 5개·4주 전이·롱런 확률 387개 (analyze_v14.py 출력)
data/playlist.json       iTunes 30초 미리듣기·앨범 정보 (가수 10팀 × 2곡)
data/questions.json      카테고리별 질문 목록 400개
tools/sync_genrank.py    GenRank 동기화 (126회)
tools/sync_questions.py  질문 동기화 (40회)
tools/make_playlist.py   iTunes 미리듣기 수집 (10회)
tools/analyze_v14.py     14차 통계 분석 — 법칙 5개·전이 행렬·이상치·롱런 확률 387개 (표준 라이브러리만)
tools/build_home_v14.py  법칙 5개·전이 행렬 SVG/CSS 원본 조각 (15차가 재사용)
tools/build_home_v15.py  15차 조각 — 곡 배지(music_badges)·앨범 아트 그리드·접이식 법칙 카드·전이 행렬 카드·롱런 확률 조회·CSS/JS
tools/build_radio.py     홈·목차·ics 빌드 (15차 첫 화면: 라디오 + 앨범 아트 그리드)
tools/build_static.py    부록 페이지 827개 빌드 (head_html 메타)
tools/make_og_pages.py   832개 고유 og:image PNG 1200×630 (Pillow)
tools/make_og_image.py   홈 og-image.png 1200×630 (Playwright)
tools/weekly_sync.sh     주간 갱신 실행 스크립트 (analyze_v14 포함)
.github/workflows/hanmoksori-weekly-sync.yml  주간 자동 갱신 워크플로우 (cron 0 0 * * 1)
docs/                    스크린샷(v15-*.png · v14-*.png · mobile-*.png · home-desktop.png) · API 응답 원본 · seo-evidence.md
verify/check_v15.py      정적 점검 — 수치 재계산 일치·법칙 5개·배지 10·접이식 카드·금지어 0·832 og:image·메타·키 미노출
verify/verify_v15.py     Playwright 점검 94/94 — 로컬·배포(오류 0·가로 넘침 0·첫 화면·앨범 카드 재생·배지·접이식 카드·라디오·상태 처리·터치 44px·스크린샷)
verify/check_v14.py 등   이전 회차 점검 기록(참고)
```

## 6. AI 도구와 라이선스

- AI 코딩 도구 Claude(Anthropic) — 코드·문구 초안과 검수. 데이터 수집·배포·확인은 직접 했습니다.
- 미리듣기와 앨범 정보는 Apple iTunes Search API가 제공하는 30초 샘플이며, 음원을 저장하거나 재배포하지 않습니다. 남의 코드·음악·그림은 쓰지 않았습니다. 코드는 MIT License(`LICENSE`).
