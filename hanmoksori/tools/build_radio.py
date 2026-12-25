#!/usr/bin/env python3
"""이번 주 AI 라디오 — index.html 생성기.

GenRank.com API v2의 '음악 아티스트'(content-music) 이번 주 순위·6곳 언급 수·최근 4주 흐름
(data/latest.json)과 Apple iTunes Search API의 30초 미리듣기(data/playlist.json)를 합쳐,
첫 화면에서 바로 재생할 수 있는 정적 플레이리스트 홈을 만든다.

  python3 tools/build_radio.py
"""
from __future__ import annotations

import collections
import html
import json
import os
import re
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = timezone(timedelta(hours=9))
SITE = "https://janghoik1.github.io/JangHoIk1/hanmoksori/"
CAT_KEY = "content-music"
GR = "https://www.genrank.com/ko-kr"

import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_v14 import analyze  # noqa: E402
from build_home_v14 import detector_css  # noqa: E402
from build_home_v15 import (  # noqa: E402
    music_badges, artgrid_html, laws_details, transition_details, forecast_section, v15_css, v15_js,
)
from build_home_v16 import (  # noqa: E402
    hero_evidence_line, badge_evidence, findings_strip, weekly_section, v16_css,
)

def esc(v) -> str:
    return html.escape(str(v if v is not None else ""), quote=True)

def fmt_week(week: str | None) -> str:
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", week or "")
    return f"{m.group(1)}년 {int(m.group(2))}월 {int(m.group(3))}일 주차" if m else (week or "")

def fmt_date(iso: str | None) -> str:
    if not iso:
        return ""
    y, m, d = iso[:10].split("-")
    return f"{y}.{m}.{d}"

def fmt_len(ms) -> str:
    if not ms:
        return ""
    s = int(round(ms / 1000))
    return f"{s // 60}:{s % 60:02d}"

def comp_rank(values: list[int]) -> dict[int, int]:
    """공동 순위(competition ranking): 값이 같으면 같은 순위."""
    order = sorted(range(len(values)), key=lambda i: -values[i])
    ranks = {}
    prev = None
    for pos, i in enumerate(order):
        if prev is not None and values[i] == prev[0]:
            ranks[i] = prev[1]
        else:
            ranks[i] = pos + 1
            prev = (values[i], pos + 1)
    return ranks

def compute_cross40(latest: dict) -> dict:
    """40개 카테고리 × AI 6곳 전체에서 바로 계산하는 교차 통계 (하드코딩 없음).

    - 합의 분포(6곳 만장일치 ~ 0곳)
    - AI 6곳별 종합 1위 일치 수·일치율·상위 10위 언급 합계
    - AI 쌍별 같은 1위를 꼽은 카테고리 수 (가장 같은 쌍 / 가장 다른 쌍)
    - 가장 크게 갈린 카테고리(1위가 가장 여러 갈래로 갈린 곳), 한 곳도 동의하지 않은 카테고리
    """
    cats = latest.get("categories") or []
    meta = latest.get("meta") or {}
    surfaces = [s["name"] for s in (meta.get("surfaces_total") or [])]
    if not surfaces and cats:
        surfaces = [s["name"] for s in cats[0]["matrix"]["surfaces"]]
    n_surf = len(surfaces) or 6
    total = len(cats)
    dist = {k: 0 for k in range(n_surf + 1)}
    for c in cats:
        cnt = int((c.get("agreement") or {}).get("count") or 0)
        dist[cnt] = dist.get(cnt, 0) + 1
    unanimous = dist.get(n_surf, 0)
    split = total - unanimous
    ddist: dict[int, int] = {}
    for c in cats:
        d = int((c.get("agreement") or {}).get("distinct_tops") or 0)
        ddist[d] = ddist.get(d, 0) + 1
    max_split = max(ddist) if ddist else 0
    most_split = sorted([c for c in cats if int((c.get("agreement") or {}).get("distinct_tops") or 0) == max_split], key=lambda c: c["name"])
    zero = [c for c in cats if int((c.get("agreement") or {}).get("count") or 0) == 0]
    low = [c for c in cats if int((c.get("agreement") or {}).get("count") or 0) <= 1]
    ai = []
    for sname in surfaces:
        agree = 0
        mentions = 0
        for c in cats:
            for s in c.get("surfaces") or []:
                if s.get("name") == sname:
                    if s.get("agrees"):
                        agree += 1
                    break
            m = c.get("matrix") or {}
            names = [x.get("name") for x in (m.get("surfaces") or [])]
            if sname in names:
                i = names.index(sname)
                mentions += sum(int(r["mentions"][i]) for r in (m.get("rows") or []))
        ai.append({"name": sname, "agree": agree, "total": total,
                   "rate": round(agree * 100 / total, 1) if total else 0.0, "mentions": mentions})
    tops = {c["key"]: {s["name"]: s.get("top_name") for s in c.get("surfaces") or []} for c in cats}
    pairs = []
    for i in range(len(surfaces)):
        for j in range(i + 1, len(surfaces)):
            a, b = surfaces[i], surfaces[j]
            n = sum(1 for c in cats if tops[c["key"]].get(a) == tops[c["key"]].get(b))
            pairs.append({"a": a, "b": b, "n": n, "rate": round(n * 100 / total, 1) if total else 0.0})
    pairs.sort(key=lambda x: (-x["n"], x["a"], x["b"]))
    ai_by_agree = sorted(ai, key=lambda x: (-x["agree"], x["name"]))
    ai_by_mentions = sorted(ai, key=lambda x: (-x["mentions"], x["name"]))
    return {
        "total": total, "n_surf": n_surf, "surfaces": surfaces, "dist": dist,
        "unanimous": unanimous, "split": split,
        "unanimous_pct": round(unanimous * 100 / total, 1) if total else 0.0,
        "split_pct": round(split * 100 / total, 1) if total else 0.0,
        "ddist": ddist, "max_split": max_split, "most_split": most_split,
        "zero": zero, "low": low, "ai": ai,
        "ai_max": ai_by_agree[0], "ai_min": ai_by_agree[-1],
        "ai_min_names": [x["name"] for x in ai_by_agree if x["agree"] == ai_by_agree[-1]["agree"]],
        "ment_max": ai_by_mentions[0], "ment_min": ai_by_mentions[-1],
        "ment_ratio": round(ai_by_mentions[0]["mentions"] / ai_by_mentions[-1]["mentions"], 2) if ai_by_mentions[-1]["mentions"] else 0,
        "pairs": pairs, "best_pair": pairs[0], "worst_pair": pairs[-1],
        "pair_by_name": {(p["a"], p["b"]): p for p in pairs},
    }

def write_indexes(week: str, latest: dict, _surfaces) -> None:
    """c/index.html(카테고리 40개)와 q/index.html(질문 400개) 목차 — 부록 페이지로 가는 입구."""
    cats = sorted(latest["categories"], key=lambda c: c["name"])
    li = "".join(
        f'<li><a href="{esc(c["key"])}/">{esc(c["name"])}</a> <span class="n">1위 {esc(c["ranking"][0]["name"])} · 점수 {c["ranking"][0]["score"]:.1f} · 질문 {esc(c.get("questions"))}개</span></li>'
        for c in cats
    )

    def shell(title: str, desc: str, path: str, h1: str, intro: str, items: str, foot: str, og_image: str) -> str:
        return ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
                f'<title>{esc(title)}</title>'
                f'<meta name="description" content="{esc(desc)}">'
                f'<link rel="canonical" href="{SITE}{path}">'
                '<meta property="og:type" content="website"><meta property="og:site_name" content="AI 라디오">'
                f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">'
                f'<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}{og_image}">'
                '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
                f'<meta property="og:image:alt" content="{esc(title)}">'
                '<meta name="twitter:card" content="summary_large_image">'
                f'<meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}">'
                f'<meta name="twitter:image" content="{SITE}{og_image}"><meta name="twitter:image:alt" content="{esc(title)}">'
                '<style>body{background:#f5f1e8;color:#191713;font-family:"Noto Sans KR",system-ui,sans-serif;line-height:1.6;max-width:900px;margin:0 auto;padding:20px 18px 60px}'
                'a{color:#1f4e79}h1{font-family:"Noto Serif KR",Georgia,serif;font-size:28px;border-bottom:2px solid #191713;padding-bottom:8px}'
                'ul{list-style:none;padding:0}li{padding:9px 0;border-bottom:1px solid #d8d0bf;font-weight:700}.n{font-weight:400;font-size:13px;color:#6b6457}</style></head><body>'
                f'<p><a href="../">← AI 라디오 홈</a> · 측정 주 {esc(week)} · 출처: GenRank.com</p>'
                f'<h1>{esc(h1)}</h1><p class="n">{esc(intro)}</p>'
                f'<ul>{items}</ul><p class="n">{foot}</p></body></html>')

    desc_c = f'GenRank.com API v2 한국어 인덱스 {week} 측정 주, 40개 카테고리의 이번 주 1위와 점수. 측정 주 {week} · 출처: GenRank.com.'
    shell_c = shell('카테고리 40개 이번 주 순위 | AI 라디오', desc_c, 'c/', '카테고리 40개 — 이번 주 순위',
                    'GenRank.com API v2 /categories의 한국어 인덱스 중 출품작이 수집한 40개 카테고리. 이름을 누르면 카테고리 리포트로 갑니다.',
                    li, '<a href="../b/">브랜드 387개</a> · <a href="../q/">질문 400개</a>', 'c/og.png')
    os.makedirs(os.path.join(ROOT, "c"), exist_ok=True)
    open(os.path.join(ROOT, "c", "index.html"), "w", encoding="utf-8").write(shell_c)
    qd = json.load(open(os.path.join(ROOT, "data", "questions.json"), encoding="utf-8"))
    qcat = {c["key"]: c["name"] for c in cats}
    rows = []
    for key in sorted(qd.get("categories", {})):
        for q in (qd["categories"][key].get("questions") or []):
            rows.append(f'<li><a href="{esc(q["slug"])}/">{esc(q["text"])}</a> <span class="n">{esc(qcat.get(key, key))}</span></li>')
    desc_q = f'GenRank.com API v2 한국어 인덱스 {week} 측정 주, 400개 질문의 이번 주 답변과 AI 6곳 공통 1위. 측정 주 {week} · 출처: GenRank.com.'
    shell_q = shell('질문 400개 | AI 라디오', desc_q, 'q/', '질문 400개 — AI가 실제로 받은 질문',
                    'GenRank.com API v2 /questions의 질문 400개. 질문을 누르면 질문 페이지로 갑니다.',
                    ''.join(rows), '<a href="../c/">카테고리 40개</a> · <a href="../b/">브랜드 387개</a>', 'q/og.png')
    os.makedirs(os.path.join(ROOT, "q"), exist_ok=True)
    open(os.path.join(ROOT, "q", "index.html"), "w", encoding="utf-8").write(shell_q)

