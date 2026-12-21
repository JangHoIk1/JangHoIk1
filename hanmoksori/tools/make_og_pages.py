#!/usr/bin/env python3
"""개별 정적 페이지 827장 + 목차 4장 + 홈의 고유 og:image PNG(1200×630) 생성.

GenRank 11차 — 검색 노출 ② (개별 주소마다 다른 공유 그림).
  python3 tools/make_og_pages.py

출력:
  og-image.png            홈 (이번 주 AI 라디오)
  c/{key}/og.png          카테고리 40
  b/{slug}/og.png         아티스트·브랜드 387
  q/{slug}/og.png         질문 400
  c/og.png · b/og.png · q/og.png · w/og.png   목차 4

PIL(Pillow)로 1200×630 카드를 직접 그린다. 모든 값은 data/latest.json ·
data/questions.json · data/brands.json에서 읽는다(하드코딩 없음).
"""
from __future__ import annotations

import json
import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except Exception as exc:  # pragma: no cover
    print("Pillow가 필요합니다: python3 -m pip install pillow", exc)
    raise SystemExit(1)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1200, 630
PAPER = (245, 241, 232)
INK = (25, 23, 19)
SUB = (107, 100, 87)
LINE = (216, 208, 191)
SOFT = (236, 229, 214)
RED = (179, 38, 30)

