# 장호익 공개 작업 저장소

## 🚀 한목소리 — 이번 주 AI 라디오: AI 6곳의 숨은 법칙으로 듣는 10팀 20곡 (GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작, 16차 · 참가 번호 0081)

**▶ 라이브 사이트: <https://janghoik1.github.io/JangHoIk1/hanmoksori/>** · **루트 포털: <https://janghoik1.github.io/JangHoIk1/>** · 시연 영상: <https://youtu.be/4GAdd_QNeTI> · 데이터 출처: **GenRank.com API v2** (측정 주 **2026-12-20**, 실데이터 수집 **2026-12-21 09:36:40 KST**, `is_sample:false`, API 호출 126회) · 30초 미리듣기: Apple iTunes

**▶ [작품 전용 README — 스크린샷·인라인 근거 스트립·AI 6곳 갈림 지도·앨범 아트 그리드·곡 배지 근거·숨은 법칙 5개·주간 갱신·API 호출 경로 표·상태 처리 코드 12줄·실행 방법](hanmoksori/README.md)**

| 모바일 390×844 실측 | 데스크톱 1440×900 실측 |
| --- | --- |
| ![모바일 390px 홈 첫 화면](hanmoksori/docs/v16-mobile-390.png) | ![데스크톱 1440px 홈 첫 화면](hanmoksori/docs/v16-desktop-1440.png) |

![인라인 근거 스트립 — 접지 않고 상시 노출되는 숨은 법칙 5개 수치와 AI 6곳 갈림 지도](hanmoksori/docs/v16-findings.png)

![재생 중 — 곡마다 롱런 확률 배지 + 근거 툴팁](hanmoksori/docs/v16-playing.png)

**한 줄 소개**: 월요일 아침 ‘뭐 듣지’ 막막할 때, AI 6곳이 가장 많이 부른 가수 10팀의 노래 20곡을 첫 화면에서 누르면 바로 이어 듣는 **주간 라디오**입니다. 곡마다 4주 전이 420번에서 계산한 롱런 확률 배지가 붙고(`만장일치 6/6 · 롱런 확률 86.7%`), 첫 화면 바로 아래 **인라인 근거 스트립**(`#findings`)이 숨은 법칙 5개의 문장·수치(ρ·p·n·배수)를 접지 않고 보여 주며, **AI 6곳이 어디서 갈렸나**(`#spreadmap`) 순위 범위 미니 바로 차이를 드러냅니다. 첫 화면 **▶ 20곡 이어 듣기** · **월요일 알림(.ics)** · **♡ 관심 저장** · **곡 목록 복사** · **Top 10 앨범 아트 그리드**.

