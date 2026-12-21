#!/usr/bin/env python3
"""data/sample.json 생성 — 실제 API 응답이 오기 전에 화면 동작을 확인하기 위한 예시 데이터.

실제 자료가 아닙니다. meta.is_sample=true 로 표시되고, 화면에도 '예시 데이터' 안내가 뜹니다.
동기화(tools/sync_genrank.py)가 만든 data/latest.json 이 있으면 앱은 그쪽을 우선 사용합니다.
"""
import json
import os
import random

random.seed(20261221)

SURFACES = [
    {"model_id": "openai/gpt", "name": "ChatGPT"},
    {"model_id": "anthropic/claude", "name": "Claude"},
    {"model_id": "google/gemini", "name": "Gemini"},
    {"model_id": "naver/ai-briefing", "name": "네이버 AI 브리핑"},
    {"model_id": "naver/ai-tab", "name": "네이버 AI탭"},
    {"model_id": "google/ai-overview", "name": "구글 AI 개요"},
]

# (카테고리 key, 이름, 질문 수, 브랜드 수, 1~5위 브랜드)
CATS = [
    ("services-restaurant-brands", "외식 프랜차이즈", 18, 42, ["맘스터치", "버거킹", "동대문 엽기떡볶이", "샐러디", "bhc"]),
    ("software-entertainment-videostreaming", "영상 스트리밍 앱", 15, 28, ["넷플릭스", "TVING", "쿠팡플레이", "디즈니+", "Wavve"]),
    ("services-cafe-bakery", "카페 및 베이커리", 22, 55, ["컴포즈커피", "투썸", "빽다방", "스타벅스", "메가커피"]),
    ("services-logistics-courier", "택배 및 퀵서비스", 12, 24, ["CJ대한통운", "우체국 소포", "롯데택배", "한진택배", "쿠팡 로켓배송"]),
    ("software-social-dating", "데이팅 앱", 9, 19, ["Tinder", "범블", "스카이피플", "글램", "위피"]),
    ("content-webnovels", "웹소설", 14, 36, ["전지적 독자 시점", "화산귀환", "재혼 황후", "시리도록 찬란하게", "천재 궁수의 스트리밍"]),
    ("orgs-education", "교육 기관", 10, 40, ["서울대학교", "연세대", "성균관대", "고려대", "한양대"]),
    ("events-gaming", "게임 이벤트", 8, 21, ["지스타", "gamescom", "AGF", "닌텐도 다이렉트", "블리즈컨"]),
    ("animals-dogs", "강아지", 16, 44, ["푸들", "말티즈", "비숑 프리제", "포메라니안", "시바이누"]),
    ("animals-cats", "고양이", 16, 38, ["랙돌", "메인쿤", "러시안 블루", "브리티시 숏헤어", "코리안 숏헤어"]),
    ("software-music-streaming", "음악 스트리밍 앱", 11, 17, ["YouTube Music", "Spotify", "Melon", "지니뮤직", "FLO"]),
    ("services-appliance-rental", "가전 렌탈", 9, 15, ["코웨이", "SK매직", "LG전자", "쿠쿠", "청호나이스"]),
    ("products-baby-safety", "베이비 모니터 및 안전용품", 7, 23, ["아가드", "TP-Link Tapo C210", "TP-Link Tapo C225", "필립스 아벤트", "모윰"]),
    ("services-logistics-storage", "셀프스토리지 및 짐보관", 6, 14, ["미니창고 다락", "편안창고", "스토어허브", "짐캐리", "다락창고"]),
    ("events-life", "라이프 이벤트 및 경험", 13, 30, ["패러글라이딩", "Skydiving", "부여 열기구 자유비행", "번지점프", "서핑"]),
    ("animals-plants", "식물 및 가드닝", 12, 33, ["산세베리아", "스투키", "금전수", "몬스테라", "스킨답서스"]),
    ("concepts-languages", "언어", 10, 22, ["일본어", "스페인어", "영어", "중국어", "프랑스어"]),
    ("activities-social", "사교 활동", 9, 18, ["보드게임 카페", "방탈출", "도예", "볼링", "클라이밍"]),
    ("orgs-nonprofit-ngo", "비영리 및 NGO", 8, 25, ["초록우산", "굿네이버스 인터내셔날", "World Vision", "유니세프", "적십자"]),
    ("events-sports", "스포츠 이벤트", 8, 20, ["서울마라톤", "FIFA 월드컵", "JTBC 서울마라톤", "KBO 리그", "올림픽"]),
]