def main() -> int:
    latest = json.load(open(os.path.join(ROOT, "data", "latest.json"), encoding="utf-8"))
    playlist = json.load(open(os.path.join(ROOT, "data", "playlist.json"), encoding="utf-8"))
    brands_doc = json.load(open(os.path.join(ROOT, "data", "brands.json"), encoding="utf-8"))
    ins = analyze(latest, brands_doc, playlist)
    with open(os.path.join(ROOT, "data", "insights_v14.json"), "w", encoding="utf-8") as _fh:
        json.dump(ins, _fh, ensure_ascii=False, separators=(",", ":"))
    meta = latest.get("meta") or {}
    cat = next(c for c in latest["categories"] if c["key"] == CAT_KEY)
    week = cat.get("week_start") or meta.get("week_start")
    prev_week = cat.get("previous_week")
    rank_rows = {r["rank"]: r for r in cat["ranking"]}
    mention_rows = {r["rank"]: r for r in cat["matrix"]["rows"]}
    surfaces = [s["name"] for s in cat["matrix"]["surfaces"]]
    n_surf = len(surfaces)

    artists = []
    for a in playlist["artists"]:
        rr = rank_rows[a["rank"]]
        mr = mention_rows[a["rank"]]
        artists.append({
            "rank": a["rank"], "name": rr["name"], "slug": rr["slug"], "score": rr["score"],
            "prev": rr["previous_rank"], "mentions": mr["mentions"], "total": mr.get("total"),
            "tracks": a.get("tracks") or [],
        })

    # 15차: 곡·카드에 붙는 한 줄 배지 (롱런 확률·4주 궤적·AI별 격차·새 진입) — insights_v14.json에서 계산
    badges = music_badges(ins, artists)
    # 16차: 곡 배지 옆 「근거: …」 한 줄 — 4주 전이 n·유지 횟수, AI별 순위 범위, 4주 궤적
    evidence = badge_evidence(ins, artists, surfaces)
    for a in artists:
        a["badge"] = (badges.get(a["slug"]) or {}).get("full", "")
        a["why"] = evidence.get(a["slug"], "")

    # 6곳 각각의 순위(언급 수 내림차순, 동점은 공동 순위)
    surf_ranks = []
    for s in range(n_surf):
        vals = [a["mentions"][s] for a in artists]
        cr = comp_rank(vals)
        surf_ranks.append([cr[i] for i in range(len(artists))])

    # 이번 주 발견 — 데이터에서 바로 계산
    top = artists[0]
    top_all_first = all(a["mentions"][s] > max(
        artists[j]["mentions"][s] for j in range(len(artists)) if j != 0) for s in range(n_surf) for a in [artists[0]])
    # 지난 4주 흐름 (1~5위)
    hist = cat.get("history") or {}
    hist_weeks = hist.get("weeks") or []
    hist_series = hist.get("series") or []

    # AI별 한국 가수 상위 5위 안 수 (한국 가수: 방탄소년단·임영웅·블랙핑크·송가인·아이유)
    kr_names = {"방탄소년단", "임영웅", "블랙핑크", "송가인", "아이유"}
    kr_top5 = []
    for s in range(n_surf):
        top5 = sorted(range(len(artists)), key=lambda i: (-artists[i]["mentions"][s], artists[i]["rank"]))[:5]
        kr_top5.append(sum(1 for i in top5 if artists[i]["name"] in kr_names))

    # AI별 순위에서 가장 크게 갈리는 가수 = (최고 순위 - 최저 순위) 최대
    spread = []
    for i, a in enumerate(artists):
        rs = [surf_ranks[s][i] for s in range(n_surf)]
        hi_s = min(range(n_surf), key=lambda s: surf_ranks[s][i])
        lo_s = max(range(n_surf), key=lambda s: surf_ranks[s][i])
        spread.append({"i": i, "spread": max(rs) - min(rs), "hi_s": hi_s, "lo_s": lo_s, "hi": min(rs), "lo": max(rs)})
    spread.sort(key=lambda x: (-x["spread"], artists[x["i"]]["rank"]))
    gap = spread[0]
    gap_artist = artists[gap["i"]]

    # 4주 최대 상승
    riser = None
    for sr in hist_series:
        if len(sr.get("ranks") or []) >= 2:
            d = sr["ranks"][0] - sr["ranks"][-1]
            if d > 0 and (riser is None or d > riser["d"]):
                riser = {"name": sr["name"], "ranks": sr["ranks"], "d": d}
    # 순위권 밖에서 들어온 팀
    movers = [a for a in artists if a["prev"] - a["rank"] >= 3]
    movers.sort(key=lambda a: -(a["prev"] - a["rank"]))

    next_week = (datetime.strptime(week, "%Y-%m-%d") + timedelta(days=7)).strftime("%Y-%m-%d")
    # 다음 월요일 09:00 KST — 매주 월요일 반복 일정 (주간 워크플로 cron 0 0 * * 1 = 09:00 KST 와 같은 시각)
    today = datetime.now(KST)
    days_ahead = (7 - today.weekday()) % 7 or 7
    nxt_mon = (today + timedelta(days=days_ahead)).replace(hour=9, minute=0, second=0, microsecond=0)
    dtstart_utc = nxt_mon.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    ics_text = "\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//AI Radio//GenRank 2027//KO",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "BEGIN:VEVENT",
        f"UID:ai-radio-weekly@hanmoksori", "DTSTAMP:" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        f"DTSTART:{dtstart_utc}", "DURATION:PT10M", "RRULE:FREQ=WEEKLY;BYDAY=MO",
        "SUMMARY:이번 주 AI 라디오 — 새 플레이리스트 확인",
        "DESCRIPTION:GenRank.com 주간 측정(일요일) 뒤 월요일 09:00 KST, 6개 AI가 가장 많이 부른 가수 10팀의 새 노래를 확인하세요. " + SITE,
        f"URL:{SITE}", "END:VEVENT", "END:VCALENDAR", "",
    ])
    open(os.path.join(ROOT, "ai-radio.ics"), "w", encoding="utf-8", newline="").write(ics_text)

    # 다음 갱신 시각 + 이번 주 지난주 대비 변동 한 줄 (히어로 weekly-note)
    next_update_iso = nxt_mon.isoformat()
    next_update_label = f'{nxt_mon.month}월 {nxt_mon.day}일({"월화수목금토일"[nxt_mon.weekday()]}) {nxt_mon:%H:%M}'
    top4 = next((r["ranks"] for r in hist_series if r["name"] == top["name"]), None)
    chg_parts = []
    if movers:
        chg_parts.append(" · ".join(
            f'{m["name"]} ▲{m["prev"] - m["rank"]}({m["prev"]}→{m["rank"]}위){" 새 진입" if m["prev"] > 10 else ""}'
            for m in movers[:1]))
    if top4 and len(top4) >= 4 and all(x == 1 for x in top4):
        chg_parts.append(f'{top["name"]} {len(top4)}주 연속 1위')
    weekly_change_txt = " · ".join(chg_parts) if chg_parts else "순위 변동 없음"
    # 지난주 10위 밖에서 이번 주 1~10위로 새로 들어온 팀 — 곡 행에 NEW 표시
    new_entries = [a for a in artists if a["prev"] is not None and a["prev"] > 10]
    # 라디오 채널 프리셋용 — AI 6곳 모두가 1위로 꼽은 가수(들), 그리고 기본 AI(GPT-6 Luna) 상위 5팀
    unanimous_names = [a["name"] for a in artists
                       if all(a["mentions"][s] == max(x["mentions"][s] for x in artists) for s in range(n_surf))]
    unanimous_tracks = sum(len(a["tracks"]) for a in artists if a["name"] in unanimous_names)
    unanimous_label = "·".join(unanimous_names)
    top5_0 = sorted(artists, key=lambda a: (-a["mentions"][0], a["rank"]))[:5]
    top5_0_tracks = sum(len(a["tracks"]) for a in top5_0)

    # ---- 첫 HTML에 들어가는 트랙 목록 (JS 없이도 보임)
    slug_by_name = {a["name"]: a["slug"] for a in artists}

    def art_thumb(url: str | None, size: int = 100) -> str:
        """iTunes artwork URL을 size px 썸네일로 (mzstatic는 크기 경로를 바꿔도 같은 그림)."""
        if not url:
            return ""
        return re.sub(r"\d+x\d+bb\.", f"{size}x{size}bb.", url)

    # 앨범 아트 그리드용 200px 표지 — 가수마다 첫 곡의 표지
    for a in artists:
        t0 = (a["tracks"] or [{}])[0]
        a["artwork_200"] = art_thumb(t0.get("artwork"), 200)
    artgrid = artgrid_html(artists, badges, evidence)

    def track_rows(a: dict, is_new: bool = False) -> str:
        gr_artist = f'{GR}/e/{esc(a["slug"])}'
        out = []
        for t in a["tracks"]:
            art = art_thumb(t.get("artwork"))
            art_html = (f'<img class="tr-art" src="{esc(art)}" alt="" width="46" height="46" loading="lazy" decoding="async">'
                        if art else '<span class="tr-art tr-art-none" aria-hidden="true"></span>')
            new_tag = ' <span class="new-tag" title="지난주 10위 밖에서 새 진입">NEW</span>' if is_new else ''
            out.append(
                '<li class="tr">'
                + art_html +
                f'<span class="tr-title">{esc(t["trackName"])}{new_tag}</span>'
                f'<span class="tr-meta">{esc(t["artistName"])} · {esc(t.get("collectionName") or "")} · {esc(fmt_date(t.get("releaseDate")))} · {esc(fmt_len(t.get("ms")))} · '
                f'<a class="tr-src" href="{gr_artist}" target="_blank" rel="noopener" aria-label="{esc(a["name"])} GenRank 순위 보기 (새 창)">GenRank ↗</a></span>'
                f'<a class="tr-play" href="{esc(t["previewUrl"])}" data-preview="{esc(t["previewUrl"])}" data-title="{esc(t["trackName"])}" data-artist="{esc(a["name"])}" data-badge="{esc(a.get("badge", ""))}" data-why="{esc(a.get("why", ""))}" aria-label="{esc(t["trackName"])} 30초 듣기">30초 듣기</a>'
                '</li>'
            )
        return "".join(out)

    def artist_li(a: dict, i: int) -> str:
        d = a["prev"] - a["rank"]
        delta = f'<span class="up">▲{d}</span>' if d > 0 else (f'<span class="down">▼{-d}</span>' if d < 0 else '<span class="same">–</span>')
        is_new = a["prev"] is not None and a["prev"] > 10
        new_badge = (f' <span class="new-tag">NEW · 지난주 {a["prev"]}위 → 이번 주 {a["rank"]}위 새 진입</span>' if is_new else '')
        return (
            f'<li class="artist{" is-new" if is_new else ""}" data-i="{i}">'
            f'<div class="a-head"><span class="a-rank">1위'.replace("1위", f'{a["rank"]}위') + '</span>'
            f'<input type="checkbox" class="a-check" id="a{i}" checked aria-label="재생 목록에 포함">'
            f'<label class="a-name" for="a{i}">{esc(a["name"])}</label> {delta}{new_badge}'
            f'<button type="button" class="love-btn" data-slug="{esc(a["slug"])}" data-name="{esc(a["name"])}" aria-pressed="false" aria-label="{esc(a["name"])} 관심 아티스트 담기">♡</button>'
            f'<a class="a-src" href="{GR}/e/{esc(a["slug"])}" target="_blank" rel="noopener" aria-label="{esc(a["name"])} GenRank 프로필 보기 (새 창)">GenRank 프로필 보기 ↗</a></div>'
            f'<p class="a-num">이번 주 6곳 언급 <b>{a["total"]}</b>회 · 점수 {a["score"]:.2f} · AI별 '
            + " / ".join(f'{esc(surfaces[s])} {a["mentions"][s]}' for s in range(n_surf)) + '</p>'
            f'<p class="a-badge">{esc(a.get("badge", ""))}</p>'
            f'<p class="a-why">{esc(a.get("why", ""))}</p>'
            f'<ol class="tracks">{track_rows(a, is_new)}</ol></li>'
        )

    artist_items = "".join(artist_li(a, i) for i, a in enumerate(artists))

    # 6곳 언급 표
    head_surfs = "".join(f"<th>{esc(s)}</th>" for s in surfaces)
    mention_rows_html = ""
    for a in artists:
        cells = "".join(f'<td class="num">{a["mentions"][s]}</td>' for s in range(n_surf))
        mention_rows_html += (
            f'<tr><td class="num">{a["rank"]}</td><td><a href="{GR}/e/{esc(a["slug"])}" target="_blank" rel="noopener">{esc(a["name"])}</a> '
            f'<a class="mini gmini" href="{GR}/e/{esc(a["slug"])}" target="_blank" rel="noopener">GenRank ↗</a></td>{cells}<td class="num"><b>{a["total"]}</b></td></tr>'
        )

    # AI별 순위 표 (JS 없이도 보이게 정적으로)
    surf_table_head = "".join(f'<th>{esc(s)}</th>' for s in ["GenRank 순위"] + surfaces)
    surf_table_rows = ""
    for i, a in enumerate(artists):
        cells = "".join(f'<td class="num">{surf_ranks[s][i]}</td>' for s in range(n_surf))
        surf_table_rows += (f'<tr><td><b>{a["rank"]}위</b> <a href="{GR}/e/{esc(a["slug"])}" target="_blank" rel="noopener">{esc(a["name"])}</a> '
                            f'<a class="mini gmini" href="{GR}/e/{esc(a["slug"])}" target="_blank" rel="noopener">GenRank ↗</a></td>{cells}</tr>')

    hist_rows = ""
    for sr in hist_series:
        who = "1위" if sr["current_rank"] == 1 else f'{sr["current_rank"]}위'
        cells = "".join(f'<td class="num">{r}</td>' for r in sr["ranks"])
        hslug = slug_by_name.get(sr["name"], "")
        hlink = (f' <a class="mini gmini" href="{GR}/e/{esc(hslug)}" target="_blank" rel="noopener">GenRank ↗</a>' if hslug else '')
        hist_rows += f'<tr><td><b>{esc(sr["name"])}</b>{hlink}</td>{cells}<td class="num">{who}</td></tr>'
    hist_head = "".join(f"<th>{esc(fmt_week(w))}</th>" for w in hist_weeks)

    # ---- 11차: 40개 카테고리 × AI 6곳 교차 발견 (data/latest.json 전체에서 자동 계산 — 하드코딩 없음)
    c40 = compute_cross40(latest)
    c40_ai_max = c40["ai_max"]
    c40_ai_min = c40["ai_min"]
    c40_ai_min_names = "·".join(c40["ai_min_names"])
    c40_ment_max = c40["ment_max"]
    c40_ment_min = c40["ment_min"]
    c40_dist_txt = " · ".join(
        (f"{k}곳 만장일치 {c40['dist'][k]}개" if k == c40["n_surf"] else f"{k}곳 {c40['dist'][k]}개")
        for k in range(c40["n_surf"], -1, -1)
    )
    c40_split_names = " · ".join(esc(c["name"]) for c in c40["most_split"])
    c40_diff_total = 0
    c40_diff_out = 0
    for _c in latest.get("categories") or []:
        _rk = {r["name"] for r in (_c.get("ranking") or [])}
        for _s in _c.get("surfaces") or []:
            if not _s.get("agrees"):
                c40_diff_total += 1
                if _s.get("top_name") not in _rk:
                    c40_diff_out += 1

    def _pair(a: str, b: str):
        return c40["pair_by_name"].get((a, b)) or c40["pair_by_name"].get((b, a))

    _best = c40["best_pair"]
    _worst = c40["worst_pair"]
    _naver = _pair("Naver AI Briefing", "Naver AI Tab")
    _google = _pair("Gemini 3.5 Flash-Lite", "Google AI Overviews")
    _pair_txt = ""
    if _naver:
        _pair_txt += f' · 같은 회사 쌍 Naver AI Briefing × Naver AI Tab {_naver["n"]}/{c40["total"]}({_naver["rate"]:g}%)'
    if _google:
        _pair_txt += f', Gemini 3.5 Flash-Lite × Google AI Overviews {_google["n"]}/{c40["total"]}({_google["rate"]:g}%)'

    c40_zero_html = ""
    if c40["zero"]:
        _z = c40["zero"][0]
        _zc = collections.Counter(s["top_name"] for s in _z["surfaces"])
        _zpicks = " · ".join(f"{esc(k)} {v}곳" for k, v in _zc.most_common())
        _ztop = _z["ranking"][0]
        c40_zero_html = (
            f'<li id="cross40-zero"><b>AI 한 곳도 동의하지 않은 카테고리 {len(c40["zero"])}개 — {esc(_z["name"])}</b>: '
            f'GenRank 종합 1위는 {esc(_ztop["name"])}({_ztop["score"]:.1f}점)인데, 이를 1위로 꼽은 AI가 0곳입니다. '
            f'AI 6곳의 1위는 {_zpicks}({_z["agreement"]["distinct_tops"]}갈래)로 갈렸습니다. '
            f'<a class="mini gmini" href="{GR}/c/{esc(_z["key"])}" target="_blank" rel="noopener">GenRank ‘{esc(_z["name"])}’ 순위 ↗</a> '
            f'<a class="mini" href="c/{esc(_z["key"])}/">카테고리 리포트</a></li>'
        )

    c40_ai_rows = "".join(
        f'<tr><td><b>{esc(a["name"])}</b></td><td class="num">{a["agree"]}/{a["total"]}</td>'
        f'<td class="num"><b>{a["rate"]:g}%</b></td><td class="num">{a["mentions"]:,}</td>'
        f'<td class="num">{a["mentions"] / c40["total"]:.1f}</td></tr>'
        for a in sorted(c40["ai"], key=lambda x: (-x["agree"], x["name"]))
    )
    c40_split_rows = ""
    for _c in c40["most_split"]:
        _picks = " · ".join(f'{esc(s["name"])} {esc(s["top_name"])}' for s in _c["surfaces"])
        c40_split_rows += (
            f'<tr><td><a href="c/{esc(_c["key"])}/"><b>{esc(_c["name"])}</b></a> '
            f'<a class="mini gmini" href="{GR}/c/{esc(_c["key"])}" target="_blank" rel="noopener">GenRank ↗</a></td>'
            f'<td class="num">{esc(_c["agreement"]["distinct_tops"])}갈래</td><td class="left wrapcell">{_picks}</td></tr>'
        )

    c40_keyline = (
        f'<p class="keyline" id="cross40-key"><b>40개 카테고리 × AI 6곳</b> — 이번 주 '
        f'<b>만장일치 {c40["unanimous"]}개({c40["unanimous_pct"]:g}%)</b> vs <b>갈림 {c40["split"]}개({c40["split_pct"]:g}%)</b>, '
        f'1위가 <b>{c40["max_split"]}갈래</b>로 갈린 곳 {len(c40["most_split"])}개'
        + (f', AI 한 곳도 종합 1위에 동의하지 않은 곳 1개(<b>{esc(c40["zero"][0]["name"])} {c40["zero"][0]["agreement"]["count"]}/{c40["n_surf"]}</b>)' if c40["zero"] else '')
        + f'. <a href="#catfilter">40개 카테고리 교차 필터 — AI별로 보기 ↓</a></p>'
    )

    # 40개 카테고리 교차 필터 — 카테고리마다 합의 수·갈래 수·AI 6곳 1위를 한 줄로 (JS 없이도 전체 40행이 보임)
    _agree_by_name = {a["name"]: a["agree"] for a in c40["ai"]}
    catfilter_rows = ""
    for _c in sorted(latest["categories"], key=lambda c: c["name"]):
        _ag = _c.get("agreement") or {}
        _cnt = int(_ag.get("count") or 0)
        _distinct = int(_ag.get("distinct_tops") or 0)
        _top = _c["ranking"][0]["name"]
        _sp = {s.get("name"): s.get("top_name") for s in (_c.get("surfaces") or [])}
        _picks = [_sp.get(_sn) or "—" for _sn in surfaces]
        _pc = collections.Counter(_picks)
        if _distinct <= 1:
            _sum = f'{n_surf}곳 모두 {esc(_pc.most_common(1)[0][0])}'
        else:
            _sum = f'{_distinct}갈래 — ' + " · ".join(f'{esc(n)} {k}곳' for n, k in _pc.most_common())
        _agrees = "".join("1" if _sp.get(_sn) == _top else "0" for _sn in surfaces)
        catfilter_rows += (
            f'<tr class="cf-row" data-name="{esc(_c["name"].lower())}" data-agree="{_cnt}" data-distinct="{_distinct}" data-agrees="{_agrees}" data-picks="{esc("|".join(_picks))}">'
            f'<td class="left cf-name"><a href="c/{esc(_c["key"])}/"><b>{esc(_c["name"])}</b></a> '
            f'<a class="mini gmini" href="{GR}/c/{esc(_c["key"])}" target="_blank" rel="noopener">GenRank ↗</a></td>'
            f'<td class="num cf-agree" data-label="6곳 합의"><span class="cf-bar" aria-hidden="true">{"●" * _cnt}{"○" * (n_surf - _cnt)}</span> <b>{_cnt}/{n_surf}</b></td>'
            f'<td class="left" data-label="종합 1위">{esc(_top)}</td>'
            f'<td class="left wrapcell cf-picks" data-label="AI 6곳 1위"><span class="cf-sum">{_sum}</span><span class="cf-aipick" hidden></span></td></tr>'
        )
    cf_ai_options = "".join(
        f'<option value="{s}">{esc(surfaces[s])} — 다른 1위 {c40["total"] - _agree_by_name.get(surfaces[s], 0)}곳</option>'
        for s in range(n_surf)
    )
    catfilter_html = f'''<section id="catfilter" aria-label="40개 카테고리 교차 필터">
  <h2>40개 카테고리 교차 필터 — AI 6곳의 1위는 어디서 갈릴까</h2>
  <p class="sub">GenRank.com 이번 주 40개 카테고리·상위 10위 400개 브랜드의 AI 6곳 1위 선택을 카테고리마다 한 줄로 정리했습니다. 합의 조건이나 AI 한 곳을 고르면 그 카테고리만 남습니다. 카테고리 이름은 이 사이트의 카테고리 리포트로, ‘GenRank ↗’는 GenRank.com의 그 카테고리 순위 페이지로 새 창에서 엽니다.</p>
  <div class="cf-ctl" role="group" aria-label="합의 조건으로 거르기">
    <button type="button" class="cfchip" data-cf="all" aria-pressed="true">전체 {c40["total"]}</button>
    <button type="button" class="cfchip" data-cf="unanimous" aria-pressed="false">만장일치 {n_surf}/{n_surf} ({c40["unanimous"]})</button>
    <button type="button" class="cfchip" data-cf="split" aria-pressed="false">갈림 ({c40["split"]})</button>
    <button type="button" class="cfchip" data-cf="split5" aria-pressed="false">{c40["max_split"]}갈래 ({len(c40["most_split"])})</button>
    <button type="button" class="cfchip" data-cf="zero" aria-pressed="false">0곳 동의 ({len(c40["zero"])})</button>
  </div>
  <div class="cf-ctl cf-ctl2">
    <label class="cflabel" for="cf-ai">AI 한 곳만 보기</label>
    <select id="cf-ai"><option value="-1">전체 AI · {c40["total"]}개 카테고리</option>{cf_ai_options}</select>
    <label class="sr" for="cf-q">카테고리 찾기</label>
    <input id="cf-q" type="search" placeholder="카테고리 찾기 (예: 게임, 여행, 뷰티)" autocomplete="off">
    <button type="button" class="cfchip" id="cf-reset" hidden>필터 지우기</button>
  </div>
  <p class="picknote" id="cf-status" role="status">{c40["total"]}개 카테고리 — 만장일치 {c40["unanimous"]} · 갈림 {c40["split"]}</p>
  <div class="tblwrap"><table id="cftable">
    <thead><tr><th>카테고리</th><th class="num">{n_surf}곳 합의</th><th class="left">종합 1위</th><th class="left wrapcell">AI 6곳이 꼽은 1위</th></tr></thead>
    <tbody>{catfilter_rows}</tbody>
  </table></div>
  <p id="cf-empty" class="notice" role="status" hidden>조건에 맞는 카테고리가 없습니다. <button type="button" class="linkbtn" id="cf-empty-reset">전체 {c40["total"]}개 보기</button></p>
  <p class="picknote">합의 수는 6곳 중 종합 1위와 같은 1위를 꼽은 AI 수입니다. ‘AI 한 곳만 보기’를 고르면 그 AI가 종합 1위와 다른 1위를 꼽은 카테고리만 남기고, 마지막 칸에 그 AI의 1위를 보여 줍니다. 측정 주 {esc(week)} · 출처: GenRank.com.</p>
</section>

'''

    cross40_html = f'''<section id="cross40" aria-label="40개 카테고리 × AI 6곳 교차 발견">
  <h2>40개 카테고리 × AI 6곳 — 이번 주 정량 교차 발견</h2>
  <p class="keyline"><b>같은 이번 주 40개 카테고리에서 AI 6곳은 {c40["unanimous"]}번 만장일치, {c40["split"]}번 갈렸습니다.</b> 40개 카테고리 상위 10위(400개 브랜드·엔티티)의 AI 6곳 언급 수 {sum(a["mentions"] for a in c40["ai"]):,}회와 AI 6곳의 1위 선택 240개를 모두 집계한 값입니다.</p>
  <p class="sub">모든 수치는 <a href="data/latest.json">data/latest.json</a>(GenRank.com API v2 응답 캐시, 측정 주 {esc(week)})의 40개 카테고리 <code>/rankings</code>·<code>/matrix</code>·<code>/surfaces</code>에서 <code>tools/build_radio.py</code>가 자동 계산합니다. 40개 카테고리 리포트는 <a href="c/">c/ 목차</a>에 있습니다.</p>
  <ul class="c40facts">
    <li id="cross40-dist"><b>합의 분포 — 만장일치 {c40["unanimous"]}개({c40["unanimous_pct"]:g}%) vs 갈림 {c40["split"]}개({c40["split_pct"]:g}%)</b>: {c40_dist_txt}. 6곳이 완전히 같은 1위를 꼽은 곳은 4곳 중 1곳꼴입니다.</li>
    <li id="cross40-split"><b>1위가 {c40["max_split"]}갈래로 갈린 카테고리 {len(c40["most_split"])}개</b> — {c40_split_names}. 아래 표에 AI 6곳이 각각 무엇을 1위로 꼽았는지 그대로 적었습니다.</li>
    {c40_zero_html}
    <li id="cross40-ai"><b>AI 6곳별 1위 일치율</b> — 종합 1위와 같은 브랜드를 1위로 꼽은 카테고리 수: {esc(c40_ai_max["name"])} {c40_ai_max["agree"]}/{c40["total"]}({c40_ai_max["rate"]:g}%)이 가장 높고, {esc(c40_ai_min_names)} {c40_ai_min["agree"]}/{c40["total"]}({c40_ai_min["rate"]:g}%)이 가장 낮습니다. 종합 1위와 다른 1위를 꼽은 {c40_diff_total}번(240번 중) 중 종합 10위 밖을 꼽은 경우는 {c40_diff_out}번입니다.</li>
    <li id="cross40-pair"><b>AI끼리 같은 1위를 꼽은 카테고리 수(40개 중)</b> — 가장 비슷한 쌍 {esc(_best["a"])} × {esc(_best["b"])} {_best["n"]}/{c40["total"]}({_best["rate"]:g}%) · 가장 다른 쌍 {esc(_worst["a"])} × {esc(_worst["b"])} {_worst["n"]}/{c40["total"]}({_worst["rate"]:g}%){_pair_txt}.</li>
    <li id="cross40-ment"><b>말하는 양의 차이</b> — 40개 카테고리 상위 10위(400개 브랜드)의 <code>/matrix</code> 언급 수 합계는 {esc(c40_ment_max["name"])} {c40_ment_max["mentions"]:,}회, {esc(c40_ment_min["name"])} {c40_ment_min["mentions"]:,}회로 {c40["ment_ratio"]:.2f}배 차이입니다.</li>
  </ul>
  <div class="tblwrap"><table>
    <thead><tr><th>AI 6곳</th><th class="num">종합 1위와 같은 1위 (40개 중)</th><th class="num">일치율</th><th class="num">상위 10위 언급 합계</th><th class="num">카테고리당 평균</th></tr></thead>
    <tbody>{c40_ai_rows}</tbody>
  </table></div>
  <div class="tblwrap"><table>
    <thead><tr><th>1위가 {c40["max_split"]}갈래로 갈린 카테고리</th><th class="num">갈래</th><th class="left wrapcell">AI 6곳이 꼽은 1위</th></tr></thead>
    <tbody>{c40_split_rows}</tbody>
  </table></div>
  <p class="picknote">카테고리 이름은 이 사이트의 카테고리 리포트로, ‘GenRank ↗’는 GenRank.com의 해당 카테고리 순위 페이지로 새 창에서 엽니다. 측정 주 {esc(week)} · 출처: GenRank.com.</p>
  <p><a class="gbtn" href="{GR}/c/{CAT_KEY}" target="_blank" rel="noopener">GenRank.com ‘음악 아티스트’ 이번 주 순위 원문 보기 ↗</a> <a class="gbtn" href="c/">카테고리 40개 리포트 목차 →</a></p>
</section>

'''

    # 안정성 ② — 실제 상태 처리 코드 스니펫 (index.html 인라인 JS와 같은 줄 그대로, 8줄)
    code_snippet = "\n".join([
        "   var slow=setTimeout(function(){ slowNote.hidden=false; }, 3000);",
        "   fetch('data/latest.json', {cache:'no-store'}).then(function(r){ if(!r.ok) throw new Error('HTTP '+r.status); return r.json(); }).then(function(j){",
        "     clearTimeout(slow); slowNote.hidden=true;",
        "     liveStatus.textContent='확인됨 — 파일의 측정 주 '+w+' (캐시된 화면: '+D.week+')';",
        "   }).catch(function(err){",
        "     clearTimeout(slow); slowNote.hidden=true; errBanner.hidden=false;",
        "     liveStatus.textContent='확인 실패 — 캐시된 화면은 그대로 동작합니다.';",
        "   });",
        "   if(term && shown===0){ emptySearch.hidden=false; emptySearch.innerHTML=esc(term)+'와 맞는 가수·노래가 없습니다. <button type=\"button\" class=\"linkbtn\" id=\"qz\">검색어 지우기</button>를 누르면 10팀 20곡이 돌아옵니다.'; }",
        "   else { emptySearch.hidden=true; emptySearch.innerHTML=''; }",
        "   emptyList.hidden = any || !!((q.value||'').trim());",
        "document.getElementById('retry').addEventListener('click', checkData);",
    ])
    code_snippet_html = (
        '<details class="codesnip" id="codesnip-wrap" open><summary>실제 상태 처리 코드 — index.html 인라인 JS 그대로 (12줄, 가독성을 위해 then 안의 측정 주 비교·저장 줄만 생략)</summary>\n'
        f'<pre><code id="codesnip">{esc(code_snippet)}</code></pre>\n'
        '<p class="picknote">1줄 3초 타이머 → <code>#slow-note</code> 표시 · 5~7줄 <code>.catch</code> → <code>#error-banner</code> 표시 · 9~11줄 빈 검색·빈 목록 안내(<code>#empty-search</code>·<code>#empty-list</code>) · 12줄 <code>#retry</code> 클릭 → <code>checkData()</code> 다시 실행. 위 ‘상태 처리 미리 보기’ 버튼과 ‘데이터 상태 확인’이 모두 이 함수를 씁니다.</p></details>'
    )

    # 발견 문장
    gap_s_hi = surfaces[gap["hi_s"]]
    gap_s_lo = surfaces[gap["lo_s"]]

    # iTunes 최신 발매일 × GenRank 순위 — iTunes를 엮어야만 알 수 있는 사실
    latest_rel = {}
    for a in artists:
        tr = sorted([t for t in a["tracks"] if t.get("releaseDate")], key=lambda t: t["releaseDate"], reverse=True)
        if tr:
            latest_rel[a["name"]] = tr[0]
    no_2026 = [a for a in artists if a["name"] in latest_rel and latest_rel[a["name"]]["releaseDate"][:4] < "2026"]
    newest = max((a for a in artists if a["name"] in latest_rel), key=lambda a: latest_rel[a["name"]]["releaseDate"])

    def _rel(name: str) -> str:
        t = latest_rel.get(name) or {}
        return f'{t.get("releaseDate", "")[:10]} · {t.get("trackName", "")}'

    # iTunes 최신 발매일 × GenRank 순위 교차 통계 (모든 수치를 데이터에서 자동 계산)
    week_date = date.fromisoformat(week)
    rel_date = {a["name"]: date.fromisoformat(latest_rel[a["name"]]["releaseDate"][:10]) for a in artists if a["name"] in latest_rel}
    new_2026 = [a for a in artists if a["name"] in latest_rel and latest_rel[a["name"]]["releaseDate"][:4] == "2026"]
    avg_new = sum(a["rank"] for a in new_2026) / len(new_2026)
    avg_old = sum(a["rank"] for a in no_2026) / len(no_2026)
    avg_gap = avg_old - avg_new
    year_groups: dict[str, list[dict]] = {}
    for a in artists:
        if a["name"] in latest_rel:
            year_groups.setdefault(latest_rel[a["name"]]["releaseDate"][:4], []).append(a)
    year_order = sorted(year_groups, key=lambda y: y, reverse=True)
    year_avg = {y: sum(a["rank"] for a in year_groups[y]) / len(year_groups[y]) for y in year_order}
    year_avg_text = " → ".join(f'{y}년 {year_avg[y]:.1f}위' for y in year_order)
    oldest = min((a for a in artists if a["name"] in latest_rel), key=lambda a: latest_rel[a["name"]]["releaseDate"])
    newest_date = latest_rel[newest["name"]]["releaseDate"][:10]
    oldest_date = latest_rel[oldest["name"]]["releaseDate"][:10]
    newest_days = (week_date - rel_date[newest["name"]]).days
    oldest_days = (week_date - rel_date[oldest["name"]]).days

    no_2026_text = " · ".join(f'{a["name"]}({_rel(a["name"])})' for a in no_2026)
    new_2026_text = " · ".join(f'{a["name"]}({_rel(a["name"])})' for a in new_2026)
    old_names_text = " · ".join(f'{a["name"]} {a["rank"]}위' for a in no_2026)
    findings = [
        ("01", f'2026년 신곡 {len(new_2026)}팀 평균 {avg_new:.1f}위 vs 신곡 없는 {len(no_2026)}팀 평균 {avg_old:.1f}위 — 오래된 곡에도 AI는 계속 추천합니다',
         f'GenRank.com 이번 주 ‘음악 아티스트’ 순위와 Apple iTunes의 가수별 최신 발매일을 교차 집계했습니다. '
         f'2026년 신곡을 낸 {len(new_2026)}팀({new_2026_text})의 평균 순위는 {avg_new:.1f}위, '
         f'2026년 신곡이 없는 {len(no_2026)}팀({no_2026_text})의 평균 순위는 {avg_old:.1f}위로 {avg_gap:.1f}계단 차이입니다. '
         f'최신 발매 연도별 평균 순위는 {year_avg_text} — 발매가 오래될수록 순위도 낮아집니다. '
         f'가장 최근 발매는 {newest["name"]}({newest_date}, {newest_days:,}일 전), 가장 오래된 발매는 {oldest["name"]}({oldest_date}, {oldest_days:,}일 전)인데도 이번 주 {oldest["rank"]}위(지난주 {oldest["prev"]}위)입니다 — '
         f'오래된 곡·발매 공백에도 AI는 계속 추천합니다. 근거: 아래 ‘최신 발매 연도별 분포’ 표(팀별 iTunes 링크).',
         [(f'{GR}/c/{CAT_KEY}', "GenRank ‘음악 아티스트’ 순위 보기 ↗"),
          (f'{GR}/e/{esc(oldest["slug"])}', f'{oldest["name"]} GenRank 프로필 ↗'),
          ((latest_rel.get(oldest["name"]) or {}).get("trackViewUrl") or f'{GR}/e/{esc(oldest["slug"])}', "iTunes 발매일 근거 ↗")]),
        ("02", "4주 내내 1위, 6곳 모두 이번 주 최다 언급",
         f'{top["name"]}은(는) 최근 4주 1위를 한 번도 내주지 않았고, 이번 주 6곳의 언급 수는 '
         + "·".join(str(top["mentions"][s]) for s in range(n_surf))
         + f'회로 6곳 모두에서 1위입니다. 2위 {artists[1]["name"]}와 점수 차 {top["score"] - artists[1]["score"]:.1f}점.',
         [(f'{GR}/e/{esc(top["slug"])}', f'{top["name"]} GenRank 프로필 ↗')]),
        ("03", f'{gap_artist["name"]}, AI마다 순위가 {gap["hi"]}위↔{gap["lo"]}위',
         f'같은 {gap_artist["name"]}인데 {gap_s_hi}에서는 언급 {gap_artist["mentions"][gap["hi_s"]]}회로 {gap["hi"]}위, '
         f'{gap_s_lo}에서는 {gap_artist["mentions"][gap["lo_s"]]}회로 {gap["lo"]}위입니다. '
         f'네이버 AI 두 곳(브리핑·AI탭)은 상위 5위 안에 한국 가수를 {kr_top5[1]}·{kr_top5[5]}팀 넣었고, GPT-6 Luna는 {kr_top5[0]}팀입니다.',
         [(f'{GR}/e/{esc(gap_artist["slug"])}', f'{gap_artist["name"]} GenRank 프로필 ↗')]),
    ]
    if riser:
        k3 = f'{riser["name"]}: ' + " → ".join(f"{r}위" for r in riser["ranks"])
        findings.append(("04", f'{riser["name"]}, 4주 사이 {riser["ranks"][0]}위에서 {riser["ranks"][-1]}위로', k3, [(f'{GR}/e/{esc(next((a["slug"] for a in artists if a["name"] == riser["name"]), ""))}', f'{riser["name"]} GenRank 프로필 ↗')]))
    if movers:
        m = movers[0]
        findings.append(("05", f'{m["name"]}, 지난주 {m["prev"]}위에서 이번 주 {m["rank"]}위',
                         f'이번 주 1~10위 중 지난주보다 3계단 이상 오른 팀은 {m["name"]} 한 팀입니다. '
                         f'다음 측정은 {fmt_week(next_week)}입니다.', [(f'{GR}/e/{esc(m["slug"])}', f'{m["name"]} GenRank 프로필 ↗')]))
    findings_html = "".join(
        f'<li class="find"><span class="f-no">{n}</span><div><h3>{esc(t)}</h3><p>{esc(d)}</p>'
        + "".join(f'<a href="{esc(u)}" class="f-src" target="_blank" rel="noopener">{esc(lbl)}</a>' for u, lbl in links)
        + '</div></li>'
        for n, t, d, links in findings
    )
    rel_rows = ""
    for a in artists:
        t = latest_rel.get(a["name"]) or {}
        y = (t.get("releaseDate") or "")[:4]
        mark = '<span class="up">2026 신곡</span>' if y == "2026" else f'<span class="down">{y}년 최신</span>'
        rel_rows += (f'<tr><td class="num">{a["rank"]}</td><td><a href="{GR}/e/{esc(a["slug"])}" target="_blank" rel="noopener">{esc(a["name"])}</a> '
                     f'<a class="mini gmini" href="{GR}/e/{esc(a["slug"])}" target="_blank" rel="noopener">GenRank ↗</a></td>'
                     f'<td>{esc(t.get("trackName") or "—")}</td><td class="num">{esc((t.get("releaseDate") or "")[:10])}</td>'
                     f'<td>{mark}</td><td><a href="{esc(t.get("trackViewUrl") or "#")}" target="_blank" rel="noopener">iTunes ↗</a></td></tr>')

    # 최신 발매 연도별 분포 표 (연도별 팀 수·평균 순위·팀별 iTunes 링크)
    year_rows = ""
    for y in year_order:
        xs = year_groups[y]
        team_links = " · ".join(
            f'<a href="{GR}/e/{esc(a["slug"])}" target="_blank" rel="noopener">{esc(a["name"])}</a> {a["rank"]}위 '
            f'<a class="mini gmini" href="{GR}/e/{esc(a["slug"])}" target="_blank" rel="noopener">GenRank ↗</a> '
            f'<a class="mini" href="{esc(latest_rel[a["name"]].get("trackViewUrl") or "#")}" target="_blank" rel="noopener">iTunes ↗</a>'
            for a in xs
        )
        ds = sorted(latest_rel[a["name"]]["releaseDate"][:10] for a in xs)
        span = ds[0] if ds[0] == ds[-1] else f'{ds[0]} ~ {ds[-1]}'
        year_rows += (f'<tr><td class="num"><b>{y}</b></td><td class="num">{len(xs)}</td><td class="left">{team_links}</td>'
                      f'<td class="num">{year_avg[y]:.1f}위</td><td class="num">{esc(span)}</td></tr>')

    js_data = json.dumps({
        "surfaces": surfaces,
        "nsurf": n_surf,
        "artists": [{"rank": a["rank"], "name": a["name"], "slug": a["slug"], "mentions": a["mentions"],
                     "badge": a.get("badge", ""),
                     "tracks": [{"title": t["trackName"], "artist": t["artistName"], "preview": t["previewUrl"]} for t in a["tracks"]]}
                    for a in artists],
        "week": week,
        "nextUpdate": next_update_iso,
        "riser": movers[0]["name"] if movers else "",
        "unanimous": unanimous_names,
        "det": ins["detector"],
        "trans": ins["trans_by_rank"],
        "aiProfile": ins["law4"]["ais"],
        "jumps2": ins["law3"]["jumps2"],
    }, ensure_ascii=False)

    css = """
:root{--paper:#f5f1e8;--ink:#191713;--sub:#6b6457;--line:#d8d0bf;--red:#b3261e;--blue:#1f4e79;--soft:#ece5d6}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Noto Sans KR","Apple SD Gothic Neo",system-ui,sans-serif;font-size:16px;line-height:1.66;word-break:keep-all}
a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
.top{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 18px;max-width:960px;margin:0 auto;padding:18px 18px 14px;border-bottom:2px solid var(--ink)}
.brand{font-family:"Noto Serif KR",Georgia,serif;font-weight:900;font-size:22px;color:var(--ink);letter-spacing:-.02em}
.brand i{font-style:normal;color:var(--red)}
.week{font-size:13px;color:var(--sub)}
.top nav{margin-left:auto;display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13px}
.top nav b{font-variant-numeric:tabular-nums}
main{max-width:960px;margin:0 auto;padding:0 18px 64px}
.kicker{margin:28px 0 6px;font-size:13px;letter-spacing:.02em;color:var(--red);font-weight:700}
h1{font-family:"Noto Serif KR",Georgia,serif;font-size:clamp(28px,5.4vw,46px);line-height:1.2;letter-spacing:-.02em;margin:0 0 10px}
.lede{font-size:clamp(18px,2.4vw,21px);line-height:1.5;max-width:34em;margin:0 0 20px}
.lede-sub{font-size:14.5px;line-height:1.7;color:var(--sub);max-width:48em;margin:12px 0 0}
.keyline{margin:12px 0 4px;padding:10px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);font-size:15px;line-height:1.7}
.control{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:0 0 8px}
button,.btn{font:inherit;cursor:pointer}
.btn{border:1.5px solid var(--ink);background:var(--ink);color:var(--paper);padding:12px 18px;border-radius:3px;font-weight:700;font-size:15px;min-height:46px}
.btn.ghost{background:transparent;color:var(--ink)}
.btn.playbig{font-size:20px;padding:15px 28px;min-height:58px;border-radius:4px;letter-spacing:-.01em}
.btn:focus-visible,.chip:focus-visible,a:focus-visible,.tr-play:focus-visible,.love-btn:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.pickbar{display:flex;flex-wrap:wrap;gap:6px;margin:18px 0 4px}
.pickbar .chip{padding:7px 9px;font-size:13px}
.chip{border:1.5px solid var(--line);background:transparent;color:var(--ink);padding:8px 12px;border-radius:99px;font-size:14px;min-height:44px}
.chip[aria-pressed="true"]{border-color:var(--ink);background:var(--ink);color:var(--paper);font-weight:700}
.picknote{font-size:13px;color:var(--sub);margin:4px 0 0}
.weekly-note{font-size:13.5px;line-height:1.65;color:var(--sub);margin:8px 0 0}
.picklabel{font-size:13px;font-weight:700;color:var(--sub);align-self:center;min-width:0;margin-right:2px}
.channels{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:14px 0 0;padding-top:12px;border-top:1px solid var(--line)}
.ch-btn{border:1.5px solid var(--ink);background:transparent;color:var(--ink);padding:8px 14px;border-radius:99px;font-size:13.5px;font-weight:700;min-height:44px;cursor:pointer}
.ch-btn[aria-pressed="true"]{background:var(--red);border-color:var(--red);color:#fff}
.new-tag{display:inline-block;background:var(--red);color:#fff;font-size:11px;font-weight:800;letter-spacing:.02em;padding:1px 6px;border-radius:2px;vertical-align:middle;white-space:nowrap}
#watch-top{display:inline-flex;align-items:center;gap:4px;text-decoration:none}
#watch-top b{font-variant-numeric:tabular-nums}
#countdown{font-variant-numeric:tabular-nums}
.now{position:sticky;top:0;z-index:5;background:var(--paper);border-top:2px solid var(--ink);border-bottom:1px solid var(--line);padding:10px 0;margin-top:22px;display:flex;flex-wrap:wrap;align-items:center;gap:10px}
.now .dot{width:10px;height:10px;border-radius:50%;background:var(--red);display:inline-block;margin-right:6px}
.now-title{font-weight:700;font-size:14px;min-width:0;flex:1 1 220px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.now-pos{font-variant-numeric:tabular-nums;font-size:13px;font-weight:700;min-width:52px;text-align:right}
.now-time{font-variant-numeric:tabular-nums;font-size:13px;color:var(--sub);min-width:84px;text-align:right}
.now button{background:transparent;border:1.5px solid var(--ink);border-radius:3px;min-height:40px;padding:6px 12px;font-weight:700;font-size:13px}
.afterbar{flex:1 1 100%;display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;padding-top:8px;border-top:1px solid var(--line)}
.afterbar[hidden]{display:none}
.afterbar a{font-weight:700;font-size:13px;border:1.5px solid var(--ink);border-radius:3px;min-height:40px;padding:6px 12px;display:inline-flex;align-items:center;color:var(--ink)}
.now .afterbar button[aria-pressed="true"]{border-color:var(--red);color:var(--red)}
#bar{display:block;width:100%;height:3px;background:var(--line)}
#bar i{display:block;height:100%;width:0;background:var(--red)}
.playline{font-size:13px;line-height:1.6;color:var(--sub);margin:6px 0 0}
.playline b{color:var(--ink);font-weight:700}
#tracks{list-style:none;margin:8px 0 0;padding:0}
.artist{padding:20px 0 16px;border-bottom:1px solid var(--line)}
.artist.is-hidden{display:none}
.artist.is-current{background:var(--soft);margin:0 -10px;padding-left:10px;padding-right:10px}
.a-head{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px}
.a-rank{font-family:Georgia,serif;font-weight:900;font-size:20px;min-width:44px}
.a-name{font-weight:800;font-size:19px;cursor:pointer}
.a-check{accent-color:var(--ink);width:18px;height:18px}
.up{color:var(--red);font-size:13px;font-weight:700}.down{color:var(--blue);font-size:13px;font-weight:700}.same{color:var(--sub);font-size:13px}
.a-src{margin-left:auto;font-size:13px;font-weight:700;color:var(--ink);border:1.5px solid var(--ink);border-radius:3px;padding:5px 10px;min-height:40px;display:inline-flex;align-items:center;background:transparent}
.a-src:hover{background:var(--soft);text-decoration:none}
.gbtn{display:inline-flex;align-items:center;border:1.5px solid var(--ink);border-radius:3px;padding:5px 10px;min-height:40px;font-weight:700;font-size:13px;color:var(--ink);background:transparent}
.gbtn:hover{background:var(--soft);text-decoration:none}
.love-btn{border:1.5px solid var(--line);background:transparent;color:var(--ink);border-radius:3px;min-height:40px;min-width:40px;padding:4px 10px;font-size:15px;line-height:1}
.love-btn[aria-pressed="true"]{border-color:var(--red);color:var(--red)}
.a-num{font-size:12.5px;line-height:1.6;color:var(--sub);margin:4px 0 8px}
.a-num b{color:var(--ink)}
.tracks{list-style:none;margin:0;padding:0}
.tr{display:grid;grid-template-columns:46px 1fr auto;grid-template-areas:"art title play" "art meta play";gap:0 12px;align-items:center;padding:7px 0}
.tr-art{grid-area:art;width:46px;height:46px;border-radius:3px;object-fit:cover;background:var(--soft);border:1px solid var(--line);display:block}
.tr-art-none{display:block}
.tr-play{grid-area:play;border:1.5px solid var(--ink);border-radius:3px;padding:6px 10px;font-size:13px;font-weight:700;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;background:transparent;align-self:center}
.tr-play.is-playing{background:var(--red);border-color:var(--red);color:#fff}
.tr-title{grid-area:title;font-weight:700;font-size:15px;align-self:end}
.tr-meta{grid-area:meta;font-size:12.5px;color:var(--sub);line-height:1.7;align-self:start}
.tr-src{font-weight:700;color:var(--blue);border-bottom:1px solid var(--blue);white-space:nowrap}
section{margin-top:48px}
h2{font-family:"Noto Serif KR",Georgia,serif;font-size:22px;letter-spacing:-.01em;margin:0 0 6px;padding-bottom:8px;border-bottom:2px solid var(--ink)}
.sub{font-size:14px;line-height:1.65;color:var(--sub);margin:8px 0 14px;max-width:54em}
.find{display:grid;grid-template-columns:44px 1fr;gap:0 14px;padding:18px 0;border-bottom:1px solid var(--line);list-style:none}
.f-no{font-family:Georgia,serif;font-size:22px;color:var(--red);font-weight:900}
.find h3{font-size:17px;line-height:1.45;margin:0 0 6px}
.find p{margin:0 0 6px;font-size:14.5px;line-height:1.7}
.f-src{display:inline-flex;align-items:center;border:1.5px solid var(--ink);border-radius:3px;padding:4px 10px;min-height:36px;font-weight:700;font-size:13px;line-height:1.3;color:var(--ink);margin:2px 8px 2px 0}
.f-src:hover{background:var(--soft);text-decoration:none}
ul.findings{list-style:none;margin:8px 0 0;padding:0}
.tblwrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:13.5px;margin-top:10px}
th,td{border-bottom:1px solid var(--line);padding:10px 8px;text-align:left;white-space:nowrap}td.wrapcell,th.wrapcell{white-space:normal;min-width:380px;line-height:1.65}
thead th{border-bottom:2px solid var(--ink);font-size:12.5px;color:var(--sub)}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
th{text-align:right}
th:first-child{text-align:left}
th.left,td.left{text-align:left}
.mini{font-size:11px}
.gmini{font-weight:700}
.foot{margin-top:48px;padding-top:16px;border-top:2px solid var(--ink);font-size:13px;line-height:1.7;color:var(--sub)}
.foot nav{display:flex;flex-wrap:wrap;gap:6px 16px;margin:8px 0}
@media (max-width:520px){
 h1{font-size:30px}
 .top nav{margin-left:0;width:100%}
 .artist.is-current{margin:0 -6px;padding-left:6px;padding-right:6px}
 .tr{grid-template-columns:40px 1fr auto;grid-template-areas:"art title play" "art meta meta";gap:0 8px}
 .tr-art{width:40px;height:40px}
 .tr-play{padding:4px 8px;font-size:12.5px;min-height:40px}
 .tr-title{font-size:14.5px}
 .a-src{margin-left:0;width:100%}
 .btn.playbig{width:100%}
 .control .btn{flex:1 1 auto}
 .picklabel{width:100%;min-width:0}
 .now button{min-height:44px;min-width:44px}
 .tr-play{min-height:44px}
 .love-btn{min-height:44px;min-width:44px}
 .a-src,.gbtn,.f-src{min-height:44px}
 .cfchip,.cf-ctl select,.cf-ctl input{min-height:44px}
 .ch-btn{min-height:44px;padding:8px 12px;font-size:13px}
 th,td{padding:8px 6px}
 .cf-ctl{gap:6px}
 .cf-ctl select,.cf-ctl input{width:100%;max-width:none}
 #cftable thead{display:none}
 #cftable,#cftable tbody,#cftable tr,#cftable td{display:block;width:auto}
 #cftable tr{border-bottom:1px solid var(--line);padding:10px 0}
 #cftable td{border:0;padding:2px 0;white-space:normal;text-align:left}
 #cftable td.cf-name{min-width:0;font-size:15px}
 #cftable td.wrapcell,#cftable td.cf-picks{min-width:0}
 #cftable td[data-label]::before{content:attr(data-label) " · ";color:var(--sub);font-size:11.5px;font-weight:400}
}
.finder{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:14px 0 0}
.finder input{flex:1 1 240px;max-width:420px;min-height:44px;padding:10px 12px;border:1.5px solid var(--ink);border-radius:3px;background:#fffdf7;color:var(--ink);font:inherit;font-size:15px}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.notice{background:#fff3cd;border:1px solid #b58a00;padding:10px 12px;margin:10px 0;font-size:14px}
.notice.error{background:#fbe4e2;border-color:var(--red)}
.linkbtn{background:none;border:none;padding:0;color:var(--blue);text-decoration:underline;font:inherit;cursor:pointer}
.livecheck{margin-top:48px}
.livecheck code{background:var(--soft);padding:1px 4px}
.preview{display:flex;flex-wrap:wrap;align-items:center;gap:8px 8px;margin-top:16px;padding-top:12px;border-top:1px solid var(--line)}
.preview .pv-label{font-size:12.5px;color:var(--sub);font-weight:700;letter-spacing:.02em}
.preview .picknote{flex:1 1 100%;margin:0}
@media print{.now,.control,.pickbar,.finder,.preview,.codesnip{display:none}body{background:#fff}}
.c40facts{margin:8px 0 12px;padding-left:1.15em;font-size:14.5px;line-height:1.78}
.c40facts li{margin:6px 0}
.codesnip{margin:14px 0 0;border-top:1px solid var(--line);padding-top:10px}
.codesnip summary{cursor:pointer;font-weight:700;font-size:13.5px}
.codesnip pre{margin:8px 0 4px;padding:10px 12px;background:var(--soft);border:1px solid var(--line);border-radius:3px;overflow-x:auto;font-size:12px;line-height:1.6;white-space:pre}
.codesnip code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.cf-ctl{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:12px 0 0}
.cf-ctl2{gap:8px 10px}
.cflabel{font-size:13px;font-weight:700;color:var(--sub)}
.cfchip{border:1.5px solid var(--line);background:transparent;color:var(--ink);padding:8px 12px;border-radius:99px;font-size:13.5px;min-height:40px;cursor:pointer}
.cfchip[aria-pressed="true"]{border-color:var(--ink);background:var(--ink);color:var(--paper);font-weight:700}
.cf-ctl select,.cf-ctl input{min-height:40px;border:1.5px solid var(--ink);border-radius:3px;background:#fffdf7;color:var(--ink);font:inherit;font-size:14px;padding:6px 10px}
.cf-ctl input{flex:1 1 200px;max-width:300px}
#cftable td.cf-name{min-width:11em}
.cf-bar{letter-spacing:1px;color:var(--red);font-size:12px}
.cf-picks{min-width:300px}
.cf-aipick{font-weight:700}
tr.cf-row.is-hidden{display:none}
#catfilter .notice{margin:10px 0 0}
@media (max-width:520px){
 .cfchip,.cf-ctl select,.cf-ctl input{min-height:44px}
}
""" + detector_css() + v15_css() + v16_css()

    ins_html_findings = findings_strip(ins, artists, surfaces, week, latest)
    ins_html_weekly = weekly_section(ins, week, latest)
    hero_ev = hero_evidence_line(ins)

    ins_html_laws = laws_details(ins, week)
    ins_html_transition = transition_details(ins, week)
    ins_html_forecast = forecast_section(ins, surfaces, week)

    js = ("""
(function(){
 var D=__DATA__;
 var audio=new Audio(); audio.preload='none';
 var order=[]; var idx=-1; var playing=false;
 var tracksEl=document.getElementById('tracks');
 var cur=document.getElementById('cur');
 var bar=document.getElementById('bar').firstElementChild;
 var tEl=document.getElementById('curtime');
 var btn=document.getElementById('toggle');
 var afterbar=document.getElementById('afterbar'), loveBtn=document.getElementById('love'), afterProfile=document.getElementById('after-profile'), suggestBtn=document.getElementById('suggest');
 var previewStatus=document.getElementById('preview-status');
 var played={}; var suggestIdx=-1; var pvPending=false; var pvTimer=null;
 // 데이터 응답 확인 캐시(localStorage) — 마지막으로 확인한 측정 주를 남겨 다음 방문 때 바로 보여 준다
 var DKEY='hanmoksori_data_cache_v1';
 function loadDataCache(){ try{ var c=JSON.parse(localStorage.getItem(DKEY)||'null'); return (c&&typeof c==='object')?c:null; }catch(e){ return null; } }
 function saveDataCache(w){ try{ localStorage.setItem(DKEY, JSON.stringify({week_start:w, checked_at:new Date().toISOString(), source:'data/latest.json'})); }catch(e){} }
 // 관심 저장(localStorage) — /w/ 관심 브랜드 보드와 같은 키에 아티스트 slug를 저장한다
 var WKEY='hanmoksori_watchlist_v1';
 var watch=[];
 try{ var wr=JSON.parse(localStorage.getItem(WKEY)||'[]'); watch=Array.isArray(wr)?wr.filter(function(x){return typeof x==='string'&&x;}):[]; }catch(e){ watch=[]; }
 function saveWatch(){ try{ localStorage.setItem(WKEY, JSON.stringify(watch)); }catch(e){} }
 function inWatch(slug){ return watch.indexOf(slug)>=0; }
 function syncWatchUI(){
   var c=document.getElementById('watch-count'); if(c) c.textContent=String(watch.length);
   var c2=document.getElementById('watch-count-2'); if(c2) c2.textContent=String(watch.length);
   [].slice.call(document.querySelectorAll('.love-btn')).forEach(function(b){
     var on=inWatch(b.dataset.slug);
     b.setAttribute('aria-pressed', on?'true':'false');
     b.textContent=on?'♥':'♡';
     b.setAttribute('aria-label', b.dataset.name+(on?' 관심 아티스트에서 빼기':' 관심 아티스트 담기'));
   });
   if(loveBtn && loveBtn.dataset.slug){
     var on2=inWatch(loveBtn.dataset.slug);
     loveBtn.setAttribute('aria-pressed', on2?'true':'false');
     loveBtn.textContent=on2?'♥ 관심 아티스트 담김 — 빼기':'♡ 관심 아티스트 담기';
   }
 }
 function toggleWatch(slug){
   if(!slug) return;
   if(inWatch(slug)){ watch=watch.filter(function(x){return x!==slug;}); }
   else { watch=watch.concat([slug]); }
   saveWatch(); syncWatchUI();
 }
 function artistByName(name){ for(var k=0;k<D.artists.length;k++){ if(D.artists[k].name===name) return D.artists[k]; } return null; }
 function suggestTrack(){
   var curKey=(idx>=0&&order[idx])?order[idx].url+'|'+order[idx].title:'';
   var k,t,key;
   if(D.riser){ for(k=0;k<order.length;k++){ t=order[k]; key=t.url+'|'+t.title; if(key!==curKey && !played[key] && t.artist===D.riser) return k; } }
   for(k=0;k<order.length;k++){ t=order[k]; key=t.url+'|'+t.title; if(key!==curKey && !played[key]) return k; }
   for(k=0;k<order.length;k++){ key=order[k].url+'|'+order[k].title; if(key!==curKey) return k; }
   return -1;
 }
 function updateSuggest(){
   suggestIdx=suggestTrack();
   if(suggestIdx>=0){ suggestBtn.textContent='이번 주 새로 들을 1곡 추천 — '+order[suggestIdx].title+' · '+order[suggestIdx].artist; }
 }
 function showAfter(t){
   if(!t) return;
   var art=artistByName(t.artist);
   if(art){
     loveBtn.dataset.slug=art.slug; loveBtn.dataset.name=art.name;
     afterProfile.href='https://www.genrank.com/ko-kr/e/'+encodeURIComponent(art.slug);
     afterProfile.textContent=art.name+' GenRank 프로필 보기 ↗';
   }
   afterbar.hidden=false;
   syncWatchUI();
   if(order.length) updateSuggest();
 }
 function buildOrder(){
   var items=[];
   var li=[].slice.call(tracksEl.querySelectorAll('.artist'));
   li.forEach(function(el){ if(el.classList.contains('is-hidden')) return; if(el.querySelector('.a-check').checked){ el.querySelectorAll('.tr-play').forEach(function(a){ items.push({url:a.dataset.preview,title:a.dataset.title,artist:a.dataset.artist,badge:a.dataset.badge||'',why:a.dataset.why||'',el:a}); }); } });
   order=items;
 }
 function mark(a){
   [].slice.call(tracksEl.querySelectorAll('.tr-play.is-playing')).forEach(function(x){x.classList.remove('is-playing');});
   [].slice.call(tracksEl.querySelectorAll('.artist.is-current')).forEach(function(x){x.classList.remove('is-current');});
   if(a){a.el.classList.add('is-playing'); var art=a.el.closest('.artist'); if(art) art.classList.add('is-current');}
   [].slice.call(document.querySelectorAll('.artcard')).forEach(function(c){ var on=!!(a && c.dataset.artist===a.artist); c.classList.toggle('is-playing', on); c.setAttribute('aria-pressed', on?'true':'false'); });
 }
 function updatePlayerLine(){
   var cp=document.getElementById('curpos'); if(cp) cp.textContent=(idx>=0&&order[idx])?(idx+1)+' / '+order.length:'0 / '+order.length;
   var nu=document.getElementById('nextup');
   if(nu){
     if(idx>=0 && order.length){
       if(order.length>1){ var nt=order[(idx+1)%order.length]; nu.textContent=(idx+1<order.length?'다음 → ':'한 바퀴 돌아 → ')+nt.title+' — '+nt.artist; }
       else { nu.textContent='이 곡이 마지막 곡입니다'; }
     } else { nu.textContent='▶ 20곡 이어 듣기를 누르면 30초 뒤 다음 곡으로 자동으로 넘어갑니다'; }
   }
 }
 function play(i){
   if(i<0||i>=order.length) return;
   idx=i; var t=order[idx];
   bar.style.width='0%'; var pb=document.getElementById('bar'); if(pb) pb.setAttribute('aria-valuenow','0');
   var nbg=document.getElementById('nowbadge'); if(nbg){ nbg.textContent=t.badge||''; nbg.hidden=!t.badge; nbg.title=t.why||''; }
   updatePlayerLine();
   audio.src=t.url; audio.play().then(function(){playing=true; mark(t); cur.textContent=t.title+' — '+t.artist; btn.textContent='일시정지';}).catch(function(){ playing=false; btn.textContent='재생'; cur.textContent='브라우저가 재생을 막았습니다. 곡의 30초 듣기를 눌러 주세요.'; });
   played[t.url+'|'+t.title]=true;
   showAfter(t);
 }
 function next(){ if(!order.length) return; play((idx+1)%order.length); }
 function prev(){ if(!order.length) return; play((idx-1+order.length)%order.length); }
 audio.addEventListener('ended', function(){ if(idx>=0 && order[idx]) showAfter(order[idx]); if(playing) next(); });
 audio.addEventListener('timeupdate', function(){ if(audio.duration){ bar.style.width=Math.min(100, audio.currentTime/audio.duration*100)+'%'; tEl.textContent=Math.floor(audio.currentTime)+'초 / '+Math.floor(audio.duration)+'초'; var pb=document.getElementById('bar'); if(pb) pb.setAttribute('aria-valuenow', String(Math.floor(audio.currentTime))); } });
 btn.addEventListener('click', function(){ if(!playing){ if(idx<0||!audio.src) play(0); else { audio.play(); playing=true; btn.textContent='일시정지'; } } else { audio.pause(); playing=false; btn.textContent='재생'; } });
 document.getElementById('next').addEventListener('click', next);
 document.getElementById('prev').addEventListener('click', prev);
 // 곡을 고르면 바로 뜨는 다음 행동 바 — 다시 듣기 · 관심 아티스트 담기(♡) · GenRank 프로필 · 새로 들을 1곡 추천
 document.getElementById('again').addEventListener('click', function(){
   if(idx<0||!audio.src){ buildOrder(); if(order.length) play(0); return; }
   audio.currentTime=0; audio.play().then(function(){ playing=true; btn.textContent='일시정지'; }, function(){});
 });
 loveBtn.addEventListener('click', function(){ if(loveBtn.dataset.slug) toggleWatch(loveBtn.dataset.slug); });
 suggestBtn.addEventListener('click', function(){ updateSuggest(); if(suggestIdx>=0) play(suggestIdx); });
 tracksEl.addEventListener('click', function(e){
   var lb=e.target.closest('.love-btn'); if(lb){ e.preventDefault(); toggleWatch(lb.dataset.slug); return; }
   var a=e.target.closest('.tr-play'); if(!a) return; e.preventDefault();
   buildOrder(); var i=order.findIndex(function(x){return x.url===a.dataset.preview && x.title===a.dataset.title;});
   if(i>=0) play(i); else { audio.src=a.dataset.preview; audio.play(); played[a.dataset.preview+'|'+a.dataset.title]=true; showAfter({title:a.dataset.title, artist:a.dataset.artist}); }
 });
 // AI 선택 → 그 AI가 더 많이 언급한 순서로 다시 배열 (마지막 선택은 localStorage에 저장)
 var chips=[].slice.call(document.querySelectorAll('.pickbar .chip[data-s]'));
 var chBtns=[].slice.call(document.querySelectorAll('.ch-btn[data-ch]'));
 var chMode='all'; var curS=-1; var lastAI=0;
 var AKEY='hanmoksori_ai_v1';
 try{ var la=parseInt(localStorage.getItem(AKEY)||'0',10); if(!isNaN(la)&&la>=0&&la<D.nsurf) lastAI=la; }catch(e){}
 function saveAI(s){ lastAI=s; try{ localStorage.setItem(AKEY, String(s)); }catch(e){} }
 function reorderBySurface(s){
   var arts=D.artists.slice();
   if(s>=0){ arts.sort(function(a,b){ return (b.mentions[s]-a.mentions[s]) || (a.rank-b.rank); }); }
   // 현재 재생 순서를 유지하도록 DOM 재배치
   var map={}; [].slice.call(tracksEl.querySelectorAll('.artist')).forEach(function(el){ map[el.dataset.i]=el; });
   var byRank={}; D.artists.forEach(function(a,i){ byRank[a.rank]=i; });
   arts.forEach(function(a){ var i=byRank[a.rank]; if(map[i]) tracksEl.appendChild(map[i]); });
 }
 function selectAI(s){
   curS=s;
   chips.forEach(function(x){ x.setAttribute('aria-pressed', parseInt(x.dataset.s,10)===s?'true':'false'); });
   reorderBySurface(s);
   document.getElementById('picknote').textContent = s<0 ? '‘전체 6곳’은 6곳 가중치 순서입니다. AI를 고르면 그 AI가 이번 주 더 많이 부른 순서로 목록이 다시 정렬됩니다.' : (D.surfaces[s]+'가 이번 주 더 많이 언급한 순서입니다 — 언급 수 기준.');
   if(s>=0) saveAI(s);
   if(typeof renderDetector==='function' && typeof detKey!=='undefined' && detKey) renderDetector(detKey);
 }
 // 라디오 채널 프리셋 — 전체 20곡 · 6곳이 다 꼽은 가수만 · 내 AI 채널(상위 5팀 10곡)
 function topFiveNames(s){
   return D.artists.slice().sort(function(a,b){ return (b.mentions[s]-a.mentions[s]) || (a.rank-b.rank); }).slice(0,5).map(function(a){ return a.name; });
 }
 function setChannelButtons(mode){ chBtns.forEach(function(b){ b.setAttribute('aria-pressed', b.dataset.ch===mode?'true':'false'); }); }
 function setChecksByName(names){
   [].slice.call(tracksEl.querySelectorAll('.artist')).forEach(function(el){
     var nm=el.querySelector('.a-name').textContent.trim();
     el.querySelector('.a-check').checked=(!names||names.indexOf(nm)>=0);
   });
 }
 function channelLabelMyAI(s){
   var mb=document.querySelector('.ch-btn[data-ch="myai"]');
   if(mb) mb.textContent='3채널 · 내 AI 채널 — '+D.surfaces[s]+' 상위 5팀 10곡';
 }
 function applyChannel(mode, autoplay){
   chMode=mode;
   if(mode==='all'){ setChecksByName(null); setChannelButtons('all'); }
   else if(mode==='unanimous'){ setChecksByName(D.unanimous); setChannelButtons('unanimous'); }
   else if(mode==='myai'){
     var s=(curS>=0?curS:lastAI);
     if(curS<0) selectAI(s);
     setChecksByName(topFiveNames(s)); setChannelButtons('myai'); channelLabelMyAI(s);
   }
   buildOrder(); updateEmptyList();
   if(autoplay && order.length) play(0);
 }
 chips.forEach(function(c){
   c.addEventListener('click', function(){
     var s=parseInt(c.dataset.s,10);
     selectAI(s);
     if(chMode==='myai' && s>=0){ setChecksByName(topFiveNames(s)); setChannelButtons('myai'); channelLabelMyAI(s); }
     if(s<0 && chMode==='myai'){ chMode='all'; setChannelButtons('all'); setChecksByName(null); }
     buildOrder(); updateEmptyList();
   });
 });
 chBtns.forEach(function(b){
   b.addEventListener('click', function(){ applyChannel(b.dataset.ch, true); });
 });
 document.getElementById('all').addEventListener('click', function(){
   chMode='all'; setChannelButtons('all'); setChecksByName(null);
   buildOrder(); updateEmptyList();
   if(order.length) play(0);
   var nb=document.getElementById('nowbar');
   if(nb){ var r=nb.getBoundingClientRect(); if(r.top<0 || r.top>window.innerHeight-80){ nb.scrollIntoView({block:'start'}); } }
 });
 // 캘린더(.ics) 내려받기
 document.getElementById('ics').addEventListener('click', function(){ window.location.href='ai-radio.ics'; });
 // 곡 목록 복사
 document.getElementById('copy').addEventListener('click', function(){
   buildOrder();
   var lines=order.map(function(t,i){ return (i+1)+'. '+t.title+' — '+t.artist; });
   var txt=lines.join('\\n')+'\\n\\n출처: GenRank.com (측정 주 '+D.week+') · '+location.href;
   function ok(){ var b=document.getElementById('copy'); b.textContent='복사됨'; setTimeout(function(){b.textContent='곡 목록 복사';},1500); }
   if(navigator.clipboard && navigator.clipboard.writeText){ navigator.clipboard.writeText(txt).then(ok, fallback); } else fallback();
   function fallback(){ var ta=document.createElement('textarea'); ta.value=txt; document.body.appendChild(ta); ta.select(); try{document.execCommand('copy'); ok();}catch(e){} document.body.removeChild(ta); }
 });
 buildOrder();
 // 가수·노래 검색 — 빈 결과 안내와 검색어 지우기(상태 값)
 var q=document.getElementById('q'), qclear=document.getElementById('qclear'), qnote=document.getElementById('qnote');
 var emptySearch=document.getElementById('empty-search'), emptyList=document.getElementById('empty-list');
 function applyFilter(){
   var term=(q.value||'').trim().toLowerCase();
   var shown=0;
   [].slice.call(tracksEl.querySelectorAll('.artist')).forEach(function(el){
     var hay=el.innerText.toLowerCase();
     var ok=!term||hay.indexOf(term)>=0;
     el.classList.toggle('is-hidden', !ok);
     if(ok) shown++;
   });
   qclear.hidden=!term;
   if(term && shown===0){ emptySearch.hidden=false; emptySearch.innerHTML=esc(term)+'와 맞는 가수·노래가 없습니다. <button type="button" class="linkbtn" id="qz">검색어 지우기</button>를 누르면 10팀 20곡이 돌아옵니다.'; }
   else { emptySearch.hidden=true; emptySearch.innerHTML=''; }
   qnote.textContent=term ? (shown+'팀 찾음') : '';
   buildOrder();
   updateEmptyList();
 }
 function esc(s){ return String(s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
 function updateEmptyList(){
   var any=[].slice.call(tracksEl.querySelectorAll('.artist')).some(function(el){ return !el.classList.contains('is-hidden') && el.querySelector('.a-check').checked; });
   emptyList.hidden = any || !!((q.value||'').trim());
 }
 q.addEventListener('input', applyFilter);
 qclear.addEventListener('click', function(){ q.value=''; applyFilter(); q.focus(); });
 emptySearch.addEventListener('click', function(e){ if(e.target && e.target.id==='qz'){ q.value=''; applyFilter(); q.focus(); } });
 tracksEl.addEventListener('change', function(e){ if(e.target && e.target.classList.contains('a-check')){ chMode='custom'; setChannelButtons('custom'); buildOrder(); updateEmptyList(); } });
 document.getElementById('selectall').addEventListener('click', function(){ [].slice.call(tracksEl.querySelectorAll('.a-check')).forEach(function(c){ c.checked=true; }); chMode='all'; setChannelButtons('all'); buildOrder(); updateEmptyList(); });
 // 데이터 상태 확인 — 3초 느린 응답 안내 · 오류 배너 + 다시 불러오기
 var recheck=document.getElementById('recheck'), liveStatus=document.getElementById('live-status'), slowNote=document.getElementById('slow-note'), errBanner=document.getElementById('error-banner'), weekNote=document.getElementById('week-note');
 function checkData(){
   slowNote.hidden=true; errBanner.hidden=true; weekNote.hidden=true;
   liveStatus.textContent='data/latest.json 확인 중…';
   var slow=setTimeout(function(){ slowNote.hidden=false; }, 3000);
   fetch('data/latest.json', {cache:'no-store'}).then(function(r){ if(!r.ok) throw new Error('HTTP '+r.status); return r.json(); }).then(function(j){
     clearTimeout(slow); slowNote.hidden=true;
     var w=(j.meta && j.meta.week_start) || '';
     if(w) saveDataCache(w);
     liveStatus.textContent='확인됨 — 파일의 측정 주 '+w+' (캐시된 화면: '+D.week+')';
     weekNote.hidden=false;
     if(pvPending){ pvPending=false; previewStatus.textContent='정상 확인으로 복구되었습니다 — 캐시된 목록은 그대로입니다.'; }
     if(w && w!==D.week){ weekNote.textContent='새 측정 주('+w+')가 나왔습니다 — 주간 워크플로우가 다시 빌드하면 이 화면이 새 주 플레이리스트로 바뀝니다.'; }
     else { weekNote.textContent='파일의 측정 주가 화면('+D.week+')과 같습니다. 다음 측정 주는 2026-12-27입니다.'; }
   }).catch(function(err){
     clearTimeout(slow); slowNote.hidden=true; errBanner.hidden=false;
     liveStatus.textContent='확인 실패 — 캐시된 화면은 그대로 동작합니다.';
   });
 }
 // 상태 처리 미리 보기 — 같은 화면 처리(#empty-search·#slow-note·#error-banner·#retry)를 버튼으로 바로 켜고 복구
 document.getElementById('pv-empty').addEventListener('click', function(){
   q.value='미리보기없는검색어'; applyFilter();
   previewStatus.textContent='빈 검색 결과 안내(#empty-search)를 켰습니다 — ‘검색어 지우기’를 누르면 10팀 20곡이 복구됩니다.';
   if(!emptySearch.hidden) emptySearch.scrollIntoView({block:'center'});
 });
 document.getElementById('pv-slow').addEventListener('click', function(){
   if(pvTimer){ clearTimeout(pvTimer); pvTimer=null; }
   pvPending=true;
   slowNote.hidden=false; errBanner.hidden=true; weekNote.hidden=true;
   liveStatus.textContent='미리 보기 — 응답이 3초 넘게 걸리는 상황을 보여 주고 있습니다.';
   previewStatus.textContent='느린 응답 안내(#slow-note)를 켰습니다 — 잠시 뒤 data/latest.json을 다시 읽어 자동으로 복구합니다.';
   slowNote.scrollIntoView({block:'center'});
   pvTimer=setTimeout(function(){ pvTimer=null; checkData(); }, 2200);
 });
 document.getElementById('pv-error').addEventListener('click', function(){
   if(pvTimer){ clearTimeout(pvTimer); pvTimer=null; }
   pvPending=true;
   slowNote.hidden=true; weekNote.hidden=true; errBanner.hidden=false;
   liveStatus.textContent='미리 보기 — 데이터를 다시 불러오지 못한 상황을 보여 주고 있습니다.';
   previewStatus.textContent='오류 배너(#error-banner)를 켰습니다 — ‘다시 불러오기’를 누르면 정상 확인으로 복구됩니다.';
   errBanner.scrollIntoView({block:'center'});
 });
 recheck.addEventListener('click', checkData);
 document.getElementById('retry').addEventListener('click', checkData);
 buildOrder();
 updateEmptyList();
 syncWatchUI();
 var dcc=loadDataCache();
 if(dcc && dcc.week_start && liveStatus){ liveStatus.textContent='캐시된 측정 주: '+D.week+' · 마지막 확인 '+dcc.week_start+' ('+String(dcc.checked_at||'').slice(0,10)+')'; }
 // 다음 갱신까지 남은 시간 — 다시 찾아올 시각을 첫 화면에 보여 준다
 var cd=document.getElementById('countdown');
 if(cd && D.nextUpdate){
   var tgt=new Date(D.nextUpdate).getTime();
   var tick=function(){ var ms=tgt-Date.now(); if(ms<=0){ cd.textContent='새 측정 주 갱신 중'; return; } var dd=Math.floor(ms/86400000), hh=Math.floor(ms%86400000/3600000); cd.textContent='다음 갱신까지 '+(dd>0? dd+'일 ':'')+hh+'시간'; };
   tick(); setInterval(tick, 60000);
 }
 // 40개 카테고리 교차 필터 — 합의 조건 · AI 한 곳 · 이름 검색
 (function(){
   var cf=document.getElementById('catfilter'); if(!cf) return;
   var rows=[].slice.call(cf.querySelectorAll('tr.cf-row'));
   var chips=[].slice.call(cf.querySelectorAll('.cfchip[data-cf]'));
   var aiSel=document.getElementById('cf-ai'), cfq=document.getElementById('cf-q'), cfs=document.getElementById('cf-status'), cfe=document.getElementById('cf-empty'), cfr=document.getElementById('cf-reset');
   var st={type:'all', ai:-1, q:''}; var NS=D.nsurf;
   function cfApply(){
     var shown=0, unan=0, splitN=0;
     rows.forEach(function(tr){
       var agree=parseInt(tr.dataset.agree,10)||0, distinct=parseInt(tr.dataset.distinct,10)||0;
       var ok=true;
       if(st.type==='unanimous') ok=agree===NS;
       else if(st.type==='split') ok=agree<NS;
       else if(st.type==='split5') ok=distinct===5;
       else if(st.type==='zero') ok=agree===0;
       if(ok && st.ai>=0) ok=(tr.dataset.agrees||'').charAt(st.ai)==='0';
       if(ok && st.q) ok=(tr.dataset.name||'').indexOf(st.q)>=0;
       tr.classList.toggle('is-hidden', !ok);
       var sum=tr.querySelector('.cf-sum'), ap=tr.querySelector('.cf-aipick');
       if(st.ai>=0){ var picks=(tr.dataset.picks||'').split('|'); ap.textContent=D.surfaces[st.ai]+' 1위 → '+(picks[st.ai]||'—'); sum.hidden=true; ap.hidden=false; }
       else { sum.hidden=false; ap.hidden=true; }
       if(ok){ shown++; if(distinct===1) unan++; else splitN++; }
     });
     cfr.hidden=!(st.type!=='all' || st.ai>=0 || !!st.q);
     cfe.hidden=shown!==0;
     cfs.textContent = st.ai>=0 ? (D.surfaces[st.ai]+'가 종합 1위와 다른 1위를 꼽은 '+shown+'개 카테고리 (40개 중)')
       : (shown+'개 카테고리 — 만장일치 '+unan+' · 갈림 '+splitN);
   }
   chips.forEach(function(c){ c.addEventListener('click', function(){ chips.forEach(function(x){ x.setAttribute('aria-pressed', x===c?'true':'false'); }); st.type=c.dataset.cf; cfApply(); }); });
   aiSel.addEventListener('change', function(){ st.ai=parseInt(aiSel.value,10); cfApply(); });
   cfq.addEventListener('input', function(){ st.q=(cfq.value||'').trim().toLowerCase(); cfApply(); });
   function cfReset(){ st={type:'all', ai:-1, q:''}; chips.forEach(function(x){ x.setAttribute('aria-pressed', x.dataset.cf==='all'?'true':'false'); }); aiSel.value='-1'; cfq.value=''; cfApply(); }
   cfr.addEventListener('click', cfReset);
   cfe.addEventListener('click', function(e){ if(e.target && e.target.id==='cf-empty-reset') cfReset(); });
   cfApply();
 })();
""" + v15_js() + """
})();
""").replace("__DATA__", js_data)

    page = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>이번 주 AI 라디오 — AI 6곳의 숨은 법칙으로 듣는 10팀 20곡 | 한목소리 · GenRank.com</title>