**16차 보완(12-26)** — 15차 심사평(56.5/80 · 데이터의 새 쓰임 5.8 · GenRank 연결 8.9 · 디자인 4.8 · 독창성 1.5) 대응, 잃은 두 항목 복구 + 차이를 한눈에:
- **① 데이터의 새 쓰임 복구 — 접지 않고 상시 노출되는 인라인 분석 스트립(`#findings`)**: 15차에서 접이식 카드 안에만 있던 숨은 법칙 5개의 발견 문장과 수치를 `<details>` 밖으로 올렸습니다. 01 만장일치는 1위 독주의 결과 **ρ=0.777 (p=3.8×10⁻⁹, n=40)** · 만장일치 **1.63배** vs 갈림 1.11배 · 1.6배 초과 6곳 모두 만장일치 ② AI의 ‘반전 픽’ 98번 중 **40번(40.8%)**은 정확히 종합 2위 (p=4.3×10⁻¹⁴, 평균 3.85위 vs 6.00위 t=-9.57, 10위 밖 0번) ③ 4주 전이 420번 — 1위 유지 **104/120 (86.7%)**, 1→3위 이하 0번, 탈환 5/16(31.2%), 급등 11번 중 6번(54.5%) 되돌림 ④ 가장 말이 많은 AI가 결정력은 가장 작다 — Gemini 3.5 Flash-Lite 21.9% 언급·가중치 16%·합의율 47.5% vs GPT-6 Luna 13.6%·25%·32/40(80.0%) ⑤ 합의가 갈린 카테고리일수록 요동 **ρ=-0.316 (p=0.047)** · HHI↔변동 ρ=-0.543 (p=2.9×10⁻⁴) · 가장 요동친 곳 웨딩 및 이벤트 서비스 34계단. 항목마다 그 데이터의 GenRank 개별 링크와 상세 카드 앵커(`#law1`~`#law5`)가 붙습니다.
- **② 곡 배지 옆 근거 한 줄·툴팁**: 앨범 카드 `title` 툴팁(`근거: 4주 전이 120번 중 1위→1위 104번(86.7%) · AI 6곳 모두 1위 · 4주 궤적 1→1→1→1위`), 재생 바 `#nowbadge`의 `title`, 가수 행 `.a-why` 10줄, 히어로 `#hero-evidence` 한 줄(“근거 40개 카테고리 2,400칸·4주 전이 420번 → ρ=0.777 (p=3.8×10⁻⁹, n=40) · 만장일치 1.63배 vs 갈림 1.11배 · 반전 픽 40.8%=종합 2위 · 1위 유지 104/120(86.7%) · 합의↔변동 ρ=-0.316”). 첫 화면 흐름(제목 한 줄·재생 버튼·앨범 아트 그리드)은 그대로 — 390×844 첫 화면에 h1·버튼·앨범 카드 첫 줄·근거 한 줄까지.
- **③ 독창성 — AI 6곳이 어디서 갈렸나(`#spreadmap`)**: 이번 주 10팀이 AI 6곳에서 받은 순위 범위를 1~10위 눈금 미니 바 10줄로 — 아이유 2↔10위(8계단, Claude Haiku 5.5 2위 ↔ GPT-6 Luna 10위) · The Beatles 3↔9위(6) · 블랙핑크 2↔7위(5) · Shakira 5↔10위(5) · Bad Bunny 3↔7위(4) · 임영웅 2↔5위(3) · Taylor Swift 3↔6위(3) · 송가인 6↔9위(3) · Arijit Singh 8↔10위(2) · 방탄소년단 6곳 모두 1위(0계단). 아래 **합의 vs 4주 변동** 미니 바 — 만장일치 10개 카테고리 변동 중앙값 **0계단** vs 갈림 30개 **4계단** (ρ=-0.316).
- **④ GenRank 연결 — 주간 갱신 주기·실행 방법(`#weekly`)**: 매주 월요일 09:00 KST `cron 0 0 * * 1` → `tools/weekly_sync.sh` / GitHub Actions 워크플로 `hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml`(`on.schedule.cron "0 0 * * 1"` + `workflow_dispatch` → `sync_genrank.py` → `sync_questions.py` → `analyze_v14.py` → `build_static.py` → `build_radio.py` → `make_og_pages.py` → 커밋·푸시). **정직 고지**: GitHub Actions는 저장소 루트 `.github/workflows/`만 읽고, 연결 토큰의 `workflows` 권한 부족으로 루트 등록은 403 — 루트에 같은 파일을 한 번 올리면 자동 실행되고, 그 전까지는 `tools/weekly_sync.sh` cron 한 줄이 같은 순서를 실행합니다. 히어로 `.ics`·카운트다운도 09:00 KST로 통일.
- **⑤ 디자인과 만듦새**: `hanmoksori/docs/v16-*.png` 14장(390×844·1440×900 실측) · 히어로 lede 2줄·근거 한 줄·주간 안내 2줄로 압축 · 320/390/768/1024/1280/1440 가로 넘침 0 · 터치 44px.
- **유지·강화**: 결과에서 바로 할 일(30초 듣기·이어 듣기·♡ 관심 담기·GenRank 프로필·곡 목록 복사·알림 .ics) · 라디오 채널 3개 · 내가 쓰는 AI 칩 7 · 가수·노래 검색 · NEW 새 진입(Arijit Singh 17→10위) · 개별 GenRank.com 링크 **213개** · 측정 주 2026-12-20 · 정적 페이지 831장 · 고유 og:image **832개** · 상태 처리(빈 검색·느린 응답 3초·오류 배너+다시 불러오기) · README 최상단 상태 처리 코드 12줄.
- **자동 점검**: `verify/verify_v16.py`(Playwright) **141/141**(로컬·배포) · `verify/check_v16.py` **244/244**.

