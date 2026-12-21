## 🚀 한목소리 — GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작 (v6)

**▶ 배포 사이트: <https://janghoik1.github.io/JangHoIk1/hanmoksori/>** · 시연 영상: <https://youtu.be/4GAdd_QNeTI> · 데이터 출처: **GenRank.com API v2** (측정 주 **2026-12-20**) · 소스: [`hanmoksori/`](hanmoksori/)

**▶ [한목소리 전용 README — 실행 방법·API 경로·상태 처리·타깃 사용자·API 응답 대조·스크린샷](hanmoksori/README.md)**

AI에게 외식·선물·여행지를 묻기 전에 **어느 AI에게 물어도 같은 답이 나오는지** 확인하는 **주간 에디토리얼 리포트**입니다. GenRank.com이 매주 측정한 AI 6곳(GPT-6 Luna · Naver AI Briefing · Claude Haiku 5.5 · Gemini 3.5 Flash-Lite · Google AI Overviews · Naver AI Tab)의 추천 데이터로 40개 카테고리의 **합의도·편차 지수**와 AI 6곳 합의 인라인 바를 보여 주고, **브랜드 역검색 → 브랜드 리포트 → 관심 브랜드 보드 → CSV·마크다운 보고서**로 이어지는 분석 흐름을 제공합니다. 6차 보완(v6)에서는 홈 최상단에 **인사이트 브리핑**(1곳만 다른 답·1% 미만 격차·만장일치 vs 0/6·6곳 중 1곳만 동의)을 전면 배치하고, 첫 화면 안에 **10초 진단** 입력창(브랜드명·카테고리 → AI 6곳 중 몇 곳에서 밀리는지·바로 할 일 한 줄·보고서 복사)을 넣었습니다.

### 개별 주소 (항목마다 따로 열리는 정적 HTML — 해시 주소 아님)

| 페이지 | 주소 |
| --- | --- |
| 이번 주 리포트(홈) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/> |
| 카테고리 리포트 **40개** (예: 여행지 및 관광) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/c/places-travel/> |
| 브랜드 리포트 **387개** (예: 일본) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/b/%EC%9D%BC%EB%B3%B8/> |
| 질문 페이지 **400개** (예: 여행하기 가장 좋은 섬은 어디인가?) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/q/islands-visit-ko/> |
| 브랜드 역검색 (387개 브랜드) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/b/> |
| 관심 브랜드 보드 (localStorage) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/w/> |
| 공유 이미지 `og:image` (1200×630) | <https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png> |
| 주간 자동 갱신 워크플로우 | [`hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml`](hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml) (저장소 루트 `.github/workflows/`에 올리면 활성화 — 아래 ‘주간 자동 갱신’ 참고) |
| 사이트맵 · 로봇 · 404 | [`hanmoksori/sitemap.xml`](hanmoksori/sitemap.xml) · [`hanmoksori/robots.txt`](hanmoksori/robots.txt) · [`hanmoksori/404.html`](hanmoksori/404.html) |

모든 페이지에 고유 `<title>`, `<meta name="description">`, `og:url`, `og:title`, `og:image`, `twitter:image`, `canonical`이 들어 있고, 자바스크립트 없이도 본문·표·GenRank.com 링크가 그대로 보입니다.

### 실행 방법 (로컬 빌드·실행)

```sh
# hanmoksori/ 폴더에서 — Python 3.12 표준 라이브러리만 사용 (og-image만 Playwright)
python3 tools/build_static.py      # data/latest.json + data/questions.json → index.html, c/ 40, b/ 387+1, q/ 400, w/, data/brands.json, sitemap.xml, robots.txt, 404.html
python3 -m http.server 8000        # → http://localhost:8000/ , /c/places-travel/ , /b/ , /w/

# 실제 데이터 갱신 (API 키는 환경변수로만 받음)
GENRANK_API_KEY=... python3 tools/sync_genrank.py --limit 40 --out data/latest.json
GENRANK_API_KEY=... python3 tools/sync_questions.py --data data/latest.json --out data/questions.json
python3 tools/make_og_image.py     # og-image.png (1200×630) 재생성
python3 tools/build_static.py
```

### GenRank.com API v2 호출 경로

