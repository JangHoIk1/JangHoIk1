# 개별 페이지 SEO 메타데이터 증거 (실제 생성 HTML 발췌)

`tools/build_static.py`의 `head_html()`이 모든 페이지에 고유 `<title>`·`<meta name="description">`·`canonical`·`og:url`·`og:title`·`og:description`·`og:image`·`og:image:alt`·`twitter:image`·`twitter:image:alt`를 넣습니다. 아래는 실제 생성된 정적 HTML에서 뽑은 값 그대로입니다.

- 개별 정적 페이지 827장 (`c/` 40 + `b/` 387 + `q/` 400): 고유 `<title>` 827종 · 고유 `description` 827종 · 고유 `canonical` 827종 · 고유 `og:image:alt` 827종 · `og:image` 1종(1200×630 공용 공유 그림 `og-image.png`).
- 구조화 데이터: 카테고리·브랜드 페이지 427장 `application/ld+json`(Article/WebPage), 질문 페이지 400장 `FAQPage` JSON-LD.
- 목차·보드 페이지 `c/`·`q/`·`w/`도 같은 메타를 가집니다.

## c/content-music/index.html

- title: <title>음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 | AI 라디오</title>
- meta description: <meta name="description" content="2026년 12월 20일 주차 GenRank.com ‘음악 아티스트’ 순위. AI 6곳 중 6곳이 방탄소년단를 1위로 꼽았고(공통 1위 비율 100 · 갈림 0 · 1위 1갈래) 지난주 대비 변동, 상위 10위, 최근 4주 흐름, 질문, API 대조표를 담았습니다. 출처: GenRank.com">
- canonical: <link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/c/content-music/">
- og:url: <meta property="og:url" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/c/content-music/">
- og:title: <meta property="og:title" content="음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 | AI 라디오">
- og:description: <meta property="og:description" content="2026년 12월 20일 주차 GenRank.com ‘음악 아티스트’ 순위. AI 6곳 중 6곳이 방탄소년단를 1위로 꼽았고(공통 1위 비율 100 · 갈림 0 · 1위 1갈래) 지난주 대비 변동, 상위 10위, 최근 4주 흐름, 질문, API 대조표를 담았습니다. 출처: GenRank.com">
- og:image: <meta property="og:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- og:image:alt: <meta property="og:image:alt" content="음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 | AI 라디오">
- twitter:image: <meta name="twitter:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- twitter:image:alt: <meta name="twitter:image:alt" content="음악 아티스트 — AI 6곳 공통 1위 6/6 · 갈림 0 | AI 라디오">

## b/방탄소년단/index.html

- title: <title>방탄소년단 — AI 6곳 언급 순위 · 음악 아티스트 1위 | AI 라디오</title>
- meta description: <meta name="description" content="2026년 12월 20일 주차 GenRank.com 기준 ‘방탄소년단’은(는) 음악 아티스트 카테고리 종합 1위, AI 6곳 중 6/6곳이 1위로 언급했습니다. 카테고리별 AI 6곳 순위·언급 수와 GenRank.com 프로필 링크. 출처: GenRank.com">
- canonical: <link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/b/%EB%B0%A9%ED%83%84%EC%86%8C%EB%85%84%EB%8B%A8/">
- og:url: <meta property="og:url" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/b/%EB%B0%A9%ED%83%84%EC%86%8C%EB%85%84%EB%8B%A8/">
- og:title: <meta property="og:title" content="방탄소년단 — AI 6곳 언급 순위 · 음악 아티스트 1위 | AI 라디오">
- og:description: <meta property="og:description" content="2026년 12월 20일 주차 GenRank.com 기준 ‘방탄소년단’은(는) 음악 아티스트 카테고리 종합 1위, AI 6곳 중 6/6곳이 1위로 언급했습니다. 카테고리별 AI 6곳 순위·언급 수와 GenRank.com 프로필 링크. 출처: GenRank.com">
- og:image: <meta property="og:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- og:image:alt: <meta property="og:image:alt" content="방탄소년단 — AI 6곳 언급 순위 · 음악 아티스트 1위 | AI 라디오">
- twitter:image: <meta name="twitter:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- twitter:image:alt: <meta name="twitter:image:alt" content="방탄소년단 — AI 6곳 언급 순위 · 음악 아티스트 1위 | AI 라디오">

## q/islands-visit-ko/index.html