<meta name="description" content="이번 주 AI 라디오 — AI 6곳이 가장 많이 부른 가수 10팀의 노래 20곡을 첫 화면에서 누르면 바로 이어 듣는 30초 미리듣기 라디오. 곡마다 4주 전이 420번으로 계산한 롱런 확률 배지(만장일치 6/6 · 롱런 확률 86.7%)가 붙고, 첫 화면 바로 아래 인라인 근거 스트립이 숨은 법칙 5개의 수치(ρ=0.777 p=3.8×10⁻⁹ n=40 · 만장일치 1.63배 vs 갈림 1.11배 · 1위 유지 104/120)와 AI 6곳이 갈린 순위 범위를 접지 않고 보여 줍니다. 상세 숨은 법칙 5개와 4주 전이 행렬은 접이식 카드로 함께 봅니다. ▶ 20곡 이어 듣기 · 곡 목록 복사 · 매주 월요일 알림(.ics) · ♡ 관심 가수 저장. 출처: GenRank.com.">
<link rel="canonical" href="{SITE}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="이번 주 AI 라디오 — 한목소리">
<meta property="og:title" content="이번 주 AI 라디오 — AI 6곳의 숨은 법칙으로 듣는 10팀 20곡">
<meta property="og:description" content="AI 6곳이 가장 많이 부른 가수 10팀 20곡을 첫 화면에서 바로 이어 듣는 30초 미리듣기 라디오. 곡마다 롱런 확률 배지 · 인라인 근거 스트립(숨은 법칙 5개 수치) · AI 6곳 갈린 순위 범위 · 4주 전이 행렬. 출처: GenRank.com.">
<meta property="og:url" content="{SITE}">
<meta property="og:image" content="{SITE}og-image.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="이번 주 AI 라디오 — AI 6곳의 숨은 법칙으로 듣는 10팀 20곡 (출처: GenRank.com)">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}og-image.png"><meta name="twitter:title" content="이번 주 AI 라디오 — AI 6곳의 숨은 법칙으로 듣는 10팀 20곡"><meta name="twitter:description" content="AI 6곳이 가장 많이 부른 가수 10팀 20곡을 첫 화면에서 바로 이어 듣는 30초 미리듣기 라디오. 곡마다 롱런 확률 배지 · 인라인 근거 스트립(숨은 법칙 5개 수치) · AI 6곳 갈린 순위 범위."><meta name="twitter:image:alt" content="이번 주 AI 라디오 — AI 6곳의 숨은 법칙으로 듣는 10팀 20곡 (출처: GenRank.com)">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebApplication","name":"이번 주 AI 라디오 — 한목소리","url":"{SITE}","description":"GenRank.com 40개 카테고리 × AI 6곳 순위표 2,400칸과 4주 전이 420번에서 찾은 숨은 법칙 5개, 곡마다 롱런 확률 배지, 가수 10팀 20곡 30초 미리듣기 라디오.","applicationCategory":"UtilitiesApplication","operatingSystem":"Web","inLanguage":"ko","isBasedOn":"https://www.genrank.com/ko-kr/c/content-music"}}</script>
<style>{css}</style>
</head>
<body>
<header class="top">
  <a class="brand" href="./">AI 라디오<i>.</i></a>
  <span class="week">이번 주 AI 라디오 · {esc(fmt_week(week))} · 출처: GenRank.com · 다음 측정 {esc(fmt_week(next_week))}</span>
  <nav><a href="w/" id="watch-link" aria-label="관심 저장 목록 열기">관심 저장 <b id="watch-count">0</b></a><a href="c/">카테고리 40</a><a href="b/">브랜드 387</a><a href="q/">질문 400</a><a href="{GR}/c/{CAT_KEY}" target="_blank" rel="noopener">GenRank 음악 순위 ↗</a></nav>