| 용도 | 엔드포인트 (`https://www.genrank.com/api/v2`) |
| --- | --- |
| AI 서비스(표면) 목록·가중치 | `GET /models?language=ko` |
| 최신 측정 주 | `GET /runs?language=ko&weeks=4` |
| 카테고리 목록 | `GET /categories?language=ko&limit=1000` |
| 카테고리 이번 주 순위 + 지난주 순위 | `GET /categories/{key}/rankings?language=ko&limit=10` |
| AI 6곳별 언급 수(최근 4주 window) | `GET /categories/{key}/matrix?language=ko&limit=10` |
| 최근 4주 순위 흐름 | `GET /categories/{key}/history?language=ko&weeks=4&top=3` |
| 카테고리 질문 목록 | `GET /categories/{key}/questions?language=ko&limit=200` |

- 실제 동기화: `tools/sync_genrank.py` 126회 호출(3.2초 간격, 429/503 `Retry-After` 재시도) + `tools/sync_questions.py` 40회. API 키는 환경변수 `GENRANK_API_KEY`로만 받고 저장소·화면·로그에 0건(키 접두사 문자열 검색 0).
- GenRank.com 공개 페이지 URL 패턴(브라우저 확인): 카테고리 `https://www.genrank.com/ko-kr/c/{key}` · 브랜드 `https://www.genrank.com/ko-kr/e/{slug}` · 질문 `https://www.genrank.com/ko-kr/q/{slug}` — 홈 40/40 카테고리, 카테고리 리포트의 AI 6곳 1위·상위 10위 브랜드, 브랜드 리포트, 질문마다 직접 링크.

### 상태 처리 — 코드 위치 · 스크린샷 · Playwright 검증 결과

| 상황 | 화면 동작 | 코드 위치 (`hanmoksori/assets/app.js`, 홈은 `index.html`에 같은 JS 인라인) | 스크린샷 |
| --- | --- | --- | --- |
| 카테고리 검색 결과 없음 | 검색어 안내 + `검색어 지우기` → 40행 복원 | `initHome()` 안 `applyFilter()` (225~244행) | [empty-search.png](hanmoksori/docs/empty-search.png) |
| 진단 결과 없음 / 여러 개 일치 | "찾지 못했습니다"+역검색 안내, 또는 항목 선택 버튼 | `renderEmpty()` (852~858행) · `renderMulti()` (842~849행) · `run()` (860~887행) | — |
| 진단: 자바스크립트 꺼짐 | 정적 예시 결과(서울아산병원) + `<noscript>` 안내 | `tools/build_static.py` `_diagnose_example_html()` (817행) | [static-nojs.png](hanmoksori/docs/static-nojs.png) |
| 브랜드 역검색 결과 없음 | 안내 + `검색어 지우기` | `initBrands()` (412~445행) | — |
| 관심 브랜드 없음 | “아직 담은 브랜드가 없습니다” + 역검색 링크 | `renderWatchBoard()` (536~548행) | [watch-empty.png](hanmoksori/docs/watch-empty.png) |
| 데이터 로드 실패 | 오류 배너(`role=alert`) + `다시 불러오기` 버튼 → 재시도 | `initWatch()` `.catch(...)` (588~597행), `.retry` (609행) | [error-state.png](hanmoksori/docs/error-state.png) |
| 응답이 3초 이상 느림 | `#slow-note` “데이터를 새로 불러오는 중입니다…” 표시, 로드되면 숨김 | `initWatch()` `setTimeout(…, 3000)` (573~576행) | [slow-response.png](hanmoksori/docs/slow-response.png) |
| 자바스크립트 꺼짐·크롤러 | 모든 페이지 정적 HTML로 본문·표·링크 표시, `w/`는 `<noscript>` | `tools/build_static.py` | [static-nojs.png](hanmoksori/docs/static-nojs.png) |
| 오래된 데이터(만료 확인) | 10일 경과 시 `#stale-note`에 경과 일수·자동 갱신 안내 | `checkStale()` (142~159행) | Playwright 시간 이동 검증 |
| 없는 주소 | 404 안내 + 홈·역검색·관심 브랜드 링크 | `404.html` (`build_404()`) | — |
| 모바일 375px | 표는 `.table-scroll` 안에서만 가로 스크롤, 인덱스 접힘, 진단·인사이트 1열 → 페이지 넘침 0 | `assets/styles.css` `@media (max-width: 520px)` | [mobile-home-375.png](hanmoksori/docs/mobile-home-375.png) · [mobile-diagnose-375.png](hanmoksori/docs/mobile-diagnose-375.png) · [mobile-insight-375.png](hanmoksori/docs/mobile-insight-375.png) 등 7장 |

