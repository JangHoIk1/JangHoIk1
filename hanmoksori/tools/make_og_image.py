#!/usr/bin/env python3
"""og-image.png (1200×630) 생성 — data/latest.json의 이번 주 수치로 공유 카드 이미지를 그린다.

Playwright(headless Chromium)로 1200×630 HTML 포스터를 렌더해 PNG로 저장한다.
사용 예:
  python3 tools/make_og_image.py
  python3 tools/make_og_image.py --data data/latest.json --out og-image.png
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re

from playwright.sync_api import sync_playwright

_PW_LIBS = "/workspace/.pw-libs/root/usr/lib/x86_64-linux-gnu:/workspace/.pw-libs/root/lib/x86_64-linux-gnu"
if os.path.isdir("/workspace/.pw-libs/root/usr/lib/x86_64-linux-gnu") and not os.environ.get("LD_LIBRARY_PATH"):
    os.environ["LD_LIBRARY_PATH"] = _PW_LIBS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = "/workspace/.pw-browsers/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell"


def esc(v):
    return html.escape(str(v if v is not None else ""), quote=True)


def fmt_week(w):
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", w or "")
    return f"{m.group(1)}년 {int(m.group(2))}월 {int(m.group(3))}일 주차" if m else (w or "")


def segs(cat):
    out = []
    for s in cat.get("surfaces") or []:
        cls = "on" if s.get("agrees") else "off"
        out.append(f'<i class="{cls}"></i>')
    return "".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "latest.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "og-image.png"))
    args = ap.parse_args()

    with open(args.data, encoding="utf-8") as fh:
        data = json.load(fh)
    meta = data.get("meta") or {}
    cats = data.get("categories") or []
    total = len(cats)
    un = sum(1 for c in cats if (c.get("agreement") or {}).get("total") and (c.get("agreement") or {}).get("count") == (c.get("agreement") or {}).get("total"))
    split = total - un
    by_key = {c.get("key"): c for c in cats}
    picks = [by_key.get("places-travel"), by_key.get("content-gaming"), by_key.get("products-beauty")]
    picks = [c for c in picks if c]

    ins_path = os.path.join(ROOT, "data", "insights_v14.json")
    ins = json.load(open(ins_path, encoding="utf-8")) if os.path.exists(ins_path) else {}
    l1 = ins.get("law1") or {}
    l2 = ins.get("law2") or {}
    l3 = ins.get("law3") or {}
    l4 = ins.get("law4") or {}
    l5 = ins.get("law5") or {}
    ais = {a["name"]: a for a in (l4.get("ais") or [])}
    gem = ais.get("Gemini 3.5 Flash-Lite") or {}
    music1 = next((x for x in (ins.get("detector") or []) if x.get("c") == "content-music" and x.get("r") == 1), {})
    rows = []
    for nm, sc in [
        (f'{music1.get("n", "1위")} · 만장일치 6/6', f'롱런 확률 {l3.get("from1_keep_pct", 0):.1f}% · 1위 유지 {l3.get("from1", {}).get("to1", 0)}/{l3.get("from1", {}).get("n", 0)}'),
        ("4주 전이 420번", f'1위 유지 {l3.get("from1_keep_pct", 0):.1f}% · 급등 되돌림 54.5%'),
        ("AI의 반전 픽 98번 중", f'{l2.get("r2", 0)}번({l2.get("r2_pct", 0):.1f}%)은 정확히 종합 2위'),
        ("합의가 갈릴수록 요동", f'ρ={l5.get("agree_vs_churn_rho", 0):.3f} · p={l5.get("agree_vs_churn_p", 0):.3f}' ),
    ]:
        rows.append(f'<div class="row"><span class="nm">{esc(nm)}</span><span class="sc">{esc(sc)}</span></div>')

    poster = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}
html,body{{margin:0;width:1200px;height:630px;background:#f5f1e6;color:#17211c;
  font-family:-apple-system,BlinkMacSystemFont,"Noto Sans KR","Noto Sans CJK KR","Apple SD Gothic Neo",sans-serif;}}
.frame{{position:absolute;inset:22px;border:3px double #17211c;padding:30px 42px 26px;display:flex;flex-direction:column}}
.top{{display:flex;align-items:baseline;justify-content:space-between;border-bottom:1px solid #17211c;padding-bottom:12px}}
.logo{{font-family:"Noto Serif CJK KR","Noto Serif KR",Georgia,serif;font-weight:900;font-size:52px;letter-spacing:-.03em;line-height:1}}
.logo-sub{{font-size:14px;letter-spacing:.18em;font-weight:800;color:#a23c21;font-family:monospace}}
.kick{{margin:20px 0 8px;font-size:15px;font-weight:800;letter-spacing:.12em;color:#a23c21;font-family:monospace}}
h1{{margin:0 0 10px;font-family:"Noto Serif CJK KR","Noto Serif KR",Georgia,serif;font-size:46px;line-height:1.14;letter-spacing:-.03em;font-weight:900}}
h1 em{{font-style:normal;color:#a23c21}}
.sub{{font-size:19px;line-height:1.48;color:#33413a;margin:0 0 12px;font-family:"Noto Serif CJK KR","Noto Serif KR",Georgia,serif}}
.rows{{display:flex;flex-direction:column;gap:2px;margin-top:auto}}
.row{{display:flex;align-items:center;gap:14px;border-top:1px solid #d6cdb9;padding-top:6px}}
.nm{{width:300px;font-family:"Noto Serif CJK KR","Noto Serif KR",Georgia,serif;font-weight:800;font-size:19px;white-space:nowrap}}
.bar{{display:flex;gap:3px}}
.bar i{{display:block;width:30px;height:22px;background:#d8cfbc}}
.bar i.on{{background:#2c6a4e}} .bar i.off{{background:#c1713c}}
.sc{{font-family:monospace;font-size:15px;color:#33413a}}
.foot{{display:flex;justify-content:space-between;align-items:baseline;margin-top:10px;border-top:3px double #17211c;padding-top:8px;font-size:14px;color:#5d6a61}}
.foot b{{color:#17211c}} .url{{font-family:monospace;font-size:15px;color:#17211c}}
</style></head><body><div class="frame">
  <div class="top"><span class="logo">한목소리</span><span class="logo-sub">이번 주 AI 라디오 · GENRANK.COM 2027</span></div>
  <p class="kick">GENRANK.COM API V2 · {esc(fmt_week(meta.get("week_start")))} ({esc(meta.get("week_start"))}) · {total}개 카테고리 × AI 6곳 · 2,400칸</p>
  <h1>이번 주 AI 라디오 —<br><em>AI 6곳의 숨은 법칙</em>으로 듣는 10팀 20곡</h1>
  <p class="sub">AI 6곳이 가장 많이 부른 가수 10팀의 노래 20곡을 첫 화면에서 누르면 바로 이어 듣는 30초 미리듣기 라디오. 첫 화면 바로 아래 인라인 근거 스트립이 숨은 법칙 5개의 수치(ρ·p·n·배수)와 AI 6곳 갈린 순위 범위를 접지 않고 보여 줍니다.</p>
  <div class="rows">{"".join(rows)}</div>
  <div class="foot"><span><b>데이터 출처: GenRank.com</b> · 측정 주 {esc(meta.get("week_start"))}</span><span class="url">janghoik1.github.io/JangHoIk1/hanmoksori/</span></div>
</div></body></html>"""

    with sync_playwright() as p:
        launch_kwargs = {"headless": True, "args": ["--no-sandbox"]}
        exe = os.environ.get("HANMOKSORI_CHROMIUM", EXE)
        if os.path.exists(exe):
            launch_kwargs["executable_path"] = exe
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        page.set_content(poster, wait_until="load")
        page.wait_for_timeout(300)
        page.screenshot(path=args.out, clip={"x": 0, "y": 0, "width": 1200, "height": 630})
        browser.close()
    print(f"make_og_image: {args.out} (1200x630)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
