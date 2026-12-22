# 장호익 공개 작업 저장소

## 🚀 이번 주 AI 라디오 — 매주 월요일 아침 20곡을 이어 듣는 주간 AI 라디오 (GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작, 13차 · 참가 번호 0081)

**▶ 라이브 사이트: <https://janghoik1.github.io/JangHoIk1/hanmoksori/>** · **루트 포털: <https://janghoik1.github.io/JangHoIk1/>** · 시연 영상: <https://youtu.be/4GAdd_QNeTI> · 데이터 출처: **GenRank.com API v2** (측정 주 **2026-12-20**, 실데이터 수집 **2026-12-21 09:36:40 KST**, `is_sample:false`, API 호출 126회) · 30초 미리듣기: Apple iTunes · 소스: [`hanmoksori/`](hanmoksori/)

**▶ [작품 전용 README — README 첫 화면에 모바일 375px·데스크톱 1440px 실측 스크린샷·GenRank.com API v2 호출 경로 표·실제 상태 처리 코드 12줄·개별 GenRank.com 링크·실행 방법](hanmoksori/README.md)**

| 모바일 375px 실측 | 데스크톱 1440px 실측 |
| --- | --- |
| ![모바일 375px 홈 첫 화면](hanmoksori/docs/mobile-home-375-top.png) | ![데스크톱 1440px 홈 첫 화면](hanmoksori/docs/home-desktop.png) |

**한 줄 소개**: 매주 월요일 아침, AI 6곳이 이번 주 가장 많이 부른 가수 10팀(방탄소년단·임영웅·Bad Bunny·Taylor Swift·블랙핑크 …)의 노래 **20곡을 30초 미리듣기 플레이어로 이어 듣는 주간 AI 라디오**입니다. 첫 화면 **▶ 20곡 이어 듣기** · **곡 목록 복사** · **매주 월요일 알림(.ics)** · **♡ 관심 가수 저장** · 라디오 채널 프리셋(1채널 20곡 전체 · 2채널 6곳이 다 꼽은 가수만 · 3채널 내 AI 채널) · 지난주 10위 밖 새 진입 곡 **NEW** 표시.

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

**13차 보완(12-22)**: ① **‘비교 표’ 오해 제거 — 라디오/플레이리스트 정체성 강화**: 제목·h1·OG 설명을 “매주 월요일 아침 20곡을 이어 듣는 주간 AI 라디오”로 시작하고, 첫 화면에서 `순위`·`비교` 표현을 뺐습니다. **라디오 채널 프리셋 3개**(1채널 20곡 전체 · 2채널 6곳이 다 꼽은 가수만 — 방탄소년단 2곡 · 3채널 내 AI 채널 — 선택한 AI 상위 5팀 10곡)를 누르면 그 목록만 골라 첫 곡부터 바로 재생합니다. ② **재생 진행률·연속 재생 UX**: 재생 바 `#curpos`(N / 20)·`#bar`(role=progressbar)·`#nextup`(다음 곡 예고) + `ended` 자동 넘김. ③ **지난주 대비 새 진입 곡**: Arijit Singh(지난주 17위 → 이번 주 10위) 가수 행과 곡 2행에 **NEW** 배지, 히어로 한 줄에도 `새 진입`. ④ **40개 카테고리 교차 필터(`#catfilter`)·교차 발견(`#cross40`)은 `#background`(배경 데이터 · 보조 탐색) 아래로 내려 설명** (수치·표는 유지). ⑤ **README 최상단**: API v2 호출 경로 표 · 실제 코드 12줄 · 모바일 375px/데스크톱 1440px 스크린샷 embed · 개별 GenRank.com 링크 193개 · 주간 자동 갱신 설정 · 375px 터치 44px·가로 넘침 0·앨범 아트 20장 로드.
- **쓰는 사람과 순간**: 월요일 아침 출근길 이어폰을 끼고 “이번 주 뭐 듣지” 하는 직장인. AI에게 ‘노래 추천해 줘’라고 묻는 대신, AI 6개 서비스가 실제로 가장 많이 부른 가수 10팀의 노래를 한 번에 이어 듣습니다.
- **이번 주 발견(화면·첫 HTML에 수치와 근거 링크)**: 2026년 신곡 4팀 평균 4.5위 vs 신곡 없는 6팀 평균 6.2위(1.7계단) · 가장 오래된 최신곡 Arijit Singh(2019-06-03, 2,757일 전) 10위(지난주 17위) · 방탄소년단 4주 연속 1위·6곳 언급 170회 · 아이유 AI마다 2~10위 · Bad Bunny 4→5→3→3위. 배경 데이터(40개 카테고리 × AI 6곳): 만장일치 10개(25%) vs 갈림 30개(75%) · 5갈래 5개 · 뷰티 및 미용 서비스 0/6 · AI별 1위 일치율 GPT-6 Luna 32/40(80%) ↔ Gemini 3.5 Flash-Lite·Naver AI Briefing 19/40(47.5%) · 언급량 7,637↔4,105회(1.86배).
- **상태 처리**: 빈 검색 안내+지우기 · 빈 재생 목록 안내+전체 선택 · 데이터 상태 확인(3초 느린 응답 안내·오류 배너+다시 불러오기) · 재생 목록 아래 `상태 처리 미리 보기` 버튼 3개(빈 검색 / 느린 응답 / 오류·재시도)로 같은 화면 처리를 실제로 켜고 복구 — 코드 위치와 `index.html` 줄 번호는 [hanmoksori/README.md](hanmoksori/README.md)에 있습니다.

### 개별 주소 (항목마다 따로 열리는 정적 HTML — 해시 주소 아님)