- **Playwright 점검 스크립트** `verify/verify_site.py` — 로컬 하위 경로 서버(`/JangHoIk1/hanmoksori/`) **219/219 통과**, 배포 URL <https://janghoik1.github.io/JangHoIk1/hanmoksori/>도 같은 219개 항목 전부 통과(`evidence/verification/verify_local.json`, `verify_deployed.json`).
- 범위: 정적 HTML 원문(og:image 1200×630·twitter:image·og:url·canonical·40행·40 GenRank 링크·API 키 접두사 0건), 40개 카테고리 페이지 전수(고유 title·og:url·GenRank 링크·API 대조표), 브랜드 387·질문 400 페이지(로컬 전수), 데스크톱 검색·정렬·CSV 41줄·마크다운 복사·checkStale, 카테고리 3/6·AI 6행·가중치 25·396.72·질문 10개·API 대조표(`396.7174`, `[21, 19, 22, 20, 21, 15]`)·CSV 11줄, 브랜드 요약·관심 브랜드 localStorage·복사, 브랜드 역검색 387행, 관심 브랜드 보드(요약·마크다운·CSV 3줄·삭제·유지·빈 목록), 질문 페이지, JS 꺼짐(홈·카테고리·브랜드), 오류 상태+재시도 회복, 3초 느린 응답, 375px 모바일 7화면 가로 넘침 0, 콘솔/페이지 오류 0.

### 6차 보완 요약 (5차 심사평 기반)

- **GenRank.com 연결**: 홈 표 **40/40 행의 공통 1위 브랜드 옆 `GenRank ↗`**(`/ko-kr/e/{slug}`) 브랜드 프로필 링크 추가(카테고리 원문 `/ko-kr/c/{key}`는 오른쪽 열). 인사이트 브리핑 각 행에도 카테고리·브랜드 프로필 원문 링크.
- **독창성·데이터의 새 쓰임**: 홈 최상단 **인사이트 브리핑 4발견** — ① 6곳 중 5곳은 같은 1위, **1곳만 다른 답** 4개 카테고리(의료 서비스 GPT-6 Luna→서울대학교병원 · 패션 및 의류 Naver AI Tab→나이키 · 반려동물 용품 Naver AI Tab→바잇미 · TV 및 스트리밍 Naver AI Briefing→런닝맨) ② **1·2위 격차 1% 미만** 2개(보안 및 개인정보 후후 287.75 vs Bitwarden 287.50 = 0.09% · 이커머스 및 쇼핑 Cafe24 429.81 vs 쿠팡 429.19 = 0.14%) ③ **만장일치 10개 vs 공통 1위 없음 0/6 1개**(뷰티 및 미용 서비스: 포쉬네일 2·블루클럽 2·네이버 예약 2) ④ **6곳 중 1곳만 공통 1위에 동의** 6개 카테고리. '만든 사람의 관점'(온라인 판매 개인사업자·IT 운영) 명시.
- **사용자와 문제·핵심 기능**: 첫 화면(히어로 오른쪽) **10초 진단** — 브랜드명·카테고리 입력(427개 datalist, 빠른 예 5개) → AI 6곳 중 몇 곳에서 밀리는지(AI 6행) · 바로 할 일 한 줄 · 보고서 복사(마크다운). 부분 검색 선택·없는 검색어 안내, JS 꺼짐 시 정적 예시(서울아산병원).
- **디자인과 만듦새**: 좌(제목·브리핑·관점·발견 바로가기) / 우(10초 진단) 2단 히어로 + 번호(01~04) 인사이트 브리핑. 375px 1열, 가로 넘침 0.
- **검증**: `verify/verify_site.py` 로컬·배포 각 **219/219 항목 통과**.

### 5차 보완 요약 (새 80점 기준 8항목)

