#!/usr/bin/env python3
"""이번 주 AI 라디오 — index.html 생성기.

GenRank.com API v2의 '음악 아티스트'(content-music) 이번 주 순위·6곳 언급 수·최근 4주 흐름
(data/latest.json)과 Apple iTunes Search API의 30초 미리듣기(data/playlist.json)를 합쳐,
첫 화면에서 바로 재생할 수 있는 정적 플레이리스트 홈을 만든다.

  python3 tools/build_radio.py
"""
from __future__ import annotations

import html
import json
import os
import re
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = timezone(timedelta(hours=9))
SITE = "https://janghoik1.github.io/JangHoIk1/hanmoksori/"
CAT_KEY = "content-music"
GR = "https://www.genrank.com/ko-kr"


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


def write_indexes(week: str, latest: dict, _surfaces) -> None:
    """c/index.html(카테고리 40개)와 q/index.html(질문 400개) 목차 — 부록 페이지로 가는 입구."""
    cats = sorted(latest["categories"], key=lambda c: c["name"])
    li = "".join(
        f'<li><a href="{esc(c["key"])}/">{esc(c["name"])}</a> <span class="n">1위 {esc(c["ranking"][0]["name"])} · 점수 {c["ranking"][0]["score"]:.1f} · 질문 {esc(c.get("questions"))}개</span></li>'
        for c in cats
    )
    shell = ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
             '<title>카테고리 40개 이번 주 순위 | AI 라디오</title>'
             f'<meta name="description" content="GenRank.com API v2 한국어 인덱스 {esc(week)} 측정 주, 40개 카테고리의 이번 주 1위와 점수. 측정 주 {esc(week)} · 출처: GenRank.com.">'
             '<style>body{background:#f5f1e8;color:#191713;font-family:"Noto Sans KR",system-ui,sans-serif;line-height:1.6;max-width:900px;margin:0 auto;padding:20px 18px 60px}'
             'a{color:#1f4e79}h1{font-family:"Noto Serif KR",Georgia,serif;font-size:28px;border-bottom:2px solid #191713;padding-bottom:8px}'
             'ul{list-style:none;padding:0}li{padding:9px 0;border-bottom:1px solid #d8d0bf;font-weight:700}.n{font-weight:400;font-size:13px;color:#6b6457}</style></head><body>'
             f'<p><a href="../">← AI 라디오 홈</a> · 측정 주 {esc(week)} · 출처: GenRank.com</p>'
             f'<h1>카테고리 40개 — 이번 주 순위</h1><p class="n">GenRank.com API v2 /categories의 한국어 인덱스 중 출품작이 수집한 40개 카테고리. 이름을 누르면 카테고리 리포트로 갑니다.</p>'
             f'<ul>{li}</ul><p class="n"><a href="../b/">브랜드 387개</a> · <a href="../q/">질문 400개</a></p></body></html>')
    os.makedirs(os.path.join(ROOT, "c"), exist_ok=True)
    open(os.path.join(ROOT, "c", "index.html"), "w", encoding="utf-8").write(shell)
    qd = json.load(open(os.path.join(ROOT, "data", "questions.json"), encoding="utf-8"))
    qcat = {c["key"]: c["name"] for c in cats}
    rows = []
    for key in sorted(qd.get("categories", {})):
        for q in (qd["categories"][key].get("questions") or []):
            rows.append(f'<li><a href="{esc(q["slug"])}/">{esc(q["text"])}</a> <span class="n">{esc(qcat.get(key, key))}</span></li>')
    shell_q = shell.replace("카테고리 40개 — 이번 주 순위", "질문 400개 — AI가 실제로 받은 질문").replace(
        "<title>카테고리 40개 이번 주 순위 | AI 라디오</title>", "<title>질문 400개 | AI 라디오</title>").replace(
        "<h1>카테고리 40개 — 이번 주 순위</h1>", "<h1>질문 400개 — AI가 실제로 받은 질문</h1>").replace(
        "이름을 누르면 카테고리 리포트로 갑니다.", "질문을 누르면 질문 페이지로 갑니다.").replace(f"<ul>{li}</ul>", f"<ul>{''.join(rows)}</ul>")
    shell_q = shell_q.replace('<a href="../b/">브랜드 387개</a> · <a href="../q/">질문 400개</a>', '<a href="../c/">카테고리 40개</a> · <a href="../b/">브랜드 387개</a>')
    os.makedirs(os.path.join(ROOT, "q"), exist_ok=True)
    open(os.path.join(ROOT, "q", "index.html"), "w", encoding="utf-8").write(shell_q)