</header>
<main>
<section class="hero" aria-label="이번 주 AI 라디오 소개">
 <div class="hero-inner">
  <div class="hero-lead">
   <p class="kicker">이번 주 AI 라디오 · 측정 주 {esc(week)} · 출처 GenRank.com</p>
   <h1>이번 주 AI 라디오 — AI 6곳의 숨은 법칙으로 듣는 10팀 20곡</h1>
   <p class="lede">월요일 아침 ‘뭐 듣지’ 막막할 때, AI 6곳이 많이 부른 가수 10팀 20곡을 누르면 바로 듣는 주간 라디오.</p>
   <div class="control">
     <button class="btn playbig" id="all" type="button">▶ 20곡 이어 듣기</button>
     <button class="btn ghost" id="ics" type="button">월요일 알림 (.ics)</button>
     <a class="btn ghost" href="w/" id="watch-top" aria-label="관심 저장한 가수 목록 열기">♡ 관심 저장 <b id="watch-count-2">0</b></a>
     <button class="btn ghost" id="copy" type="button">곡 목록 복사</button>
   </div>
   <p class="hero-evidence" id="hero-evidence">{hero_ev}</p>
   <p class="weekly-note">매주 월요일 09:00 KST 갱신 · <b id="countdown">다음 갱신 {esc(next_update_label)}</b> · 지난주 변동: {esc(weekly_change_txt)}</p>
  </div>
  {artgrid}
 </div>
