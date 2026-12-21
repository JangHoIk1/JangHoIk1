#!/usr/bin/env python3
"""AI 라디오 v5 — data/latest.json(+ data/questions.json) -> 정적 리포트 사이트 생성.

에디토리얼/분석 리포트형 레이아웃(상단 한 줄 브리핑 + 빠른 카테고리 인덱스 + 비교 밀도 높은
데이터 표 + AI 6곳 공통 1위/갈림 인라인 바)으로 아래 정적 페이지를 만든다. 모든 페이지는 자바스크립트
없이도 내용이 그대로 보이고, 자바스크립트(assets/app.js)는 검색·정렬·CSV·마크다운 복사·
관심 브랜드 담기 같은 기능을 점진적으로 강화한다.

생성물:
  index.html                 홈 — 이번 주 공통 1위·갈림 리포트 (40개 카테고리 표·급등락/신규 진입·측정 패널·분석 흐름)
  c/{key}/index.html    ×40  카테고리 리포트 — AI 6곳 인라인 바, 상위 10위, 4주 흐름, 질문, API 대조표
  b/index.html               브랜드 역검색 — 상위 10위 387개 브랜드
  b/{slug}/index.html   ×387 브랜드 리포트 — 카테고리별 순위·AI 6곳별 언급 순위·관심 브랜드 담기
  q/{slug}/index.html   ×400 질문 페이지 — 질문이 속한 카테고리의 공통 1위·순위
  w/index.html               관심 브랜드 보드 (JS; data/brands.json 로드)
  data/brands.json           브랜드 역검색·관심 브랜드 보드용 브랜드 색인
  sitemap.xml, robots.txt

사용 예:
  python3 tools/build_static.py
  python3 tools/build_static.py --data data/latest.json --questions data/questions.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import shutil
from typing import Any
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://janghoik1.github.io/JangHoIk1/hanmoksori"
GENRANK_SITE = "https://www.genrank.com"
KST = dt.timezone(dt.timedelta(hours=9))

CRITICAL_CSS = (
    ":root{--paper:#f5f1e6;--ink:#17211c}body{margin:0;background:var(--paper);color:var(--ink);"
    "font-family:-apple-system,BlinkMacSystemFont,'Apple SD Gothic Neo','Noto Sans KR','Malgun Gothic',sans-serif;line-height:1.58}"
    ".wrap{width:min(1180px,100% - 32px);margin:0 auto}.table-scroll,.table-card{overflow-x:auto}img{max-width:100%}"
    "a{color:#1d4b37}table{border-collapse:collapse;width:100%}"
)


# --------------------------------------------------------------------------- helpers

def esc(v: Any) -> str:
    return html.escape(str(v if v is not None else ""), quote=True)


def qseg(v: Any) -> str:
    """URL 경로 한 칸(카테고리 key·브랜드 slug·질문 slug)을 퍼센트 인코딩."""
    return quote(str(v if v is not None else ""), safe="")


def fmt_week(week: str | None) -> str:
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", week or "")
    if not m:
        return week or "—"
    return f"{m.group(1)}년 {int(m.group(2))}월 {int(m.group(3))}일 주차"


def short_week(week: str | None) -> str:
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", week or "")
    if not m:
        return week or ""
    return f"{int(m.group(2))}/{int(m.group(3))}"


def fmt_dt(iso: str | None) -> str:
    if not iso:
        return ""
    try:
        t = dt.datetime.fromisoformat(iso)
        if t.tzinfo is None:
            t = t.replace(tzinfo=KST)
        return t.astimezone(KST).strftime("%Y-%m-%d %H:%M KST")
    except ValueError:
        return iso


def fmt_int(n: Any) -> str:
    try:
        return f"{int(n):,}"
    except (TypeError, ValueError):
        return str(n if n is not None else "")


def delta_text(rank: Any, prev: Any) -> str:
    if prev is None or prev == "":
        return "NEW"
    d = int(prev) - int(rank)
    if d > 0:
        return f"▲{d}"
    if d < 0:
        return f"▼{-d}"
    return "–"


def delta_cls(rank: Any, prev: Any) -> str:
    if prev is None or prev == "":
        return "new"
    d = int(prev) - int(rank)
    return "up" if d > 0 else ("down" if d < 0 else "same")


def delta_html(rank: Any, prev: Any) -> str:
    return f'<span class="delta {delta_cls(rank, prev)}">{esc(delta_text(rank, prev))}</span>'


def rank_change_text(prev: Any, rank: Any) -> str:
    if prev is None or prev == "":
        return "NEW"
    d = int(prev) - int(rank)
    return "0" if d == 0 else (f"+{d}" if d > 0 else str(d))


def genrank_cat_url(key: str) -> str:
    return f"{GENRANK_SITE}/ko-kr/c/{qseg(key)}"


def genrank_entity_url(slug: str) -> str:
    return f"{GENRANK_SITE}/ko-kr/e/{qseg(slug)}"


def genrank_question_url(qslug: str) -> str:
    return f"{GENRANK_SITE}/ko-kr/q/{qseg(qslug)}"


def page_url(kind: str, ident: str | None = None) -> str:
    if kind == "home":
        return SITE + "/"
    if kind == "brands":
        return SITE + "/b/"
    if kind == "watch":
        return SITE + "/w/"
    if kind == "category":
        return f"{SITE}/c/{qseg(ident)}/"
    if kind == "brand":
        return f"{SITE}/b/{qseg(ident)}/"
    if kind == "question":
        return f"{SITE}/q/{qseg(ident)}/"
    return SITE + "/"


# --------------------------------------------------------------------------- model

def enrich_category(c: dict[str, Any], questions: dict[str, Any] | None, name_to_slug: dict[str, str]) -> dict[str, Any]:
    e = dict(c)
    a = c.get("agreement") or {}
    count = int(a.get("count") or 0)
    total = int(a.get("total") or 6) or 6
    e["cons_idx"] = int(round(count * 100 / total))
    e["dev_idx"] = 100 - e["cons_idx"]
    rk = c.get("ranking") or []
    gap = None
    if len(rk) > 1 and rk[0].get("score") and rk[1].get("score") is not None:
        try:
            gap = round((float(rk[0]["score"]) - float(rk[1]["score"])) / float(rk[0]["score"]) * 100, 1)
        except (TypeError, ValueError, ZeroDivisionError):
            gap = None
    e["gap_pct"] = gap
    e["change_score"] = sum(
        abs(int(r["previous_rank"]) - int(r["rank"]))
        for r in rk[:10]
        if r.get("previous_rank") not in (None, "")
    )
    e["max_mentions"] = max([int(s.get("mentions") or 0) for s in (c.get("surfaces") or [])] or [1]) or 1
    e["search"] = " ".join(
        [str(c.get("name") or ""), str(c.get("key") or "")] + [str(r.get("name") or "") for r in rk[:5]]
    ).lower()
    qdata = ((questions or {}).get("categories") or {}).get(c.get("key"), {}) or {}
    e["questions_list"] = qdata.get("questions") or []
    e["questions_total_api"] = qdata.get("total")
    # 표면별 1위 브랜드 slug (내부 브랜드 페이지 링크용)와 가중치(matrix surfaces 의 weight)
    weights = {s.get("name"): s.get("weight") for s in ((c.get("matrix") or {}).get("surfaces") or [])}
    for s in e.get("surfaces") or []:
        tn = s.get("top_name")
        s["top_slug"] = name_to_slug.get(tn, tn) if tn else None
        if s.get("weight") is None:
            s["weight"] = weights.get(s.get("name"))
    e["genrank_url"] = genrank_cat_url(c["key"])
    e["local_url"] = f"c/{qseg(c['key'])}/"
    e["abs_url"] = page_url("category", c["key"])
    return e


def build_brands(cats: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    brands: dict[str, dict[str, Any]] = {}
    for c in cats:
        mx = c.get("matrix") or {}
        surfaces = mx.get("surfaces") or []
        rows = mx.get("rows") or []
        row_by_name = {r.get("name"): r for r in rows}
        ai_ranks: dict[str, list[int | None]] = {}
        for r in rows:
            arr: list[int | None] = []
            for j in range(len(surfaces)):
                m = int((r.get("mentions") or [0])[j] or 0) if j < len(r.get("mentions") or []) else 0
                if m <= 0:
                    arr.append(None)
                else:
                    better = sum(
                        1 for r2 in rows
                        if (int((r2.get("mentions") or [0])[j] or 0) if j < len(r2.get("mentions") or []) else 0) > m
                    )
                    arr.append(better + 1)
            ai_ranks[r.get("name")] = arr
        ag = c.get("agreement") or {}
        consensus = ag.get("consensus_name") or ((c.get("ranking") or [{}])[0].get("name") or "")
        for rk in c.get("ranking") or []:
            name = rk.get("name")
            slug = rk.get("slug") or name
            row = row_by_name.get(name)
            ai = []
            for j, s in enumerate(c.get("surfaces") or []):
                m = 0
                if row and j < len(row.get("mentions") or []):
                    m = int(row["mentions"][j] or 0)
                ranks = ai_ranks.get(name) or []
                ai.append({
                    "name": s.get("name"),
                    "mentions": m,
                    "rank": ranks[j] if j < len(ranks) else None,
                    "isTop": bool(s.get("top_name") == name),
                    "top_name": s.get("top_name"),
                    "top_mentions": s.get("mentions"),
                })
            b = brands.setdefault(slug, {"name": name, "slug": slug, "cats": []})
            b["cats"].append({
                "key": c["key"],
                "name": c["name"],
                "week_start": c.get("week_start"),
                "rank": rk.get("rank"),
                "previous_rank": rk.get("previous_rank"),
                "score": rk.get("score"),
                "consensus": consensus,
                "isConsensus": consensus == name,
                "agreement": {
                    "count": ag.get("count"),
                    "total": ag.get("total"),
                    "distinct_tops": ag.get("distinct_tops"),
                    "consensus_name": consensus,
                },
                "cons_idx": c.get("cons_idx"),
                "dev_idx": c.get("dev_idx"),
                "ai": ai,
            })
    for b in brands.values():
        b["cats"].sort(key=lambda x: (x.get("rank") or 999))
    return brands


def brand_summary_sentence(b: dict[str, Any], week: str) -> str:
    lines = []
    for cat in b["cats"]:
        d = delta_text(cat["rank"], cat.get("previous_rank"))
        if d == "NEW":
            delta_txt = "신규 진입"
        elif d.startswith("▲"):
            delta_txt = "전주 대비 " + d + " 상승"
        elif d.startswith("▼"):
            delta_txt = "전주 대비 " + d + " 하락"
        else:
            delta_txt = "전주와 같은 순위"
        ai = cat.get("ai") or []
        tops = sum(1 for x in ai if x.get("isTop"))
        total = len(ai)
        ag = cat.get("agreement") or {}
        if total and tops == total:
            agree_txt = f"AI {total}곳 모두 1위로 언급"
        elif cat.get("isConsensus"):
            agree_txt = f"AI {total}곳 중 {tops}곳이 1위로 언급(공통 1위 {cat['consensus']})"
        else:
            agree_txt = f"AI 공통 1위는 {cat['consensus']}({ag.get('count')}/{ag.get('total')}), 이 브랜드는 AI 1위 {tops}/{total}곳"
        score = f"{cat['score']:.2f}" if isinstance(cat.get("score"), (int, float)) else cat.get("score")
        lines.append(
            f"- {week} 주차 · {b['name']}: {cat['name']} 종합 {cat['rank']}위 (GenRank {score}점, {delta_txt}). {agree_txt}."
        )
    return "\n".join(lines)


def build_model(data: dict[str, Any], questions: dict[str, Any] | None) -> dict[str, Any]:
    meta = data.get("meta") or {}
    cats_raw = data.get("categories") or []
    name_to_slug = {}
    for c in cats_raw:
        for r in c.get("ranking") or []:
            if r.get("name"):
                name_to_slug[r["name"]] = r.get("slug") or r["name"]
    cats = [enrich_category(c, questions, name_to_slug) for c in cats_raw]
    brands = build_brands(cats)

    total = len(cats)
    unanimous = [c for c in cats if (c.get("agreement") or {}).get("total") and (c.get("agreement") or {}).get("count") == (c.get("agreement") or {}).get("total")]
    un_n = len(unanimous)
    split_n = total - un_n
    most_split = max(cats, key=lambda c: (c["dev_idx"], (c.get("agreement") or {}).get("distinct_tops") or 0, c.get("name") or "")) if cats else None
    top_unanimous = max(unanimous, key=lambda c: (c.get("questions") or 0, c.get("name") or "")) if unanimous else None

    movers: list[dict[str, Any]] = []
    news: list[dict[str, Any]] = []
    for c in cats:
        for r in (c.get("ranking") or [])[:10]:
            item = {
                "cat": c, "name": r.get("name"), "slug": r.get("slug") or r.get("name"),
                "rank": r.get("rank"), "prev": r.get("previous_rank"), "score": r.get("score"),
            }
            if r.get("previous_rank") in (None, ""):
                news.append(item)
            else:
                d = int(r["previous_rank"]) - int(r["rank"])
                if d != 0:
                    item["delta"] = d
                    movers.append(item)
    movers.sort(key=lambda m: (-abs(m["delta"]), -m["delta"], m["rank"] or 99, m["cat"]["name"]))
    risers = [m for m in movers if m["delta"] > 0]
    fallers = sorted([m for m in movers if m["delta"] < 0], key=lambda m: (m["delta"], m["rank"] or 99, m["cat"]["name"]))
    news.sort(key=lambda m: (m["cat"]["name"], m["rank"] or 99))

    surfaces_total = meta.get("surfaces_total") or []
    ai_stats = []
    for i, m in enumerate(surfaces_total):
        agree = 0
        covered = 0
        for c in cats:
            ss = c.get("surfaces") or []
            if i < len(ss):
                covered += 1
                if ss[i].get("agrees"):
                    agree += 1
        ai_stats.append({
            "name": m.get("name"), "provider": m.get("provider"), "weight": m.get("weight"),
            "agree": agree, "covered": covered, "rate": int(round(agree * 100 / covered)) if covered else 0,
        })

    week = meta.get("week_start")
    prev_week = meta.get("previous_week")
    gen_iso = meta.get("generated_at") or ""
    generated = fmt_dt(gen_iso)
    methodology = cats[0].get("methodology_version") if cats else None

    # 한 줄 브리핑 (HTML·텍스트) — 6차: 이번 주 발견과 같은 발견을 한 줄로
    insights = build_insights(cats, surfaces_total, week)
    brief_parts = [
        f"이번 주 <strong>{total}개 카테고리</strong> 가운데 <strong>{un_n}개</strong>는 AI 6곳이 같은 1위를 꼽았고, "
        f"<strong>{split_n}개</strong>는 갈렸습니다."
    ]
    if insights["close"]:
        brief_parts.append(
            "1·2위 점수 격차가 1% 미만인 곳은 "
            + ", ".join(f"{esc(x['cat']['name'])} {x['gap']:.2f}%" for x in insights["close"])
            + "이고,"
        )
    if most_split:
        ms_a = most_split.get("agreement") or {}
        brief_parts.append(
            f"가장 크게 갈린 곳은 ‘{esc(most_split['name'])}’(공통 1위 {ms_a.get('count')}/{ms_a.get('total')} · 1위 {ms_a.get('distinct_tops')}갈래)입니다."
        )
    if risers:
        r0 = risers[0]
        brief_parts.append(
            f"지난주 대비 가장 크게 오른 브랜드는 {esc(r0['name'])}({esc(r0['cat']['name'])}, {r0['prev']}위→{r0['rank']}위 ▲{r0['delta']})입니다."
        )
    briefing_html = " ".join(brief_parts)
    briefing_text = re.sub(r"<[^>]+>", "", briefing_html)

    return {
        "meta": meta,
        "cats": cats,
        "brands": brands,
        "name_to_slug": name_to_slug,
        "total": total,
        "unanimous_n": un_n,
        "split_n": split_n,
        "most_split": most_split,
        "top_unanimous": top_unanimous,
        "movers": movers,
        "risers": risers,
        "fallers": fallers,
        "news": news,
        "ai_stats": ai_stats,
        "surfaces_total": surfaces_total,
        "week": week,
        "prev_week": prev_week,
        "generated": generated,
        "gen_iso": gen_iso,
        "methodology": methodology,
        "briefing_html": briefing_html,
        "briefing_text": briefing_text,
        "insights": insights,
        "diag": build_diag_data(cats, brands, surfaces_total, week, generated),
    }


def _gap_exact(c: dict[str, Any]) -> float | None:
    rk = c.get("ranking") or []
    if len(rk) > 1 and rk[0].get("score") and rk[1].get("score") is not None:
        try:
            return round((float(rk[0]["score"]) - float(rk[1]["score"])) / float(rk[0]["score"]) * 100, 2)
        except (TypeError, ValueError, ZeroDivisionError):
            return None
    return None


def _top_counts(c: dict[str, Any]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for s in c.get("surfaces") or []:
        t = s.get("top_name") or ""
        if t:
            counts[t] = counts.get(t, 0) + 1
    return counts


def _counts_text(counts: dict[str, int]) -> str:
    return " · ".join(f"{k} {v}곳" for k, v in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


def build_insights(cats: list[dict[str, Any]], surfaces_total: list[dict[str, Any]], week: str | None) -> dict[str, Any]:
    """6차: 5차 심사평의 '이 서비스가 아니면 알 수 없는 고유 발견'을 홈 최상단에 세우기 위한 계산."""
    lone: list[dict[str, Any]] = []
    close: list[dict[str, Any]] = []
    single: list[dict[str, Any]] = []
    unanimous: list[dict[str, Any]] = []
    zero: list[dict[str, Any]] = []
    for c in cats:
        a = c.get("agreement") or {}
        cnt = int(a.get("count") or 0)
        tot = int(a.get("total") or 6) or 6
        dist = int(a.get("distinct_tops") or 0)
        cons = a.get("consensus_name") or ((c.get("ranking") or [{}])[0].get("name") or "")
        g2 = _gap_exact(c)
        if tot and cnt == tot:
            unanimous.append(c)
        if cnt == 0:
            zero.append({"cat": c, "counts": _top_counts(c)})
        if cnt == tot - 1 and dist == 2:
            diss = [s for s in (c.get("surfaces") or []) if not s.get("agrees")]
            lone.append({"cat": c, "consensus": cons, "dissenters": diss})
        if g2 is not None and g2 < 1.0:
            rk = c.get("ranking") or []
            close.append({"cat": c, "gap": g2, "first": rk[0], "second": rk[1]})
        if cnt == 1:
            agree_s = [s.get("name") for s in (c.get("surfaces") or []) if s.get("agrees")]
            single.append({"cat": c, "consensus": cons, "ai": (agree_s[0] if agree_s else ""), "counts": _top_counts(c)})
    close.sort(key=lambda x: x["gap"])
    unanimous.sort(key=lambda c: (c.get("name") or ""))
    single.sort(key=lambda x: (x["cat"].get("name") or ""))
    lone.sort(key=lambda x: (x["cat"].get("name") or ""))
    return {
        "week": week,
        "lone": lone,
        "close": close,
        "single": single,
        "unanimous": unanimous,
        "zero": zero,
        "surfaces": [s.get("name") for s in (surfaces_total or [])],
    }


def build_diag_data(cats: list[dict[str, Any]], brands: dict[str, dict[str, Any]],
                    surfaces_total: list[dict[str, Any]], week: str | None, generated: str) -> dict[str, Any]:
    """6차: 홈 '10초 진단'이 페이지 안에서 바로 계산하도록 넣는 압축 색인."""
    cats_out: dict[str, Any] = {}
    for c in cats:
        a = c.get("agreement") or {}
        rk = c.get("ranking") or []
        tops = [s.get("top_name") or "" for s in (c.get("surfaces") or [])]
        cats_out[c["key"]] = {
            "n": c["name"],
            "a": int(a.get("count") or 0),
            "t": int(a.get("total") or 6),
            "d": int(a.get("distinct_tops") or 0),
            "cn": a.get("consensus_name") or (rk[0].get("name") if rk else ""),
            "gp": c.get("gap_pct"),
            "gp2": _gap_exact(c),
            "r": [[r.get("rank"), r.get("name"), round(float(r.get("score") or 0), 2)] for r in rk[:3]],
            "tp": tops,
            "q": c.get("questions"),
            "u": c["local_url"],
            "g": c["genrank_url"],
        }
    brands_out: dict[str, Any] = {}
    for slug, b in brands.items():
        brands_out[slug] = {
            "n": b["name"],
            "c": [[x["key"], x.get("rank"), x.get("previous_rank"),
                   round(float(x["score"]), 2) if isinstance(x.get("score"), (int, float)) else None]
                  for x in b.get("cats") or []],
        }
    return {
        "week": week or "",
        "generated": generated,
        "pageUrl": SITE + "/",
        "genrank": GENRANK_SITE,
        "surfaces": [s.get("name") for s in (surfaces_total or [])],
        "cats": cats_out,
        "brands": brands_out,
    }


# --------------------------------------------------------------------------- shared chrome

def head_html(*, title: str, desc: str, canonical: str, prefix: str, page: str,
              inline_css: str | None = None, inline_js: str | None = None,
              og_type: str = "website", jsonld: str | None = None,
              og_image: str | None = None) -> str:
    css = f'<link rel="stylesheet" href="{prefix}assets/styles.css">'
    if inline_css:
        css += f"<style>{inline_css}</style>"
    else:
        css += f"<style>{CRITICAL_CSS}</style>"
    scripts = ""
    if not inline_js:
        scripts += f'<script src="{prefix}assets/app.js" defer></script>\n'
    ld = ""
    if jsonld:
        ld = f'<script type="application/ld+json">{jsonld}</script>\n'
    og_img = og_image or f"{SITE}/og-image.png"
    return (
        "<!doctype html>\n"
        '<html lang="ko">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"  <title>{esc(title)}</title>\n"
        f'  <meta name="description" content="{esc(desc)}">\n'
        '  <meta name="robots" content="index,follow,max-image-preview:large">\n'
        f'  <link rel="canonical" href="{esc(canonical)}">\n'
        '  <meta name="theme-color" content="#1d4b37">\n'
        f'  <meta property="og:site_name" content="AI 라디오">\n'
        f'  <meta property="og:locale" content="ko_KR">\n'
        f'  <meta property="og:type" content="{esc(og_type)}">\n'
        f'  <meta property="og:title" content="{esc(title)}">\n'
        f'  <meta property="og:description" content="{esc(desc)}">\n'
        f'  <meta property="og:url" content="{esc(canonical)}">\n'
        f'  <meta property="og:image" content="{esc(og_img)}">\n'
        '  <meta property="og:image:width" content="1200">\n'
        '  <meta property="og:image:height" content="630">\n'
        f'  <meta property="og:image:alt" content="{esc(title)}">\n'
        '  <meta name="twitter:card" content="summary_large_image">\n'
        f'  <meta name="twitter:title" content="{esc(title)}">\n'
        f'  <meta name="twitter:description" content="{esc(desc)}">\n'
        f'  <meta name="twitter:image" content="{esc(og_img)}">\n'
        f'  <meta name="twitter:image:alt" content="{esc(title)}">\n'
        f'  <link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">\n'
        f"  {css}\n"
        f"{ld}"
        f"{scripts}"
        "</head>\n"
    )


def masthead(prefix: str, current: str) -> str:
    def cur(k: str) -> str:
        return ' aria-current="page"' if current == k else ""
    return (
        '<header class="masthead">\n'
        '  <div class="wrap mast-top">\n'
        f'    <a class="logo" href="{prefix}">AI 라디오</a>\n'
        '    <span class="logo-sub">GenRank.com 주간 순위 부록</span>\n'
        '    <nav class="nav" aria-label="화면 전환">\n'
        f'      <a href="{prefix}"{cur("home")}>AI 라디오 홈</a>\n'
        f'      <a href="{prefix}b/"{cur("brands")}>브랜드 역검색</a>\n'
        f'      <a href="{prefix}w/"{cur("watch")}>관심 브랜드</a>\n'
        f'      <a href="{prefix}#diagnose">10초 진단</a>\n'
        '      <a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener">GenRank.com ↗</a>\n'
        "    </nav>\n"
        "  </div>\n"
        "</header>\n"
    )


def footer_html(prefix: str, model: dict[str, Any]) -> str:
    meta = model["meta"]
    errors = meta.get("errors") or []
    return (
        '<footer class="foot">\n'
        '  <div class="wrap">\n'
        f'    <p><strong>데이터 출처</strong> <a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener">GenRank.com</a> API v2 (한국어 인덱스) · '
        f'측정 주 <strong>{esc(fmt_week(model["week"]))}</strong> ({esc(model["week"])}) · 동기화 {esc(model["generated"])} · '
        f'API 호출 {esc(meta.get("api_calls"))}회 · 오류 {len(errors)}건 · 방법론 v{esc(model.get("methodology") or "—")}</p>\n'
        f'    <p>원본 캐시 <a href="{prefix}data/latest.json">data/latest.json</a> · 질문 목록 <a href="{prefix}data/questions.json">data/questions.json</a> · '
        f'브랜드 색인 <a href="{prefix}data/brands.json">data/brands.json</a> · 카테고리 {esc(model["total"])}개 · 브랜드 {len(model["brands"])}개 (각 카테고리 상위 10위)</p>\n'
        '    <p class="small">순위는 AI 추천 빈도이며 품질·판매 순위가 아닙니다. GenRank 점수는 같은 카테고리·같은 주 안에서만 비교할 수 있습니다. '
        '공통 1위 비율 = 공통 1위를 꼽은 AI 수 ÷ 6 × 100, 갈림 정도 = 100 − 공통 1위 비율, 1위 분산 = AI 6곳이 꼽은 서로 다른 1위 브랜드 수, '
        '1·2위 격차 = (1위 점수 − 2위 점수) ÷ 1위 점수 × 100. 이 작품은 GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작입니다.</p>\n'
        f'    <p class="small"><a href="{prefix}">AI 라디오 홈</a> · <a href="{prefix}b/">브랜드 역검색</a> · <a href="{prefix}w/">관심 브랜드</a> · '
        f'<a href="{prefix}sitemap.xml">sitemap.xml</a> · <a href="{prefix}README.md">README.md</a></p>\n'
        "  </div>\n"
        "</footer>\n"
    )


def page_shell(*, model: dict[str, Any], page: str, title: str, desc: str, canonical: str, prefix: str,
               nav_current: str, body: str, inline_css: str | None = None, inline_js: str | None = None,
               jsonld: str | None = None, og_type: str = "website", og_image: str | None = None) -> str:
    head = head_html(title=title, desc=desc, canonical=canonical, prefix=prefix, page=page,
                     inline_css=inline_css, inline_js=inline_js, og_type=og_type, jsonld=jsonld,
                     og_image=og_image)
    body_attrs = (
        f'data-page="{esc(page)}" data-week="{esc(model["week"])}" '
        f'data-generated="{esc(model["generated"])}" data-generated-iso="{esc(model["gen_iso"])}" '
        f'data-page-url="{esc(canonical)}"'
    )
    return (
        head
        + f"<body {body_attrs}>\n"
        + f'<a class="skip" href="#main">본문으로 건너뛰기</a>\n'
        + masthead(prefix, nav_current)
        + body
        + footer_html(prefix, model)
        + (("<script>\n" + inline_js + "\n</script>\n") if inline_js else "")
        + "</body>\n</html>\n"
    )


def agbar_html(cat: dict[str, Any]) -> str:
    segs = []
    for s in cat.get("surfaces") or []:
        cls = "on" if s.get("agrees") else "off"
        title = f"{s.get('name')}: {s.get('top_name') or '언급 없음'} ({s.get('mentions')}건)"
        segs.append(f'<span class="seg {cls}" title="{esc(title)}"></span>')
    a = cat.get("agreement") or {}
    label = f"AI {a.get('total', 6)}곳 중 {a.get('count', 0)}곳이 공통 1위 {a.get('consensus_name') or ''} 선택, 1위 {a.get('distinct_tops', 0)}갈래"
    return f'<span class="agbar" role="img" aria-label="{esc(label)}">' + "".join(segs) + "</span>"


def stackbar_html(cat: dict[str, Any]) -> str:
    segs = []
    for s in cat.get("surfaces") or []:
        cls = "on" if s.get("agrees") else "off"
        title = f"{s.get('name')}: {s.get('top_name') or '언급 없음'} ({s.get('mentions')}건)"
        segs.append(f'<i class="{cls}" title="{esc(title)}"></i>')
    return '<div class="stackbar-lg" role="img" aria-label="AI 6곳 공통 1위 막대">' + "".join(segs) + "</div>"


def stack_legend(cat: dict[str, Any]) -> str:
    out = []
    for s in cat.get("surfaces") or []:
        cls = "on" if s.get("agrees") else "off"
        out.append(
            f'<span><i class="sw {cls}"></i>{esc(s.get("name"))} → {esc(s.get("top_name") or "언급 없음")}</span>'
        )
    return '<p class="stack-legend">' + " · ".join(out) + "</p>"


# --------------------------------------------------------------------------- insight briefing + 10초 진단

def _insight_cat_link(c: dict[str, Any]) -> str:
    return f'<a class="ib-cat-link" href="{c["local_url"]}">{esc(c["name"])}</a>'


def _insight_brand_link(name: str, name_to_slug: dict[str, str], cls: str = "ib-brand") -> str:
    slug = name_to_slug.get(name, name)
    return f'<a class="{cls}" href="b/{qseg(slug)}/">{esc(name)}</a>'


def _insight_src(c: dict[str, Any], brand_slug: str | None = None) -> str:
    out = f'<a class="ext" href="{esc(genrank_cat_url(c["key"]))}" target="_blank" rel="noopener">카테고리 ↗</a>'
    if brand_slug:
        out += f' <a class="ext" href="{esc(genrank_entity_url(brand_slug))}" target="_blank" rel="noopener">브랜드 프로필 ↗</a>'
    return out


def build_insights_html(model: dict[str, Any]) -> str:
    ins = model["insights"]
    n2s = model["name_to_slug"]
    items: list[str] = []

    # 01 — 한 곳만 다른 답 (lone dissenter)
    lone = ins["lone"]
    if lone:
        rows = []
        for it in lone:
            c = it["cat"]
            top = (c.get("ranking") or [{}])[0]
            diss = (it["dissenters"] or [{}])[0]
            dname = diss.get("top_name") or ""
            dslug = n2s.get(dname, dname)
            rows.append(
                "<li>"
                f'<span class="ib-lead">{_insight_cat_link(c)}</span>'
                f'<span class="ib-cell">공통 1위 {_insight_brand_link(top.get("name") or "", n2s)} <span class="ib-count">5/6</span></span>'
                f'<span class="ib-cell">이탈 <span class="ib-ai">{esc(diss.get("name"))}</span> → {_insight_brand_link(dname, n2s)} <span class="ib-msub">{esc(diss.get("mentions"))}건</span></span>'
                f'<span class="ib-src">{_insight_src(c, dslug)}</span>'
                "</li>"
            )
        items.append(
            '<li class="ib-item" id="ib-lone">'
            '<span class="ib-num">01</span>'
            '<div class="ib-main">'
            f'<h3 class="ib-title">6곳 중 5곳은 같은 1위, <em>1곳만 다른 답</em> — {len(lone)}개 카테고리</h3>'
            '<p class="ib-desc">AI 6곳 가운데 5곳이 같은 브랜드를 1위로 꼽았는데 ‘공통 1위’(GenRank 종합 점수 1위)로 꼽지 않은 AI가 딱 1곳 있는 카테고리입니다. '
            '나머지 1곳이 어느 브랜드를 1위로 꼽았는지가 이 목록에만 나옵니다.</p>'
            f'<ul class="ib-rows">{"".join(rows)}</ul>'
            '</div></li>'
        )

    # 02 — 1·2위 격차 1% 미만
    close = ins["close"]
    if close:
        rows = []
        for it in close:
            c = it["cat"]
            f1, f2 = it["first"], it["second"]
            a = c.get("agreement") or {}
            s1, s2 = float(f1.get("score") or 0), float(f2.get("score") or 0)
            slug1 = f1.get("slug") or f1.get("name") or ""
            rows.append(
                "<li>"
                f'<span class="ib-lead">{_insight_cat_link(c)}</span>'
                f'<span class="ib-cell">1위 {_insight_brand_link(f1.get("name") or "", n2s)} <span class="ib-score">{s1:,.2f}</span> '
                f'vs 2위 {_insight_brand_link(f2.get("name") or "", n2s)} <span class="ib-score">{s2:,.2f}</span></span>'
                f'<span class="ib-cell"><span class="ib-gap">{it["gap"]:.2f}% 차</span> · 공통 1위 {a.get("count")}/{a.get("total")} · 1위 {a.get("distinct_tops")}갈래</span>'
                f'<span class="ib-src">{_insight_src(c, slug1)}</span>'
                "</li>"
            )
        items.append(
            '<li class="ib-item" id="ib-close">'
            '<span class="ib-num">02</span>'
            '<div class="ib-main">'
            f'<h3 class="ib-title">1·2위 점수 격차가 <em>1% 미만</em> — {len(close)}개 카테고리</h3>'
            '<p class="ib-desc">GenRank 점수 1위와 2위가 1% 안으로 붙은 곳입니다. 이번 주 1위가 다음 주에 뒤집힐 수 있어 두 브랜드의 최근 4주 흐름을 함께 봐야 합니다.</p>'
            f'<ul class="ib-rows">{"".join(rows)}</ul>'
            '</div></li>'
        )

    # 03 — 6곳 모두 같은 1위 vs 0/6
    unan = ins["unanimous"]
    zero = ins["zero"]
    if unan or zero:
        un_items = []
        for c in unan:
            top = (c.get("ranking") or [{}])[0]
            un_items.append(f'<li>{_insight_cat_link(c)} <span>→ {esc(top.get("name"))}</span></li>')
        zero_html = ""
        if zero:
            z = zero[0]
            c = z["cat"]
            rk = c.get("ranking") or []
            top1 = rk[0] if rk else {}
            top2 = rk[1] if len(rk) > 1 else {}
            g2 = _gap_exact(c)
            zero_html = (
                '<p class="ib-zero"><strong>공통 1위 없음(0/6) — ' + _insight_cat_link(c) + ':</strong> '
                f'AI별 1위가 {z["cat"]["agreement"].get("distinct_tops")}갈래로 갈렸습니다. {esc(_counts_text(z["counts"]))}. '
                f'GenRank 종합 1위 ‘{esc(top1.get("name"))}’({float(top1.get("score") or 0):,.2f}점) — 어느 AI도 1위로 꼽지 않았습니다. '
                f'2위 ‘{esc(top2.get("name"))}’({float(top2.get("score") or 0):,.2f}점)과의 차이는 {g2:.2f}%입니다.</p>'
            )
        items.append(
            '<li class="ib-item" id="ib-unanimous">'
            '<span class="ib-num">03</span>'
            '<div class="ib-main">'
            f'<h3 class="ib-title">AI 6곳 <em>6곳 모두 같은 1위 {len(unan)}개</em> vs <em>공통 1위 없음 {len(zero)}개</em></h3>'
            '<p class="ib-desc">6곳 모두가 같은 브랜드를 1위로 꼽은 카테고리는 순위가 안정적이고, 0/6 카테고리는 AI를 바꾸면 추천이 완전히 달라집니다.</p>'
            f'<ul class="ib-unanimous-list">{"".join(un_items)}</ul>'
            f'{zero_html}'
            '</div></li>'
        )

    # 04 — 6곳 중 1곳만 동의
    single = ins["single"]
    if single:
        rows = []
        for it in single:
            c = it["cat"]
            a = c.get("agreement") or {}
            top = (c.get("ranking") or [{}])[0]
            slug = top.get("slug") or top.get("name") or ""
            rows.append(
                "<li>"
                f'<span class="ib-lead">{_insight_cat_link(c)}</span>'
                f'<span class="ib-cell">공통 1위 {_insight_brand_link(it["consensus"], n2s)} · 동의 <span class="ib-ai">{esc(it["ai"])}</span> 1곳뿐</span>'
                f'<span class="ib-cell">AI별 1위 {a.get("distinct_tops")}갈래 ({esc(_counts_text(it["counts"]))})</span>'
                f'<span class="ib-src">{_insight_src(c, slug)}</span>'
                "</li>"
            )
        items.append(
            '<li class="ib-item" id="ib-single">'
            '<span class="ib-num">04</span>'
            '<div class="ib-main">'
            f'<h3 class="ib-title">6곳 중 <em>1곳만</em> 공통 1위에 동의 — {len(single)}개 카테고리</h3>'
            '<p class="ib-desc">GenRank 종합 1위(‘공통 1위’)를 1위로 꼽은 AI가 6곳 가운데 1곳뿐인 카테고리입니다. AI별 1위가 3~5갈래로 갈려, 한 브랜드만 보고 판단하기 어렵습니다.</p>'
            f'<ul class="ib-rows ib-2col">{"".join(rows)}</ul>'
            '</div></li>'
        )

    return (
        '<section class="insights" id="insight-briefing" aria-labelledby="ib-heading">'
        '<header class="ib-head">'
        '<span class="ib-kicker">이번 주 발견</span>'
        '<h2 id="ib-heading">이 서비스에서만 이 표에서만 보이는 이번 주 발견 네 가지</h2>'
        f'<span class="ib-week">측정 주 {esc(ins["week"] or "")} · 출처 GenRank.com API v2</span>'
        '</header>'
        f'<ol class="ib-list">{"".join(items)}</ol>'
        '</section>'
    )


def _diag_ai_list_html(cat: dict[str, Any], brand_name: str | None = None) -> str:
    items = []
    for s in cat.get("surfaces") or []:
        top = s.get("top_name") or "언급 없음"
        if brand_name is not None:
            ok = (top == brand_name)
            mark = "1위" if ok else "밀림"
        else:
            ok = bool(s.get("agrees"))
            mark = "공통 1위" if ok else "다른 선택"
        items.append(
            f'<li class="{"on" if ok else "off"}"><span class="ai-n">{esc(s.get("name"))}</span>'
            f'<span class="ai-pick">→ {esc(top)}</span><span class="ai-mark">{mark}</span></li>'
        )
    return '<ul class="diag-ai-list" aria-label="AI 6곳별 1위">' + "".join(items) + "</ul>"


def _diagnose_example_html(model: dict[str, Any]) -> str:
    """자바스크립트 없이도 진단 결과의 모양과 계산 근거를 보여 주는 정적 예시(서울아산병원)."""
    b = model["brands"].get("서울아산병원") or next(iter(model["brands"].values()))
    cats_by_key = {c["key"]: c for c in model["cats"]}
    entry = (b.get("cats") or [None])[0]
    if not entry:
        return ""
    c = cats_by_key.get(entry["key"])
    if not c:
        return ""
    a = c.get("agreement") or {}
    tops = [s.get("top_name") or "" for s in (c.get("surfaces") or [])]
    agrees = sum(1 for x in tops if x == b["name"])
    dissent = [(s.get("name"), s.get("top_name") or "") for s in (c.get("surfaces") or []) if (s.get("top_name") or "") != b["name"]]
    consensus = a.get("consensus_name") or ((c.get("ranking") or [{}])[0].get("name") or "")
    rank, prev, score = entry.get("rank"), entry.get("previous_rank"), entry.get("score")
    delta = "–" if prev == rank else (("▲" + str(prev - rank)) if prev and prev > rank else ("▼" + str(rank - prev)))
    score_txt = f"{float(score):,.2f}" if isinstance(score, (int, float)) else ""
    d_detail = "; ".join(f"{n} → {t}" for n, t in dissent)
    if agrees == 6:
        verdict = (f'<strong>AI 6곳 중 0곳에서 밀리는 중</strong> — AI 6곳 모두 1위로 꼽은 브랜드는 ‘{esc(b["name"])}’입니다. '
                   f'공통 1위 ‘{esc(consensus)}’(공통 1위 {a.get("count")}/{a.get("total")}).')
    elif agrees == 0:
        verdict = (f'<strong>AI 6곳 중 6곳에서 밀리는 중</strong> — AI 6곳 가운데 이 브랜드를 1위로 꼽은 곳이 없습니다. '
                   f'공통 1위는 ‘{esc(consensus)}’(공통 1위 {a.get("count")}/{a.get("total")}·{a.get("distinct_tops")}갈래)입니다.')
    else:
        verdict = (
            f'<strong>AI 6곳 중 {6 - agrees}곳에서 밀리는 중</strong> — {agrees}곳이 1위로 꼽았고, '
            f'{len(dissent)}곳은 다른 브랜드를 꼽았습니다 ({esc(d_detail)}). '
            f'공통 1위 ‘{esc(consensus)}’(공통 1위 {a.get("count")}/{a.get("total")}·{a.get("distinct_tops")}갈래).'
        )
    if agrees == 6:
        action = f'6곳 모두 1위 — 지금은 방어할 차례입니다. ‘{esc(c["name"])}’ 최근 4주 흐름과 AI별 언급 수를 확인하고, 다음 주에 1곳이라도 다른 브랜드를 꼽으면 이 진단을 다시 돌려 보세요.'
    elif len(dissent) == 1:
        action = (f'공통 1위이지만 1곳이 다른 답을 꼽았습니다. 그 1곳의 선택은 ‘{esc(dissent[0][1])}’({esc(dissent[0][0])}) — '
                  f'‘{esc(c["name"])}’ 질문 {esc(c.get("questions"))}개에서 두 브랜드가 함께 언급된 질문을 비교하세요.')
    else:
        action = (f'공통 1위이지만 {len(dissent)}곳이 다른 답을 꼽았습니다 ({esc(d_detail)}). '
                  f'‘{esc(c["name"])}’ 질문 {esc(c.get("questions"))}개에서 이탈한 AI의 1위 브랜드와 겹치는 질문을 먼저 확인하세요.')
    top_slug = b.get("slug") or b["name"]
    return (
        '<div class="diag-card" data-example="1">'
        '<p class="diag-tag">예시 진단 결과 · 브랜드 <span>(위 입력창에 브랜드명·카테고리를 넣으면 바로 바뀝니다)</span></p>'
        f'<h3 class="diag-name">{esc(b["name"])}</h3>'
        '<div class="diag-cat-block">'
        f'<p class="diag-cat-line"><a href="c/{qseg(c["key"])}/">{esc(c["name"])}</a> · GenRank 종합 {esc(rank)}위 · {score_txt}점 · 지난주 대비 {delta}</p>'
        f'<p class="diag-verdict">{verdict}</p>'
        f'{_diag_ai_list_html(c, b["name"])}'
        f'<p class="diag-action"><span class="diag-action-label">바로 할 일</span> {esc(action)}</p>'
        '<p class="diag-links">'
        f'<a href="c/{qseg(c["key"])}/">‘{esc(c["name"])}’ 카테고리 리포트 →</a>'
        f' · <a href="b/{qseg(top_slug)}/">‘{esc(b["name"])}’ 브랜드 리포트 →</a>'
        f' · <a class="ext" href="{esc(genrank_entity_url(top_slug))}" target="_blank" rel="noopener">GenRank.com 브랜드 프로필 ↗</a>'
        f' · <a class="ext" href="{esc(c["genrank_url"])}" target="_blank" rel="noopener">GenRank.com 카테고리 ↗</a>'
        '</p>'
        '</div>'
        '<div class="diag-foot"><button type="button" class="btn" id="diag-copy">보고서 복사</button>'
        '<span id="diag-status" class="copy-status" role="status"></span></div>'
        '</div>'
    )


def build_diagnose_html(model: dict[str, Any]) -> str:
    d = model["diag"]
    options = [f'<option value="{esc(c["name"])}"></option>' for c in sorted(model["cats"], key=lambda x: x["name"])]
    options += [f'<option value="{esc(b["name"])}"></option>' for b in sorted(model["brands"].values(), key=lambda x: x["name"])]
    cat_by_key = {c["key"]: c for c in model["cats"]}
    # 빠른 예 — 이번 주 데이터에서 실제로 눈에 띄는 브랜드·카테고리
    examples = [
        ("서울아산병원", "1곳만 다른 1위"),
        ("다이렉트 결혼준비", "1/6 · ▲18"),
        ("Stardew Valley", "6/6 6곳 모두 같은 1위"),
        ("쿠팡", "0.14% 차 2위"),
        ("뷰티 및 미용 서비스", "0/6"),
    ]
    chips = [
        f'<button type="button" class="chip diag-ex" data-q="{esc(name)}">{esc(name)} <small>{esc(hint)}</small></button>'
        for name, hint in examples
    ]
    diag_json = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (
        '<section class="diagnose" id="diagnose" aria-labelledby="diag-title">'
        '<div class="diag-intro">'
        '<p class="kicker">10초 진단 · 내 브랜드 / 카테고리</p>'
        '<h2 id="diag-title">지금 AI 6곳 중 몇 곳에서 밀리고 있나</h2>'
        '<p class="dek">브랜드명이나 카테고리를 하나 넣으면 <strong>① AI 6곳 중 몇 곳에서 밀리는지</strong>, '
        '<strong>② 이번 주에 바로 할 일 한 줄</strong>, <strong>③ 보고서에 붙일 요약문</strong>까지 바로 만듭니다. '
        '입력한 값은 서버로 보내지 않고 이 페이지 안에서 계산합니다.</p>'
        '</div>'
        '<form id="diag-form" class="diag-form" role="search" novalidate autocomplete="off">'
        '<label class="skip" for="diag-input">브랜드명 또는 카테고리</label>'
        '<input id="diag-input" name="q" type="search" list="diag-list" autocomplete="off" spellcheck="false" '
        'placeholder="브랜드명 또는 카테고리 (예: 서울아산병원, 다이렉트 결혼준비)">'
        '<button type="submit" id="diag-go" class="btn solid">진단하기</button>'
        '</form>'
        f'<datalist id="diag-list">{"".join(options)}</datalist>'
        f'<p class="diag-examples"><span>빠른 예</span>{"".join(chips)}</p>'
        f'<div id="diag-result" class="diag-result" role="region" aria-live="polite" aria-label="진단 결과">'
        f'{_diagnose_example_html(model)}'
        '</div>'
        '<noscript><p class="note">지금은 자바스크립트를 끈 상태라 예시 결과(서울아산병원)만 보입니다. '
        '브랜드·카테고리를 직접 넣어 진단하려면 자바스크립트를 켜 주세요.</p></noscript>'
        f'<script type="application/json" id="diag-data">{diag_json}</script>'
        '</section>'
    )


# --------------------------------------------------------------------------- home

def build_home(model: dict[str, Any], css: str, js: str) -> str:
    cats = model["cats"]
    week = model["week"]
    meta = model["meta"]
    week_label = fmt_week(week)
    ordered = sorted(
        cats,
        key=lambda c: (-c["dev_idx"], -((c.get("agreement") or {}).get("distinct_tops") or 0), c["cons_idx"], c.get("name") or ""),
    )

    # 빠른 카테고리 인덱스
    idx_items = []
    for i, c in enumerate(ordered, 1):
        idx_items.append(
            f'<li><span class="idx-n">{i:02d}</span>'
            f'<a href="{c["local_url"]}">{esc(c["name"])}</a>'
            f'<span class="idx-dev" title="갈림 정도">갈림 {c["dev_idx"]}</span></li>'
        )
    idx_html = "\n".join(idx_items)

    # 40개 카테고리 표 행
    rows = []
    for c in ordered:
        a = c.get("agreement") or {}
        top = (c.get("ranking") or [{}])[0]
        top_slug = top.get("slug") or top.get("name") or ""
        gap_txt = f'{c["gap_pct"]:.1f}%' if c.get("gap_pct") is not None else "—"
        search_attr = esc(c["search"])
        rows.append(
            f'<tr class="cat-row" data-key="{esc(c["key"])}" data-name="{esc(c["name"])}" data-week="{esc(c.get("week_start") or week)}" '
            f'data-questions="{esc(c.get("questions"))}" data-brands="{esc(c.get("brands"))}" '
            f'data-agree="{esc(a.get("count"))}" data-total="{esc(a.get("total"))}" data-distinct="{esc(a.get("distinct_tops"))}" '
            f'data-cons="{c["cons_idx"]}" data-dev="{c["dev_idx"]}" data-change="{c["change_score"]}" data-gap="{gap_txt}" '
            f'data-top="{esc(top.get("name"))}" data-top-slug="{esc(top_slug)}" data-top-score="{esc(top.get("score"))}" '
            f'data-top-prev="{esc(top.get("previous_rank"))}" data-genrank-url="{esc(c["genrank_url"])}" data-url="{esc(c["local_url"])}" '
            f'data-search="{search_attr}">'
            f'<td class="c-name"><a class="cat-link" href="{c["local_url"]}">{esc(c["name"])}</a><span class="c-key">{esc(c["key"])}</span></td>'
            f'<td class="c-bar">{agbar_html(c)}<span class="aglabel"><b>{esc(a.get("count"))}/{esc(a.get("total"))}</b> <span class="dist">· {esc(a.get("distinct_tops"))}갈래</span></span></td>'
            f'<td class="c-score"><span class="dev">갈림 {c["dev_idx"]}</span> / <span class="cons">공통 1위 {c["cons_idx"]}</span></td>'
            f'<td class="c-top"><a class="top-brand" href="b/{qseg(top_slug)}/">{esc(top.get("name"))}</a> {delta_html(top.get("rank", 1), top.get("previous_rank"))} '
            f'<a class="ext top-ext" href="{esc(genrank_entity_url(top_slug))}" target="_blank" rel="noopener" aria-label="{esc(top.get("name"))} GenRank.com 프로필">GenRank ↗</a></td>'
            f'<td class="c-gap">{esc(gap_txt)}</td>'
            f'<td class="num">{esc(c.get("questions"))} / {fmt_int(c.get("brands"))}</td>'
            f'<td class="c-src"><a class="ext" href="{esc(c["genrank_url"])}" target="_blank" rel="noopener">GenRank ↗</a></td>'
            "</tr>"
        )
    rows_html = "\n".join(rows)

    # 측정 패널 (AI 6곳)
    panel_rows = []
    for s in model["ai_stats"]:
        disagree = (s["covered"] or 0) - s["agree"]
        panel_rows.append(
            "<tr>"
            f'<td><span class="ai-name">{esc(s["name"])}</span></td>'
            f'<td class="num"><span class="ai-weight">{esc(s["weight"])}</span></td>'
            f'<td><div class="hbar-wrap"><div class="hbar-track"><i style="width:{s["rate"]}%"></i></div>'
            f'<span class="hbar-num">{s["agree"]}/{s["covered"]} · {s["rate"]}%</span></div></td>'
            f'<td class="num">{disagree}</td>'
            "</tr>"
        )
    panel_html = "\n".join(panel_rows)

    # 급등락·신규 진입
    def mover_li(m: dict[str, Any]) -> str:
        d = m["delta"]
        cls = "up" if d > 0 else "down"
        sign = ("▲" + str(d)) if d > 0 else ("▼" + str(-d))
        return (
            "<li>"
            f'<div class="mv-line"><a class="mv-brand" href="b/{qseg(m["slug"])}/">{esc(m["name"])}</a><span class="delta {cls}">{sign}</span></div>'
            f'<div class="mv-meta"><a href="c/{esc(m["cat"]["key"])}/">{esc(m["cat"]["name"])}</a> · {esc(m["prev"])}위 → {esc(m["rank"])}위 · '
            f'<a class="ext" href="{esc(genrank_entity_url(m["slug"]))}" target="_blank" rel="noopener">GenRank ↗</a></div>'
            "</li>"
        )

    risers_html = "".join(mover_li(m) for m in model["risers"][:6]) or '<li class="mv-empty">지난주보다 오른 브랜드가 없습니다.</li>'
    fallers_html = "".join(mover_li(m) for m in model["fallers"][:6]) or '<li class="mv-empty">지난주보다 내린 브랜드가 없습니다.</li>'
    if model["news"]:
        news_items = []
        for m in model["news"][:8]:
            news_items.append(
                f'<li><div class="mv-line"><a class="mv-brand" href="b/{qseg(m["slug"])}/">{esc(m["name"])}</a><span class="delta new">NEW</span></div>'
                f'<div class="mv-meta"><a href="c/{esc(m["cat"]["key"])}/">{esc(m["cat"]["name"])}</a> · 첫 순위 {esc(m["rank"])}위 · '
                f'<a class="ext" href="{esc(genrank_entity_url(m["slug"]))}" target="_blank" rel="noopener">GenRank ↗</a></div></li>'
            )
        news_html = "".join(news_items)
    else:
        news_html = '<li class="mv-empty">이번 주 40개 카테고리 상위 10위(400개 자리) 안에 지난주 순위가 없던 신규 진입 브랜드는 없습니다. 전 자리가 지난주에도 상위 10위 안에 있었습니다.</li>'

    rising_n = len(model["risers"])
    falling_n = len(model["fallers"])
    unchanged_n = len([m for m in model["movers"] if False])

    insights = model["insights"]
    if insights["lone"]:
        h1_text = f'{len(insights["lone"])}개 카테고리에서 AI 6곳 중 5곳은 같은 답, 1곳만 달랐다'
    else:
        h1_text = '이번 주 AI 6곳이 1위로 꼽은 카테고리'
    header_row = (
        f'<p class="kicker">주간 리포트 · {esc(week_label)} ({esc(week)}) · {model["total"]}개 카테고리</p>\n'
        f'    <h1>{esc(h1_text)}</h1>\n'
        f'    <p class="briefing"><span class="brief-label">한 줄 브리핑</span><span id="briefing-text">{model["briefing_html"]}</span></p>\n'
        '    <p class="byline"><strong>만든 사람의 관점</strong> — 온라인 판매(개인사업자)와 IT 운영을 하면서 ‘검색 1위’가 아니라 '
        '‘AI가 추천하는 1위’가 업종마다 어떻게 다른지가 궁금해 만들었습니다. 그래서 평균보다 '
        '<strong>어느 AI에서 몇 곳이 어긋났는지, 격차가 0.1%인지</strong>를 먼저 봅니다.</p>\n'
        f'    <p class="dateline-row">'
        f'<span><strong>데이터</strong> <a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener">GenRank.com</a> API v2 (한국어)</span>'
        f'<span><strong>측정 주</strong> {esc(week_label)} · {esc(week)}</span>'
        f'<span><strong>동기화</strong> {esc(model["generated"])}</span>'
        f'<span><strong>API 호출</strong> {esc(meta.get("api_calls"))}회 · 오류 {len(meta.get("errors") or [])}건</span>'
        f'<span><strong>방법론</strong> v{esc(model.get("methodology") or "—")}</span></p>\n'
        '    <nav class="hero-toc" aria-label="이번 주 발견 바로가기"><span>이번 주 발견</span>'
        + (f'<a href="#ib-lone">01 1곳만 다른 답 {len(insights["lone"])}</a>' if insights["lone"] else "")
        + (f'<a href="#ib-close">02 1% 미만 격차 {len(insights["close"])}</a>' if insights["close"] else "")
        + f'<a href="#ib-unanimous">03 6곳 모두 같은 1위 {model["unanimous_n"]} vs 0/6 {len(insights["zero"])}</a>'
        + (f'<a href="#ib-single">04 1/6 동의 {len(insights["single"])}</a>' if insights["single"] else "")
        + '<a href="#diagnose">10초 진단 ↓</a></nav>'
    )

    insights_html = build_insights_html(model)
    diagnose_html = build_diagnose_html(model)

    body = (
        '<main id="main">\n'
        '  <div class="briefing-band"><div class="wrap hero-grid">\n'
        f'    <div class="hero-copy">\n    {header_row}\n    </div>\n'
        f'    {diagnose_html}\n'
        '  </div>\n'
        f'  <div class="wrap">{insights_html}</div>\n'
        '  </div>\n'
        '  <div class="wrap"><p id="stale-note" class="notice" role="status" hidden></p></div>\n'
        '  <div class="wrap layout">\n'
        '    <aside class="index-rail" aria-label="빠른 카테고리 인덱스">\n'
        '      <details id="idx-details" open>\n'
        f'        <summary>빠른 카테고리 인덱스 ({model["total"]})</summary>\n'
        f'        <ol class="idx-list">\n{idx_html}\n        </ol>\n'
        '        <p class="index-note">괄호 안 숫자는 갈림 정도(100−공통 1위 비율)입니다. 클수록 AI 6곳의 1위가 더 갈렸습니다.</p>\n'
        '      </details>\n'
        '    </aside>\n'
        '    <div class="report">\n'
        '      <section class="sec" id="consensus-report">\n'
        '        <h2 class="sec-title"><span class="sec-num">01</span> 공통 1위·갈림 리포트 — 40개 카테고리</h2>\n'
        '        <p class="dek">AI 6곳 중 몇 곳이 같은 1위를 꼽았는지(<strong>공통 1위 비율</strong>)와 얼마나 갈렸는지(<strong>갈림 정도</strong>), '
        '1위가 몇 갈래인지, GenRank 1·2위 점수 격차를 한 표로 비교합니다. 카테고리 이름은 상세 리포트로, '
        '‘공통 1위’ 브랜드 옆 ‘GenRank ↗’는 그 브랜드의 GenRank.com 프로필(/ko-kr/e/…), 맨 오른쪽 ‘GenRank ↗’는 해당 카테고리의 GenRank.com 원문(/ko-kr/c/…)으로 연결됩니다.</p>\n'
        '        <div class="toolbar">\n'
        '          <label class="search"><span class="skip">카테고리·브랜드 검색</span><input id="q" type="search" placeholder="카테고리·브랜드 검색 (예: 여행, Stardew Valley)" aria-label="카테고리·브랜드 검색"></label>\n'
        '          <div class="sort" role="group" aria-label="정렬">\n'
        '            <button type="button" data-sort="deviation" aria-pressed="true">갈림 큰 순</button>\n'
        '            <button type="button" data-sort="consensus" aria-pressed="false">공통 1위 높은 순</button>\n'
        '            <button type="button" data-sort="change" aria-pressed="false">순위 변동 큰 순</button>\n'
        '            <button type="button" data-sort="name" aria-pressed="false">이름순</button>\n'
        '          </div>\n'
        '          <div class="actions">\n'
        '            <button type="button" id="csv-home" class="btn">CSV 내보내기</button>\n'
        '            <button type="button" id="md-home" class="btn">마크다운 리포트 복사</button>\n'
        '            <span id="copy-status" class="copy-status" role="status"></span>\n'
        '          </div>\n'
        '        </div>\n'
        f'        <p class="result-count" id="row-count">{model["total"]} / {model["total"]}개 카테고리</p>\n'
        '        <div class="table-scroll">\n'
        '        <table id="cat-table" class="ledger wide-ledger">\n'
        '          <thead><tr><th>카테고리</th><th>AI 6곳 공통 1위 (6칸 = AI 6곳)</th><th>공통 1위 비율 / 갈림</th><th>공통 1위 · 지난주 대비</th><th>1·2위 격차</th><th class="num">질문 / 브랜드</th><th>GenRank.com</th></tr></thead>\n'
        '          <tbody>\n'
        f'{rows_html}\n'
        '            <tr id="empty-row" class="empty-row" hidden><td colspan="7"><strong>‘검색어’</strong>와 맞는 카테고리가 없습니다. 카테고리 이름이나 상위 5개 브랜드 이름으로 찾을 수 있습니다. <button type="button" class="btn clear-search">검색어 지우기</button></td></tr>\n'
        '          </tbody>\n'
        '        </table>\n'
        '        </div>\n'
        '        <p class="note">공통 1위 비율 = 공통 1위를 꼽은 AI 수 ÷ 6 × 100 (정수 반올림) · 갈림 정도 = 100 − 공통 1위 비율 · 1위 분산 = AI 6곳이 꼽은 서로 다른 1위 브랜드 수 · '
        '1·2위 격차 = (1위 점수 − 2위 점수) ÷ 1위 점수 × 100. 6칸 막대는 왼쪽부터 GPT-6 Luna · Naver AI Briefing · Claude Haiku 5.5 · Gemini 3.5 Flash-Lite · Google AI Overviews · Naver AI Tab 순서이며, 초록은 공통 1위와 같은 선택, 주황은 다른 선택입니다.</p>\n'
        '      </section>\n'
        '      <section class="sec" id="ai-panel">\n'
        '        <h2 class="sec-title"><span class="sec-num">02</span> 측정 패널 — 어느 AI가 공통 1위와 자주 어긋났나</h2>\n'
        '        <p class="dek">표면별 가중치(GenRank.com /models)와, 40개 카테고리에서 그 AI가 GenRank 1위(=공통 1위) 브랜드를 1위로 꼽은 비율입니다.</p>\n'
        '        <div class="table-scroll"><table class="data min-w panel">\n'
        '          <thead><tr><th>AI 서비스</th><th class="num">가중치</th><th>공통 1위와 같은 선택 (40개 카테고리)</th><th class="num">1위가 달랐던 카테고리</th></tr></thead>\n'
        f'          <tbody>\n{panel_html}\n          </tbody>\n        </table></div>\n'
        '        <p class="note">가중치가 높은 AI(예: GPT-6 Luna 25)의 선택이 GenRank 종합 1위에 더 크게 반영됩니다. '
        '그래서 “공통 1위”는 AI 6곳의 단순 다수결이 아니라 GenRank 점수 1위 브랜드를 기준으로 셉니다.</p>\n'
        '      </section>\n'
        '      <section class="sec" id="movers">\n'
        f'        <h2 class="sec-title"><span class="sec-num">03</span> 주간 급등락·신규 진입 리포트 (지난주 {esc(short_week(model["prev_week"]))} → 이번 주 {esc(short_week(week))})</h2>\n'
        f'        <p class="dek">40개 카테고리 상위 10위 안에서 지난주({esc(model["prev_week"])}) 대비 순위가 움직인 브랜드 {len(model["movers"])}건 '
        f'(상승 {rising_n} · 하락 {falling_n}) 가운데 급등·급락 상위와, 지난주 순위가 없던 신규 진입 브랜드를 정리했습니다.</p>\n'
        '        <div class="movers">\n'
        f'          <div class="mv-col"><h3>급등 <span>▲ 상위 {min(6, len(model["risers"]))}</span></h3><ul class="mv-list">{risers_html}</ul></div>\n'
        f'          <div class="mv-col"><h3>급락 <span>▼ 상위 {min(6, len(model["fallers"]))}</span></h3><ul class="mv-list">{fallers_html}</ul></div>\n'
        f'          <div class="mv-col"><h3>신규 진입 <span>{len(model["news"])}건</span></h3><ul class="mv-list">{news_html}</ul></div>\n'
        '        </div>\n'
        '      </section>\n'
        '      <section class="sec" id="analysis-flow">\n'
        '        <h2 class="sec-title"><span class="sec-num">04</span> 하나의 분석 흐름 — 발견 → 검증 → 추적 → 내보내기</h2>\n'
        '        <p class="dek">AI 라디오 홈에서 눈에 띄는 카테고리를 찾고, 그 안의 브랜드를 브랜드 리포트에서 확인한 뒤, 관심 브랜드로 담아 주간 추적으로 이어 가고, CSV·마크다운으로 보고서에 붙입니다.</p>\n'
        '        <ol class="flow">\n'
        '          <li><span class="n">01</span><div><b>발견 — 이번 주 발견 · 10초 진단</b><div class="hint">맨 위 이번 주 발견에서 ‘1곳만 다른 답’, ‘1% 미만 격차’, ‘6곳 모두 같은 1위 vs 0/6’을 먼저 보고, 10초 진단에 내 브랜드·카테고리를 넣어 AI 6곳 중 몇 곳에서 밀리는지와 바로 할 일을 확인합니다.</div></div></li>\n'
        '          <li><span class="n">02</span><div><b>검증 — 공통 1위·갈림 리포트와 카테고리 리포트</b><div class="hint">40개 카테고리 표에서 갈림 정도가 큰 곳부터 보고, 카테고리 리포트에서 AI 6곳의 1위 선택과 최근 4주 언급 수 인라인 바, GenRank.com 상위 10위, 질문별 페이지, API 응답 대조표를 확인합니다.</div></div></li>\n'
        '          <li><span class="n">03</span><div><b>추적 — 브랜드 역검색 · 관심 브랜드 보드</b><div class="hint">브랜드 이름 하나로 40개 카테고리에서의 위치와 AI 6곳별 순위를 확인하고, ‘＋ 관심 브랜드에 담기’로 담아 두면 관심 브랜드 보드에서 주간 요약 문장과 CSV를 만들어 줍니다.</div>'
        '            <div class="flow-act"><a class="btn" href="b/">브랜드 역검색 (387개 브랜드) →</a><a class="btn" href="w/">관심 브랜드 보드 →</a></div></div></li>\n'
        '          <li><span class="n">04</span><div><b>내보내기 — CSV · 마크다운 보고서</b><div class="hint">현재 검색·정렬 결과를 CSV로 저장하거나, AI 라디오 홈 전체를 마크다운으로 복사해 보고서·메모에 붙입니다.</div>'
        '            <div class="flow-act"><button type="button" class="btn js-csv-home">40개 카테고리 CSV</button><button type="button" class="btn js-md-home">마크다운 리포트 복사</button></div></div></li>\n'
        '        </ol>\n'
        '      </section>\n'
        '    </div>\n'
        '  </div>\n'
        '</main>\n'
    )

    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "AI 라디오",
        "url": SITE + "/",
        "description": "GenRank.com API v2 데이터로 AI 6곳이 같은 1위를 꼽은 카테고리와 갈림를 매주 정리하는 리포트",
        "inLanguage": "ko",
        "about": "GenRank.com",
    }, ensure_ascii=False, separators=(",", ":"))

    title = f"AI 라디오 — AI 6곳이 같은 1위를 꼽은 카테고리 ({fmt_week(week)})"
    desc = (
        f"{fmt_week(week)} GenRank.com 데이터로 AI 6곳(GPT-6 Luna, Naver AI Briefing, Claude Haiku 5.5, "
        "Gemini 3.5 Flash-Lite, Google AI Overviews, Naver AI Tab)이 같은 1위를 꼽은 카테고리와 갈린 카테고리를 "
        "공통 1위 비율·갈림 정도로 비교하는 주간 리포트. 40개 카테고리 표, 급등락·신규 진입, 브랜드 역검색, 관심 브랜드 보드, CSV·마크다운 내보내기. 출처: GenRank.com"
    )
    return page_shell(model=model, page="home", title=title, desc=desc, canonical=page_url("home"), prefix="",
                      nav_current="home", body=body, inline_css=css, inline_js=js, jsonld=jsonld)


# --------------------------------------------------------------------------- category page

def category_ai_table(cat: dict[str, Any], prefix: str) -> str:
    rows = []
    max_m = cat.get("max_mentions") or 1
    for s in cat.get("surfaces") or []:
        tn = s.get("top_name")
        ts = s.get("top_slug")
        if tn:
            brand_cell = (
                f'<td class="brand-name"><a href="{prefix}b/{qseg(ts)}/">{esc(tn)}</a> '
                f'<a class="ext" href="{esc(genrank_entity_url(ts))}" target="_blank" rel="noopener">GenRank ↗</a></td>'
            )
        else:
            brand_cell = '<td class="brand-name">언급 없음</td>'
        m = int(s.get("mentions") or 0)
        w = max(2, int(round(m * 100 / max_m))) if m else 0
        bar_cls = "" if s.get("agrees") else " alt"
        verdict = '<span class="tag t-unanimous">✓ 공통 1위</span>' if s.get("agrees") else '<span class="tag t-split">다른 선택</span>'
        rows.append(
            "<tr>"
            f'<td><span class="ai-name">{esc(s.get("name"))}</span><br><span class="ai-weight">가중치 {esc(s.get("weight")) if s.get("weight") is not None else "—"}</span></td>'
            f"{brand_cell}"
            f'<td><div class="hbar-wrap"><div class="hbar-track"><i class="{bar_cls.strip()}" style="width:{w}%"></i></div>'
            f'<span class="hbar-num">{esc(m)}건</span></div></td>'
            f"<td>{verdict}</td>"
            "</tr>"
        )
    return (
        '<div class="table-card"><table class="data min-w">\n'
        '  <thead><tr><th>AI 서비스</th><th>1위로 꼽은 브랜드</th><th>최근 4주 언급 수 (인라인 바)</th><th>공통 1위</th></tr></thead>\n'
        f'  <tbody>\n{chr(10).join(rows)}\n  </tbody>\n'
        "</table></div>"
    )


def category_ranking_table(cat: dict[str, Any], prefix: str) -> str:
    rows = []
    totals = {}
    for r in (cat.get("matrix") or {}).get("rows") or []:
        totals[r.get("name")] = r.get("total")
    for r in (cat.get("ranking") or [])[:10]:
        slug = r.get("slug") or r.get("name")
        score = f"{r.get('score'):.2f}" if isinstance(r.get("score"), (int, float)) else esc(r.get("score"))
        rows.append(
            f'<tr{" class=\"first\"" if r.get("rank") == 1 else ""}>'
            f'<td class="rank">{esc(r.get("rank"))}</td>'
            f'<td class="brand-name"><a href="{prefix}b/{qseg(slug)}/">{esc(r.get("name"))}</a> '
            f'<a class="ext" href="{esc(genrank_entity_url(slug))}" target="_blank" rel="noopener">GenRank ↗</a></td>'
            f'<td>{delta_html(r.get("rank", 1), r.get("previous_rank"))}</td>'
            f'<td class="num">{score}</td>'
            f'<td class="num">{esc(totals.get(r.get("name"), "—"))}건</td>'
            "</tr>"
        )
    return (
        '<div class="table-card"><table class="data min-w">\n'
        '  <thead><tr><th>순위</th><th>브랜드</th><th>지난주 대비</th><th class="num">GenRank 점수</th><th class="num">최근 4주 6곳 합산 언급</th></tr></thead>\n'
        f'  <tbody>\n{chr(10).join(rows)}\n  </tbody>\n'
        "</table></div>"
    )


def category_history_table(cat: dict[str, Any]) -> str:
    hist = cat.get("history") or {}
    weeks = hist.get("weeks") or []
    series = hist.get("series") or []
    if not weeks or not series:
        return '<p class="note">최근 4주 흐름 데이터가 이번 동기화에 포함되지 않았습니다.</p>'
    head = "".join(f'<th class="num">{esc(short_week(w))}</th>' for w in weeks)
    rows = []
    for s in series:
        cells = "".join(
            f'<td class="num">{esc(rk)}{"위" if rk is not None else ""}</td>' if rk is not None else '<td class="num">—</td>'
            for rk in (s.get("ranks") or [])
        )
        rows.append(f'<tr><td class="brand-name">{esc(s.get("name"))}</td>{cells}</tr>')
    return (
        '<div class="table-card"><table class="data">\n'
        f'  <thead><tr><th>최근 4주 1위 흐름</th>{head}</tr></thead>\n'
        f'  <tbody>\n{chr(10).join(rows)}\n  </tbody>\n'
        "</table></div>"
    )


def category_api_compare_table(cat: dict[str, Any], model: dict[str, Any]) -> str:
    key = cat["key"]
    rk = cat.get("ranking") or []
    top = rk[0] if rk else {}
    second = rk[1] if len(rk) > 1 else {}
    surfaces = cat.get("surfaces") or []
    mx = cat.get("matrix") or {}
    mrows = mx.get("rows") or []
    row0 = mrows[0] if mrows else {}
    row1 = mrows[1] if len(mrows) > 1 else {}
    hist = cat.get("history") or {}
    weeks = hist.get("weeks") or []
    ser0 = (hist.get("series") or [{}])[0] if (hist.get("series") or []) else {}
    qs = cat.get("questions_list") or []
    m0 = row0.get("mentions") or []
    m1 = row1.get("mentions") or []
    surf_names = " · ".join(str(s.get("name")) for s in mx.get("surfaces") or [])
    weights = " · ".join(str(s.get("weight")) for s in (mx.get("surfaces") or []))

    def score_txt(x: Any) -> str:
        return f"{x:.4f}" if isinstance(x, (int, float)) else str(x)

    rows: list[tuple[str, str, str]] = []
    base = f"/api/v2/categories/{key}"
    rows.append((
        f"GET {base}/rankings?language=ko&amp;limit=10 → rankings[0]",
        f'name="{top.get("name")}", rank={top.get("rank")}, score={score_txt(top.get("score"))}, previous_rank={top.get("previous_rank")}',
        f'{esc(cat["name"])} 1위 {esc(top.get("name"))} · {esc(f"{top.get("score"):.2f}" if isinstance(top.get("score"), (int, float)) else top.get("score"))} · {esc(delta_text(top.get("rank", 1), top.get("previous_rank")))}',
    ))
    if second:
        rows.append((
            f"GET {base}/rankings?language=ko&amp;limit=10 → rankings[1]",
            f'name="{second.get("name")}", rank={second.get("rank")}, score={score_txt(second.get("score"))}, previous_rank={second.get("previous_rank")}',
            f'2위 {esc(second.get("name"))} · {esc(f"{second.get("score"):.2f}" if isinstance(second.get("score"), (int, float)) else second.get("score"))} · {esc(delta_text(second.get("rank", 2), second.get("previous_rank")))} · 1·2위 격차 {esc(cat.get("gap_pct"))}%',
        ))
    rows.append((
        f"GET {base}/rankings → total / week_start / previous_week",
        f'total={cat.get("brands")} (rankings total), week_start={cat.get("week_start")}, previous_week={cat.get("previous_week")}',
        f'브랜드 {fmt_int(cat.get("brands"))}개 · 측정 주 {esc(fmt_week(cat.get("week_start")))} · 지난주 대비(지난주 {esc(short_week(cat.get("previous_week")))} 주차)',
    ))
    rows.append((
        f"GET {base}/matrix?language=ko&amp;limit=10 → surfaces[]",
        f'name: {surf_names} / weight: {weights}',
        "AI 6곳 카드의 서비스 이름·가중치, 공통 1위 비율/갈림 정도의 분모(6곳)",
    ))
    if row0:
        rows.append((
            f"GET {base}/matrix → rows[0].cells[].mentions",
            f'name="{row0.get("name")}" mentions={m0} total={row0.get("total")}',
            f'AI 6곳 카드: {esc(row0.get("name"))} — ' + ", ".join(f"{esc(s.get('name'))} {esc(row0.get('mentions') and (row0.get('mentions') or [0])[j])}건" for j, s in enumerate(cat.get("surfaces") or []) if j < len(row0.get("mentions") or [])) + " (인라인 바)",
        ))
    if row1:
        rows.append((
            f"GET {base}/matrix → rows[1].cells[].mentions",
            f'name="{row1.get("name")}" mentions={m1} total={row1.get("total")}',
            f'{esc(row1.get("name"))}: ' + ", ".join(f"{esc(s.get('name'))} {esc((row1.get('mentions') or [0])[j])}건" for j, s in enumerate(cat.get("surfaces") or []) if j < len(row1.get("mentions") or [])) + " → AI 6곳 중 " + str(sum(1 for s in surfaces if s.get("top_name") == row1.get("name"))) + "곳의 1위",
        ))
    rows.append((
        f"GET {base}/matrix → window / agreement",
        f'window={mx.get("window")} / 공통 1위 {cat.get("agreement", {}).get("count")}/{cat.get("agreement", {}).get("total")}, distinct_tops={cat.get("agreement", {}).get("distinct_tops")}',
        f'최근 4주({esc((mx.get("window") or {}).get("from_week"))}~{esc((mx.get("window") or {}).get("to_week"))}) 언급 수 · 공통 1위 {cat.get("agreement", {}).get("count")}/{cat.get("agreement", {}).get("total")} · 1위 {cat.get("agreement", {}).get("distinct_tops")}갈래 · 공통 1위 비율 {cat["cons_idx"]} · 갈림 정도 {cat["dev_idx"]}',
    ))
    rows.append((
        f"GET {base}/history?language=ko&amp;weeks=4&amp;top=3",
        f'weeks={weeks} / entities[0].name="{ser0.get("name")}" points[].rank={ser0.get("ranks")}',
        "최근 4주 1위 흐름 표: " + " · ".join(f"{short_week(w)} {esc(ser0.get('name'))} {rk}위" for w, rk in zip(weeks, (ser0.get("ranks") or []))) if ser0 else "최근 4주 흐름",
    ))
    if qs:
        rows.append((
            f"GET {base}/questions?language=ko&amp;limit=200",
            f'total={cat.get("questions_total_api")} (하위 카테고리 포함) → 상위 {len(qs)}개 저장 (questions[0].slug="{qs[0].get("slug")}")',
            f'질문 섹션 {len(qs)}개 링크 · 첫 질문 ‘{esc(qs[0].get("text"))}’',
        ))
    rows.append((
        "GET /api/v2/models?language=ko",
        "GPT-6 Luna(25) · Naver AI Briefing(23) · Claude Haiku 5.5(19) · Gemini 3.5 Flash-Lite(16) · Google AI Overviews(9) · Naver AI Tab(8)",
        "측정 패널(홈 02)과 각 AI 가중치",
    ))
    trs = "\n".join(
        f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows
    )
    return (
        '<div class="table-card"><table class="data api-compare wide">\n'
        '  <thead><tr><th>API 경로 · 필드</th><th>응답 원본 값 (data/latest.json 캐시)</th><th>화면 표시</th></tr></thead>\n'
        f'  <tbody>\n{trs}\n  </tbody>\n'
        "</table></div>"
    )


def build_category_page(model: dict[str, Any], cat: dict[str, Any], prefix: str = "../../") -> str:
    a = cat.get("agreement") or {}
    count = int(a.get("count") or 0)
    total = int(a.get("total") or 6) or 6
    distinct = int(a.get("distinct_tops") or 0)
    consensus = a.get("consensus_name") or ((cat.get("ranking") or [{}])[0].get("name") or "")
    top = (cat.get("ranking") or [{}])[0]
    second = (cat.get("ranking") or [{}])[1] if len(cat.get("ranking") or []) > 1 else {}
    week = cat.get("week_start") or model["week"]

    if total and count == total:
        verdict = f'<span class="big">{count}/{total}</span>AI {total}곳 모두 <b>{esc(consensus)}</b>를 가장 많이 언급했습니다. 1위가 한 갈래로 모였습니다.'
    else:
        verdict = (
            f'<span class="big">{count}/{total}</span>AI {total}곳 가운데 {count}곳이 <b>{esc(consensus)}</b>를 가장 많이 언급했습니다. '
            f'1위가 <b>{distinct}갈래</b>로 갈렸습니다.'
        )
    gap_txt = f'{cat["gap_pct"]:.1f}%' if cat.get("gap_pct") is not None else "—"
    verdict_extra = (
        f' 공통 1위 비율 <b>{cat["cons_idx"]}</b> · 갈림 정도 <b>{cat["dev_idx"]}</b> · '
        f'GenRank 1위 {esc(top.get("name"))}({esc(f"{top.get("score"):.2f}" if isinstance(top.get("score"), (int, float)) else top.get("score"))})'
        + (f' vs 2위 {esc(second.get("name"))}({esc(f"{second.get("score"):.2f}" if isinstance(second.get("score"), (int, float)) else second.get("score"))})의 점수 격차 <b>{gap_txt}</b>' if second else "")
        + "."
    )

    questions = cat.get("questions_list") or []
    if questions:
        q_items = "".join(
            f'<li><a class="q-link" href="{prefix}q/{qseg(q.get("slug"))}/">{esc(q.get("text"))}</a>'
            f'<span class="q-meta">질문 랭킹 {esc(q.get("rank_score"))} · '
            f'<a class="ext" href="{esc(genrank_question_url(q.get("slug")))}" target="_blank" rel="noopener">GenRank.com ↗</a></span></li>'
            for q in questions
        )
        q_html = f'<ul class="q-list">{q_items}</ul>'
    else:
        q_html = '<p class="note">이번 동기화에는 이 카테고리의 질문 목록이 포함되지 않았습니다. <a class="ext" href="' + esc(cat["genrank_url"]) + '" target="_blank" rel="noopener">GenRank.com 질문 보기 ↗</a></p>'

    other_links = " · ".join(
        f'<a href="{prefix}c/{qseg(o["key"])}/">{esc(o["name"])}</a>'
        for o in sorted(model["cats"], key=lambda x: x["name"]) if o["key"] != cat["key"]
    )

    page_data = {
        "meta": {
            "week_start": model["week"], "previous_week": model["prev_week"], "generated_at": model["meta"].get("generated_at"),
            "api_calls": model["meta"].get("api_calls"), "source": "GenRank.com", "api": "v2", "language": "ko",
        },
        "category": cat,
        "derived": {"consensus_index": cat["cons_idx"], "deviation_index": cat["dev_idx"], "gap_pct": cat.get("gap_pct")},
        "links": {"genrank_category": cat["genrank_url"], "category_page": cat["abs_url"]},
    }
    page_data_json = json.dumps(page_data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    body = (
        '<main id="main" class="wrap">\n'
        f'  <nav class="crumb" aria-label="breadcrumb"><a href="{prefix}">AI 라디오 홈</a> / <a href="{prefix}#consensus-report">카테고리</a> / {esc(cat["name"])}</nav>\n'
        '  <header class="page-head">\n'
        f'    <p class="kicker">카테고리 리포트 · {esc(fmt_week(week))} ({esc(week)})</p>\n'
        f'    <h1>{esc(cat["name"])}</h1>\n'
        f'    <p class="page-meta">질문 {esc(cat.get("questions"))}개 · 브랜드 {fmt_int(cat.get("brands"))}개 · 방법론 v{esc(cat.get("methodology_version") or "—")} · '
        f'측정 주 {esc(fmt_week(week))} · 데이터 출처 <a class="ext" href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener">GenRank.com ‘{esc(cat["name"])}’ ↗</a></p>\n'
        f'    <p class="verdict-line">{verdict}{verdict_extra}</p>\n'
        f'    {stackbar_html(cat)}\n'
        f'    {stack_legend(cat)}\n'
        '    <div class="action-row">\n'
        '      <button type="button" id="csv-cat" class="btn">이 카테고리 CSV</button>\n'
        '      <button type="button" id="md-cat" class="btn">리포트 마크다운 복사</button>\n'
        '      <span id="copy-status" class="copy-status" role="status"></span>\n'
        f'      <a class="btn" href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener">GenRank.com ‘{esc(cat["name"])}’ 전체 순위 ↗</a>\n'
        '    </div>\n'
        '    <p id="stale-note" class="notice" role="status" hidden></p>\n'
        '  </header>\n'
        '  <h2 class="subhead"><span class="sub-num">01</span>AI 6곳 공통 1위 — 누가 무엇을 1위로 꼽았나</h2>\n'
        '  <p class="dek">AI 6곳 각각이 최근 4주(표면별 언급 수) 가장 많이 언급한 브랜드입니다. 인라인 바는 가장 큰 값 대비 비율이고, '
        '‘✓ 공통 1위’는 GenRank 종합 1위 브랜드와 같은 선택을 뜻합니다. 브랜드를 누르면 브랜드 리포트로, ‘GenRank ↗’는 해당 브랜드의 GenRank.com 프로필로 갑니다.</p>\n'
        f'  {category_ai_table(cat, prefix)}\n'
        '  <h2 class="subhead"><span class="sub-num">02</span>GenRank.com 이번 주 순위 (상위 10)</h2>\n'
        '  <p class="dek">GenRank.com 점수는 같은 카테고리·같은 주 안에서만 비교할 수 있습니다. 순위는 AI 추천 빈도이며 품질이나 판매 순위가 아닙니다.</p>\n'
        f'  {category_ranking_table(cat, prefix)}\n'
        f'  <p class="note"><a class="ext" href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener">GenRank.com에서 ‘{esc(cat["name"])}’ 전체 순위 보기 ({fmt_int(cat.get("brands"))}개 브랜드) ↗</a></p>\n'
        '  <h2 class="subhead"><span class="sub-num">03</span>최근 4주 1위 흐름</h2>\n'
        f'  {category_history_table(cat)}\n'
        '  <h2 class="subhead" id="questions"><span class="sub-num">04</span>이 카테고리의 질문 (GenRank.com)</h2>\n'
        '  <p class="dek">질문을 누르면 이 사이트의 질문 페이지로, ‘GenRank.com ↗’는 GenRank.com의 질문 결과 페이지로 갑니다.</p>\n'
        f'  {q_html}\n'
        '  <h2 class="subhead"><span class="sub-num">05</span>API 응답 ↔ 화면 수치 대조표</h2>\n'
        '  <p class="dek">이 페이지의 모든 수치는 <a href="' + prefix + 'data/latest.json">data/latest.json</a>(GenRank.com API v2 응답을 그대로 저장한 캐시)과 '
        '<a href="' + prefix + 'data/questions.json">data/questions.json</a>에서 계산했습니다. 아래는 그 원본 값과 화면 표시를 1:1로 맞춘 것입니다.</p>\n'
        f'  {category_api_compare_table(cat, model)}\n'
        '  <div class="src-box">\n'
        '    <h3>원본 응답·다시 확인하기</h3>\n'
        f'    <p>동기화 <strong>{esc(model["generated"])}</strong> · API 호출 {esc(model["meta"].get("api_calls"))}회 · 오류 {len(model["meta"].get("errors") or [])}건 · '
        f'방법론 v{esc(cat.get("methodology_version") or "—")} · 원본 <a href="{prefix}data/latest.json">data/latest.json</a></p>\n'
        '    <div class="src-links">\n'
        f'      <a class="ext" href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener">GenRank.com ‘{esc(cat["name"])}’ 카테고리 순위 ↗</a>\n'
        f'      <a class="ext" href="{esc(genrank_entity_url(top.get("slug") or top.get("name") or ""))}" target="_blank" rel="noopener">GenRank.com 1위 ‘{esc(top.get("name"))}’ 프로필 ↗</a>\n'
        '      <a class="ext" href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener">GenRank.com 첫 화면 ↗</a>\n'
        f'      <a class="ext" href="https://www.genrank.com/api/v2/docs" target="_blank" rel="noopener">GenRank API v2 문서 ↗</a>\n'
        '    </div>\n'
        '  </div>\n'
        '  <h2 class="subhead"><span class="sub-num">06</span>이번 주 다른 카테고리</h2>\n'
        f'  <p class="note">{other_links}</p>\n'
        f'  <p class="note"><a href="{prefix}">← AI 라디오 홈로 돌아가기</a></p>\n'
        '  <script type="application/json" id="page-data">' + page_data_json + "</script>\n"
        "</main>\n"
    )

    title = f"{cat['name']} — AI 6곳 공통 1위 {count}/{total} · 갈림 {cat['dev_idx']} | AI 라디오"
    desc = (
        f"{fmt_week(week)} GenRank.com ‘{cat['name']}’ 순위. AI 6곳 중 {count}곳이 {consensus}를 1위로 꼽았고"
        f"(공통 1위 비율 {cat['cons_idx']} · 갈림 {cat['dev_idx']} · 1위 {distinct}갈래) 지난주 대비 변동, 상위 10위, 최근 4주 흐름, 질문, API 대조표를 담았습니다. 출처: GenRank.com"
    )
    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "Article",
        "headline": f"{cat['name']} — AI 6곳 공통 1위·갈림 리포트",
        "description": desc, "url": cat["abs_url"], "inLanguage": "ko",
        "datePublished": model.get("gen_iso") or None, "dateModified": model.get("gen_iso") or None,
        "isPartOf": {"@type": "WebSite", "name": "AI 라디오", "url": SITE + "/"},
        "about": {"@type": "Dataset", "name": "GenRank.com", "url": "https://www.genrank.com"},
    }, ensure_ascii=False, separators=(",", ":"))

    return page_shell(model=model, page="category", title=title, desc=desc, canonical=cat["abs_url"], prefix=prefix,
                      nav_current="home", body=body, jsonld=jsonld, og_type="article",
                      og_image=f"{SITE}/c/{qseg(cat['key'])}/og.png")


# --------------------------------------------------------------------------- brand pages

def brand_page_data(b: dict[str, Any], week: str) -> tuple[str, int, int]:
    ai_top = 0
    ai_total = 0
    for c in b["cats"]:
        ai = c.get("ai") or []
        ai_total += len(ai)
        ai_top += sum(1 for x in ai if x.get("isTop"))
    return brand_summary_sentence(b, week), ai_top, ai_total


def build_brand_page(model: dict[str, Any], b: dict[str, Any], prefix: str = "../../") -> str:
    week = model["week"]
    slug = b["slug"]
    name = b["name"]
    md, ai_top, ai_total = brand_page_data(b, week)
    blocks = []
    for c in b["cats"]:
        ai = c.get("ai") or []
        ag = c.get("agreement") or {}
        tops = sum(1 for x in ai if x.get("isTop"))
        total = len(ai)
        if total and tops == total:
            note = f"AI {total}곳 모두 이 브랜드를 가장 많이 언급했습니다."
        elif tops == 0:
            other = []
            for x in ai:
                if x.get("top_name") and x["top_name"] not in other:
                    other.append(x["top_name"])
            note = f"AI {total}곳 중 이 브랜드를 1위로 꼽은 곳은 없습니다. AI별 1위는 {'·'.join(other)}입니다."
        else:
            other_tops = []
            who = []
            for x in ai:
                if x.get("isTop"):
                    who.append(x.get("name"))
                elif x.get("top_name") and x["top_name"] not in other_tops:
                    other_tops.append(x["top_name"])
            note = f"AI {total}곳 중 {tops}곳({', '.join(who)})이 이 브랜드를 가장 많이 언급했습니다."
            if other_tops:
                note += f" 나머지 {total - tops}곳의 1위는 {'·'.join(other_tops)}입니다."
        ai_rows = []
        for x in ai:
            rank_txt = f"{x['rank']}위" if x.get("rank") else "—"
            if x.get("isTop"):
                verdict = '<span class="tag t-unanimous">✓ 이 AI의 1위</span>'
            elif x.get("top_name"):
                verdict = f'AI 1위: <a href="{prefix}b/{qseg(model["name_to_slug"].get(x["top_name"], x["top_name"]))}/">{esc(x["top_name"])}</a>'
                if x.get("top_mentions") is not None:
                    verdict += f' ({esc(x["top_mentions"])}건)'
            else:
                verdict = "언급 없음"
            ai_rows.append(
                f'<tr><td>{esc(x.get("name"))}</td><td class="num">{esc(x.get("mentions"))}건</td>'
                f'<td class="num"><b>{esc(rank_txt)}</b></td><td>{verdict}</td></tr>'
            )
        score = f"{c['score']:.2f}" if isinstance(c.get("score"), (int, float)) else esc(c.get("score"))
        blocks.append(
            '<section class="brand-cat">\n'
            f'  <h3><a href="{prefix}c/{qseg(c["key"])}/">{esc(c["name"])}</a> '
            f'<a class="ext" href="{esc(genrank_cat_url(c["key"]))}" target="_blank" rel="noopener">GenRank.com 카테고리 ↗</a></h3>\n'
            f'  <p class="bc-meta">종합 <b>{esc(c["rank"])}위</b> {delta_html(c["rank"], c.get("previous_rank"))} · GenRank {score}점 · '
            f'공통 1위 {esc(c["consensus"])} ({esc(ag.get("count"))}/{esc(ag.get("total"))}) · 공통 1위 비율 {esc(c.get("cons_idx"))} · 갈림 {esc(c.get("dev_idx"))}</p>\n'
            f'  <p class="bc-note">{esc(note)}</p>\n'
            '  <div class="table-scroll"><table class="data min-w"><thead><tr><th>AI 서비스</th><th class="num">최근 4주 언급 수</th><th class="num">이 카테고리 상위 10위 안 순위</th><th>판정</th></tr></thead>\n'
            f'    <tbody>{"".join(ai_rows)}</tbody></table></div>\n'
            f'  <p class="note"><a class="ext" href="{esc(genrank_entity_url(slug))}" target="_blank" rel="noopener">GenRank.com ‘{esc(name)}’ 프로필 ↗</a> · '
            f'<a href="{prefix}c/{qseg(c["key"])}/">{esc(c["name"])} 카테고리 리포트 →</a></p>\n'
            "</section>\n"
        )

    body = (
        '<main id="main" class="wrap">\n'
        f'  <nav class="crumb" aria-label="breadcrumb"><a href="{prefix}">AI 라디오 홈</a> / <a href="{prefix}b/">브랜드 역검색</a> / {esc(name)}</nav>\n'
        '  <header class="page-head">\n'
        f'    <p class="kicker">브랜드 리포트 · {esc(fmt_week(week))} ({esc(week)}) · GenRank.com 프로필</p>\n'
        f'    <h1>{esc(name)}</h1>\n'
        f'    <p class="page-meta">카테고리 {len(b["cats"])}곳 · AI 1위 {ai_top}/{ai_total}곳 · 측정 주 {esc(fmt_week(week))} · '
        f'<a class="ext" href="{esc(genrank_entity_url(slug))}" target="_blank" rel="noopener">GenRank.com ‘{esc(name)}’ 프로필 ↗</a></p>\n'
        '    <div class="action-row">\n'
        f'      <button type="button" class="btn watch-toggle" data-slug="{esc(slug)}" data-name="{esc(name)}" aria-pressed="false">＋ 관심 브랜드에 담기</button>\n'
        '      <button type="button" class="btn copy-brand-md">요약 문장 마크다운 복사</button>\n'
        '      <span id="watch-status" class="copy-status" role="status"></span>\n'
        '      <span id="copy-status" class="copy-status" role="status"></span>\n'
        f'      <a class="btn" href="{prefix}w/">관심 브랜드 보드 →</a>\n'
        '    </div>\n'
        '    <p id="stale-note" class="notice" role="status" hidden></p>\n'
        '  </header>\n'
        '  <h2 class="subhead"><span class="sub-num">01</span>이번 주 요약 문장 (마크다운)</h2>\n'
        '  <p class="dek">‘요약 문장 마크다운 복사’를 누르면 아래 문장이 클립보드에 복사되어 보고서·메일에 바로 붙여 넣을 수 있습니다. '
        '‘＋ 관심 브랜드에 담기’를 누르면 이 브랜드가 관심 브랜드 보드(브라우저 localStorage)에 저장됩니다.</p>\n'
        f'  <pre id="brand-md" class="md-block">{esc(md)}</pre>\n'
        '  <h2 class="subhead"><span class="sub-num">02</span>카테고리별 순위와 AI 6곳별 위치</h2>\n'
        f'  {"".join(blocks)}\n'
        f'  <p class="note"><a href="{prefix}b/">← 브랜드 역검색으로 돌아가기</a> · <a href="{prefix}">AI 라디오 홈 →</a></p>\n'
        "</main>\n"
    )

    title = f"{name} — AI 6곳 언급 순위 · {b['cats'][0]['name']} {b['cats'][0]['rank']}위 | AI 라디오" if b["cats"] else f"{name} | AI 라디오"
    first = b["cats"][0] if b["cats"] else {}
    desc = (
        f"{fmt_week(week)} GenRank.com 기준 ‘{name}’은(는) {first.get('name', '')} 카테고리 종합 {first.get('rank', '')}위, "
        f"AI 6곳 중 {ai_top}/{ai_total}곳이 1위로 언급했습니다. 카테고리별 AI 6곳 순위·언급 수와 GenRank.com 프로필 링크. 출처: GenRank.com"
    )
    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "WebPage",
        "name": f"{name} — 브랜드 리포트", "url": page_url("brand", slug), "inLanguage": "ko",
        "isPartOf": {"@type": "WebSite", "name": "AI 라디오", "url": SITE + "/"},
        "about": {"@type": "Thing", "name": name, "sameAs": genrank_entity_url(slug)},
    }, ensure_ascii=False, separators=(",", ":"))
    return page_shell(model=model, page="brand", title=title, desc=desc, canonical=page_url("brand", slug), prefix=prefix,
                      nav_current="brands", body=body, jsonld=jsonld,
                      og_image=f"{SITE}/b/{qseg(slug)}/og.png")


# --------------------------------------------------------------------------- brands directory

def build_brands_index(model: dict[str, Any], prefix: str = "../") -> str:
    brands = sorted(model["brands"].values(), key=lambda b: b["name"].lower())
    rows = []
    for b in brands:
        cats_txt = " · ".join(
            f'<a href="{prefix}c/{qseg(c["key"])}/">{esc(c["name"])}</a> ({c["rank"]}위)' for c in b["cats"]
        )
        ai_top = sum(1 for c in b["cats"] for x in (c.get("ai") or []) if x.get("isTop"))
        ai_total = sum(len(c.get("ai") or []) for c in b["cats"])
        best = min(c["rank"] for c in b["cats"])
        search = " ".join([b["name"], b["slug"]] + [c["name"] for c in b["cats"]]
                          + [x.get("name", "") for c in b["cats"] for x in (c.get("ai") or [])]).lower()
        rows.append(
            f'<tr class="brand-row" data-slug="{esc(b["slug"])}" data-search="{esc(search)}">'
            f'<td class="brand-name"><a href="{qseg(b["slug"])}/">{esc(b["name"])}</a></td>'
            f'<td class="ai-tops">{cats_txt}</td>'
            f'<td class="num">{esc(best)}위</td>'
            f'<td class="num">{ai_top}/{ai_total}</td>'
            f'<td><a class="ext" href="{esc(genrank_entity_url(b["slug"]))}" target="_blank" rel="noopener">GenRank ↗</a></td>'
            "</tr>"
        )
    rows_html = "\n".join(rows)
    body = (
        '<main id="main" class="wrap">\n'
        f'  <nav class="crumb" aria-label="breadcrumb"><a href="{prefix}">AI 라디오 홈</a> / 브랜드 역검색</nav>\n'
        '  <header class="page-head">\n'
        f'    <p class="kicker">브랜드 역검색 · {esc(fmt_week(model["week"]))} ({esc(model["week"])})</p>\n'
        '    <h1>브랜드 역검색</h1>\n'
        f'    <p class="dek">40개 카테고리 상위 10위 안에 든 <strong>{len(brands)}개 브랜드</strong>를 이름으로 찾아, 어느 카테고리에서 몇 위이고 '
        'AI 6곳 중 몇 곳이 1위로 꼽았는지 확인하세요. 검색어를 넣거나 아래 표에서 브랜드 이름을 누르면 브랜드 리포트로 이동합니다. '
        '각 브랜드의 ‘GenRank ↗’는 해당 브랜드의 GenRank.com 프로필로 갑니다.</p>\n'
        '    <div class="toolbar">\n'
        '      <label class="search"><span class="skip">브랜드 검색</span><input id="bq" type="search" placeholder="브랜드·장소 이름 (예: 일본, Stardew Valley, 서울아산병원)" aria-label="브랜드 검색"></label>\n'
        f'      <span id="brand-count" class="result-count">{len(brands)} / {len(brands)}개 브랜드</span>\n'
        '    </div>\n'
        '    <p id="stale-note" class="notice" role="status" hidden></p>\n'
        '  </header>\n'
        '  <div class="table-scroll">\n'
        '  <table class="data wide" id="brand-table">\n'
        '    <thead><tr><th>브랜드</th><th>등장 카테고리 (순위)</th><th class="num">최고 순위</th><th class="num">AI 1위</th><th>GenRank.com</th></tr></thead>\n'
        f'    <tbody id="brand-table-body">\n{rows_html}\n'
        '      <tr id="brand-empty" class="empty-row" hidden><td colspan="5"><strong>‘검색어’</strong>와 맞는 브랜드가 없습니다. 40개 카테고리 상위 10위 안의 브랜드만 찾을 수 있습니다. <button type="button" class="btn clear-brand">검색어 지우기</button></td></tr>\n'
        '    </tbody>\n'
        '  </table>\n'
        '  </div>\n'
        f'  <p class="note">이번 주 GenRank.com API v2 캐시 기준 · 측정 주 {esc(fmt_week(model["week"]))} · 원본 <a href="{prefix}data/latest.json">data/latest.json</a> · '
        f'브랜드 색인 <a href="{prefix}data/brands.json">data/brands.json</a> · 출처: GenRank.com</p>\n'
        "</main>\n"
    )
    title = f"브랜드 역검색 — {len(brands)}개 브랜드의 AI 6곳 언급 순위 | AI 라디오"
    desc = (
        f"{fmt_week(model['week'])} GenRank.com 기준 40개 카테고리 상위 10위 {len(brands)}개 브랜드를 이름으로 찾는 브랜드 역검색. "
        "어느 카테고리에서 몇 위이고 AI 6곳 중 몇 곳이 1위로 꼽았는지, GenRank.com 프로필 링크까지 확인합니다. 출처: GenRank.com"
    )
    return page_shell(model=model, page="brands", title=title, desc=desc, canonical=page_url("brands"), prefix=prefix,
                      nav_current="brands", body=body, og_image=f"{SITE}/b/og.png")


# --------------------------------------------------------------------------- question page

def build_question_page(model: dict[str, Any], cat: dict[str, Any], q: dict[str, Any], prefix: str = "../../") -> str:
    a = cat.get("agreement") or {}
    count = int(a.get("count") or 0)
    total = int(a.get("total") or 6) or 6
    consensus = a.get("consensus_name") or ((cat.get("ranking") or [{}])[0].get("name") or "")
    week = cat.get("week_start") or model["week"]
    if total and count == total:
        verdict = f'<span class="big">{count}/{total}</span>AI {total}곳 모두 <b>{esc(consensus)}</b>를 가장 많이 언급했습니다.'
    else:
        verdict = (f'<span class="big">{count}/{total}</span>AI {total}곳 가운데 {count}곳이 <b>{esc(consensus)}</b>를 가장 많이 언급했습니다. '
                   f'1위가 <b>{esc(a.get("distinct_tops"))}갈래</b>로 갈렸습니다.')
    other_qs = [x for x in (cat.get("questions_list") or []) if x.get("slug") != q.get("slug")]
    other_html = "".join(
        f'<li><a class="q-link" href="{prefix}q/{qseg(x.get("slug"))}/">{esc(x.get("text"))}</a></li>' for x in other_qs
    )
    body = (
        '<main id="main" class="wrap">\n'
        f'  <nav class="crumb" aria-label="breadcrumb"><a href="{prefix}">AI 라디오 홈</a> / <a href="{prefix}c/{qseg(cat["key"])}/">{esc(cat["name"])}</a> / 질문</nav>\n'
        '  <header class="page-head">\n'
        f'    <p class="kicker">질문 페이지 · 카테고리 <a href="{prefix}c/{qseg(cat["key"])}/">{esc(cat["name"])}</a> · {esc(fmt_week(week))}</p>\n'
        f'    <h1>{esc(q.get("text"))}</h1>\n'
        f'    <p class="page-meta">질문 slug <span class="code">{esc(q.get("slug"))}</span> · 질문 랭킹 점수 {esc(q.get("rank_score"))} · '
        f'카테고리 질문 {esc(cat.get("questions"))}개 · 측정 주 {esc(fmt_week(week))} · '
        f'<a class="ext" href="{esc(genrank_question_url(q.get("slug")))}" target="_blank" rel="noopener">GenRank.com에서 이 질문 결과 보기 ↗</a></p>\n'
        f'    <p class="verdict-line">{verdict} <span class="hint">({esc(cat["name"])} 카테고리 · 공통 1위 비율 {cat["cons_idx"]} · 갈림 정도 {cat["dev_idx"]})</span></p>\n'
        '    <p id="stale-note" class="notice" role="status" hidden></p>\n'
        '  </header>\n'
        '  <h2 class="subhead"><span class="sub-num">01</span>이 질문이 속한 카테고리의 AI 6곳 공통 1위</h2>\n'
        '  <p class="dek">GenRank.com은 이 질문을 ‘' + esc(cat["name"]) + '’ 카테고리에 묶어 매주 6개 AI 서비스에 묻습니다. 아래는 그 카테고리의 이번 주 AI별 1위 선택과 언급 수입니다.</p>\n'
        f'  {category_ai_table(cat, prefix)}\n'
        '  <h2 class="subhead"><span class="sub-num">02</span>GenRank.com 이번 주 순위 (상위 10)</h2>\n'
        '  <p class="dek">질문별 결과는 GenRank.com 질문 페이지에서, 카테고리 전체 순위는 카테고리 리포트에서 볼 수 있습니다.</p>\n'
        f'  {category_ranking_table(cat, prefix)}\n'
        '  <div class="src-box">\n'
        '    <h3>원본·연결</h3>\n'
        f'    <p>질문 목록 출처: GenRank.com API v2 <span class="code">GET /api/v2/categories/{esc(cat["key"])}/questions?language=ko</span> → '
        f'<a href="{prefix}data/questions.json">data/questions.json</a> · 카테고리 수치 <a href="{prefix}data/latest.json">data/latest.json</a></p>\n'
        '    <div class="src-links">\n'
        f'      <a class="ext" href="{esc(genrank_question_url(q.get("slug")))}" target="_blank" rel="noopener">GenRank.com 질문 ‘{esc(q.get("text"))}’ 결과 ↗</a>\n'
        f'      <a class="ext" href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener">GenRank.com ‘{esc(cat["name"])}’ 카테고리 순위 ↗</a>\n'
        f'      <a href="{prefix}c/{qseg(cat["key"])}/">{esc(cat["name"])} 카테고리 리포트 →</a>\n'
        '    </div>\n'
        '  </div>\n'
        + (f'  <h2 class="subhead"><span class="sub-num">03</span>같은 카테고리의 다른 질문</h2>\n  <ul class="q-list">{other_html}</ul>\n' if other_html else "")
        + f'  <p class="note"><a href="{prefix}">← AI 라디오 홈로 돌아가기</a></p>\n'
        "</main>\n"
    )
    title = f"{q.get('text')} — {cat['name']} AI 6곳 공통 1위 {count}/{total} | AI 라디오"
    desc = (
        f"{fmt_week(week)} GenRank.com 질문 ‘{q.get('text')}’이(가) 속한 ‘{cat['name']}’ 카테고리의 AI 6곳 공통 1위 {count}/{total}, "
        f"1위 {consensus}, 상위 10위와 AI별 언급 수. 출처: GenRank.com"
    )
    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [{
            "@type": "Question",
            "name": q.get("text"),
            "acceptedAnswer": {
                "@type": "Answer",
                "text": f"{fmt_week(week)} GenRank.com 기준, AI {total}곳 가운데 {count}곳이 ‘{cat['name']}’ 카테고리 1위로 {consensus}를 가장 많이 언급했습니다. 상위 10위와 AI별 언급 수는 질문 페이지 본문에서 볼 수 있습니다.",
            },
        }],
    }, ensure_ascii=False)
    return page_shell(model=model, page="question", title=title, desc=desc, canonical=page_url("question", q.get("slug")),
                      prefix=prefix, nav_current="home", body=body, jsonld=jsonld,
                      og_image=f"{SITE}/q/{qseg(q.get('slug'))}/og.png")


# --------------------------------------------------------------------------- watch page

def build_watch_page(model: dict[str, Any], prefix: str = "../") -> str:
    body = (
        '<main id="main" class="wrap">\n'
        f'  <nav class="crumb" aria-label="breadcrumb"><a href="{prefix}">AI 라디오 홈</a> / 관심 브랜드</nav>\n'
        '  <header class="page-head">\n'
        f'    <p class="kicker">관심 브랜드 보드 · {esc(fmt_week(model["week"]))} ({esc(model["week"])})</p>\n'
        '    <h1>관심 브랜드 보드</h1>\n'
        '    <p class="dek">브랜드 리포트에서 ‘＋ 관심 브랜드에 담기’를 누르면 이 브라우저(localStorage)에 목록이 남고, 이 페이지가 '
        '<strong>이번 주 순위·전주 대비 변동·AI 6곳별 위치</strong>와 <strong>보고서에 바로 붙일 요약 문장</strong>을 모아 보여 줍니다. '
        '요약 문장·마크다운·CSV로 내보내세요. 목록은 서버로 보내지 않습니다.</p>\n'
        '    <p id="stale-note" class="notice" role="status" hidden></p>\n'
        '    <p id="slow-note" class="loading-note" role="status" hidden>데이터를 새로 불러오는 중입니다. 응답이 느리면 잠시만 기다려 주세요.</p>\n'
        '  </header>\n'
        '  <noscript><p class="state noscript-note">관심 브랜드 보드는 브라우저에 저장된 관심 브랜드 목록(localStorage)을 읽어 그리므로 자바스크립트가 필요합니다. '
        f'브랜드 역검색(<a href="{prefix}b/">b/</a>)에서는 자바스크립트 없이도 387개 브랜드 표를 볼 수 있습니다.</p></noscript>\n'
        '  <div id="watch-app" aria-live="polite"><p class="state">관심 브랜드 보드를 불러오는 중…</p></div>\n'
        '  <div class="src-box">\n'
        '    <h3>이 보드의 상태 처리</h3>\n'
        '    <p>· 브랜드 데이터 로드가 3초를 넘으면 위의 <span class="code">#slow-note</span> 안내가 나타나고, 로드가 끝나면 사라집니다.<br>'
        '· 로드가 실패하면 <span class="code">.error-state</span> 오류 배너와 ‘다시 불러오기’ 버튼을 보여 줍니다.<br>'
        '· 담은 브랜드가 없으면 빈 안내와 브랜드 역검색 링크를 보여 줍니다.</p>\n'
        f'    <p>데이터: <a href="{prefix}data/brands.json">data/brands.json</a> (브랜드 색인) · <a href="{prefix}data/latest.json">data/latest.json</a> (원본 캐시) · '
        f'<a href="{prefix}b/">브랜드 역검색</a></p>\n'
        '  </div>\n'
        "</main>\n"
    )
    title = "관심 브랜드 보드 — 주간 순위·변동·AI별 위치 | AI 라디오"
    desc = (
        "GenRank.com 데이터로 관심 브랜드의 이번 주 순위·전주 대비 변동·AI 6곳별 언급 순위를 모아 보고, "
        "보고서용 요약 문장·마크다운·CSV로 내보내는 관심 브랜드 보드. 목록은 브라우저에만 저장됩니다. 출처: GenRank.com"
    )
    return page_shell(model=model, page="watch", title=title, desc=desc, canonical=page_url("watch"), prefix=prefix,
                      nav_current="watch", body=body, og_image=f"{SITE}/w/og.png")


# --------------------------------------------------------------------------- 404 page

def build_404(model: dict[str, Any]) -> str:
    body = (
        '<main id="main" class="wrap">\n'
        '  <header class="page-head">\n'
        '    <p class="kicker">404 · 페이지를 찾을 수 없습니다</p>\n'
        '    <h1>요청한 주소의 리포트가 없습니다</h1>\n'
        '    <p class="verdict-line">주소가 바뀌었거나 이번 주 동기화에 없는 카테고리·브랜드·질문일 수 있습니다.</p>\n'
        '    <div class="action-row">'
        '      <a class="btn solid" href="/JangHoIk1/hanmoksori/">AI 라디오 홈로 돌아가기 →</a>'
        '      <a class="btn" href="/JangHoIk1/hanmoksori/b/">브랜드 역검색</a>'
        '      <a class="btn" href="/JangHoIk1/hanmoksori/w/">관심 브랜드 보드</a>'
        '    </div>\n'
        '  </header>\n'
        '  <p class="note">AI 라디오 홈는 <a href="/JangHoIk1/hanmoksori/">홈</a>에서, 40개 카테고리는 <a href="/JangHoIk1/hanmoksori/#consensus-report">공통 1위·갈림 표</a>에서, '
        '387개 브랜드는 <a href="/JangHoIk1/hanmoksori/b/">브랜드 역검색</a>에서 찾을 수 있습니다. 데이터 출처: GenRank.com</p>\n'
        '</main>\n'
    )
    return page_shell(model=model, page="notfound", title="페이지를 찾을 수 없습니다 — AI 라디오",
                      desc="요청한 주소의 AI 라디오 리포트를 찾을 수 없습니다. AI 라디오 홈와 브랜드 역검색으로 이동하세요.",
                      canonical=SITE + "/404.html", prefix="/JangHoIk1/hanmoksori/", nav_current="", body=body)


# --------------------------------------------------------------------------- write files

def write_text(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def build_brands_json(model: dict[str, Any]) -> dict[str, Any]:
    meta = model["meta"]
    return {
        "meta": {
            "source": "GenRank.com", "api": "v2", "language": "ko",
            "week_start": model["week"], "previous_week": model["prev_week"],
            "generated_at": meta.get("generated_at"), "category_count": model["total"],
            "brand_count": len(model["brands"]),
        },
        "surfaces": [{"name": s.get("name"), "weight": s.get("weight")} for s in model["surfaces_total"]],
        "brands": model["brands"],
    }


def build_sitemap(model: dict[str, Any]) -> str:
    lastmod = (model["week"] or "")[:10] or (model["gen_iso"] or "")[:10]
    urls = [page_url("home"), page_url("brands"), page_url("watch")]
    urls += [c["abs_url"] for c in model["cats"]]
    urls += [page_url("brand", b["slug"]) for b in model["brands"].values()]
    urls += [page_url("question", q["slug"]) for c in model["cats"] for q in (c.get("questions_list") or [])]
    entries = "\n".join(f"  <url><loc>{esc(u)}</loc><lastmod>{esc(lastmod)}</lastmod></url>" for u in urls)
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + entries + "\n</urlset>\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "latest.json"))
    ap.add_argument("--questions", default=os.path.join(ROOT, "data", "questions.json"))
    ap.add_argument("--root", default=ROOT)
    args = ap.parse_args()

    root = os.path.abspath(args.root)
    with open(args.data, encoding="utf-8") as fh:
        data = json.load(fh)
    questions = None
    if args.questions and os.path.exists(args.questions):
        with open(args.questions, encoding="utf-8") as fh:
            questions = json.load(fh)

    with open(os.path.join(root, "assets", "styles.css"), encoding="utf-8") as fh:
        css = fh.read()
    with open(os.path.join(root, "assets", "app.js"), encoding="utf-8") as fh:
        app_js = fh.read()
    if "</script" in app_js.lower():
        raise SystemExit("assets/app.js에 </script> 문자열이 있어 inline할 수 없습니다.")

    model = build_model(data, questions)

    # 생성물 디렉터리 정리
    for d in ("c", "b", "q", "w"):
        p = os.path.join(root, d)
        if os.path.isdir(p):
            shutil.rmtree(p)

    # 홈
    home_html = build_home(model, css, app_js)
    write_text(os.path.join(root, "index.html"), home_html)

    # 카테고리 40
    for c in model["cats"]:
        write_text(os.path.join(root, "c", c["key"], "index.html"), build_category_page(model, c, prefix="../../"))

    # 브랜드 역검색 + 브랜드 387
    write_text(os.path.join(root, "b", "index.html"), build_brands_index(model, prefix="../"))
    for b in model["brands"].values():
        write_text(os.path.join(root, "b", b["slug"], "index.html"), build_brand_page(model, b, prefix="../../"))

    # 질문 400
    q_count = 0
    for c in model["cats"]:
        for q in c.get("questions_list") or []:
            write_text(os.path.join(root, "q", q["slug"], "index.html"), build_question_page(model, c, q, prefix="../../"))
            q_count += 1

    # 관심 브랜드 보드 + data + sitemap/robots/favicon
    write_text(os.path.join(root, "w", "index.html"), build_watch_page(model, prefix="../"))
    write_text(os.path.join(root, "404.html"), build_404(model))
    write_text(
        os.path.join(root, "data", "brands.json"),
        json.dumps(build_brands_json(model), ensure_ascii=False, separators=(",", ":")),
    )
    write_text(os.path.join(root, "sitemap.xml"), build_sitemap(model))
    write_text(
        os.path.join(root, "robots.txt"),
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n",
    )
    write_text(
        os.path.join(root, "favicon.svg"),
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#17211c"/>'
        '<text x="32" y="45" font-size="40" text-anchor="middle" font-family="Georgia,serif" font-weight="700" fill="#f5f1e6">6</text></svg>\n',
    )

    print(
        f"build_static(v6): home + {len(model['cats'])} categories + {len(model['brands'])} brands + {q_count} questions + watch + brands.json "
        f"(week {model['week']}, generated {model['generated']}, index {len(home_html)} chars)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