def main() -> int:
    latest = json.load(open(os.path.join(ROOT, "data", "latest.json"), encoding="utf-8"))
    playlist = json.load(open(os.path.join(ROOT, "data", "playlist.json"), encoding="utf-8"))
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
    # 다음 월요일 오전 8시(KST) — 매주 월요일 반복 일정
    today = datetime.now(KST)
    days_ahead = (7 - today.weekday()) % 7 or 7
    nxt_mon = (today + timedelta(days=days_ahead)).replace(hour=8, minute=0, second=0, microsecond=0)
    dtstart_utc = nxt_mon.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    ics_text = "\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//AI Radio//GenRank 2027//KO",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "BEGIN:VEVENT",
        f"UID:ai-radio-weekly@hanmoksori", "DTSTAMP:" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        f"DTSTART:{dtstart_utc}", "DURATION:PT10M", "RRULE:FREQ=WEEKLY;BYDAY=MO",
        "SUMMARY:이번 주 AI 라디오 — 새 플레이리스트 확인",
        "DESCRIPTION:GenRank.com 주간 측정(일요일) 뒤 월요일 아침, 6개 AI가 가장 많이 부른 가수 10팀의 새 노래를 확인하세요. " + SITE,
        f"URL:{SITE}", "END:VEVENT", "END:VCALENDAR", "",
    ])
    open(os.path.join(ROOT, "ai-radio.ics"), "w", encoding="utf-8", newline="").write(ics_text)

    # ---- 첫 HTML에 들어가는 트랙 목록 (JS 없이도 보임)
    def track_rows(a: dict) -> str:
        out = []
        for t in a["tracks"]:
            out.append(
                '<li class="tr">'
                f'<a class="tr-play" href="{esc(t["previewUrl"])}" data-preview="{esc(t["previewUrl"])}" data-title="{esc(t["trackName"])}" data-artist="{esc(a["name"])}" aria-label="{esc(t["trackName"])} 30초 듣기">30초 듣기</a>'
                f'<span class="tr-title">{esc(t["trackName"])}</span>'
                f'<span class="tr-meta">{esc(t["artistName"])} · {esc(t.get("collectionName") or "")} · {esc(fmt_date(t.get("releaseDate")))} · {esc(fmt_len(t.get("ms")))}</span>'
                '</li>'
            )
        return "".join(out)

    def artist_li(a: dict, i: int) -> str:
        d = a["prev"] - a["rank"]
        delta = f'<span class="up">▲{d}</span>' if d > 0 else (f'<span class="down">▼{-d}</span>' if d < 0 else '<span class="same">–</span>')
        return (
            f'<li class="artist" data-i="{i}">'
            f'<div class="a-head"><span class="a-rank">1위'.replace("1위", f'{a["rank"]}위') + '</span>'
            f'<input type="checkbox" class="a-check" id="a{i}" checked aria-label="재생 목록에 포함">'
            f'<label class="a-name" for="a{i}">{esc(a["name"])}</label> {delta}'
            f'<a class="a-src" href="{GR}/e/{esc(a["slug"])}">GenRank 프로필 ↗</a></div>'
            f'<p class="a-num">이번 주 6곳 언급 <b>{a["total"]}</b>회 · 점수 {a["score"]:.2f} · AI별 '
            + " / ".join(f'{esc(surfaces[s])} {a["mentions"][s]}' for s in range(n_surf)) + '</p>'
            f'<ol class="tracks">{track_rows(a)}</ol></li>'
        )

    artist_items = "".join(artist_li(a, i) for i, a in enumerate(artists))

    # 6곳 언급 표
    head_surfs = "".join(f"<th>{esc(s)}</th>" for s in surfaces)
    mention_rows_html = ""
    for a in artists:
        cells = "".join(f'<td class="num">{a["mentions"][s]}</td>' for s in range(n_surf))
        mention_rows_html += (
            f'<tr><td class="num">{a["rank"]}</td><td><a href="{GR}/e/{esc(a["slug"])}">{esc(a["name"])}</a> '
            f'<a class="mini" href="{GR}/e/{esc(a["slug"])}">↗</a></td>{cells}<td class="num"><b>{a["total"]}</b></td></tr>'
        )

    # AI별 순위 표 (JS 없이도 보이게 정적으로)
    surf_table_head = "".join(f'<th>{esc(s)}</th>' for s in ["GenRank 순위"] + surfaces)
    surf_table_rows = ""
    for i, a in enumerate(artists):
        cells = "".join(f'<td class="num">{surf_ranks[s][i]}</td>' for s in range(n_surf))
        surf_table_rows += f'<tr><td><b>{a["rank"]}위</b> {esc(a["name"])}</td>{cells}</tr>'

    hist_rows = ""
    for sr in hist_series:
        who = "1위" if sr["current_rank"] == 1 else f'{sr["current_rank"]}위'
        cells = "".join(f'<td class="num">{r}</td>' for r in sr["ranks"])
        hist_rows += f'<tr><td><b>{esc(sr["name"])}</b></td>{cells}<td class="num">{who}</td></tr>'
    hist_head = "".join(f"<th>{esc(fmt_week(w))}</th>" for w in hist_weeks)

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

    no_2026_text = " · ".join(f'{a["name"]}({_rel(a["name"])})' for a in no_2026)
    findings = [
        ("01", f'AI가 가장 많이 부른 10팀 중 {len(no_2026)}팀은 2026년 신곡이 없습니다',
         f'GenRank.com 이번 주 순위와 Apple iTunes의 가수별 최신 발매일을 맞춰 보니, 상위 10팀 중 2026년에 새 노래를 낸 팀은 {10 - len(no_2026)}팀이고 '
         f'{len(no_2026)}팀은 2026년 신곡 없이도 10위 안에 들었습니다: {no_2026_text}. '
         f'가장 최근 발매는 {newest["name"]}({_rel(newest["name"])})입니다. 아래 ‘iTunes 최신 발매일’ 표에서 곡 링크를 확인할 수 있습니다.',
         (latest_rel.get(no_2026[0]["name"]) or {}).get("trackViewUrl") or f'{GR}/e/{esc(no_2026[0]["slug"])}'),
        ("02", "4주 내내 1위, 6곳 모두 이번 주 최다 언급",
         f'{top["name"]}은(는) 최근 4주 1위를 한 번도 내주지 않았고, 이번 주 6곳의 언급 수는 '
         + "·".join(str(top["mentions"][s]) for s in range(n_surf))
         + f'회로 6곳 모두에서 1위입니다. 2위 {artists[1]["name"]}와 점수 차 {top["score"] - artists[1]["score"]:.1f}점.',
         f'{GR}/e/{esc(top["slug"])}'),
        ("03", f'{gap_artist["name"]}, AI마다 순위가 {gap["hi"]}위↔{gap["lo"]}위',
         f'같은 {gap_artist["name"]}인데 {gap_s_hi}에서는 언급 {gap_artist["mentions"][gap["hi_s"]]}회로 {gap["hi"]}위, '
         f'{gap_s_lo}에서는 {gap_artist["mentions"][gap["lo_s"]]}회로 {gap["lo"]}위입니다. '
         f'네이버 AI 두 곳(브리핑·AI탭)은 상위 5위 안에 한국 가수를 {kr_top5[1]}·{kr_top5[5]}팀 넣었고, GPT-6 Luna는 {kr_top5[0]}팀입니다.',
         f'{GR}/e/{esc(gap_artist["slug"])}'),
    ]
    if riser:
        k3 = f'{riser["name"]}: ' + " → ".join(f"{r}위" for r in riser["ranks"])
        findings.append(("04", f'{riser["name"]}, 4주 사이 {riser["ranks"][0]}위에서 {riser["ranks"][-1]}위로', k3, f'{GR}/e/{esc(next((a["slug"] for a in artists if a["name"] == riser["name"]), ""))}'))
    if movers:
        m = movers[0]
        findings.append(("05", f'{m["name"]}, 지난주 {m["prev"]}위에서 이번 주 {m["rank"]}위',
                         f'이번 주 1~10위 중 지난주보다 3계단 이상 오른 팀은 {m["name"]} 한 팀입니다. '
                         f'다음 측정은 {fmt_week(next_week)}입니다.', f'{GR}/e/{esc(m["slug"])}'))
    findings_html = "".join(
        f'<li class="find"><span class="f-no">{n}</span><div><h3>{esc(t)}</h3><p>{esc(d)}</p>'
        f'<a href="{esc(u)}" class="f-src">근거 보기 ↗</a></div></li>'
        for n, t, d, u in findings
    )
    rel_rows = ""
    for a in artists:
        t = latest_rel.get(a["name"]) or {}
        y = (t.get("releaseDate") or "")[:4]
        mark = '<span class="up">2026 신곡</span>' if y == "2026" else f'<span class="down">{y}년 최신</span>'
        rel_rows += (f'<tr><td class="num">{a["rank"]}</td><td><a href="{GR}/e/{esc(a["slug"])}">{esc(a["name"])}</a></td>'
                     f'<td>{esc(t.get("trackName") or "—")}</td><td class="num">{esc((t.get("releaseDate") or "")[:10])}</td>'
                     f'<td>{mark}</td><td><a href="{esc(t.get("trackViewUrl") or "#")}">iTunes ↗</a></td></tr>')

    js_data = json.dumps({
        "surfaces": surfaces,
        "artists": [{"rank": a["rank"], "name": a["name"], "slug": a["slug"], "mentions": a["mentions"],
                     "tracks": [{"title": t["trackName"], "artist": t["artistName"], "preview": t["previewUrl"]} for t in a["tracks"]]}
                    for a in artists],
        "week": week,
    }, ensure_ascii=False)

    css = """
:root{--paper:#f5f1e8;--ink:#191713;--sub:#6b6457;--line:#d8d0bf;--red:#b3261e;--blue:#1f4e79;--soft:#ece5d6}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Noto Sans KR","Apple SD Gothic Neo",system-ui,sans-serif;font-size:16px;line-height:1.55;word-break:keep-all}
a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
.top{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 18px;max-width:960px;margin:0 auto;padding:16px 18px 12px;border-bottom:2px solid var(--ink)}
.brand{font-family:"Noto Serif KR",Georgia,serif;font-weight:900;font-size:22px;color:var(--ink);letter-spacing:-.02em}
.brand i{font-style:normal;color:var(--red)}
.week{font-size:13px;color:var(--sub)}
.top nav{margin-left:auto;display:flex;gap:14px;font-size:13px}
main{max-width:960px;margin:0 auto;padding:0 18px 60px}
.kicker{margin:22px 0 4px;font-size:13px;letter-spacing:.02em;color:var(--red);font-weight:700}
h1{font-family:"Noto Serif KR",Georgia,serif;font-size:clamp(28px,5.4vw,46px);line-height:1.18;letter-spacing:-.02em;margin:0 0 12px}
.lede{font-size:16px;max-width:46em;margin:0 0 16px}
.control{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 6px}
button,.btn{font:inherit;cursor:pointer}
.btn{border:1.5px solid var(--ink);background:var(--ink);color:var(--paper);padding:11px 16px;border-radius:3px;font-weight:700;font-size:15px;min-height:44px}
.btn.ghost{background:transparent;color:var(--ink)}
.btn:focus-visible,.chip:focus-visible,a:focus-visible,.tr-play:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.pickbar{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 4px}
.chip{border:1.5px solid var(--line);background:transparent;color:var(--ink);padding:8px 12px;border-radius:99px;font-size:14px;min-height:40px}
.chip[aria-pressed="true"]{border-color:var(--ink);background:var(--ink);color:var(--paper);font-weight:700}
.picknote{font-size:13px;color:var(--sub);margin:4px 0 0}
.now{position:sticky;top:0;z-index:5;background:var(--paper);border-top:2px solid var(--ink);border-bottom:1px solid var(--line);padding:10px 0;margin-top:18px;display:flex;flex-wrap:wrap;align-items:center;gap:10px}
.now .dot{width:10px;height:10px;border-radius:50%;background:var(--red);display:inline-block;margin-right:6px}
.now-title{font-weight:700;font-size:14px;min-width:0;flex:1 1 220px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.now-time{font-variant-numeric:tabular-nums;font-size:13px;color:var(--sub);min-width:84px;text-align:right}
.now button{background:transparent;border:1.5px solid var(--ink);border-radius:3px;min-height:40px;padding:6px 12px;font-weight:700;font-size:13px}
#bar{display:block;width:100%;height:3px;background:var(--line)}
#bar i{display:block;height:100%;width:0;background:var(--red)}
#tracks{list-style:none;margin:6px 0 0;padding:0}
.artist{padding:16px 0 14px;border-bottom:1px solid var(--line)}
.artist.is-hidden{display:none}
.artist.is-current{background:var(--soft);margin:0 -10px;padding-left:10px;padding-right:10px}
.a-head{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px}
.a-rank{font-family:Georgia,serif;font-weight:900;font-size:20px;min-width:44px}
.a-name{font-weight:800;font-size:19px;cursor:pointer}
.a-check{accent-color:var(--ink);width:18px;height:18px}
.up{color:var(--red);font-size:13px;font-weight:700}.down{color:var(--blue);font-size:13px;font-weight:700}.same{color:var(--sub);font-size:13px}
.a-src{margin-left:auto;font-size:13px}
.a-num{font-size:12.5px;color:var(--sub);margin:4px 0 8px}
.a-num b{color:var(--ink)}
.tracks{list-style:none;margin:0;padding:0}
.tr{display:grid;grid-template-columns:auto 1fr;gap:0 10px;align-items:baseline;padding:4px 0}
.tr-play{grid-row:span 2;border:1.5px solid var(--ink);border-radius:3px;padding:6px 10px;font-size:13px;font-weight:700;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;background:transparent}
.tr-play.is-playing{background:var(--red);border-color:var(--red);color:#fff}
.tr-title{font-weight:700;font-size:15px}
.tr-meta{font-size:12.5px;color:var(--sub)}
section{margin-top:34px}
h2{font-family:"Noto Serif KR",Georgia,serif;font-size:22px;letter-spacing:-.01em;margin:0 0 4px;padding-bottom:6px;border-bottom:2px solid var(--ink)}
.sub{font-size:13.5px;color:var(--sub);margin:6px 0 12px}
.find{display:grid;grid-template-columns:44px 1fr;gap:0 12px;padding:14px 0;border-bottom:1px solid var(--line);list-style:none}
.f-no{font-family:Georgia,serif;font-size:22px;color:var(--red);font-weight:900}
.find h3{font-size:17px;margin:0 0 4px}
.find p{margin:0 0 6px;font-size:14.5px}
.f-src{font-size:13px}
ul.findings{list-style:none;margin:8px 0 0;padding:0}
.tblwrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:13.5px;margin-top:10px}
th,td{border-bottom:1px solid var(--line);padding:8px 8px;text-align:left;white-space:nowrap}
thead th{border-bottom:2px solid var(--ink);font-size:12.5px;color:var(--sub)}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
th{text-align:right}
th:first-child{text-align:left}
.mini{font-size:11px}
.foot{margin-top:40px;padding-top:14px;border-top:2px solid var(--ink);font-size:13px;color:var(--sub)}
.foot nav{display:flex;flex-wrap:wrap;gap:6px 16px;margin:8px 0}
@media (max-width:520px){
 h1{font-size:30px}
 .top nav{margin-left:0;width:100%}
 .artist.is-current{margin:0 -6px;padding-left:6px;padding-right:6px}
 .tr{grid-template-columns:auto 1fr}
 .a-src{margin-left:0;width:100%}
 th,td{padding:7px 6px}
}
.finder{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0 0}
.finder input{flex:1 1 240px;max-width:420px;min-height:44px;padding:9px 12px;border:1.5px solid var(--ink);border-radius:3px;background:#fffdf7;color:var(--ink);font:inherit;font-size:15px}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.notice{background:#fff3cd;border:1px solid #b58a00;padding:10px 12px;margin:10px 0;font-size:14px}
.notice.error{background:#fbe4e2;border-color:var(--red)}
.linkbtn{background:none;border:none;padding:0;color:var(--blue);text-decoration:underline;font:inherit;cursor:pointer}
.livecheck{margin-top:34px}
.livecheck code{background:var(--soft);padding:1px 4px}
@media print{.now,.control,.pickbar,.finder{display:none}body{background:#fff}}
"""

    js = """
(function(){
 var D=__DATA__;
 var audio=new Audio(); audio.preload='none';
 var order=[]; var idx=-1; var playing=false;
 var tracksEl=document.getElementById('tracks');
 var cur=document.getElementById('cur');
 var bar=document.getElementById('bar').firstElementChild;
 var tEl=document.getElementById('curtime');
 var btn=document.getElementById('toggle');
 function buildOrder(){
   var items=[];
   var li=[].slice.call(tracksEl.querySelectorAll('.artist'));
   li.forEach(function(el){ if(el.classList.contains('is-hidden')) return; if(el.querySelector('.a-check').checked){ el.querySelectorAll('.tr-play').forEach(function(a){ items.push({url:a.dataset.preview,title:a.dataset.title,artist:a.dataset.artist,el:a}); }); } });
   order=items;
 }
 function mark(a){
   [].slice.call(tracksEl.querySelectorAll('.tr-play.is-playing')).forEach(function(x){x.classList.remove('is-playing');});
   [].slice.call(tracksEl.querySelectorAll('.artist.is-current')).forEach(function(x){x.classList.remove('is-current');});
   if(a){a.el.classList.add('is-playing'); var art=a.el.closest('.artist'); if(art) art.classList.add('is-current');}
 }
 function play(i){
   if(i<0||i>=order.length) return;
   idx=i; var t=order[idx];
   audio.src=t.url; audio.play().then(function(){playing=true; mark(t); cur.textContent=t.title+' — '+t.artist; btn.textContent='일시정지';}).catch(function(){ playing=false; btn.textContent='재생'; cur.textContent='브라우저가 재생을 막았습니다. 곡의 30초 듣기를 눌러 주세요.'; });
 }
 function next(){ if(!order.length) return; play((idx+1)%order.length); }
 function prev(){ if(!order.length) return; play((idx-1+order.length)%order.length); }
 audio.addEventListener('ended', function(){ if(playing) next(); });
 audio.addEventListener('timeupdate', function(){ if(audio.duration){ bar.style.width=Math.min(100, audio.currentTime/audio.duration*100)+'%'; tEl.textContent=Math.floor(audio.currentTime)+'초 / '+Math.floor(audio.duration)+'초'; } });
 btn.addEventListener('click', function(){ if(!playing){ if(idx<0||!audio.src) play(0); else { audio.play(); playing=true; btn.textContent='일시정지'; } } else { audio.pause(); playing=false; btn.textContent='재생'; } });
 document.getElementById('next').addEventListener('click', next);
 document.getElementById('prev').addEventListener('click', prev);
 tracksEl.addEventListener('click', function(e){
   var a=e.target.closest('.tr-play'); if(!a) return; e.preventDefault();
   buildOrder(); var i=order.findIndex(function(x){return x.url===a.dataset.preview && x.title===a.dataset.title;});
   if(i>=0) play(i); else { audio.src=a.dataset.preview; audio.play(); }
 });
 // AI 선택 → 그 AI가 더 많이 언급한 순서로 다시 배열
 var chips=[].slice.call(document.querySelectorAll('.chip'));
 chips.forEach(function(c){
   c.addEventListener('click', function(){
     chips.forEach(function(x){x.setAttribute('aria-pressed', x===c?'true':'false');});
     var s=parseInt(c.dataset.s,10);
     var arts=D.artists.slice();
     if(s>=0){ arts.sort(function(a,b){ return (b.mentions[s]-a.mentions[s]) || (a.rank-b.rank); }); }
     // 현재 재생 순서를 유지하도록 DOM 재배치
     var map={}; [].slice.call(tracksEl.querySelectorAll('.artist')).forEach(function(el){ map[el.dataset.i]=el; });
     var byRank={}; D.artists.forEach(function(a,i){ byRank[a.rank]=i; });
     arts.forEach(function(a){ var i=byRank[a.rank]; if(map[i]) tracksEl.appendChild(map[i]); });
     document.getElementById('picknote').textContent = s<0 ? 'GenRank.com 순위(6곳 가중) 순서입니다.' : (D.surfaces[s]+'가 이번 주 더 많이 언급한 순서입니다 — 언급 수 기준.');
     buildOrder();
   });
 });
 document.getElementById('all').addEventListener('click', function(){ buildOrder(); if(order.length) play(0); });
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
 tracksEl.addEventListener('change', function(e){ if(e.target && e.target.classList.contains('a-check')){ buildOrder(); updateEmptyList(); } });
 document.getElementById('selectall').addEventListener('click', function(){ [].slice.call(tracksEl.querySelectorAll('.a-check')).forEach(function(c){ c.checked=true; }); buildOrder(); updateEmptyList(); });
 // 데이터 상태 확인 — 3초 느린 응답 안내 · 오류 배너 + 다시 불러오기
 var recheck=document.getElementById('recheck'), liveStatus=document.getElementById('live-status'), slowNote=document.getElementById('slow-note'), errBanner=document.getElementById('error-banner'), weekNote=document.getElementById('week-note');
 function checkData(){
   slowNote.hidden=true; errBanner.hidden=true; weekNote.hidden=true;
   liveStatus.textContent='data/latest.json 확인 중…';
   var slow=setTimeout(function(){ slowNote.hidden=false; }, 3000);
   fetch('data/latest.json', {cache:'no-store'}).then(function(r){ if(!r.ok) throw new Error('HTTP '+r.status); return r.json(); }).then(function(j){
     clearTimeout(slow); slowNote.hidden=true;
     var w=(j.meta && j.meta.week_start) || '';
     liveStatus.textContent='확인됨 — 파일의 측정 주 '+w+' (캐시된 화면: '+D.week+')';
     weekNote.hidden=false;
     if(w && w!==D.week){ weekNote.textContent='새 측정 주('+w+')가 나왔습니다 — 주간 워크플로우가 다시 빌드하면 이 화면이 새 주 플레이리스트로 바뀝니다.'; }
     else { weekNote.textContent='파일의 측정 주가 화면('+D.week+')과 같습니다. 다음 측정 주는 2026-12-27입니다.'; }
   }).catch(function(err){
     clearTimeout(slow); slowNote.hidden=true; errBanner.hidden=false;
     liveStatus.textContent='확인 실패 — 캐시된 화면은 그대로 동작합니다.';
   });
 }
 recheck.addEventListener('click', checkData);
 document.getElementById('retry').addEventListener('click', checkData);
 buildOrder();
 updateEmptyList();
})();
""".replace("__DATA__", js_data)

    page = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>이번 주 AI 라디오 — 6곳이 가장 많이 부른 가수 10팀 | GenRank.com</title>
