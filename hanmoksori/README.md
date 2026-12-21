# 한목소리 — AI 6곳이 같은 1위를 꼽은 카테고리

**이 서비스는 AI에게 외식·선물·여행지 같은 걸 물어보기 전에 "어느 AI에게 물어도 같은 답이 나오는지" 먼저 확인하려는 사람이 쓰는 웹 앱입니다.** 지금은 ChatGPT·Claude·Gemini·네이버 AI·구글 AI 개요에 같은 질문을 하나씩 던져 보거나, 한 곳의 답만 믿고 고르는 수밖에 없는데, 한목소리는 GenRank.com이 매주 측정한 6개 AI 서비스의 추천 데이터를 모아 **6곳 모두가 같은 1위를 꼽은 카테고리**와 **AI마다 1위가 갈린 카테고리**를 한 화면에서 보여 줍니다.

> 데이터 출처: **GenRank.com** (API v2, 한국어 인덱스) · 측정 주 2026-12-20 (매주 일요일 갱신)

## 무엇을 보여 주나요

- **홈**: 이번 주 조사한 카테고리 수, AI 6곳 만장일치 카테고리 수, 1위가 갈린 카테고리 수. 카테고리·브랜드 검색과 세 가지 정렬(갈린 순 / 만장일치 순 / 순위 변동 큰 순).
- **카테고리 카드**: 1위 브랜드, 지난주 대비 변동(▲▼/NEW), 6개 AI 서비스가 각각 같은 1위를 꼽았는지 점 6개로 표시.
- **카테고리 상세**:
  - AI 6곳이 **가장 많이 언급한 브랜드**와 동의 정도(예: 6곳 중 5곳)
  - 이번 주 GenRank 순위 상위 10개와 지난주 대비 변동, GenRank 점수
  - 최근 4주 1위 흐름
  - GenRank.com 원문 카테고리 페이지 링크
- 화면 곳곳에 측정 주와 `출처: GenRank.com`을 표시합니다. 순위는 **AI 추천 빈도**이며 품질·판매 순위가 아니고, GenRank 점수는 같은 카테고리·같은 주 안에서만 비교할 수 있다는 설명도 함께 적습니다.

## GenRank.com API를 어떻게 쓰나요

브라우저는 GenRank API를 직접 호출할 수 없고(CORS 헤더 없음), API 키도 페이지에 두면 공개됩니다. 그래서 **키는 서버 쪽 동기화 스크립트에만 두고**, 스크립트가 미리 받아 저장한 응답을 정적 페이지가 읽습니다.

`tools/sync_genrank.py`가 호출하는 엔드포인트(`https://www.genrank.com/api/v2`):

| 용도 | 엔드포인트 |
| --- | --- |
| AI 서비스(표면) 목록 | `GET /models?language=ko` |
| 최신 측정 주 확인 | `GET /runs?language=ko&weeks=4` |
| 카테고리 목록·질문/브랜드 수 | `GET /categories?language=ko&limit=1000` |
| 카테고리 이번 주 순위 + 지난주 순위 | `GET /categories/{key}/rankings?language=ko&limit=10` |
| AI 서비스별 언급 수(4주) | `GET /categories/{key}/matrix?language=ko&limit=10` |
| 최근 4주 순위 흐름 | `GET /categories/{key}/history?language=ko&weeks=4&top=3` |

- 대회 참가 키 한도(분당 30건 / 하루 1,000건 / 한 달 10,000건)를 지키도록 요청 사이에 기본 3.2초(분당 약 18건)를 쉽니다. 카테고리 1개당 3번 호출, 기본 40개 카테고리면 약 120회 호출(약 6~7분)입니다.
- 카테고리는 최상위 묶음(제품·서비스 같은 level 1)은 세부 값이 합산돼 /matrix가 비어 오므로 빼고, 질문·브랜드가 충분한 **하위 카테고리(level 2 이상) 40개**를 질문 수 순으로 고릅니다.
- 받은 응답은 `data/latest.json`에 캐시해 두고, 페이지는 이 파일만 읽습니다. 매주 동기화를 다시 돌리면 화면이 새 측정 주로 바뀝니다.
- 429/503 응답은 `Retry-After`를 보고 기다렸다 다시 시도하고, 일부 카테고리가 실패해도 나머지로 계속 진행합니다.
- API 키는 환경변수 `GENRANK_API_KEY`로만 받으며 저장소·화면·로그 어디에도 남기지 않습니다.

## 로컬에서 실행하기

배포 주소: <https://janghoik1.github.io/JangHoIk1/hanmoksori/> (GitHub Pages, 공개 저장소 `JangHoIk1/JangHoIk1`의 `hanmoksori/` 하위 경로)

> 저장소 안의 모든 링크·데이터 경로는 상대경로(`assets/…`, `data/…`)라서 `/JangHoIk1/hanmoksori/` 하위 경로에서도 그대로 동작합니다.

별도 빌드 도구가 필요 없습니다(정적 HTML/CSS/JS + Python 표준 라이브러리).

```sh
# 1) 저장소를 받은 뒤
python3 -m http.server 8000
# 브라우저에서 http://localhost:8000 열기

# 2) 실제 데이터로 갱신 (API 키를 가진 서버에서)
GENRANK_API_KEY=... python3 tools/sync_genrank.py --limit 40 --out data/latest.json

# 3) API 키 없이 화면만 확인하고 싶으면
python3 tools/make_sample.py   # data/sample.json (예시 데이터, meta.is_sample=true 로 표시)
```

- `data/latest.json`이 있으면 그 파일을 읽고, 없으면 `data/sample.json`을 읽습니다. 예시 데이터를 읽을 때는 화면 위에 "예시 데이터" 안내가 뜹니다.
- 사전 확인용: `tools/make_sample.py`의 예시 데이터로 홈·검색·정렬·상세·빈 결과·없는 카테고리 화면을 확인했습니다.

## 파일 구조

```
index.html            화면 뼈대
assets/app.js         화면 렌더링·검색·정렬·상세 보기 (의존성 없는 바닐라 JS)
assets/styles.css     반응형 스타일 (모바일 우선)
data/latest.json      실제 동기화 결과 (GenRank API v2 캐시)
data/sample.json      개발용 예시 데이터 (실제 값 아님, is_sample=true)
tools/sync_genrank.py GenRank API v2 → data/latest.json 동기화 스크립트
tools/make_sample.py  예시 데이터 생성
```

## AI 코딩 도구 사용 명시

- 사용 도구: **Claude (Anthropic)** — AI 코딩 도구.
- 사용 범위: HTML/CSS/JS 화면 코드, Python 동기화 스크립트, README·안내 문구의 초안 작성과 검수. 코드 구조 결정, 실제 데이터 동기화·배포·동작 확인은 참가자가 직접 수행했습니다.
- GenRank API 응답의 문구·브랜드명 등 자료 자체를 AI가 생성한 것은 아닙니다.

## 출처 및 라이선스

- 데이터: [GenRank.com](https://www.genrank.com) — 화면에 `출처: GenRank.com` 표기.
- 코드: MIT License (`LICENSE` 참고).
- 이 작품은 GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작입니다.