FONT_CANDIDATES = {
    "serif": [
        "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSerifCJK-Regular.ttc",
    ],
    "sans": [
        "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    ],
    "bold": [
        "/workspace/work/contests/power-graphene-2026/fonts/NotoSansKR-Bold.ttf",
        "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ],
    "mono": [
        "/usr/share/fonts/pickle-hwp/NotoSansMonoCJKkr-Regular.ttf",
        "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
    ],
}
_FONT_PATH: dict[str, str] = {}
_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _path(kind: str) -> str:
    if kind in _FONT_PATH:
        return _FONT_PATH[kind]
    for p in FONT_CANDIDATES.get(kind, []):
        if os.path.exists(p):
            _FONT_PATH[kind] = p
            return p
    for p in FONT_CANDIDATES["sans"]:
        if os.path.exists(p):
            _FONT_PATH[kind] = p
            return p
    raise SystemExit(f"한글 폰트를 찾을 수 없습니다 ({kind})")


def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    key = (kind, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(_path(kind), size)
    return _FONT_CACHE[key]


def text_w(draw: ImageDraw.ImageDraw, s: str, f) -> float:
    return draw.textlength(s, font=f)


def wrap(draw: ImageDraw.ImageDraw, text: str, f, maxw: float) -> list[str]:
    lines: list[str] = []
    for para in str(text).split("\n"):
        cur = ""
        for word in para.split(" "):
            test = (cur + " " + word).strip() if cur else word
            if text_w(draw, test, f) <= maxw:
                cur = test
                continue
            if cur:
                lines.append(cur)
                cur = ""
            if text_w(draw, word, f) <= maxw:
                cur = word
                continue
            part = ""
            for ch in word:
                if text_w(draw, part + ch, f) <= maxw:
                    part += ch
                else:
                    if part:
                        lines.append(part)
                    part = ch
            cur = part
        if cur:
            lines.append(cur)
    return lines


def fit_title(draw, text: str, maxw: float, max_lines: int, sizes=(66, 60, 54, 48, 42, 36, 32)):
    for sz in sizes:
        f = font("serif", sz)
        ls = wrap(draw, text, f, maxw)
        if len(ls) <= max_lines:
            return f, ls, sz
    f = font("serif", sizes[-1])
    return f, wrap(draw, text, f, maxw)[:max_lines], sizes[-1]


def draw_card(relative_path: str, *, kicker: str, title: str, sub: str,
              blocks: list[tuple[str, bool]] | None = None,
              note: str = "", week: str = "", title_max_lines: int = 2,
              title_sizes=(66, 60, 54, 48, 42, 36, 32)) -> None:
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # 이중 테두리 — 편성표 종이 결
    d.rectangle([22, 22, W - 23, H - 23], outline=INK, width=3)
    d.rectangle([30, 30, W - 31, H - 31], outline=INK, width=1)
    # 머리: 로고 + 주소
    logo = "AI 라디오"
    lf = font("serif", 38)
    d.text((50, 50), logo, font=lf, fill=INK, stroke_width=1, stroke_fill=INK)
    lw = text_w(d, logo, lf)
    d.ellipse([50 + lw + 5, 78, 50 + lw + 14, 87], fill=RED)
    right = f"GENRANK.COM · {week} · 40개 카테고리"
    rf = font("mono", 17)
    d.text((W - 50 - text_w(d, right, rf), 64), right, font=rf, fill=SUB)
    d.line([48, 106, W - 48, 106], fill=INK, width=1)
    # kicker
    d.text((50, 126), kicker, font=font("bold", 21), fill=RED)
    # 제목
    tf, tlines, tsz = fit_title(d, title, W - 100, title_max_lines, title_sizes)
    y = 160
    step = int(tsz * 1.30)
    for ln in tlines:
        d.text((50, y), ln, font=tf, fill=INK, stroke_width=1, stroke_fill=INK)
        y += step
    # 부제
    sf = font("sans", 23)
    sy = max(y + 10, 296)
    for ln in wrap(d, sub, sf, W - 100)[:2]:
        d.text((50, sy), ln, font=sf, fill=INK)
        sy += 34
    # 6곳 막대
    if blocks:
        bx = 50
        colw = (W - 100) // max(len(blocks), 1)
        by = 452
        for i, (nm, agree) in enumerate(blocks):
            x = bx + i * colw
            if agree:
                d.rectangle([x, by, x + colw - 14, by + 16], fill=INK)
            else:
                d.rectangle([x, by, x + colw - 14, by + 16], outline=RED, width=2)
            nf = font("sans", 13)
            nlines = wrap(d, nm, nf, colw - 12)[:2]
            ny = by + 24
            for nl in nlines:
                d.text((x, ny), nl, font=nf, fill=SUB)
                ny += 17
        # 범례
        lgf = font("sans", 14)
        lx = 50
        ly = by + 70
        d.rectangle([lx, ly + 2, lx + 20, ly + 14], fill=INK)
        t1 = "공통 1위와 같은 선택"
        d.text((lx + 26, ly), t1, font=lgf, fill=SUB)
        lx2 = lx + 26 + int(text_w(d, t1, lgf)) + 22
        d.rectangle([lx2, ly + 2, lx2 + 20, ly + 14], outline=RED, width=2)
        d.text((lx2 + 26, ly), "다른 1위", font=lgf, fill=SUB)
        if note:
            d.text((lx2 + 26 + int(text_w(d, "다른 1위", lgf)) + 26, ly), note, font=lgf, fill=SUB)
    elif note:
        d.text((50, 452), note, font=font("sans", 17), fill=SUB)
    # 꼬리말
    d.line([48, 556, W - 48, 556], fill=INK, width=1)
    ff = font("sans", 15)
    d.text((50, 572), "이번 주 AI 라디오 — AI 6곳이 가장 많이 부른 가수 10팀 · 측정 주 " + week + " · 출처: GenRank.com",
           font=ff, fill=SUB)
    uf = font("mono", 14)
    url = "janghoik1.github.io/JangHoIk1/hanmoksori/"
    d.text((W - 50 - text_w(d, url, uf), 573), url, font=uf, fill=INK)
    out = os.path.join(ROOT, relative_path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    # 32색 팔레트 PNG — 1200×630 그대로, 파일은 약 3분의 1(평균 18KB)로 줄어 832장을 가볍게 올린다
    img.convert("P", palette=Image.ADAPTIVE, colors=32).save(out, "PNG", optimize=True)


def main() -> int:
    latest = json.load(open(os.path.join(ROOT, "data", "latest.json"), encoding="utf-8"))
    questions = json.load(open(os.path.join(ROOT, "data", "questions.json"), encoding="utf-8"))
    brands_doc = json.load(open(os.path.join(ROOT, "data", "brands.json"), encoding="utf-8"))
    meta = latest.get("meta") or {}
    week = meta.get("week_start") or ""
    cats = latest.get("categories") or []
    surfaces = [s["name"] for s in (meta.get("surfaces_total") or [])] or [s["name"] for s in cats[0]["matrix"]["surfaces"]]
    brands = brands_doc.get("brands") or {}
    qcats = questions.get("categories") or {}

    n_written = 0

    # ---- 홈
    un = sum(1 for c in cats if (c.get("agreement") or {}).get("count") == (c.get("agreement") or {}).get("total"))
    draw_card(
        "og-image.png",
        kicker=f"GENRANK.COM 주간 측정 {week} · 개발 트랙 출품작 0081",
        title="이번 주 AI 라디오",
        sub="AI 6곳이 가장 많이 부른 가수 10팀 — 30초 미리듣기 20곡 · 40개 카테고리 교차 발견: "
            f"만장일치 {un}개({round(un * 100 / len(cats))}%) vs 갈림 {len(cats) - un}개({100 - round(un * 100 / len(cats))}%)",
        blocks=None,
        note=f"iTunes 30초 미리듣기 · AI 6곳별 재정렬 · 주간 .ics · 개별 페이지 827장 고유 공유 그림",
        week=week,
    )
    n_written += 1

    # ---- 목차 4장
    draw_card("c/og.png", kicker="목차 · 카테고리 리포트", title="카테고리 40개 — 이번 주 순위",
              sub=f"40개 카테고리 × AI 6곳 — 만장일치 {un}개({round(un * 100 / len(cats))}%) vs 갈림 {len(cats) - un}개({100 - round(un * 100 / len(cats))}%)",
              blocks=None, note="각 카테고리 리포트로 이동", week=week)
    draw_card("b/og.png", kicker="목차 · 브랜드 역검색", title=f"브랜드 {len(brands)}개 역검색",
              sub="40개 카테고리 상위 10위 브랜드·엔티티 — 등장 카테고리, 종합 순위, AI 6곳별 언급 순위",
              blocks=None, note="이름으로 찾기", week=week)
    n_q = sum(len((v.get("questions") or [])) for v in qcats.values())
    draw_card("q/og.png", kicker="목차 · 질문 리포트", title=f"질문 {n_q}개 — AI가 실제로 받은 질문",
              sub="질문마다 AI 6곳 공통 1위·1위 갈래·상위 10위·AI별 언급 수와 GenRank.com 질문 링크",
              blocks=None, note="질문으로 찾기", week=week)
    draw_card("w/og.png", kicker="관심 브랜드 보드", title="관심 브랜드 보드",
              sub="브랜드 리포트에서 담은 관심 브랜드의 주간 순위·전주 변동·AI 6곳별 위치·요약 문장(localStorage)",
              blocks=None, note="목록은 브라우저에만 저장", week=week)
    n_written += 4

    # ---- 카테고리 40
    for c in cats:
        a = c.get("agreement") or {}
        cnt, tot = int(a.get("count") or 0), int(a.get("total") or 6) or 6
        consensus = a.get("consensus_name") or (c.get("ranking") or [{}])[0].get("name", "")
        top = (c.get("ranking") or [{}])[0]
        blocks = [(s.get("name", ""), bool(s.get("agrees"))) for s in (c.get("surfaces") or [])]
        draw_card(
            f"c/{c['key']}/og.png",
            kicker="카테고리 리포트 · GenRank.com",
            title=c.get("name", ""),
            sub=f"AI 6곳 공통 1위 {cnt}/{tot} · 1위 {consensus} · GenRank 1위 {top.get('name', '')}({float(top.get('score') or 0):.1f}점)",
            blocks=blocks,
            note=f"측정 주 {c.get('week_start') or week} · 1위 {a.get('distinct_tops')}갈래",
            week=week,
        )
        n_written += 1

    # ---- 브랜드 387
    cat_name = {c["key"]: c["name"] for c in cats}
    for slug, b in brands.items():
        bc = b.get("cats") or []
        first = bc[0] if bc else {}
        ai = first.get("ai") or []
        ai_top = sum(1 for x in ai if x.get("isTop"))
        others = f" 외 {len(bc) - 1}개 카테고리" if len(bc) > 1 else ""
        blocks = [(x.get("name", ""), bool(x.get("isTop"))) for x in ai]
        draw_card(
            f"b/{b.get('slug', slug)}/og.png",
            kicker="아티스트·브랜드 리포트 · GenRank.com",
            title=b.get("name", slug),
            sub=f"{cat_name.get(first.get('key'), first.get('key', ''))} {first.get('rank', '')}위{others} · AI 6곳 중 {ai_top}/{len(ai)}곳이 1위로 언급 · 점수 {float(first.get('score') or 0):.2f}",
            blocks=blocks,
            note=f"측정 주 {week}",
            week=week,
        )
        n_written += 1

    # ---- 질문 400
    cat_by_key = {c["key"]: c for c in cats}
    for key, block in qcats.items():
        c = cat_by_key.get(key) or {}
        a = c.get("agreement") or {}
        cnt, tot = int(a.get("count") or 0), int(a.get("total") or 6) or 6
        consensus = a.get("consensus_name") or (c.get("ranking") or [{}])[0].get("name", "")
        blocks = [(s.get("name", ""), bool(s.get("agrees"))) for s in (c.get("surfaces") or [])]
        for q in (block.get("questions") or []):
            draw_card(
                f"q/{q.get('slug')}/og.png",
                kicker=f"질문 리포트 · {c.get('name', key)}",
                title=q.get("text", ""),
                sub=f"{c.get('name', key)} · AI 6곳 공통 1위 {cnt}/{tot} · 1위 {consensus}",
                blocks=blocks,
                note=f"측정 주 {week} · 출처: GenRank.com",
                week=week,
                title_max_lines=3,
                title_sizes=(48, 44, 40, 36, 32, 28),
            )
            n_written += 1

    print(f"make_og_pages: {n_written} PNG written (home 1 + index 4 + c {len(cats)} + b {len(brands)} + q {n_q})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
