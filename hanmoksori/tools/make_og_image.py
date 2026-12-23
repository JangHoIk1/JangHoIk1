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
    ais = {a["name"]: a for a in (l4.get("ais") or [])}
    gem = ais.get("Gemini 3.5 Flash-Lite") or {}
    rows = []
    for nm, sc in [
        ("만장일치 = 1위 독주", f'ρ={l1.get("spearman_rho", 0):.3f} · n={l1.get("n_cats", 0)}'),
        ("이견 98번 중 종합 2위", f'{l2.get("r2", 0)}번 ({l2.get("r2_pct", 0):.1f}%)'),
        ("1위 유지율 (4주 전이)", f'{l3.get("from1", {}).get("to1", 0)}/{l3.get("from1", {}).get("n", 0)} ({l3.get("from1_keep_pct", 0):.1f}%)'),
        ("말 많은 AI의 합의율", f'Gemini 3.5 Flash-Lite {gem.get("share_pct", 0):.1f}% 언급 → {gem.get("agree_rate_pct", 0):.1f}%'),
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
h1{{margin:0 0 10px;font-family:"Noto Serif CJK KR","Noto Serif KR",Georgia,serif;font-size:53px;line-height:1.12;letter-spacing:-.03em;font-weight:900}}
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
  <div class="top"><span class="logo">한목소리</span><span class="logo-sub">차트 이상치 탐지기 · GENRANK.COM 2027</span></div>
  <p class="kick">GENRANK.COM API V2 · {esc(fmt_week(meta.get("week_start")))} ({esc(meta.get("week_start"))}) · {total}개 카테고리 × AI 6곳 · 2,400칸</p>
  <h1>이 곡, 다음 주에도<br><em>1위</em>일까 — 숨은 법칙 5개</h1>
  <p class="sub">AI 6곳 순위표 2,400칸과 4주 전이 420번에서 찾은 숨은 법칙 5개. 가수·브랜드를 고르면 롱런/반짝 확률과 내 AI가 꼽은 1위가 종합 1위까지 갈 확률이 즉시 나옵니다.</p>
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