**GenRank.com API v2 호출 경로** (`https://www.genrank.com/api/v2`, 키는 서버 환경변수 `GENRANK_API_KEY`로만):

| 엔드포인트 | 쓰임 | 스크립트 |
| --- | --- | --- |
| `GET /models?language=ko` · `GET /runs?language=ko&weeks=4` · `GET /categories?language=ko&limit=1000` | AI 6곳·최신 측정 주·40개 카테고리 | `tools/sync_genrank.py` |
| `GET /categories/content-music/rankings?language=ko&limit=10` · `/matrix?language=ko&limit=10` · `/history?language=ko&weeks=4&top=3` | 가수 1~10위·AI 6곳 언급 수·4주 흐름 | `tools/sync_genrank.py` |
| `GET /categories/{key}/questions?language=ko&limit=200` | 질문 400개 | `tools/sync_questions.py` |
| `https://itunes.apple.com/search?term=…&media=music&entity=song&country=US` | 30초 미리듣기·앨범 아트 | `tools/make_playlist.py` |

**실제 상태 처리 코드 — `hanmoksori/index.html` 인라인 JS 그대로 (느린 응답·오류·빈 결과, 12줄)**:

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

### 개별 주소 (항목마다 따로 열리는 정적 HTML — 해시 주소 아님)

| 페이지 | 주소 |
| --- | --- |
| 한목소리 — 이번 주 AI 라디오(홈) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/> |
| 인라인 근거 스트립 · AI 6곳 갈림 지도 | <https://janghoik1.github.io/JangHoIk1/hanmoksori/#findings> · <https://janghoik1.github.io/JangHoIk1/hanmoksori/#spreadmap> |
| 주간 갱신 주기·실행 방법 | <https://janghoik1.github.io/JangHoIk1/hanmoksori/#weekly> |
| 접이식 숨은 법칙 5개 · 4주 전이 행렬 | <https://janghoik1.github.io/JangHoIk1/hanmoksori/#laws> · <https://janghoik1.github.io/JangHoIk1/hanmoksori/#transition> |
| 롱런 확률 조회 (387개) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/#forecast> |
| 40개 카테고리 교차 필터 (배경 데이터) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/#catfilter> |
| 카테고리 목차·리포트 **40개** (예: 음악 아티스트) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/c/> · <https://janghoik1.github.io/JangHoIk1/hanmoksori/c/content-music/> |
| 브랜드 리포트 **387개** (예: 방탄소년단) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/b/%EB%B0%A9%ED%83%84%EC%86%8C%EB%85%84%EB%8B%A8/> |
| 질문 페이지 **400개** (예: 여행하기 가장 좋은 섬은 어디인가?) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/q/islands-visit-ko/> |
| 브랜드 찾기 (387개) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/b/> |
| 관심 브랜드 보드 (localStorage) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/w/> |
| 주간 캘린더 `.ics` | <https://janghoik1.github.io/JangHoIk1/hanmoksori/ai-radio.ics> |
| 공유 이미지 `og:image` (홈 1200×630) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png> |
| **페이지마다 다른 공유 이미지** (827장 + 목차 4장) | 예: <https://janghoik1.github.io/JangHoIk1/hanmoksori/c/content-music/og.png> · `b/{slug}/og.png` · `q/{slug}/og.png` |
| 주간 자동 갱신 워크플로우 | [`hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml`](hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml) (`cron "0 0 * * 1"` 매주 월 09:00 KST + `workflow_dispatch` · 루트 등록은 `workflows` 권한 403 · 같은 순서의 로컬 스크립트 `hanmoksori/tools/weekly_sync.sh`) |
| 사이트맵 · 로봇 · 404 | [`hanmoksori/sitemap.xml`](hanmoksori/sitemap.xml) · [`hanmoksori/robots.txt`](hanmoksori/robots.txt) · [`hanmoksori/404.html`](hanmoksori/404.html) |

개별 정적 페이지 827장(`c/` 40 + `b/` 387 + `q/` 400)은 모두 고유 `<title>`·`description`·`canonical`·`og:image:alt`를 가지고(질문 400장은 `FAQPage` JSON-LD), **각 페이지의 `<meta property="og:image">`가 페이지마다 다른 1200×630 PNG**(`c/{key}/og.png`·`b/{slug}/og.png`·`q/{slug}/og.png`)입니다. 홈 `og-image.png`·목차 4장까지 **832개 고유 PNG**.