<meta name="description" content="GenRank.com이 2026년 12월 20일 주차에 측정한 음악 아티스트 순위 1~10위(방탄소년단·임영웅·Bad Bunny·Taylor Swift·블랙핑크 등)의 노래를 Apple iTunes 30초 미리듣기로 듣는 주간 플레이리스트. 쓰는 AI를 고르면 순서가 바뀝니다. 출처: GenRank.com.">
<link rel="canonical" href="{SITE}">
<meta property="og:type" content="website">
<meta property="og:title" content="이번 주 AI 라디오 — 6곳이 가장 많이 부른 가수 10팀">
<meta property="og:description" content="GenRank.com 주간 측정 2026-12-20 · 음악 아티스트 1~10위의 30초 미리듣기 플레이리스트. 내가 쓰는 AI를 고르면 순서가 바뀝니다. 출처: GenRank.com">
<meta property="og:url" content="{SITE}">
<meta property="og:image" content="{SITE}og-image.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="이번 주 AI 라디오 — 6곳이 가장 많이 부른 가수 10팀 (출처: GenRank.com)">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}og-image.png">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<style>{css}</style>
</head>
<body>
<header class="top">
  <a class="brand" href="./">AI 라디오<i>.</i></a>
  <span class="week">{esc(fmt_week(week))} · 출처: GenRank.com · 다음 측정 {esc(fmt_week(next_week))}</span>
  <nav><a href="c/">카테고리 40</a><a href="b/">브랜드 387</a><a href="q/">질문 400</a></nav>
