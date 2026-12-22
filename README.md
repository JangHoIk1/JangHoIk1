# 장호익 공개 작업 저장소

## 🚀 이번 주 AI 라디오 — GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작 (12차, 참가 번호 0081)

**▶ 배포 사이트: <https://janghoik1.github.io/JangHoIk1/hanmoksori/>** · **루트 포털: <https://janghoik1.github.io/JangHoIk1/>** · 시연 영상: <https://youtu.be/4GAdd_QNeTI> · 데이터 출처: **GenRank.com API v2** (측정 주 **2026-12-20**) · 소스: [`hanmoksori/`](hanmoksori/)

**▶ [작품 전용 README — 실행 방법·GenRank.com API 경로·상태 처리 코드 위치·타깃 사용자·이번 주 발견·827장 메타 요약·스크린샷](hanmoksori/README.md)**

**한 줄 소개**: GenRank.com이 매주 측정한 ‘음악 아티스트’ 순위 1~10위 팀(방탄소년단·임영웅·Bad Bunny·Taylor Swift·블랙핑크 …)의 노래 20곡을 Apple iTunes 30초 미리듣기로 이어 듣는 **주간 라디오**입니다. 첫 화면 맨 위 한 줄 부제와 큰 **▶ 20곡 이어 듣기** 버튼으로 바로 재생되고, 내가 주로 쓰는 AI를 고르면 그 AI가 더 많이 언급한 순서로 목록이 다시 정렬됩니다.