### 실행 방법 (로컬 빌드·실행)

```sh
# hanmoksori/ 폴더에서 — Python 3.12 표준 라이브러리만 사용
python3 tools/analyze_v14.py       # data/latest.json·brands.json·playlist.json → data/insights_v14.json (법칙 5개·전이 행렬·롱런 확률 387개)
python3 tools/build_static.py      # 부록 정적 페이지: c/ 40, b/ 387, q/ 400, w/, sitemap.xml, robots.txt, 404.html
python3 tools/build_radio.py       # 홈 index.html(라디오 첫 화면·인라인 근거 스트립·갈림 지도·앨범 아트 그리드·곡 배지·접이식 법칙·주간 갱신) · c/index.html · q/index.html · ai-radio.ics
python3 tools/make_og_pages.py     # 832개 고유 og:image PNG 1200×630 (Pillow)
python3 -m http.server 8000        # → http://localhost:8000/ , /c/content-music/ , /b/방탄소년단/ , /q/

# 실제 데이터 갱신 (키는 환경변수로만)
GENRANK_API_KEY=... python3 tools/sync_genrank.py --limit 40 --out data/latest.json
GENRANK_API_KEY=... python3 tools/sync_questions.py --data data/latest.json --out data/questions.json
python3 tools/make_playlist.py     # iTunes 30초 미리듣기 → data/playlist.json
python3 tools/analyze_v14.py && python3 tools/build_static.py && python3 tools/build_radio.py && python3 tools/make_og_pages.py

# 주간 갱신 (cron 0 0 * * 1 = 매주 월요일 09:00 KST)
sh tools/weekly_sync.sh
```

### 검증

- `verify/verify_v16.py`(Playwright Chromium, 로컬·배포 URL): **141/141** — 페이지/콘솔 오류 0, 320·390·768·1024·1440 가로 넘침 0, 첫 화면(히어로 좌/앨범 아트 그리드 우 2단, h1·재생 버튼·근거 한 줄·첫 줄 카드 ≤900·≤844), 앨범 카드 클릭 → 즉시 재생 + `#nowbadge` 한 줄 배지 + `title` 근거, **인라인 분석 스트립**(`#findings`, `<details>` 밖·5항목·수치 28토큰·GenRank 링크 5·`#law1`~`#law5` 앵커), **AI 6곳 갈림 지도**(`#spreadmap` 10행·10링크·미니 바 10·아이유 2↔10위 8계단·합의↔변동 0 vs 4계단), 가수 행 `.a-why` 10줄, **주간 갱신**(`#weekly` cron·weekly_sync.sh·워크플로·workflow_dispatch·403 고지), 접이식 법칙 5개·전이 행렬, 롱런 확률 조회(기본 카드·칩 아이유·다이렉트 결혼준비 ▲18·2.1×·+2.6σ·빈 검색·서울아산병원), AI 칩 → 전이 확률·라디오 재정렬, 라디오 채널·검색·빈 결과, 상태 처리 미리 보기 3버튼, 교차 필터, 앨범 아트 30장 로드, 모바일 터치 44px, 스크린샷.
- `verify/check_v16.py`: `data/latest.json`·`data/brands.json`·`data/playlist.json`에서 다시 계산한 수치가 `data/insights_v14.json`·`index.html`·`README.md`·`submission_desc_v16.txt`에 100% 일치, 금지어 0건, 827장 메타 고유·832개 og:image PNG, README 최상단 코드 12줄=HTML `#codesnip`, 키 미노출, evidence 스크린샷 실측 크기(1440×900·390×844) — **244/244**.
- 개별 페이지 메타데이터 증거: `hanmoksori/docs/seo-evidence.md`

### 이 저장소의 다른 폴더

`hanmoksori/`(이번 작품) 외에 다른 공모전·해커톤 출품작 폴더가 함께 있습니다. 이 README의 소개는 GenRank.com 공모전 2027 개발 트랙 출품작에 대한 것입니다.