def build():
    cats = []
    for key, name, questions, brands, names in CATS:
        n = 10
        top = names + [f"브랜드{i}" for i in range(len(names) + 1, n + 1)]
        ranking = []
        for i, b in enumerate(top):
            rank = i + 1
            prev = None
            if i < 5:
                delta = random.choice([-2, -1, 0, 0, 0, 1, 2])
                prev = max(1, min(10, rank + delta))
                if prev == rank:
                    prev = rank
            score = round(max(0.5, 40 - i * 3.7 + random.uniform(-0.8, 0.8)), 2)
            ranking.append({"rank": rank, "name": b, "slug": f"sample-{i+1}", "score": score, "previous_rank": prev})

        # AI별 언급 수: 대부분 종합 1위에 몰리지만 카테고리마다 조금씩 갈림
        agree_model = random.choice(["consensus", "consensus", "consensus", "split2", "split3"])
        matrix_rows = []
        for i, b in enumerate(top):
            mentions = []
            for j, s in enumerate(SURFACES):
                if i == 0:
                    base = random.randint(6, 12)
                elif i == 1:
                    base = random.randint(3, 8)
                else:
                    base = random.randint(0, 4)
                mentions.append(base)
            matrix_rows.append({"name": b, "slug": f"sample-{i+1}", "rank": i + 1, "mentions": mentions, "total": sum(mentions)})
        # 카테고리별로 1위가 아닌 브랜드가 어떤 표면에서 앞서게 만든다
        if agree_model == "split2":
            for j in (1, 4):
                matrix_rows[1]["mentions"][j] = matrix_rows[0]["mentions"][j] + 5
        elif agree_model == "split3":
            for j in (2, 5):
                matrix_rows[2]["mentions"][j] = matrix_rows[0]["mentions"][j] + 4
            matrix_rows[1]["mentions"][0] += 3
        for r in matrix_rows:
            r["total"] = sum(r["mentions"])

        per_surface = []
        for j, s in enumerate(SURFACES):
            best_i, best_m = 0, -1
            for i, r in enumerate(matrix_rows):
                if r["mentions"][j] > best_m:
                    best_m = r["mentions"][j]
                    best_i = i
            per_surface.append(
                {
                    "model_id": s["model_id"],
                    "name": s["name"],
                    "top_name": matrix_rows[best_i]["name"],
                    "mentions": best_m,
                    "agrees": matrix_rows[best_i]["name"] == ranking[0]["name"],
                }
            )
        agreeing = sum(1 for p in per_surface if p["agrees"])
        distinct = len({p["top_name"] for p in per_surface})
        weeks = ["2026-11-29", "2026-12-06", "2026-12-13", "2026-12-20"]
        series = []
        for i in range(3):
            base_rank = i + 1
            ranks = [max(1, min(10, base_rank + random.choice([-1, 0, 0, 1]))) for _ in weeks[:-1]] + [base_rank]
            series.append({"name": ranking[i]["name"], "current_rank": base_rank, "ranks": ranks})

        cats.append(
            {
                "key": key,
                "name": name,
                "level": 2,
                "parent_key": None,
                "questions": questions,
                "brands": brands,
                "week_start": "2026-12-20",
                "previous_week": "2026-12-13",
                "methodology_version": "sample",
                "ranking": ranking,
                "matrix": {"surfaces": [{"model_id": s["model_id"], "name": s["name"], "weight": 0.17} for s in SURFACES], "rows": matrix_rows, "window": {"from_week": "2026-11-29", "to_week": "2026-12-20", "weeks": 4}},
                "surfaces": per_surface,
                "agreement": {"count": agreeing, "total": len(SURFACES), "distinct_tops": distinct, "consensus_name": ranking[0]["name"], "missing_surfaces": 0},
                "history": {"weeks": weeks, "series": series},
            }
        )

    return {
        "meta": {
            "source": "GenRank.com",
            "api": "v2",
            "language": "ko",
            "is_sample": True,
            "sample_notice": "화면 동작 확인용 예시 데이터입니다. 실제 GenRank.com 측정값이 아닙니다.",
            "generated_at": "2026-12-18T20:00:00+09:00",
            "week_start": "2026-12-20",
            "previous_week": "2026-12-13",
            "window": {"from_week": "2026-11-29", "to_week": "2026-12-20", "weeks": 4},
            "category_count": len(cats),
            "surfaces_total": SURFACES,
            "errors": [],
        },
        "categories": cats,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "..", "data", "sample.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(build(), f, ensure_ascii=False, separators=(",", ":"))
    print("wrote", os.path.normpath(out))