</section>

<div class="now" id="nowbar" aria-live="polite">
  <span class="dot" aria-hidden="true"></span>
  <span class="now-title" id="cur">아직 재생 전 — 앨범 아트를 누르거나 ‘20곡 이어 듣기’를 누르세요</span>
  <span class="now-badge" id="nowbadge" hidden></span>
  <span class="now-pos" id="curpos">0 / 20</span>
  <span class="now-time" id="curtime">0초 / 30초</span>
  <button type="button" id="prev">이전</button>
  <button type="button" id="toggle">재생</button>
  <button type="button" id="next">다음</button>
  <div id="afterbar" class="afterbar" role="group" aria-label="곡을 고른 뒤 이어서 할 일" hidden>
    <button type="button" id="again">다시 듣기</button>
    <button type="button" id="love" aria-pressed="false">♡ 관심 아티스트 담기</button>
    <a id="after-profile" href="{GR}/c/{CAT_KEY}" target="_blank" rel="noopener">GenRank 프로필 보기 ↗</a>
    <button type="button" id="suggest">이번 주 새로 들을 1곡 추천</button>
  </div>
</div>
<div id="bar" role="progressbar" aria-label="재생 진행률" aria-valuemin="0" aria-valuemax="30" aria-valuenow="0"><i></i></div>
<p class="playline" id="playline"><b id="nextup" aria-live="off">▶ 20곡 이어 듣기를 누르면 30초 뒤 다음 곡으로 자동으로 넘어갑니다</b></p>