- title: <title>여행하기 가장 좋은 섬은 어디인가? — 여행지 및 관광 AI 6곳 공통 1위 3/6 | AI 라디오</title>
- meta description: <meta name="description" content="2026년 12월 20일 주차 GenRank.com 질문 ‘여행하기 가장 좋은 섬은 어디인가?’이(가) 속한 ‘여행지 및 관광’ 카테고리의 AI 6곳 공통 1위 3/6, 1위 일본, 상위 10위와 AI별 언급 수. 출처: GenRank.com">
- canonical: <link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/q/islands-visit-ko/">
- og:url: <meta property="og:url" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/q/islands-visit-ko/">
- og:title: <meta property="og:title" content="여행하기 가장 좋은 섬은 어디인가? — 여행지 및 관광 AI 6곳 공통 1위 3/6 | AI 라디오">
- og:description: <meta property="og:description" content="2026년 12월 20일 주차 GenRank.com 질문 ‘여행하기 가장 좋은 섬은 어디인가?’이(가) 속한 ‘여행지 및 관광’ 카테고리의 AI 6곳 공통 1위 3/6, 1위 일본, 상위 10위와 AI별 언급 수. 출처: GenRank.com">
- og:image: <meta property="og:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- og:image:alt: <meta property="og:image:alt" content="여행하기 가장 좋은 섬은 어디인가? — 여행지 및 관광 AI 6곳 공통 1위 3/6 | AI 라디오">
- twitter:image: <meta name="twitter:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- twitter:image:alt: <meta name="twitter:image:alt" content="여행하기 가장 좋은 섬은 어디인가? — 여행지 및 관광 AI 6곳 공통 1위 3/6 | AI 라디오">

## c/index.html

- title: <title>카테고리 40개 이번 주 순위 | AI 라디오</title>
- meta description: <meta name="description" content="GenRank.com API v2 한국어 인덱스 2026-12-20 측정 주, 40개 카테고리의 이번 주 1위와 점수. 측정 주 2026-12-20 · 출처: GenRank.com.">
- canonical: <link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/c/">
- og:url: <meta property="og:url" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/c/">
- og:title: <meta property="og:title" content="카테고리 40개 이번 주 순위 | AI 라디오">
- og:description: <meta property="og:description" content="GenRank.com API v2 한국어 인덱스 2026-12-20 측정 주, 40개 카테고리의 이번 주 1위와 점수. 측정 주 2026-12-20 · 출처: GenRank.com.">
- og:image: <meta property="og:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- og:image:alt: <meta property="og:image:alt" content="카테고리 40개 이번 주 순위 | AI 라디오">
- twitter:image: <meta name="twitter:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- twitter:image:alt: <meta name="twitter:image:alt" content="카테고리 40개 이번 주 순위 | AI 라디오">

## q/index.html

- title: <title>질문 400개 | AI 라디오</title>
- meta description: <meta name="description" content="GenRank.com API v2 한국어 인덱스 2026-12-20 측정 주, 400개 질문의 이번 주 답변과 AI 6곳 공통 1위. 측정 주 2026-12-20 · 출처: GenRank.com.">
- canonical: <link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/q/">
- og:url: <meta property="og:url" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/q/">
- og:title: <meta property="og:title" content="질문 400개 | AI 라디오">
- og:description: <meta property="og:description" content="GenRank.com API v2 한국어 인덱스 2026-12-20 측정 주, 400개 질문의 이번 주 답변과 AI 6곳 공통 1위. 측정 주 2026-12-20 · 출처: GenRank.com.">
- og:image: <meta property="og:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- og:image:alt: <meta property="og:image:alt" content="질문 400개 | AI 라디오">
- twitter:image: <meta name="twitter:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- twitter:image:alt: <meta name="twitter:image:alt" content="질문 400개 | AI 라디오">

## w/index.html

- title: <title>관심 브랜드 보드 — 주간 순위·변동·AI별 위치 | AI 라디오</title>
- meta description: <meta name="description" content="GenRank.com 데이터로 관심 브랜드의 이번 주 순위·전주 대비 변동·AI 6곳별 언급 순위를 모아 보고, 보고서용 요약 문장·마크다운·CSV로 내보내는 관심 브랜드 보드. 목록은 브라우저에만 저장됩니다. 출처: GenRank.com">
- canonical: <link rel="canonical" href="https://janghoik1.github.io/JangHoIk1/hanmoksori/w/">
- og:url: <meta property="og:url" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/w/">
- og:title: <meta property="og:title" content="관심 브랜드 보드 — 주간 순위·변동·AI별 위치 | AI 라디오">
- og:description: <meta property="og:description" content="GenRank.com 데이터로 관심 브랜드의 이번 주 순위·전주 대비 변동·AI 6곳별 언급 순위를 모아 보고, 보고서용 요약 문장·마크다운·CSV로 내보내는 관심 브랜드 보드. 목록은 브라우저에만 저장됩니다. 출처: GenRank.com">
- og:image: <meta property="og:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- og:image:alt: <meta property="og:image:alt" content="관심 브랜드 보드 — 주간 순위·변동·AI별 위치 | AI 라디오">
- twitter:image: <meta name="twitter:image" content="https://janghoik1.github.io/JangHoIk1/hanmoksori/og-image.png">
- twitter:image:alt: <meta name="twitter:image:alt" content="관심 브랜드 보드 — 주간 순위·변동·AI별 위치 | AI 라디오">