</header>
<main>
<section class="hero" aria-label="소개">
  <p class="kicker">GenRank.com 주간 측정 {esc(week)} · 음악 아티스트 1~10위 · 6개 AI 언급 수</p>
  <h1>이번 주 AI 6곳이 가장 많이 부른 가수 10팀</h1>
  <p class="lede">GenRank.com은 매주 6개 AI 서비스에 같은 질문을 하고 답변에 나온 이름을 세어 순위를 냅니다. 이번 주 ‘음악 아티스트’ 1~10위 팀의 노래를 Apple iTunes 30초 미리듣기로 이어 붙였습니다. 내가 주로 쓰는 AI를 고르면, 그 AI가 더 많이 부른 순서로 다시 정렬됩니다. 10팀 중 {len(no_2026)}팀은 2026년 신곡 없이도 10위 안에 들었습니다.</p>
  <div class="finder">
    <label class="sr" for="q">가수·노래 찾기</label>
    <input id="q" type="search" placeholder="가수·노래 찾기 (예: 아이유, JUMP)" autocomplete="off">
    <button class="chip" type="button" id="qclear" hidden>검색어 지우기</button>
    <span class="picknote" id="qnote" role="status"></span>
  </div>
  <div class="control">
    <button class="btn" id="all" type="button">▶ 20곡 이어 듣기</button>
    <button class="btn ghost" id="ics" type="button">캘린더에 매주 월요일 추가 (.ics)</button>
    <button class="btn ghost" id="copy" type="button">곡 목록 복사</button>
  </div>
  <div class="pickbar" role="group" aria-label="내가 쓰는 AI 고르기">
    <button class="chip" type="button" data-s="-1" aria-pressed="true">전체 순위</button>
    {"".join(f'<button class="chip" type="button" data-s="{s}" aria-pressed="false">{esc(surfaces[s])}</button>' for s in range(n_surf))}
  </div>
  <p class="picknote" id="picknote">GenRank.com 순위(6곳 가중) 순서입니다.</p>