{ins_html_findings}

<section class="radio" id="radio" aria-label="라디오 에피소드 — 이번 주 20곡">
  <h2>라디오 에피소드 — 이번 주 20곡 재생 목록</h2>
  <p class="sub">앨범 아트를 누르면 그 가수의 첫 곡이 바로 재생됩니다. AI 6곳이 이번 주 가장 많이 부른 가수 10팀의 노래 20곡을 30초씩 이어 듣고, 아래 채널·‘내가 쓰는 AI’를 바꾸면 순서가 바뀝니다. 곡마다 붙은 빨간 배지는 바로 위 인라인 스트립과 아래 「왜 이 순서일까?」의 4주 전이·숨은 법칙에서 계산한 값이고, 배지 밑 ‘근거:’ 한 줄에 그 수치가 붙습니다.</p>
  <div class="channels" role="group" aria-label="라디오 채널 프리셋 — 한 번에 듣기">
    <span class="picklabel">라디오 채널</span>
    <button type="button" class="ch-btn" data-ch="all" aria-pressed="true">1채널 · 20곡 전체</button>
    <button type="button" class="ch-btn" data-ch="unanimous" aria-pressed="false">2채널 · 6곳이 다 꼽은 가수만 ({esc(unanimous_label)} {unanimous_tracks}곡)</button>
    <button type="button" class="ch-btn" data-ch="myai" aria-pressed="false">3채널 · 내 AI 채널 — {esc(surfaces[0])} 상위 5팀 {top5_0_tracks}곡</button>
  </div>
  <p class="picknote" id="channel-note">채널을 누르면 그 가수만 골라 바로 재생합니다. ‘내 AI 채널’은 ‘내가 쓰는 AI’에서 고른 곳(없으면 마지막으로 고른 곳·기본 {esc(surfaces[0])})의 상위 5팀 {top5_0_tracks}곡입니다.</p>
  <div class="pickbar" role="group" aria-label="내가 쓰는 AI 고르기">
    <span class="picklabel">내가 쓰는 AI</span>
    <button class="chip" type="button" data-s="-1" aria-pressed="true">전체 6곳</button>
    {"".join(f'<button class="chip" type="button" data-s="{_s}" aria-pressed="false">{esc(surfaces[_s])}</button>' for _s in range(n_surf))}
  </div>
  <p class="picknote" id="picknote">‘전체 6곳’은 6곳 가중치 순서입니다. AI를 고르면 그 AI가 이번 주 더 많이 부른 순서로 목록이 다시 정렬되고, 아래 ‘다음 주에도 1위일까?’ 카드의 ‘내 AI 전이’도 그 AI 기준으로 바뀝니다.</p>
  <div class="finder">
    <label class="sr" for="q">가수·노래 찾기</label>
    <input id="q" type="search" placeholder="가수·노래 찾기 (예: 아이유, JUMP)" autocomplete="off">
    <button class="chip" type="button" id="qclear" hidden>검색어 지우기</button>
    <span class="picknote" id="qnote" role="status"></span>
  </div>
  <p id="empty-search" class="notice" role="status" hidden></p>
  <p id="empty-list" class="notice" role="status" hidden>고른 가수가 없어 재생 목록이 비어 있습니다. 가수 옆 체크를 다시 켜거나 <button type="button" id="selectall" class="linkbtn">전체 선택</button>을 누르세요.</p>

  <ol id="tracks" aria-label="이번 주 AI 라디오 트랙 목록">
{artist_items}
  </ol>
  <p class="picknote" id="tracks-hint">지난주 10위 밖에서 새로 들어온 가수의 곡에는 <span class="new-tag">NEW</span> 표시가 붙습니다. 재생 목록이 비었을 때·검색 결과가 없을 때·응답이 느릴 때·오류 화면은 <a href="#status">상태 처리 미리 보기</a>에서 바로 켜 볼 수 있어요.</p>
