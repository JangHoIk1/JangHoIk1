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

    rows = []
    for c in picks:
        a = c.get("agreement") or {}
        rows.append(
            '<div class="row">'
            f'<span class="nm">{esc(c.get("name"))}</span>'
            f'<span class="bar">{segs(c)}</span>'
            f'<span class="sc">{esc(a.get("count"))}/{esc(a.get("total"))} · 편차 {100 - int(round((a.get("count") or 0) * 100 / (a.get("total") or 6)))}</span>'
            "</div>"
        )

    poster = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}
html,body{{margin:0;width:1200px;height:630px;background:#f5f1e6;color:#17211c;
  font-family:-apple-system,BlinkMacSystemFont,"Noto Sans KR","Noto Sans CJK KR","Apple SD Gothic Neo",sans-serif;}}
.frame{{position:absolute;inset:22px;border:3px double #17211c;padding:30px 42px 26px;display:flex;flex-direction:column}}
.top{{display:flex;align-items:baseline;justify-content:space-between;border-bottom:1px solid #17211c;padding-bottom:12px}}
.logo{{font-family:"Noto Serif CJK KR","Noto Serif KR",Georgia,serif;font-weight:900;font-size:52px;letter-spacing:-.03em;line-height:1}}
.logo-sub{{font-size:14px;letter-spacing:.18em;font-weight:800;color:#a23c21;font-family:monospace}}
.kick{{margin:20px 0 8px;font-size:15px;font-weight:800;letter-spacing:.12em;color:#a23c21;font-family:monospace}}
h1{{margin:0 0 12px;font-family:"Noto Serif CJK KR","Noto Serif KR",Georgia,serif;font-size:62px;line-height:1.12;letter-spacing:-.03em;font-weight:900}}
h1 em{{font-style:normal;color:#a23c21}}
.sub{{font-size:21px;line-height:1.5;color:#33413a;margin:0 0 18px;font-family:"Noto Serif CJK KR","Noto Serif KR",Georgia,serif}}
.rows{{display:flex;flex-direction:column;gap:8px;margin-top:auto}}
.row{{display:flex;align-items:center;gap:14px;border-top:1px solid #d6cdb9;padding-top:8px}}
.nm{{width:210px;font-family:"Noto Serif CJK KR","Noto Serif KR",Georgia,serif;font-weight:800;font-size:20px;white-space:nowrap}}
.bar{{display:flex;gap:3px}}
.bar i{{display:block;width:30px;height:22px;background:#d8cfbc}}
.bar i.on{{background:#2c6a4e}} .bar i.off{{background:#c1713c}}
.sc{{font-family:monospace;font-size:16px;color:#33413a}}
.foot{{display:flex;justify-content:space-between;align-items:baseline;margin-top:18px;border-top:3px double #17211c;padding-top:12px;font-size:15px;color:#5d6a61}}
.foot b{{color:#17211c}} .url{{font-family:monospace;font-size:15px;color:#17211c}}
</style></head><body><div class="frame">
  <div class="top"><span class="logo">한목소리</span><span class="logo-sub">AI 6곳 합의 · 편차 주간 리포트</span></div>
  <p class="kick">GENRANK.COM API V2 · {esc(fmt_week(meta.get("week_start")))} ({esc(meta.get("week_start"))}) · {total}개 카테고리</p>
  <h1>AI 6곳은 이번 주<br>무엇을 <em>1위</em>로 꼽았나</h1>
  <p class="sub">{total}개 카테고리 가운데 <b>{un}개</b>는 AI 6곳이 같은 1위를 꼽았고, <b>{split}개</b>는 갈렸습니다. 합의도·편차 지수와 AI별 언급 수를 한 표에서 비교합니다.</p>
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