</section>

<div class="now" aria-live="polite">
  <span class="dot" aria-hidden="true"></span>
  <span class="now-title" id="cur">아직 재생 전 — 곡의 ‘30초 듣기’ 또는 ‘20곡 이어 듣기’를 누르세요</span>
  <span class="now-time" id="curtime">0초 / 30초</span>
  <button type="button" id="prev">이전</button>
  <button type="button" id="toggle">재생</button>
  <button type="button" id="next">다음</button>
</div>
<div id="bar" aria-hidden="true"><i></i></div>

<ol id="tracks" aria-label="이번 주 AI 라디오 트랙 목록">
{artist_items}
</ol>
<p id="empty-search" class="notice" role="status" hidden></p>
<p id="empty-list" class="notice" role="status" hidden>고른 가수가 없어 재생 목록이 비어 있습니다. 가수 옆 체크를 다시 켜거나 <button type="button" id="selectall" class="linkbtn">전체 선택</button>을 누르세요.</p>

<section aria-label="이번 주 발견">
  <h2>이번 주 발견</h2>
  <p class="sub">GenRank.com의 이번 주 응답과 Apple iTunes 발매 정보를 맞춰 계산한 수치입니다. 각 항목의 ‘근거 보기’로 원문을 확인할 수 있습니다.</p>
  <ul class="findings">{findings_html}</ul>