- **GenRank.com 연결**: 홈 40/40 카테고리 `GenRank ↗`, 카테고리의 AI 6곳 1위·상위 10위 브랜드마다 `/ko-kr/e/{slug}` 프로필 링크, 질문마다 `/ko-kr/q/{slug}`, 모든 페이지 푸터에 출처·측정 주.
- **검색 노출**: `og-image.png`(1200×630)·`twitter:image`·`og:url`·`canonical`, 실제 개별 주소 827개(`/c/` 40 · `/b/` 387 · `/q/` 400 + `/b/`·`/w/`·홈), `sitemap.xml`(830 URL)·`robots.txt`·`404.html`.
- **디자인**: KPI 숫자 상자 격자(`.summary`/`.stat`)와 반복 카드 격자(`.card`/`.cards`) 삭제 → 상단 한 줄 브리핑 헤더 + 좌측 빠른 카테고리 인덱스 + 40행 시그니처 데이터 표(6칸 합의 막대·합의도/편차·1위 분산·1·2위 격차·GenRank) + AI 6곳 인라인 바 + 급등락 3단 리포트.
- **데이터의 새 쓰임**: 합의도·편차 지수 계산·정렬, 주간 급등락·신규 진입 리포트, 브랜드 역검색·브랜드 리포트, 관심 브랜드 보드, CSV·마크다운 보고서 복사 — “발견 → 검증 → 추적 → 내보내기” 흐름.
- **주간 자동 갱신**: [`hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml`](hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml) — 매주 월 09:00 KST(`cron "0 0 * * 1"`) + `workflow_dispatch`, `${{ secrets.GENRANK_API_KEY }}` 참조만, 동기화 → 정적 빌드 → `og-image.png` → 변경 시 커밋·푸시. ⚠️ GitHub Actions는 저장소 루트 `.github/workflows/`의 워크플로우만 실행합니다. 이 저장소의 GitHub App 토큰에는 `workflows` 권한이 없어 루트 푸시가 `refusing to allow a GitHub App to create or update workflow … without workflows permission`으로 거부되었습니다(2026-12-21). 파일은 프로젝트 폴더 안에만 있으며, **GitHub 웹 화면에서 루트 `.github/workflows/hanmoksori-weekly-sync.yml`로 같은 내용을 올리는 한 단계가 남아 있습니다**(상세는 [`hanmoksori/README.md` §8](hanmoksori/README.md)). 페이지 수준 만료 확인 `checkStale()`(10일 경과 시 안내)은 이미 적용되어 동작합니다.

**스크린샷(`hanmoksori/docs/`)**: [home-desktop.png](hanmoksori/docs/home-desktop.png) · [home-full.png](hanmoksori/docs/home-full.png) · [insight-briefing.png](hanmoksori/docs/insight-briefing.png) · [diagnose-result.png](hanmoksori/docs/diagnose-result.png) · [category-places-travel.png](hanmoksori/docs/category-places-travel.png) · [category-api-compare.png](hanmoksori/docs/category-api-compare.png) · [brand-japan.png](hanmoksori/docs/brand-japan.png) · [brands-index.png](hanmoksori/docs/brands-index.png) · [watchlist.png](hanmoksori/docs/watchlist.png) · [watch-empty.png](hanmoksori/docs/watch-empty.png) · [question-islands.png](hanmoksori/docs/question-islands.png) · [empty-search.png](hanmoksori/docs/empty-search.png) · [error-state.png](hanmoksori/docs/error-state.png) · [slow-response.png](hanmoksori/docs/slow-response.png) · [static-nojs.png](hanmoksori/docs/static-nojs.png) · 모바일 375px 7장(`mobile-home/diagnose/insight/category/brand/brands/watch-375.png`) · API 응답 원본 [`hanmoksori/docs/api-sample/`](hanmoksori/docs/api-sample/)

> 전체 내용(타깃 사용자·시나리오·API 1:1 대조표·파일 구조)은 [`hanmoksori/README.md`](hanmoksori/README.md)에 있습니다.

---

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:E34C26,10:DA5B0B,30:C6538C,75:3572A5,100:A371F7&height=100&section=header&text=&fontSize=0" width="100%"/>