| 페이지 | 주소 |
| --- | --- |
| 이번 주 AI 라디오(홈) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/> |
| 40개 카테고리 교차 필터 (배경 데이터) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/#catfilter> |
| 카테고리 목차·리포트 **40개** (예: 음악 아티스트) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/c/> · <https://janghoik1.github.io/JangHoIk1/hanmoksori/c/content-music/> |
| 아티스트 리포트 **387개** (예: 방탄소년단) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/b/%EB%B0%A9%ED%83%84%EC%86%8C%EB%85%84%EB%8B%A8/> |
| 질문 페이지 **400개** (예: 여행하기 가장 좋은 섬은 어디인가?) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/q/islands-visit-ko/> |
| 아티스트 찾기 (387개) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/b/> |
| 관심 아티스트 보드 (localStorage) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/w/> |
| 주간 캘린더 `.ics` | <https://janghoik1.github.io/JangHoIk1/hanmoksori/ai-radio.ics> |
| 공유 이미지 `og:image` (홈 1200×630) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png> |
| **페이지마다 다른 공유 이미지** (827장 + 목차 4장) | 예: <https://janghoik1.github.io/JangHoIk1/hanmoksori/c/content-music/og.png> · `b/{slug}/og.png` · `q/{slug}/og.png` |
| 주간 자동 갱신 워크플로우 | [`hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml`](hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml) (`cron "0 0 * * 1"` 매주 월 09:00 KST · 루트 등록은 `workflows` 권한 403) |
| 사이트맵 · 로봇 · 404 | [`hanmoksori/sitemap.xml`](hanmoksori/sitemap.xml) · [`hanmoksori/robots.txt`](hanmoksori/robots.txt) · [`hanmoksori/404.html`](hanmoksori/404.html) |

개별 정적 페이지 827장(`c/` 40 + `b/` 387 + `q/` 400)은 모두 고유 `<title>`·`description`·`canonical`·`og:image:alt`를 가지고(질문 400장은 `FAQPage` JSON-LD), **각 페이지의 `<meta property="og:image">`가 페이지마다 다른 1200×630 PNG(`og.png`)를 가리킵니다** — `tools/make_og_pages.py`(Pillow)가 홈·목차 4장·개별 827장까지 **832개 고유 그림**을 그립니다. 요약 표·실제 HTML 발췌는 [hanmoksori/README.md](hanmoksori/README.md) §0-1과 [hanmoksori/docs/seo-evidence.md](hanmoksori/docs/seo-evidence.md)에 있습니다.

### 실행 방법 (로컬 빌드·실행)

```sh
# hanmoksori/ 폴더에서 — Python 3.12 표준 라이브러리만 사용
python3 tools/build_static.py      # 부록 정적 페이지: c/ 40, b/ 387, q/ 400, w/, sitemap.xml, robots.txt, 404.html
python3 tools/build_radio.py       # 홈 index.html · c/index.html · q/index.html · ai-radio.ics
python3 tools/make_og_pages.py     # 832개 고유 og:image PNG 1200×630 (Pillow)
python3 -m http.server 8000        # → http://localhost:8000/ , /c/content-music/ , /b/방탄소년단/ , /q/

# 실제 데이터 갱신 (키는 환경변수로만)
GENRANK_API_KEY=... python3 tools/sync_genrank.py --limit 40 --out data/latest.json
GENRANK_API_KEY=... python3 tools/sync_questions.py --data data/latest.json --out data/questions.json
python3 tools/make_playlist.py     # iTunes 30초 미리듣기 → data/playlist.json
python3 tools/build_static.py && python3 tools/build_radio.py && python3 tools/make_og_pages.py
```

### 검증

- `verify/check_radio.py`(Playwright, 로컬·배포 URL): **126항목** — radio-first title/h1/OG, 히어로 순위·비교 표현 0, 라디오 채널 3개 원클릭(2채널 방탄소년단 1팀 2곡·3채널 GPT-6 Luna·Claude Haiku 5.5 상위 5팀 10곡), NEW 새 진입(Arijit Singh 17→10위·곡 2행 NEW), 진행률 `#bar` role=progressbar·`#curpos`·`#nextup`·`next` 이동, `#background` 아래 `#cross40`·`#catfilter`, `#codesnip` 12줄, 앨범 아트 20장 실제 로드, 모바일 375px 가로 넘침 0·화면 밖 요소 0·터치 높이 ≥44px, 빈 검색·빈 목록·느린 응답·오류 배너·다시 불러오기, 상태 미리 보기 3개, 40개 카테고리 필터 40행, 부록 200, 페이지 오류 0 — **로컬·배포 126/126 통과**
- `verify/check_v13.py`: `data/latest.json`에서 다시 계산한 40개 카테고리 × AI 6곳 수치와 iTunes 수치(4.5·6.2·1.7·2,757일)가 `index.html`·`hanmoksori/README.md`·`submission_desc_v13.txt`에 100% 일치, 금지 빈말 0건, 832개 og:image PNG 존재·1200×630·내용 고유·HTML URL 일치, README 최상단 API 경로 8행·코드 12줄이 인라인 JS와 그대로 일치, README 최상단 모바일 375px·데스크톱 1440px 스크린샷 PNG 실재, 개별 GenRank.com 링크 193개 — 통과
- 개별 페이지 메타데이터 증거: `hanmoksori/docs/seo-evidence.md`

### 이 저장소의 다른 폴더

`hanmoksori/`(이번 작품) 외에 다른 공모전·해커톤 출품작 폴더가 함께 있습니다. 이 README의 소개는 GenRank.com 공모전 2027 개발 트랙 출품작에 대한 것입니다.