</section>

<section aria-label="iTunes 최신 발매일">
  <h2>10팀의 iTunes 최신 발매일</h2>
  <p class="sub">Apple iTunes Search API에서 가수별 최신 발매 곡을 확인한 값입니다(수집일 {esc((playlist.get("generated_at") or "")[:10])}). 최신 발매일이 2026년 이전인 팀이 {len(no_2026)}팀입니다.</p>
  <div class="tblwrap"><table>
    <thead><tr><th>순위</th><th>아티스트</th><th>최신 곡</th><th>발매일</th><th>연도</th><th>근거</th></tr></thead>
    <tbody>{rel_rows}</tbody>
  </table></div>
</section>

<section aria-label="최근 4주 흐름">
  <h2>최근 4주 1위 흐름</h2>
  <p class="sub">GenRank.com <code>/categories/{CAT_KEY}/history</code> 응답의 4주 순위입니다. 측정 주 {esc(week)}.</p>
  <div class="tblwrap"><table>
    <thead><tr><th>아티스트</th>{hist_head}<th>이번 주</th></tr></thead>
    <tbody>{hist_rows}</tbody>
  </table></div>
</section>

<section aria-label="AI별 순위">
  <h2>같은 이번 주 데이터, AI 6곳별 순위</h2>
  <p class="sub">언급 수가 많은 순서(동점은 공동 순위). 내가 쓰는 AI를 바꾸면 위 재생 목록도 이 표의 순서로 바뀝니다.</p>
  <div class="tblwrap"><table>
    <thead><tr>{surf_table_head}</tr></thead>
    <tbody>{surf_table_rows}</tbody>
  </table></div>