# HOIK 😉
[![Gmail Badge](https://img.shields.io/badge/Gmail-D14836?style=flat&logo=Gmail&logoColor=white)](mailto:bluesky2915@gmail.com)
<span>
  <a href="https://www.instagram.com/jangikho/">
    <img src="https://img.shields.io/badge/Instagram-ff69b4?style=plastic&logo=Instagram&logoColor=white"/>
  </a>
</span>
[![Naver Badge](https://img.shields.io/badge/Naver-03C75A?style=flat-square&logo=Naver&logoColor=white&link=mailto:wkdghdlr1@naver.com)](mailto:wkdghdlr1@naver.com)



<div>
<h1> Who Am I</h1>
</div> 

[![Typing SVG](https://readme-typing-svg.demolab.com?font=Fira+Code&weight=300&duration=7000&pause=100&color=000000&repeat=false&random=false&width=700&height=49&lines=-+%F0%9F%9A%89+My+hometown+is+Busan%2C+in+Korea)](https://git.io/typing-svg)
[![Typing SVG](https://readme-typing-svg.demolab.com?font=Fira+Code&weight=300&duration=7000&pause=100&color=000000&repeat=false&random=false&width=700&height=49&lines=-+%F0%9F%A5%87+I+majored+in+Computer+Science)](https://git.io/typing-svg)
[![Typing SVG](https://readme-typing-svg.demolab.com?font=Fira+Code&weight=300&pause=100&color=000000&repeat=false&random=false&width=700&height=49&lines=-+%F0%9F%8C%B1+I'm+currently+learning+Java%2C+Spring%2C+Algorithm)](https://git.io/typing-svg)


<div>

<h1>Certificate</h1>

  <p>
    <h6>증권투자권유자문인력</h6>

  <p>
    <h6>파생투자권유자문인력</h6>
  
  <p>
    <h6>정보처리기사</h6>

  <p>
    <h6>SQL 개발자</h6>

  <p>
    <h6>데이터분석 준전문가</h6>

  <p>
    <h6>증권투자권유대행인</h6>

  <p>
    <h6>파이썬프로그래밍활용능력 1급</h6>

  <p>
    <h6>Google Analytics Individual Qualification</h6>
    
  <p>
    <h6>빅데이터분석실무 2급</h6>

  <p>
    <h6> 6시그마경영전문가 GB</h6>

  <p>
    <h6>워드프로세서 1급</h6>


</div>


<h1>Education</h1>

<div>
  <p>
    <h4>금융사관학교 국제경제전문가 55기 수료</h4>

<p>
  <h4>6시그마 경영전문가 GB 수료 </h4>  

<p>
  <h4>파이썬 프로그래밍 실무과정 고급 수료</h4>

<p>
  <h4>빅데이터 분석실무 기초과정 수료</h4>
</div>


<h1>Tech Stack</h1>
<div class="image-container" style="display: flex;">
  <img src="https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=HTML5&logoColor=white">
  <img src="https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=CSS3&logoColor=white">
  <img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=JavaScript&logoColor=white">
  <img src="https://img.shields.io/badge/React-61DAFB?style=for-the-badge&logo=React&logoColor=white">
  <img src="https://img.shields.io/badge/java-007396?style=for-the-badge&logo=OpenJDK&logoColor=white">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=Python&logoColor=white">
  <img src="https://img.shields.io/badge/C-A8B9CC?style=for-the-badge&logo=C&logoColor=white">
  <img src="https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=MySQL&logoColor=white">
</div>




<h1>Experience</h1>
<div class="image-container">

  
- 📄 유안타증권 IT운영팀 금융상품파트 (2024.08 ~ )
- 📄 부국증권 정보보호부 (2024.07 ~ 2024.08)
- 💵 신한투자증권 프로 디지털 아카데미 4기 (2024.03 ~ 2024.06)
- 📄 레이즈지엘에스, 인턴 (2023.07 ~ 2023.08, 2023.12 ~ 2024.02)
- 🧑‍💻 피나클 인베스트먼트, 웹 개발자 (2022.08 ~ 2023.05)
- 🎓 세종대학교 컴퓨터공학과 전공 (2021.03 ~ )
- 🏢 (주)이투스 교육, 서비스 운영팀 (2020.10 ~ 2021.02)
- 🎓 세종대학교 전자정보통신공학과 전공 (2018.03 ~ 2020.06)
- 🎓 울산애니원고등학교 컴퓨터게임개발과 전공 (2015.03 ~ 2018.02)
</div>


<p class="image-container" style="display: flex;">

  ![HoIk's GitHub stats](https://github-readme-stats.vercel.app/api?username=JangHoIk1&show_icons=true&theme=radical)
  [![Solved.ac Profile](http://mazassumnida.wtf/api/v2/generate_badge?boj=wkdghdlr1)](https://solved.ac/wkdghdlr1/)


</div>


</div>


<img src="https://capsule-render.vercel.app/api?type=rect&color=0:E34C26,10:DA5B0B,30:C6538C,75:3572A5,100:A371F7&height=40&section=footer&text=&fontSize=0" width="100%"/>

