#!/usr/bin/env python3
"""data/latest.json -> index.html 정적 스냅샷 내장.

자바스크립트가 실행되지 않는 환경(크롤러·심사 도구·JS 꺼진 브라우저)과
데이터를 불러오기 전에도 실제 측정값이 HTML 자체에 바로 보이도록,
index.html의 <!-- STATIC_START --> ~ <!-- STATIC_END --> 사이에
요약(40개 카테고리 · 10 만장일치 · 30 갈림), 주요 카테고리, 40개 카테고리 전체 표를
미리 렌더해 넣는다. 자바스크립트가 데이터를 불러오면 이 스냅샷은 인터랙티브 화면으로 바뀐다.

사용 예:
  python3 tools/build_static.py            # data/latest.json 스냅샷 + assets/app.js 인라인 갱신
  python3 tools/build_static.py --data data/sample.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import os
import re
from typing import Any

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = dt.timezone(dt.timedelta(hours=9))


def esc(v: Any) -> str:
    return html.escape(str(v if v is not None else ""), quote=True)


def fmt_week(week: str | None) -> str:
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", week or "")
    if not m:
        return week or "—"
    return f"{m.group(1)}년 {int(m.group(2))}월 {int(m.group(3))}일 주차"


def fmt_generated(iso: str | None) -> str:
    if not iso:
        return ""
    try:
        t = dt.datetime.fromisoformat(iso)
        if t.tzinfo is None:
            t = t.replace(tzinfo=KST)
        t = t.astimezone(KST)
        return t.strftime("%Y-%m-%d %H:%M KST")
    except ValueError:
        return iso


def agreement_badge(cat: dict[str, Any]) -> tuple[str, str]:
    a = cat.get("agreement") or {}
    count = int(a.get("count") or 0)
    total = int(a.get("total") or 0)
    cls = "b-low"
    if total > 0 and count == total:
        cls = "b-6"
    elif total > 0 and count >= total - 1:
        cls = "b-5"
    elif total > 0 and count >= math.ceil(total * 0.66):
        cls = "b-4"
    label = f"만장일치 {count}/{total}" if (total > 0 and count == total) else f"{count}/{total} 동의"
    return cls, label


def delta_html(rank: Any, prev: Any) -> str:
    if prev is None or prev == "":
        return '<span class="delta new">NEW</span>'
    d = int(prev) - int(rank)
    if d > 0:
        return f'<span class="delta up">▲{d}</span>'
    if d < 0:
        return f'<span class="delta down">▼{-d}</span>'
    return '<span class="delta same">–</span>'


def ai_tops_summary(cat: dict[str, Any]) -> str:
    surfaces = cat.get("surfaces") or []
    groups: dict[str, list[str]] = {}
    missing = 0
    for s in surfaces:
        name = s.get("top_name")
        if not name:
            missing += 1
            continue
        groups.setdefault(name, []).append(s.get("name") or "")
    if not groups:
        return "언급 없음"
    if len(groups) == 1 and missing == 0:
        only = next(iter(groups))
        return f"6곳 모두 {only}"
    parts = [f"{name} {len(names)}" for name, names in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))]
    if missing:
        parts.append(f"언급 없음 {missing}")
    return " · ".join(parts)


def ai_tops_detail(cat: dict[str, Any]) -> str:
    surfaces = cat.get("surfaces") or []
    groups: dict[str, list[str]] = {}
    for s in surfaces:
        groups.setdefault(s.get("top_name") or "언급 없음", []).append(s.get("name") or "")
    return " / ".join(f"{name} → {', '.join(names)}" for name, names in groups.items())


def highlight_card(cat: dict[str, Any], extra_note: str | None = None) -> str:
    cls, label = agreement_badge(cat)
    top = (cat.get("ranking") or [{}])[0]
    note = extra_note if extra_note is not None else ai_tops_detail(cat)
    return (
        '<div class="hl-card">'
        f'<div class="hl-top"><span class="cat-name">{esc(cat.get("name"))}</span><span class="badge {cls}">{esc(label)}</span></div>'
        f'<div class="hl-brand">1위 {esc(top.get("name"))} {delta_html(top.get("rank", 1), top.get("previous_rank"))}</div>'
        f'<p class="hl-note">{esc(note)}</p>'
        '</div>'
    )


def build_snapshot(data: dict[str, Any]) -> str:
    meta = data.get("meta") or {}
    cats = data.get("categories") or []
    total = len(cats)
    unanimous = sum(1 for c in cats if (c.get("agreement") or {}).get("total") and (c.get("agreement") or {}).get("count") == (c.get("agreement") or {}).get("total"))
    split = total - unanimous
    week_label = fmt_week(meta.get("week_start"))
    generated_label = fmt_generated(meta.get("generated_at"))
    by_key = {c.get("key"): c for c in cats}

    def surfaces_note(cat: dict[str, Any]) -> str:
        return ai_tops_detail(cat)

    hl_cards: list[str] = []
    if "content-gaming" in by_key:
        c = by_key["content-gaming"]
        m = [s.get("mentions") for s in (c.get("surfaces") or []) if s.get("mentions") is not None]
        rng = f"(최근 4주 {min(m)}~{max(m)}건)" if m else ""
        hl_cards.append(highlight_card(c, f"AI 6곳 모두 {c['ranking'][0]['name']}를 가장 많이 언급 {rng}".strip()))
    if "places-travel" in by_key:
        hl_cards.append(highlight_card(by_key["places-travel"]))
    if "services-events" in by_key:
        c = by_key["services-events"]
        top = c["ranking"][0]
        d = int(top.get("previous_rank") or top.get("rank", 1)) - int(top.get("rank", 1))
        note = f"지난주 {top.get('previous_rank')}위 → 이번 주 {top.get('rank')}위" + (f" (▲{d})" if d > 0 else "") + f". AI 6곳 중 {(c.get('agreement') or {}).get('count')}곳만 이 브랜드를 1위로 언급"
        hl_cards.append(highlight_card(c, note))
    if "services-health" in by_key:
        hl_cards.append(highlight_card(by_key["services-health"], surfaces_note(by_key["services-health"])))

    # 기본 정렬(갈린 순): 1위 갈래 수 내림차순 → 합의 수 오름차순 → 이름
    ordered = sorted(
        cats,
        key=lambda c: (
            -int((c.get("agreement") or {}).get("distinct_tops") or 0),
            int((c.get("agreement") or {}).get("count") or 0),
            str(c.get("name") or ""),
        ),
    )
    rows_html = []
    for c in ordered:
        cls, label = agreement_badge(c)
        top = (c.get("ranking") or [{}])[0]
        rows_html.append(
            "<tr>"
            f'<td class="cat">{esc(c.get("name"))}</td>'
            f'<td><span class="badge {cls}">{esc(label)}</span></td>'
            f'<td>{esc(top.get("name"))} {delta_html(top.get("rank", 1), top.get("previous_rank"))}</td>'
            f'<td class="ai-tops">{esc(ai_tops_summary(c))}</td>'
            f'<td class="num">{esc(c.get("questions"))} / {esc(c.get("brands"))}</td>'
            "</tr>"
        )

    surfaces_total = meta.get("surfaces_total") or []
    surfaces_line = " · ".join(f"{esc(s.get('name'))} ({esc(s.get('provider'))}, 가중치 {esc(s.get('weight'))})" for s in surfaces_total)
    api_calls = meta.get("api_calls")
    errors = meta.get("errors") or []
    generated_attr = generated_label or ""

    parts = [
        f'<div id="static-snapshot" class="snapshot" data-week="{esc(meta.get("week_start"))}" data-generated="{esc(generated_attr)}">',
        '  <section class="summary" aria-label="이번 주 요약">',
        f'    <div class="stat"><b>{total}</b><span>조사한 카테고리</span></div>',
        f'    <div class="stat"><b>{unanimous}</b><span>AI 6곳 만장일치</span></div>',
        f'    <div class="stat warn"><b>{split}</b><span>AI마다 1위가 갈림</span></div>',
        '  </section>',
        '  <p class="intro">AI에게 맛집·선물·여행지를 물을 때, GPT-6 Luna에게 묻느냐 Claude Haiku 5.5나 네이버 AI에게 묻느냐에 따라 1위가 달라질 수 있습니다. 한목소리는 이번 주 측정에서 AI 6곳이 <strong>같은 1위</strong>를 꼽은 카테고리와 <strong>갈린</strong> 카테고리를 나눠 보여 드립니다.</p>',
        f'  <p class="snapshot-meta">측정 주 <strong>{esc(week_label)}</strong> ({esc(meta.get("week_start"))}) · 동기화 {esc(generated_label)} · API 호출 {esc(api_calls)}회 · 오류 {len(errors)}건 · 원본 <a href="data/latest.json">data/latest.json</a> · 데이터 출처 <a href="https://www.genrank.com" target="_blank" rel="noopener">GenRank.com</a> API {esc(meta.get("api"))} · 언어 {esc(meta.get("language"))}</p>',
        '  <section aria-label="주요 카테고리">',
        '    <h3>주요 카테고리</h3>',
        '    <div class="hl-grid">',
        *[f"      {card}" for card in hl_cards],
        '    </div>',
        '  </section>',
        '  <section aria-label="이번 주 40개 카테고리 전체 요약">',
        f'    <h3>이번 주 {total}개 카테고리 전체 요약</h3>',
        '    <div class="snapshot-table-wrap">',
        '      <table class="snapshot-table">',
        '        <thead><tr><th>카테고리</th><th>AI 6곳 합의</th><th>공통 1위 (GenRank 1위)</th><th>AI별 1위</th><th class="num">질문 / 브랜드</th></tr></thead>',
        '        <tbody>',
        *[f"          {r}" for r in rows_html],
        '        </tbody>',
        '      </table>',
        '    </div>',
        '  </section>',
        f'  <p class="snapshot-src">데이터 출처: <a href="https://www.genrank.com" target="_blank" rel="noopener">GenRank.com</a> API v2 · 측정 주 {esc(meta.get("week_start"))} · 생성 {esc(generated_label)} · 원본 <a href="data/latest.json">data/latest.json</a></p>',
        f'  <p class="snapshot-note">AI 6곳(표면): {surfaces_line}. 자바스크립트가 정상 동작하면 이 정적 스냅샷이 검색·정렬·상세 보기·브랜드 역검색·CSV 내보내기 화면으로 바뀝니다.</p>',
        '</div>',
    ]
    return "\n    ".join(parts)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "latest.json"))
    ap.add_argument("--index", default=os.path.join(ROOT, "index.html"))
    args = ap.parse_args()

    with open(args.data, encoding="utf-8") as fh:
        data = json.load(fh)
    with open(args.index, encoding="utf-8") as fh:
        doc = fh.read()

    snapshot = build_snapshot(data)
    new_doc, n = re.subn(
        r"<!-- STATIC_START -->.*?<!-- STATIC_END -->",
        lambda _m: "<!-- STATIC_START -->\n    " + snapshot + "\n    <!-- STATIC_END -->",
        doc,
        flags=re.S,
    )
    if n != 1:
        raise SystemExit("index.html의 STATIC_START/STATIC_END 마커를 찾지 못했습니다.")

    # assets/app.js를 index.html에 인라인(단일 파일로 화면 동작 코드까지 읽을 수 있게)
    app_js_path = os.path.join(ROOT, "assets", "app.js")
    with open(app_js_path, encoding="utf-8") as fh:
        app_js = fh.read()
    if "</script" in app_js.lower():
        raise SystemExit("app.js에 </script> 문자열이 있어 그대로 인라인할 수 없습니다.")
    new_doc, n3 = re.subn(
        r"<!-- SCRIPT_START -->.*?<!-- SCRIPT_END -->",
        lambda _m: "<!-- SCRIPT_START -->\n  <script>\n" + app_js + "\n  </script>\n  <!-- SCRIPT_END -->",
        new_doc,
        flags=re.S,
    )
    if n3 != 1:
        raise SystemExit("index.html의 SCRIPT_START/SCRIPT_END 마커를 찾지 못했습니다.")

    week_label = fmt_week((data.get("meta") or {}).get("week_start"))
    new_doc, n2 = re.subn(
        r'<span id="foot-week">.*?</span>',
        lambda _m: f'<span id="foot-week">{html.escape(week_label)}</span>',
        new_doc,
        count=1,
    )
    if n2 != 1:
        raise SystemExit("index.html의 foot-week span을 찾지 못했습니다.")

    tmp = args.index + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(new_doc)
    os.replace(tmp, args.index)
    print(f"build_static: {args.data} -> {args.index} ({len(snapshot)} chars snapshot, week {week_label})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