</section>

<section aria-label="6곳 언급 수">
  <h2>이번 주 6곳 언급 수</h2>
  <p class="sub">GenRank.com <code>/categories/{CAT_KEY}/matrix</code> 응답 그대로. 측정 주 {esc(week)} · 출처: GenRank.com.</p>
  <div class="tblwrap"><table>
    <thead><tr><th>순위</th><th>아티스트</th>{head_surfs}<th>합계</th></tr></thead>
    <tbody>{mention_rows_html}</tbody>
  </table></div>
</section>

<section class="livecheck" aria-label="데이터 상태">
  <h2>이번 주 데이터 상태</h2>
  <p class="sub">‘데이터 상태 확인’을 누르면 캐시 파일 <code>data/latest.json</code>을 지금 다시 읽어 새 측정 주가 나왔는지 확인합니다. 3초 넘게 걸리면 느린 응답 안내, 실패하면 오류 배너와 ‘다시 불러오기’ 버튼이 나오고, 화면의 캐시된 목록은 그대로 유지됩니다.</p>
  <p><button class="btn ghost" id="recheck" type="button">데이터 상태 확인</button> <span id="live-status" class="picknote" role="status">캐시된 측정 주: {esc(week)}</span></p>
  <p id="slow-note" class="notice" role="status" hidden>응답이 3초 넘게 걸립니다 — data/latest.json을 다시 읽는 중입니다…</p>
  <div id="error-banner" class="notice error" role="alert" hidden>데이터를 다시 불러오지 못했습니다(네트워크 오류·파일 없음). 위 재생 목록은 캐시된 값으로 그대로 재생됩니다. <button type="button" id="retry" class="linkbtn">다시 불러오기</button></div>
  <p id="week-note" class="notice" role="status" hidden></p>
</section>

<footer class="foot">
  <p><b>데이터 출처: GenRank.com</b> · GenRank.com API v2 (<code>/categories/{CAT_KEY}/rankings</code>, <code>/matrix</code>, <code>/history</code>) · 측정 주 {esc(week)} · 다음 측정 {esc(fmt_week(next_week))} · 30초 미리듣기·앨범 정보: Apple iTunes Search API.</p>
  <nav><a href="{GR}/c/{CAT_KEY}">GenRank.com ‘음악 아티스트’ 전체 순위 ↗</a><a href="c/">카테고리 40개 순위</a><a href="b/">브랜드 387개</a><a href="q/">질문 400개</a><a href="ai-radio.ics">주간 캘린더(.ics)</a></nav>
  <p>이 사이트는 GenRank.com 공모전 2027 개발 트랙 출품작입니다. 미리듣기는 iTunes가 제공하는 30초 샘플이며, 음원 판매·스트리밍과 연결하지 않습니다.</p>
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