- **12차 보완(12-22)**: ① 첫 화면 정리 — 히어로의 긴 문단 2개를 걷어내고 부제 ‘월요일 아침 이번 주 뭐 듣지 막막할 때’ → ▶ 20곡 이어 듣기 → 매주 월요일 알림(.ics)·♡ 관심 저장 N(`#watch-top`)·곡 목록 복사 → 내가 쓰는 AI 칩 7개 → 가수·노래 찾기 → 한 줄 교차 발견(`#cross40-key`) → 재생 바 → 재생 목록 순서(데스크톱 첫 화면 안에서 재생 목록 시작) ② 곡 20행에 Apple iTunes 앨범 아트 100×100 썸네일(`img.tr-art`) ③ **`#catfilter` 40개 카테고리 교차 필터** — 합의 조건 칩(전체 40·만장일치 6/6 (10)·갈림 (30)·5갈래 (5)·0곳 동의 (1)) · AI 한 곳만 보기(`#cf-ai`, 그 AI가 종합 1위와 다른 1위를 꼽은 8~21곳만 남기고 그 AI의 1위 표시) · 카테고리 이름 검색 · 40행 표마다 카테고리 리포트·GenRank 카테고리 링크 ④ 다음 갱신 카운트다운(`#countdown`)·지난주 대비 변동 한 줄(Arijit Singh ▲7 17→10위·방탄소년단 4주 연속 1위) ⑤ JS 없이도 40행 표가 보이고 375px에서는 표가 쌓인 목록으로 전환.
- **쓰는 사람과 순간**: 월요일 아침 출근길 이어폰을 끼고 “이번 주 뭐 듣지” 하는 직장인.
- **40개 카테고리 × AI 6곳 정량 교차 발견 (11차, 첫 화면 `#cross40-key` · 본문 `#cross40`)**: data/latest.json의 40개 카테고리 상위 10위 400개 브랜드·AI 6곳 언급 34,908회·1위 선택 240개를 전부 집계 — **만장일치 10개(25%) vs 갈림 30개(75%)** · **1위가 5갈래로 갈린 카테고리 5개**(마케팅 및 영업 소프트웨어·법률 서비스·베이비 및 키즈·웨딩 및 이벤트 서비스·전자기기 및 가젯) · **한 곳도 동의하지 않은 카테고리 1개 — 뷰티 및 미용 서비스 0/6**(종합 1위 리안헤어 215.5점 vs AI별 1위 포쉬네일·블루클럽·네이버 예약 각 2곳) · **AI별 1위 일치율 GPT-6 Luna 32/40(80%) ↔ Gemini 3.5 Flash-Lite·Naver AI Briefing 19/40(47.5%)**(Google AI Overviews 25/40·Claude Haiku 5.5 24/40·Naver AI Tab 23/40) · **AI 쌍** 최고 Gemini×Google AI Overviews 24/40(60%)·최저 Naver AI Briefing×Claude Haiku 5.5 16/40(40%)·같은 회사 Naver AI Briefing×Naver AI Tab 18/40(45%) · **언급량** Gemini 3.5 Flash-Lite 7,637회 ↔ Naver AI Tab 4,105회(1.86배).
- **한 줄 핵심 발견(2)**: **오래된 곡·발매 공백에도 AI는 계속 추천합니다** — 가장 오래된 최신곡은 Arijit Singh(2019-06-03 · 2,757일 전)인데도 이번 주 10위(지난주 17위)이고, 최신 발매 연도별 평균 순위는 2026년 4.5위 → 2025년 4.7위 → 2023년 6.0위 → 2022년 7.0위 → 2019년 10.0위입니다. **2026년 신곡 4팀 평균 4.5위 vs 신곡 없는 6팀 평균 6.2위(1.7계단 차이)** — 2026년 신곡 4팀 방탄소년단(2026-03-20)·Taylor Swift(2026-09-24)·블랙핑크(2026-02-18)·아이유(2026-09-10), 신곡 없는 6팀 임영웅(2025-08-29)·Bad Bunny(2025-01-05)·The Beatles(2023-11-02)·송가인(2022-04-21)·Shakira(2025-10-10)·Arijit Singh(2019-06-03). GenRank 순위 × Apple iTunes 최신 발매일 교차 집계(연도별 분포 표에 팀별 iTunes 링크).
- **이번 주 발견(화면·첫 HTML에 수치와 근거 링크)**: ① 위 교차 통계 ② 방탄소년단 4주 연속 1위, 6곳 언급 22·30·32·29·26·31회(합계 170회) ③ 아이유는 Claude Haiku 5.5에서 19회·2위, GPT-6 Luna에서 7회·10위 ④ Bad Bunny 4주 4→5→3→3위 ⑤ Arijit Singh 지난주 17위→10위
- **첫 화면에서 바로 하는 일**: 큰 `▶ 20곡 이어 듣기`(30초 미리듣기 자동 넘김) · 곡별 `30초 듣기` · 가수 체크로 골라 듣기 · `내가 쓰는 AI` 칩 6개로 순서 바꾸기 · `곡 목록 복사` · `매주 월요일 알림(.ics)` · 곡을 고르면 재생 바에 `다시 듣기`·`♡ 관심 아티스트 담기`·`GenRank 프로필 보기`·`새로 들을 1곡 추천`이 바로 뜸. ♡는 상단 `관심 저장(N)`과 [`w/` 보드](https://janghoik1.github.io/JangHoIk1/hanmoksori/w/)(localStorage)에 저장.
- **다른 데이터·기능**: Apple iTunes Search API의 30초 미리듣기·최신 발매일(가수 10팀 × 2곡, `data/playlist.json`)을 GenRank 순위와 교차 집계한 연도별 분포 표, 오디오 재생, 주간 반복 일정(`.ics`, RRULE FREQ=WEEKLY;BYDAY=MO)
- **상태 처리**: 빈 검색 안내+지우기 · 빈 재생 목록 안내+전체 선택 · 데이터 상태 확인(3초 느린 응답 안내·오류 배너+다시 불러오기) · 재생 목록 아래 `상태 처리 미리 보기` 버튼 3개(빈 검색 / 느린 응답 / 오류·재시도)로 같은 화면 처리를 실제로 켜고 복구 — 코드 위치와 `index.html` 줄 번호는 [hanmoksori/README.md](hanmoksori/README.md) §3에 있습니다.

### 개별 주소 (항목마다 따로 열리는 정적 HTML — 해시 주소 아님)

| 페이지 | 주소 |
| --- | --- |
| 이번 주 AI 라디오(홈) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/> |
| 40개 카테고리 교차 필터 | <https://janghoik1.github.io/JangHoIk1/hanmoksori/#catfilter> |
| 카테고리 목차·리포트 **40개** (예: 음악 아티스트) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/c/> · <https://janghoik1.github.io/JangHoIk1/hanmoksori/c/content-music/> |
| 아티스트 리포트 **387개** (예: 방탄소년단) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/b/%EB%B0%A9%ED%83%84%EC%86%8C%EB%85%84%EB%8B%A8/> |
| 질문 페이지 **400개** (예: 여행하기 가장 좋은 섬은 어디인가?) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/q/islands-visit-ko/> |
| 아티스트 찾기 (387개) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/b/> |
| 관심 아티스트 보드 (localStorage) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/w/> |
| 주간 캘린더 `.ics` | <https://janghoik1.github.io/JangHoIk1/hanmoksori/ai-radio.ics> |
| 공유 이미지 `og:image` (홈 1200×630) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png> |
| **페이지마다 다른 공유 이미지** (827장 + 목차 4장) | 예: <https://janghoik1.github.io/JangHoIk1/hanmoksori/c/content-music/og.png> · `b/{slug}/og.png` · `q/{slug}/og.png` |
| 주간 자동 갱신 워크플로우 | [`hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml`](hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml) |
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

### GenRank.com API v2 경로 (`https://www.genrank.com/api/v2`)

`/models` · `/runs` · `/categories` · `/categories/{key}/rankings` · `/categories/{key}/matrix` · `/categories/{key}/history` · `/categories/{key}/questions` — 키는 서버 환경변수 `GENRANK_API_KEY`로만 받고 브라우저·저장소에 노출하지 않습니다. 자세한 표와 API 응답↔화면 수치 대조는 [`hanmoksori/README.md`](hanmoksori/README.md)에 있습니다.

### 검증

- `verify/check_radio.py`(Playwright, 로컬·배포 URL): 히어로 부제·큰 ▶ 버튼 순서·첫 화면 `#cross40-key`·`#cross40` 섹션(일치율 표 6행·5갈래 표 5행)·`#codesnip` 코드 9줄·검색 필터·빈 검색 안내·빈 재생 목록 안내·데이터 상태 확인(정상/3초 느린 응답 안내/오류 배너+다시 불러오기)·상태 처리 미리 보기 3개·곡 선택 후 다음 행동 바 4개·새 곡 추천·♡ 관심 저장(localStorage·상단 카운터·첫 화면 `#watch-top`)·발견 5·iTunes 발매일 표 10행·교차 통계 표 5행(평균 4.5/6.2위)·iTunes 링크 10·가수 10·곡 20·미리듣기 URL 20·GenRank 링크 10·AI 칩 재정렬·재생·복사·`.ics` RRULE·부록 200·375px 넘침 0·페이지 오류 0 + 12차: 앨범 아트 20·카운트다운·`#catfilter` 40행(합의 칩 5·AI 옵션 7·AI 필터 8·검색 2·0건 안내·리셋) — **로컬·배포 100/100 통과**
- `verify/check_v12.py`: `data/latest.json`에서 다시 계산한 40개 카테고리 × AI 6곳 수치(만장일치 10·갈림 30·5갈래 5·0/6 뷰티 및 미용 서비스·일치율 32/40·25/40·24/40·23/40·19/40·19/40·언급량 7,637·4,105·1.86배·쌍 24/40·16/40·18/40·다른 1위 98번·10위 밖 0번)와 iTunes 수치(4.5·6.2·1.7·2,757일)가 `index.html`·`hanmoksori/README.md`·제출 설명문 100% 일치, 금지 빈말 0건, **832개 og:image PNG 존재·1200×630·내용 고유·HTML URL 일치**, README 첫 15줄 코드 스니펫이 인라인 JS와 그대로 일치, README 줄 번호 일치 + 12차(첫 화면 `#watch-top`·`#countdown`·앨범 아트 20·`#catfilter` 40행·칩 5·AI 옵션 7·GenRank 카테고리 링크 40) — **141/141 통과**
- 개별 페이지 메타데이터 증거: `hanmoksori/docs/seo-evidence.md`

### 이 저장소의 다른 폴더

`hanmoksori/`(이번 작품) 외에 다른 공모전·해커톤 출품작 폴더가 함께 있습니다. 이 README의 소개는 GenRank.com 공모전 2027 개발 트랙 출품작에 대한 것입니다.