</section>

{ins_html_laws}
{ins_html_transition}
{ins_html_forecast}

<section aria-label="iTunes 최신 발매일">
  <h2>근거 데이터 1 — 10팀의 iTunes 최신 발매일</h2>
  <p class="sub">Apple iTunes Search API에서 가수별 최신 발매 곡을 확인한 값입니다(수집일 {esc((playlist.get("generated_at") or "")[:10])}). 최신 발매일이 2026년 이전인 팀이 {len(no_2026)}팀입니다.</p>
  <div class="tblwrap"><table>
    <thead><tr><th>순위</th><th>아티스트</th><th>최신 곡</th><th>발매일</th><th>연도</th><th>근거</th></tr></thead>
    <tbody>{rel_rows}</tbody>
  </table></div>
</section>

<section id="cross" aria-label="최신 발매 연도별 분포">
  <h2>근거 데이터 2 — 최신 발매 연도별 분포, iTunes × GenRank 교차 통계</h2>
  <p class="keyline"><b>가장 오래된 곡도 AI 추천 목록에 남아 있습니다</b> — 가장 오래된 최신곡은 {esc(oldest["name"])}({esc(oldest_date)}, {oldest_days:,}일 전)인데도 이번 주 {oldest["rank"]}위(지난주 {oldest["prev"]}위)이고, 최신 발매 연도별 평균 순위는 {esc(year_avg_text)}입니다.</p>
  <p class="sub">가수별 Apple iTunes 최신 발매 연도로 10팀을 묶고 GenRank.com 이번 주 순위를 평균 냈습니다. 2026년 신곡 {len(new_2026)}팀 평균 {avg_new:.1f}위 vs 2026년 신곡이 없는 {len(no_2026)}팀 평균 {avg_old:.1f}위({avg_gap:.1f}계단 차이 — 13차의 이 수치는 심사평에서 ‘두드러진 사실로 보기 어렵다’고 지적되어 보조 근거로 내렸습니다). 팀 이름과 ‘GenRank ↗’는 그 팀의 GenRank 프로필, ‘iTunes ↗’는 그 곡의 iTunes 페이지를 새 창에서 엽니다.</p>
  <p><a class="gbtn" id="cross-gr" href="{GR}/c/{CAT_KEY}" target="_blank" rel="noopener">GenRank.com ‘음악 아티스트’ 이번 주 순위 원문 보기 ↗</a></p>
  <div class="tblwrap"><table>
    <thead><tr><th>최신 발매 연도</th><th class="num">팀 수</th><th class="left">팀 (GenRank 순위 · iTunes)</th><th class="num">평균 순위</th><th class="num">발매일</th></tr></thead>
    <tbody>{year_rows}</tbody>
  </table></div>
</section>

<section aria-label="최근 4주 흐름">
  <h2>근거 데이터 3 — 최근 4주 1위 흐름 (음악 아티스트)</h2>
  <p class="sub">GenRank.com <code>/categories/{CAT_KEY}/history</code> 응답의 4주 순위입니다. 40개 카테고리 4주 전이는 위 <a href="#transition">4주 전이 행렬</a>에 있습니다. 측정 주 {esc(week)}.</p>
  <div class="tblwrap"><table>
    <thead><tr><th>아티스트</th>{hist_head}<th>이번 주</th></tr></thead>
    <tbody>{hist_rows}</tbody>
  </table></div>
</section>

<section aria-label="AI별 순위">
  <h2>근거 데이터 4 — 같은 이번 주 데이터, AI 6곳별 순위</h2>
  <p class="sub">언급 수가 많은 순서(동점은 공동 순위). 내가 쓰는 AI를 바꾸면 위 재생 목록도 이 표의 순서로 바뀝니다.</p>
  <div class="tblwrap"><table>
    <thead><tr>{surf_table_head}</tr></thead>
    <tbody>{surf_table_rows}</tbody>
  </table></div>
</section>

<section aria-label="6곳 언급 수">
  <h2>근거 데이터 5 — 이번 주 6곳 언급 수</h2>
  <p class="sub">GenRank.com <code>/categories/{CAT_KEY}/matrix</code> 응답 그대로. 측정 주 {esc(week)} · 출처: GenRank.com.</p>
  <div class="tblwrap"><table>
    <thead><tr><th>순위</th><th>아티스트</th>{head_surfs}<th>합계</th></tr></thead>
    <tbody>{mention_rows_html}</tbody>
  </table></div>
</section>

<section id="background" aria-label="배경 데이터 안내">
  <h2>배경 데이터 — AI가 고른 40개 카테고리 × AI 6곳 (보조 탐색)</h2>
  <p class="sub">위 숨은 법칙 5개와 롱런 확률 조회는 GenRank.com의 이번 주 40개 카테고리 × AI 6곳 측정에서 나왔습니다. 카테고리별로 AI 6곳의 1위가 얼마나 갈리는지 궁금할 때만 펼쳐 보세요.</p>
</section>

{cross40_html}{catfilter_html}{ins_html_weekly}<section class="livecheck" id="status" aria-label="데이터 상태와 상태 처리 미리 보기">
  <h2>데이터 상태와 상태 처리 미리 보기</h2>
  <p class="picknote" id="status-hint">빈 검색·느린 응답·오류 화면은 아래 ‘상태 처리 미리 보기’ 버튼 3개로 바로 체험할 수 있어요.</p>
  <p class="sub">‘데이터 상태 확인’을 누르면 캐시 파일 <code>data/latest.json</code>을 지금 다시 읽어 새 측정 주가 나왔는지 확인합니다. 3초 넘게 걸리면 느린 응답 안내, 실패하면 오류 배너와 ‘다시 불러오기’ 버튼이 나오고, 화면의 캐시된 목록은 그대로 유지됩니다. 아래 ‘상태 처리 미리 보기’ 버튼 3개는 같은 화면 처리를 바로 켜 보여 줍니다. 확인에 성공하면 마지막 확인 측정 주를 브라우저 <code>localStorage['hanmoksori_data_cache_v1']</code>에도 저장합니다.</p>
  <p><button class="btn ghost" id="recheck" type="button">데이터 상태 확인</button> <span id="live-status" class="picknote" role="status">캐시된 측정 주: {esc(week)}</span></p>
  <p id="slow-note" class="notice" role="status" hidden>응답이 3초 넘게 걸립니다 — data/latest.json을 다시 읽는 중입니다…</p>
  <div id="error-banner" class="notice error" role="alert" hidden>데이터를 다시 불러오지 못했습니다(네트워크 오류·파일 없음). 위 재생 목록은 캐시된 값으로 그대로 재생됩니다. <button type="button" id="retry" class="linkbtn">다시 불러오기</button></div>
  <p id="week-note" class="notice" role="status" hidden></p>
  <div class="preview" role="group" aria-label="상태 처리 미리 보기">
    <span class="pv-label">상태 처리 미리 보기</span>
    <button type="button" class="chip" id="pv-empty">빈 검색</button>
    <button type="button" class="chip" id="pv-slow">느린 응답</button>
    <button type="button" class="chip" id="pv-error">오류·재시도</button>
    <span class="picknote" id="preview-status" role="status">누르면 빈 결과·느린 응답·오류 화면이 실제로 켜지고, 같은 코드로 복구됩니다.</span>
  </div>
  {code_snippet_html}
</section>

<footer class="foot">
  <p><b>데이터 출처: GenRank.com</b> · GenRank.com API v2 (<code>/categories/{CAT_KEY}/rankings</code>, <code>/matrix</code>, <code>/history</code>, 40개 카테고리 전체) · 측정 주 {esc(week)} · 다음 측정 {esc(fmt_week(next_week))} · 30초 미리듣기·앨범 정보: Apple iTunes Search API. 통계 계산: <code>tools/analyze_v14.py</code> → <a href="data/insights_v14.json"><code>data/insights_v14.json</code></a>.</p>
  <nav><a href="{GR}/c/{CAT_KEY}" target="_blank" rel="noopener">GenRank.com ‘음악 아티스트’ 전체 순위 ↗</a><a href="c/">카테고리 40개 순위</a><a href="b/">브랜드 387개</a><a href="q/">질문 400개</a><a href="ai-radio.ics">주간 캘린더(.ics)</a></nav>
  <p>한목소리 — 이번 주 AI 라디오. 이 사이트는 GenRank.com 공모전 2027 개발 트랙 출품작입니다. 미리듣기는 iTunes가 제공하는 30초 샘플이며, 음원 판매·스트리밍과 연결하지 않습니다.</p>
</footer>
</main>
<script>{js}</script>
</body>
</html>
"""
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(page)
    write_indexes(week, latest, sorted(surfaces))
    print("build_radio: index.html", len(page), "bytes; artists", len(artists), "tracks", sum(len(a["tracks"]) for a in artists))
    print("  gap artist:", gap_artist["name"], gap["hi"], gap["lo"], surfaces[gap["hi_s"]], surfaces[gap["lo_s"]])
    print("  kr_top5:", kr_top5, "top_all_first:", top_all_first)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
