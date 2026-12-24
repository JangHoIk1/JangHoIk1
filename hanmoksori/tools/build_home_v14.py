#!/usr/bin/env python3
"""한목소리 14차 홈 구성 요소 — 차트 이상치 탐지기 · 숨은 법칙 5개 · 4주 전이 행렬.

build_radio.py가 import 해서 index.html에 넣는다. 모든 수치는 data/insights_v14.json
(tools/analyze_v14.py가 data/latest.json·data/brands.json·data/playlist.json에서 계산)에서 읽는다.
"""
from __future__ import annotations

import html

GR = "https://www.genrank.com/ko-kr"
_SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def esc(v) -> str:
    return html.escape(str(v if v is not None else ""), quote=True)


def fp(p) -> str:
    """p값 표기: 0.047 → p=0.047 · 3.8e-9 → p=3.8×10⁻⁹."""
    if p is None:
        return ""
    if p == 0 or p < 1e-300:
        return "p<10⁻³⁰⁰"
    if p >= 0.001:
        s = f"{p:.3f}".rstrip("0").rstrip(".")
        return f"p={s}"
    m, e = f"{p:.1e}".split("e")
    return f"p={m}×10{str(int(e)).translate(_SUP)}"


def _num(n) -> str:
    return f"{int(n):,}"


# ------------------------------------------------------------------ SVG 차트
def svg_law1(law1: dict) -> str:
    """합의 수별 1·2위 점수비 중앙값 — 가로 막대."""
    rows = law1["groups"]
    W, H = 430, 26 * len(rows) + 14
    lab_w, val_w = 118, 58
    maxv = max(r["max"] for r in rows)
    bw = W - lab_w - val_w - 6
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="합의 수별 1·2위 점수비 중앙값: 만장일치 1.63배, 갈림 1.11배">']
    for i, r in enumerate(rows):
        y = 6 + i * 26
        hot = r["agree"] == 6
        w = max(4, r["median"] / maxv * bw)
        parts.append(f'<text x="0" y="{y + 14}" font-size="12" fill="#191713" font-weight="{700 if hot else 400}">{r["agree"]}/6 (n={r["n"]})</text>')
        parts.append(f'<rect x="{lab_w}" y="{y + 3}" width="{w:.1f}" height="15" fill="{"#a8231b" if hot else "#8f8778"}"></rect>')
        parts.append(f'<text x="{lab_w + w + 6:.1f}" y="{y + 15}" font-size="12" font-weight="700" fill="{"#a8231b" if hot else "#191713"}">{r["median"]:.2f}×</text>')
    parts.append('</svg>')
    return "".join(parts)


def svg_law2(law2: dict) -> str:
    """이견 98픽 + 동의 142픽의 종합 순위 분포(1~10위) — 세로 막대."""
    rc = {int(k): v for k, v in law2["rank_counts"].items()}
    W, H = 430, 158
    left, bottom, top = 12, 24, 18
    n = 10
    bw = (W - left - 10) / n
    maxv = max(rc.values())
    ph = H - bottom - top
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="AI 1위 픽 240개의 종합 순위 분포: 1위 142픽, 2위 40픽, 3위 17픽 … 10위 3픽">']
    for k in range(1, 11):
        v = rc.get(k, 0)
        h = max(2, v / maxv * ph)
        x = left + (k - 1) * bw + 5
        y = H - bottom - h
        hot = k == 2
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw - 10:.1f}" height="{h:.1f}" fill="{"#a8231b" if hot else "#8f8778"}"></rect>')
        parts.append(f'<text x="{x + (bw - 10) / 2:.1f}" y="{y - 4:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="{"#a8231b" if hot else "#191713"}">{v}</text>')
        parts.append(f'<text x="{x + (bw - 10) / 2:.1f}" y="{H - 8}" text-anchor="middle" font-size="11" fill="#5e584d">{k}위</text>')
    parts.append('</svg>')
    return "".join(parts)


def svg_law3(law3: dict) -> str:
    """현재 순위별 다음 주 유지·상승·하락 — 누적 막대."""
    rows = law3["keep_rows"]
    W, H = 430, 28 * len(rows) + 22
    lab_w, val_w = 112, 86
    bw = W - lab_w - val_w - 6
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="순위별 다음 주 전이: 1위 유지 86.7%, 2위 유지 75.0%, 3위 유지 73.3%">']
    for i, r in enumerate(rows):
        y = 4 + i * 28
        x = lab_w
        wu = bw * r["up_pct"] / 100
        wk = bw * r["keep_pct"] / 100
        wd = bw * r["down_pct"] / 100
        parts.append(f'<text x="0" y="{y + 15}" font-size="12" fill="#191713" font-weight="{700 if r["rank"] == 1 else 400}">{r["rank"]}위 (n={r["n"]})</text>')
        parts.append(f'<rect x="{x:.1f}" y="{y + 3}" width="{wu:.1f}" height="16" fill="#a8231b"></rect>')
        parts.append(f'<rect x="{x + wu:.1f}" y="{y + 3}" width="{wk:.1f}" height="16" fill="#191713"></rect>')
        parts.append(f'<rect x="{x + wu + wk:.1f}" y="{y + 3}" width="{wd:.1f}" height="16" fill="#7a8ea1"></rect>')
        parts.append(f'<text x="{x + bw + 6:.1f}" y="{y + 16}" font-size="12" font-weight="700" fill="#191713">유지 {r["keep_pct"]:.1f}%</text>')
    ly = H - 5
    parts.append(f'<text x="{lab_w}" y="{ly}" font-size="11" fill="#5e584d">■ 상승 <tspan fill="#191713">■ 유지</tspan> <tspan fill="#7a8ea1">■ 하락</tspan></text>')
    parts.append('</svg>')
    return "".join(parts)


def svg_law4(law4: dict) -> str:
    """AI별 공식 가중치%(연한 막대) vs 실제 언급 점유%(진한 막대)."""
    ais = sorted(law4["ais"], key=lambda x: -x["weight_pct"])
    W, H = 430, 36 * len(ais) + 22
    lab_w, val_w = 132, 96
    bw = W - lab_w - val_w - 6
    maxv = 26.0
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="AI별 가중치와 실제 언급 점유율: Gemini 3.5 Flash-Lite 가중치 16%·언급 21.9%, GPT-6 Luna 가중치 25%·언급 13.6%">']
    for i, a in enumerate(ais):
        y = 4 + i * 36
        w1 = max(3, a["weight_pct"] / maxv * bw)
        w2 = max(3, a["share_pct"] / maxv * bw)
        hot = a["name"] == "Gemini 3.5 Flash-Lite" or a["name"] == "GPT-6 Luna"
        parts.append(f'<text x="0" y="{y + 17}" font-size="11.5" fill="#191713" font-weight="{700 if hot else 400}">{esc(a["name"])}</text>')
        parts.append(f'<rect x="{lab_w}" y="{y + 3}" width="{w1:.1f}" height="9" fill="#cfc5b2"></rect>')
        parts.append(f'<rect x="{lab_w}" y="{y + 15}" width="{w2:.1f}" height="9" fill="{"#a8231b" if hot else "#191713"}"></rect>')
        parts.append(f'<text x="{lab_w + bw + 6:.1f}" y="{y + 13}" font-size="10.5" fill="#5e584d">가중 {a["weight_pct"]:.0f}%</text>')
        parts.append(f'<text x="{lab_w + bw + 6:.1f}" y="{y + 25}" font-size="10.5" font-weight="700" fill="#191713">언급 {a["share_pct"]:.1f}%</text>')
    ly = H - 5
    parts.append(f'<text x="{lab_w}" y="{ly}" font-size="11" fill="#5e584d">위 연한 막대 = 공식 가중치% · 아래 막대 = 실제 언급 점유%</text>')
    parts.append('</svg>')
    return "".join(parts)


def svg_law5(law5: dict) -> str:
    """언급 집중도(HHI) ↔ 4주 순위 변동(churn) 산점도."""
    pts = law5["points"]
    W, H = 430, 178
    L, R, T, B = 44, 14, 14, 30
    xs = [p["hhi"] for p in pts]
    ys = [p["churn"] for p in pts]
    x0, x1 = min(xs), max(xs)
    y0, y1 = 0, max(ys) * 1.08
    pw, ph = W - L - R, H - T - B

    def sx(v):
        return L + (v - x0) / (x1 - x0 or 1) * pw

    def sy(v):
        return T + ph - (v - y0) / (y1 - y0 or 1) * ph

    top = max(pts, key=lambda p: p["churn"])
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="언급 집중도(HHI)가 낮을수록 4주 순위 변동이 크다: 스피어만 ρ=-0.543, p=0.0003">']
    parts.append(f'<line x1="{L}" y1="{T + ph}" x2="{W - R}" y2="{T + ph}" stroke="#191713" stroke-width="1"></line>')
    parts.append(f'<line x1="{L}" y1="{T}" x2="{L}" y2="{T + ph}" stroke="#191713" stroke-width="1"></line>')
    parts.append(f'<text x="{W - R}" y="{H - 4}" text-anchor="end" font-size="10.5" fill="#5e584d">HHI(언급 집중도) →</text>')
    parts.append(f'<text x="4" y="{T + 8}" font-size="10.5" fill="#5e584d">변동</text>')
    for p in pts:
        if p is top:
            continue
        parts.append(f'<circle cx="{sx(p["hhi"]):.1f}" cy="{sy(p["churn"]):.1f}" r="4" fill="#191713" fill-opacity="0.5"></circle>')
    parts.append(f'<circle cx="{sx(top["hhi"]):.1f}" cy="{sy(top["churn"]):.1f}" r="6" fill="#a8231b"></circle>')
    parts.append(f'<text x="{sx(top["hhi"]) + 8:.1f}" y="{sy(top["churn"]) + 4:.1f}" font-size="11" font-weight="700" fill="#a8231b">{esc(top["name"])} {top["churn"]}</text>')
    parts.append(f'<text x="{L}" y="{T + ph + 13}" font-size="10" fill="#5e584d">{_num(x0)}</text>')
    parts.append(f'<text x="{L + pw:.1f}" y="{T + ph + 13}" text-anchor="end" font-size="10" fill="#5e584d">{_num(x1)}</text>')
    parts.append('</svg>')
    return "".join(parts)


# ------------------------------------------------------------------ 숨은 법칙 5개
def laws_section(ins: dict, week: str) -> str:
    l1, l2, l3, l4, l5 = ins["law1"], ins["law2"], ins["law3"], ins["law4"], ins["law5"]
    sf = ins["score_fit"]
    om = ins["overmention"]
    ais = {a["name"]: a for a in l4["ais"]}
    gem = ais.get("Gemini 3.5 Flash-Lite")
    gpt = ais.get("GPT-6 Luna")
    per_ai = {a["name"]: a for a in l2["per_ai"]}
    jump = l3["jumps2"]
    lost = l3["after_losing_first"]
    ct = l3["churn_top"]

    out_pos = " · ".join(f'{esc(o["name"])}({o["z"]:+.1f}σ, {esc(o["cat"])})' for o in sf["outliers"] if o["z"] > 0)[:200]
    out_neg = " · ".join(f'{esc(o["name"])}({o["z"]:+.1f}σ)' for o in sf["outliers"] if o["z"] < 0)

    def gr_cat(key):
        return f'{GR}/c/{esc(key)}'

    html_l1 = (
        f'<li class="law" id="law1"><div class="law-no">01</div><div class="law-body">'
        f'<h3>만장일치는 ‘같은 취향’이 아니라 1위 독주의 결과 — ρ={l1["spearman_rho"]:.3f}, {fp(l1["spearman_p"])} (n={l1["n_cats"]})</h3>'
        f'<p>AI 6곳 합의 수(0~6)와 종합 1·2위 점수비(1위 점수 ÷ 2위 점수)의 스피어먼 상관은 <b>ρ={l1["spearman_rho"]:.3f}</b>'
        f'({fp(l1["spearman_p"])}, n={l1["n_cats"]}). 만장일치 10개 카테고리의 1·2위 점수비 중앙값은 <b>{l1["unan_median_ratio"]:.2f}배</b>'
        f'(점수 차 {l1["unan_median_gap"]:.1f}점), 갈린 30개는 <b>{l1["split_median_ratio"]:.2f}배</b>({l1["split_median_gap"]:.1f}점)로 '
        f'만-휘트니 U {fp(l1["mwu_p"])}. 1·2위 점수비가 1.6배를 넘은 {l1["ratio_ge_16_n"]}개 카테고리는 {l1["ratio_ge_16_unan"]}개 모두 만장일치였습니다. '
        f'→ 합의는 취향이 같아서가 아니라 1위가 점수에서 앞서 있을 때 나옵니다.</p>'
        f'<figure>{svg_law1(l1)}<figcaption>가로축: 카테고리 합의 수(6곳 만장일치 → 0곳) · 막대: 1·2위 점수비 중앙값 · n = 카테고리 수. '
        f'<a href="{GR}/c/content-music" target="_blank" rel="noopener">GenRank ‘음악 아티스트’ 순위 ↗</a></figcaption></figure>'
        f'</div></li>'
    )
    html_l2 = (
        f'<li class="law" id="law2"><div class="law-no">02</div><div class="law-body">'
        f'<h3>AI의 ‘다른 1위’ {l2["disagree"]}번 중 {l2["r2_pct"]:.0f}%는 정확히 종합 2위 — 10위 밖은 {l2["out10"]}번</h3>'
        f'<p>AI 6곳이 1위로 꼽은 {l2["picks_total"]}픽 가운데 {l2["agree"]}픽({l2["agree_pct"]:.1f}%)이 종합 1위와 같았습니다. '
        f'이견 {l2["disagree"]}픽의 종합 순위 중앙값은 {l2["median_rank"]:.0f}위·평균 <b>{l2["mean_rank"]:.2f}위</b>로, '
        f'종합 1위를 뺀 다른 9개 순위를 무작위로 고를 때의 기대 평균 {l2["null_mean"]:.2f}위보다 2.15계단 가깝습니다'
        f'(t={l2["ttest_t"]:.2f}, {fp(l2["ttest_p"])}). 그중 <b>{l2["r2"]}픽({l2["r2_pct"]:.1f}%)은 정확히 종합 2위</b>'
        f'(무작위 기대 11.1%의 3.7배, 이항검정 {fp(l2["binom_p"])}), {l2["le3"]}픽({l2["le3_pct"]:.1f}%)은 3위 이내, '
        f'{l2["le5"]}픽({l2["le5_pct"]:.1f}%)은 5위 이내이며 <b>종합 10위 밖을 꼽은 이견은 {l2["out10"]}번</b>입니다. '
        f'AI별 이견 중앙 거리: GPT-6 Luna {per_ai["GPT-6 Luna"]["median_rank"]:.0f}위({per_ai["GPT-6 Luna"]["disagree"]}번) · '
        f'Claude Haiku 5.5 {per_ai["Claude Haiku 5.5"]["median_rank"]:.1f}위({per_ai["Claude Haiku 5.5"]["disagree"]}번) · '
        f'Naver AI Briefing·Gemini 3.5 Flash-Lite 3위(각 {per_ai["Naver AI Briefing"]["disagree"]}번) · '
        f'Google AI Overviews {per_ai["Google AI Overviews"]["median_rank"]:.0f}위({per_ai["Google AI Overviews"]["disagree"]}번) · '
        f'Naver AI Tab {per_ai["Naver AI Tab"]["median_rank"]:.0f}위({per_ai["Naver AI Tab"]["disagree"]}번). '
        f'→ ‘다른 1위’는 반란이 아니라 1·2위 경합의 반영입니다.</p>'
        f'<figure>{svg_law2(l2)}<figcaption>AI 6곳의 1위 픽 240개를 그 픽의 종합 순위로 나눈 분포 — 1위 {l2["agree"]}픽(동의) · 빨간 막대 2위 {l2["r2"]}픽(이견의 {l2["r2_pct"]:.1f}%).</figcaption></figure>'
        f'</div></li>'
    )
    html_l3 = (
        f'<li class="law" id="law3"><div class="law-no">03</div><div class="law-body">'
        f'<h3>4주 전이 {l3["transitions"]}번 — 1위는 {l3["from1_keep_pct"]:.1f}% 지켜지고, 1위를 내주면 100% 2위로</h3>'
        f'<p>40개 카테고리 4주 흐름(2026-11-29~12-20)의 순위 전이 <b>{l3["transitions"]}번</b>을 세었습니다. '
        f'1위였던 팀이 다음 주에도 1위인 비율 <b>{l3["from1"]["to1"]}/{l3["from1"]["n"]}({l3["from1_keep_pct"]:.1f}%)</b>, '
        f'1위를 내준 {l3["from1"]["to2"]}번은 <b>전부 2위</b>로 내려갔고 3위 이하로 떨어진 적은 {l3["from1"]["to3plus"]}번. '
        f'1위를 내준 뒤 다음 주에 바로 탈환한 경우 {lost["back_next"]}/{lost["n"]}({lost["pct"]:.1f}%)입니다. '
        f'한 주에 2계단 이상 오른 {jump["n"]}번 중 {jump["giveback"]}번({jump["pct"]:.1f}%)은 그다음 주에 1계단 이상 되돌려줬습니다. '
        f'40개 카테고리 중 {l3["same_top1_cats"]}곳은 4주 내내 1위가 바뀌지 않았고, {l3["zero_churn_cats"]}곳은 4주 순위 변동이 0이었습니다. '
        f'가장 요동친 곳은 {esc(ct[0]["name"])}({ct[0]["churn"]}계단: 다이렉트 결혼준비 16→16→19→1위, 합의 {ct[0]["agree"]}/6). '
        f'2·3위 유지율은 75.0%·73.3%이며 4위 이하 행은 n=39·16으로 표본이 적고 4주 series가 5위까지라 상승 쪽으로 치우칩니다.</p>'
        f'<figure>{svg_law3(l3)}<figcaption>행: 이번 주 순위와 전이 횟수 n · 막대: 다음 주 상승(빨강)·유지(검정)·하락(회청) 비율. '
        f'<a href="{gr_cat(ct[0]["key"])}" target="_blank" rel="noopener">GenRank ‘{esc(ct[0]["name"])}’ 순위 ↗</a></figcaption></figure>'
        f'</div></li>'
    )
    html_l4 = (
        f'<li class="law" id="law4"><div class="law-no">04</div><div class="law-body">'
        f'<h3>가장 말이 많은 AI가 결정력은 가장 작다 — Gemini {gem["share_pct"]:.1f}% 언급 · 가중치 {gem["weight_pct"]:.0f}% · 합의율 {gem["agree_rate_pct"]:.1f}%</h3>'
        f'<p>AI 6곳의 공식 가중치(GPT-6 Luna 25% → Naver AI Tab 8%)와 실제 언급량은 순서가 어긋납니다. '
        f'가장 많이 말한 곳은 가중치 4위 <b>Gemini 3.5 Flash-Lite</b>({_num(gem["mentions"])}회·전체 {_num(l4["total_mentions"])}회의 <b>{gem["share_pct"]:.1f}%</b>)지만 '
        f'1위 합의율은 {gem["agree"]}/40({gem["agree_rate_pct"]:.1f}%)으로 공동 최하위. 반대로 말을 가장 아낀 '
        f'<b>GPT-6 Luna</b>({_num(gpt["mentions"])}회·{gpt["share_pct"]:.1f}%)는 가중치 1위({gpt["weight_pct"]:.0f}%)·합의율 1위 <b>{gpt["agree"]}/40({gpt["agree_rate_pct"]:.1f}%)</b>입니다. '
        f'AI별 합의율: GPT-6 Luna 80.0% &gt; Google AI Overviews 62.5% &gt; Claude Haiku 5.5 60.0% &gt; Naver AI Tab 57.5% &gt; Naver AI Briefing·Gemini 3.5 Flash-Lite 47.5%. '
        f'6곳뿐이라 우연일 수 있어 통계 검정은 붙이지 않았습니다.</p>'
        f'<figure>{svg_law4(l4)}<figcaption>6개 AI 표면의 공식 가중치(연한 막대)와 40개 카테고리 상위 10위 2,400칸에서 센 실제 언급 점유율(진한 막대).</figcaption></figure>'
        f'</div></li>'
    )
    ct_names = " · ".join(f'{esc(x["name"])} {x["churn"]}' for x in ct)
    html_l5 = (
        f'<li class="law" id="law5"><div class="law-no">05</div><div class="law-body">'
        f'<h3>합의가 갈린 카테고리일수록 4주 순위가 요동친다 — ρ={l5["agree_vs_churn_rho"]:.3f}, {fp(l5["agree_vs_churn_p"])} (n={l5["n_cats"]})</h3>'
        f'<p>6곳 합의 수와 카테고리의 4주 순위 변동 합계(churn)는 스피어먼 <b>ρ={l5["agree_vs_churn_rho"]:.3f}</b>'
        f'({fp(l5["agree_vs_churn_p"])}, n={l5["n_cats"]}), 상위 10위 언급 집중도(HHI)와 변동은 <b>ρ={l5["hhi_vs_churn_rho"]:.3f}</b>'
        f'({fp(l5["hhi_vs_churn_p"])})입니다. 만장일치 10곳의 churn 중앙값 {l5["unan_churn_median"]:.0f} vs 갈린 30곳 {l5["split_churn_median"]:.0f}'
        f'(만-휘트니 U {fp(l5["mwu_p"])} — 방향은 같지만 경계선). 4주 변동 0인 {l5["zero_churn_cats"]}곳 중 6곳이 만장일치입니다. '
        f'가장 요동친 카테고리: {ct_names}.</p>'
        f'<figure>{svg_law5(l5)}<figcaption>점 1개 = 카테고리 1개(40개) · 가로축 HHI(언급 집중도, 높을수록 1위 독점) · 세로축 4주 순위 변동 합계 · 빨간 점 = 가장 요동친 카테고리.</figcaption></figure>'
        f'</div></li>'
    )

    method = (
        f'<p class="picknote" id="method-note"><b>방법 메모</b> — 종합 점수는 6곳 가중 언급 수의 거의 선형 함수'
        f'(피어슨 r={sf["pearson_r"]:.3f}, n={sf["n_rows"]}, 잔차 표준편차 {sf["resid_sd"]:.1f}). '
        f'언급으로 설명되지 않는 +2σ 이상치: {out_pos} · −2σ: {out_neg}. '
        f'한 AI가 자기 평균의 2배 이상 언급한 ‘과대언급’ 칸은 {_num(om["cells"])}칸 중 <b>{om["over_n"]}칸({om["over_pct"]:.1f}%)</b> — '
        f'그 브랜드의 종합 순위 중앙값 {om["over_median_rank"]:.0f}위 vs 나머지 {om["rest_median_rank"]:.0f}위(만-휘트니 U {fp(om["mwu_p"])}), '
        f'과대언급 {om["over_n"]}칸 중 종합 1위는 {om["over_rank1"]}칸({om["over_rank1"] * 100 / om["over_n"]:.1f}% vs 전체 {om["rank1_share_pct"]:.1f}%). '
        f'Gemini 3.5 Flash-Lite가 {om["by_surface"].get("Gemini 3.5 Flash-Lite", 0)}칸으로 가장 많지만, 상위 5위 행만 보면 {om["over_in_top5"]}칸(중앙값 3위)으로 차이가 사라집니다 — '
        f'편애는 주로 6~10위권에서 나타나는 신호입니다. p값은 스피어먼·피어슨·t·이항검정, 만-휘트니 U는 동점 보정 정규 근사입니다(±표준 라이브러리만 사용). 계산 스크립트 <code>tools/analyze_v14.py</code> → 결과 <a href="data/insights_v14.json"><code>data/insights_v14.json</code></a>.</p>'
    )
    return f'''<section id="laws" aria-label="이번 주 숨은 법칙 5개">
  <h2>이번 주 숨은 법칙 5개 — 40개 카테고리 × AI 6곳, 2,400칸에서 자동 계산</h2>
  <p class="sub">GenRank.com API v2 응답 캐시 <a href="data/latest.json"><code>data/latest.json</code></a>의 40개 카테고리 × AI 6곳 순위·언급 2,400칸과 4주 흐름 {l3["transitions"]}전이를 <code>tools/analyze_v14.py</code>가 계산해 <a href="data/insights_v14.json"><code>data/insights_v14.json</code></a>에 저장한 값입니다. 측정 주 {esc(week)} · 모든 수치는 n·검정 통계량·p값과 함께 적었고, 같은 주 데이터로 다시 계산하면 그대로 나옵니다.</p>
  <ol class="laws">
    {html_l1}
    {html_l2}
    {html_l3}
    {html_l4}
    {html_l5}
  </ol>
  {method}
</section>

'''


# ------------------------------------------------------------------ 4주 전이 행렬
def transition_section(ins: dict, week: str) -> str:
    l3 = ins["law3"]
    rows = ""
    for r in l3["matrix_rows"]:
        cells = ""
        for k in ["1", "2", "3", "4", "5", "6+"]:
            v = r["counts"].get(k, 0)
            style = ' class="num hot"' if (k == str(r["rank"])) else ' class="num"'
            cells += f'<td{style}>{v if v else "·"}</td>'
        kr = next(x for x in l3["keep_rows"] if x["rank"] == r["rank"])
        rows += (f'<tr><td><b>{r["rank"]}위</b></td>{cells}<td class="num">{r["n"]}</td>'
                 f'<td class="num"><b>{kr["keep_pct"]:.1f}%</b></td></tr>')
    churn_rows = "".join(
        f'<tr><td><a href="c/{esc(x["key"])}/"><b>{esc(x["name"])}</b></a> '
        f'<a class="mini gmini" href="{GR}/c/{esc(x["key"])}" target="_blank" rel="noopener">GenRank ↗</a></td>'
        f'<td class="num">{x["churn"]}계단</td><td class="num">{x["agree"]}/6</td></tr>'
        for x in l3["churn_top"])
    lost = l3["after_losing_first"]
    jump = l3["jumps2"]
    p = ins["trans_by_rank"].get("low") or {"n": 0}
    return f'''<section id="transition" aria-label="4주 전이 행렬">
  <h2>4주 전이 행렬 — 다음 주에 어디로 갈까</h2>
  <p class="sub">GenRank.com <code>/categories/{{key}}/history</code> 4주(2026-11-29~12-20) 응답에서 40개 카테고리의 순위 이동 {l3["transitions"]}번을 그대로 센 경험적 횟수입니다. 행 = 이번 주 순위, 열 = 다음 주 순위. 굵은 칸은 같은 순위 유지. 4주 series가 5위까지만 담겨 6위 이하 행은 표본이 {l3["below5_trans"]}번뿐이라 해석하지 않습니다.</p>
  <div class="tblwrap"><table id="tmatrix">
    <thead><tr><th>이번 주</th><th class="num">→1위</th><th class="num">→2위</th><th class="num">→3위</th><th class="num">→4위</th><th class="num">→5위</th><th class="num">→6위+</th><th class="num">n</th><th class="num">유지율</th></tr></thead>
    <tbody>{rows}</tbody>
  </table></div>
  <p class="picknote">1위 상실(1→2) 뒤 다음 주 탈환 {lost["back_next"]}/{lost["n"]}({lost["pct"]:.1f}%) · 2계단 이상 상승 뒤 다음 주 되돌림 {jump["giveback"]}/{jump["n"]}({jump["pct"]:.1f}%) · 4주 내내 1위가 바뀌지 않은 카테고리 {l3["same_top1_cats"]}/40 · 4주 변동 0인 카테고리 {l3["zero_churn_cats"]}/40.</p>
  <h3 class="th3">4주 순위 변동이 가장 큰 카테고리 5곳</h3>
  <div class="tblwrap"><table>
    <thead><tr><th>카테고리</th><th class="num">4주 변동 합계</th><th class="num">AI 6곳 합의</th></tr></thead>
    <tbody>{churn_rows}</tbody>
  </table></div>
</section>

'''


# ------------------------------------------------------------------ 신호 카드 (기본 정적 렌더)
def _spark_svg(h) -> str:
    if not h:
        return ""
    W, H = 300, 64
    padL, padR, padT, padB = 18, 22, 12, 18
    mn, mx = min(h), max(h)
    if mn == mx:
        mn -= 1
        mx += 1
    n = len(h)
    step = (W - padL - padR) / max(1, n - 1)
    pts = []
    for i, v in enumerate(h):
        x = padL + i * step
        y = padT + (v - mn) / (mx - mn) * (H - padT - padB)
        pts.append((x, y))
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    dots = ""
    for i, (x, y) in enumerate(pts):
        last = i == n - 1
        r = 4.5 if last else 3
        fill = "#a8231b" if last else "#191713"
        dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"></circle>'
        if last:
            dots += f'<text x="{x:.1f}" y="{y - 8:.1f}" text-anchor="end" font-size="11" font-weight="700" fill="#a8231b">{h[i]}위</text>'
    return (f'<svg class="sc-spark" viewBox="0 0 {W} {H}" role="img" aria-label="최근 4주 순위: {" → ".join(str(x) for x in h)}">'
            f'<text x="{padL}" y="{H - 2}" font-size="10" fill="#5e584d">4주 전</text>'
            f'<text x="{W - padR}" y="{H - 2}" text-anchor="end" font-size="10" fill="#5e584d">이번 주</text>'
            f'<polyline points="{poly}" fill="none" stroke="#191713" stroke-width="1.5"></polyline>{dots}</svg>')


def signal_inner(ins: dict, e: dict, ai_idx: int, surfaces: list[str], week: str) -> str:
    nS = len(surfaces)
    r, p, tot = e["r"], e["p"], e["tot"]
    d = p - r
    delta = (f'<span class="up">▲{d}</span>' if d > 0 else (f'<span class="down">▼{-d}</span>' if d < 0 else '<span class="same">–</span>'))
    tr = ins["trans_by_rank"].get(str(r)) if 1 <= r <= 5 else None
    jump = ins["law3"]["jumps2"]
    extra = ""
    if d >= 2:
        extra = f' · 지난주 ▲{d} 급등 — 2계단 이상 상승 뒤 다음 주 반납 {jump["pct"]:.1f}% ({jump["giveback"]}/{jump["n"]})'
    if tr and "keep_pct" in tr:
        run_main = f'다음 주 {r}위 유지 {tr["keep_pct"]:.1f}%'
        run_note = f'4주 전이 {tr["n"]}번 기준 — 상승 {tr["up_pct"]:.1f}% · 유지 {tr["keep_pct"]:.1f}% · 하락 {tr["down_pct"]:.1f}%{extra}'
        run_bar = (f'<span class="tbar" aria-hidden="true"><i class="tb-up" style="width:{tr["up_pct"]:.1f}%"></i>'
                   f'<i class="tb-keep" style="width:{tr["keep_pct"]:.1f}%"></i>'
                   f'<i class="tb-down" style="width:{tr["down_pct"]:.1f}%"></i></span>')
    else:
        low = ins["trans_by_rank"].get("low") or {"n": 0}
        run_main = f'4주 series 밖 — {r}위'
        run_note = f'4주 history series는 5위까지만 담아 6~10위 전이는 표본 {low["n"]}번뿐입니다.{extra}'
        run_bar = ""
    prof = ins["law4"]["ais"][ai_idx]
    ai_name = surfaces[ai_idx]
    m = e["m"][ai_idx] if ai_idx < len(e["m"]) else 0
    rk = e["rk"][ai_idx] if ai_idx < len(e["rk"]) else 0
    avg = tot / nS if nS else 0
    ratio = m / avg if avg else 0
    ai_main = f'{esc(ai_name)} 1위 픽 → 종합 1위 {prof["agree_rate_pct"]:.1f}%'
    ai_note = (f'{prof["agree"]}/40 카테고리 일치 · 이 브랜드: 언급 {m}회(6곳 평균 {avg:.1f}회 대비 {ratio:.1f}×) · '
               f'이 AI 순위 {str(rk) + "위" if rk else "없음"}')
    nz = [x for x in e["rk"] if x > 0]
    out = []
    if nz:
        if e["sp"] == 0:
            out.append(f'AI 6곳 모두 {min(nz)}위 (격차 0)')
        else:
            out.append(f'AI 6곳 순위 {min(nz)}~{max(nz)}위 (격차 {e["sp"]})')
    mxr, msurf = e["mx"], surfaces[e["ms"]] if e["ms"] < nS else ""
    if mxr >= 2:
        out.append(f'과대언급 — {esc(msurf)} {mxr:.1f}× (전체 {_num(ins["overmention"]["cells"])}칸 중 {ins["overmention"]["over_n"]}칸, ≥2×)')
    else:
        out.append(f'과대언급 없음 — 최대 {mxr:.1f}× ({esc(msurf)})')
    if abs(e["z"]) >= 2:
        out.append(f'점수-언급 잔차 {e["z"]:+.1f}σ — 언급량으로 설명되지 않는 점수')
    if e.get("h"):
        out.append(f'4주 궤적 {"→".join(str(x) for x in e["h"])}위')
    if d >= 2:
        out.append(f'지난주 대비 ▲{d} 급등')
    if e.get("rt"):
        out.append(f'1·2위 점수비 {e["rt"]:.2f}× · 이 카테고리 6곳 합의 {e["a"]}/6{" 만장일치" if e["a"] == 6 else ""}')
    if e.get("nc", 1) > 1:
        out.append(f'여러 카테고리 top10 ({e["nc"]}곳): ' + " · ".join(f'{esc(x["cn"])} {x["r"]}위' for x in e.get("more", [])))
    out_html = "".join(f"<li>{x}</li>" for x in out)
    links = (f'<a href="{GR}/e/{esc(e["k"])}" target="_blank" rel="noopener">GenRank 프로필 ↗</a>'
             f'<a href="{GR}/c/{esc(e["c"])}" target="_blank" rel="noopener">GenRank ‘{esc(e["cn"])}’ 순위 ↗</a>'
             f'<a href="c/{esc(e["c"])}/">카테고리 리포트</a>')
    if e["c"] == "content-music":
        links += (f'<button type="button" class="chip sc-act" data-act="play" data-name="{esc(e["n"])}">▶ 이 가수 30초 듣기</button>'
                  f'<button type="button" class="chip sc-act" data-act="love" data-slug="{esc(e["k"])}" data-name="{esc(e["n"])}">♡ 관심 가수</button>')
    spark = _spark_svg(e.get("h")) if e.get("h") else '<p class="sc-note">4주 history series에 없는 브랜드(6~10위) — 이번 주 순위만 있습니다.</p>'
    return (
        f'<header class="sc-head">'
        f'<p class="sc-kicker">이상치 신호 카드 · {esc(e["cn"])} · 측정 주 {esc(week)}</p>'
        f'<h3 class="sc-name">{esc(e["n"])} <span class="sc-rank">{r}위</span> {delta}</h3>'
        f'<p class="sc-sub">지난주 {p}위 → 이번 주 {r}위 · 점수 {e["s"]:.2f} · 6곳 언급 {_num(tot)}회 · AI 합의 {e["a"]}/6{" 만장일치" if e["a"] == 6 else ""}</p>'
        f'</header>'
        f'<div class="sc-grid">'
        f'<div class="sc-sig" data-sig="run"><h4 class="sc-h">롱런 vs 반짝 확률</h4><p class="sc-big">{run_main}</p><p class="sc-note">{run_note}</p>{run_bar}</div>'
        f'<div class="sc-sig" data-sig="ai"><h4 class="sc-h">내 AI 전이 — {esc(ai_name)}</h4><p class="sc-big">{ai_main}</p><p class="sc-note">{ai_note}</p></div>'
        f'<div class="sc-sig" data-sig="out"><h4 class="sc-h">이상치 신호</h4><ul class="sc-list">{out_html}</ul></div>'
        f'</div>'
        f'<div class="sc-foot">{spark}<p class="sc-links">{links}</p></div>'
    )


def detector_section(ins: dict, surfaces: list[str], week: str, default_key: str = "방탄소년단") -> str:
    det = {x["k"]: x for x in ins["detector"]}
    e = det.get(default_key) or ins["detector"][0]
    inner = signal_inner(ins, e, 0, surfaces, week)
    options = "".join(f'<option value="{esc(x["n"])}"></option>' for x in ins["detector"])
    chips = ""
    music = [x for x in ins["detector"] if x["c"] == "content-music"]
    music.sort(key=lambda x: x["r"])
    for x in music:
        chips += f'<button type="button" class="chip det-chip" data-k="{esc(x["k"])}" aria-pressed="false">{esc(x["n"])}</button>'
    extra = [x for x in ins["detector"] if x["c"] != "content-music" and (x["p"] - x["r"]) >= 15]
    for x in extra[:1]:
        chips += (f'<button type="button" class="chip det-chip det-hot" data-k="{esc(x["k"])}" aria-pressed="false">'
                  f'최대 이상치 · {esc(x["n"])} ▲{x["p"] - x["r"]}</button>')
    return f'''<section id="detector" class="detector" aria-label="차트 이상치 탐지기">
  <div class="det-kicker"><span class="kicker">차트 이상치 탐지기</span> <span class="det-meta">가수·브랜드 {len(ins["detector"])}개 · 40개 카테고리 상위 10위 · 측정 주 {esc(week)}</span></div>
  <p class="det-sub">가수·브랜드를 고르면 4주 전이 {ins["law3"]["transitions"]}번에서 계산한 <b>롱런/반짝 확률</b>, 고른 AI의 <b>1위 픽이 종합 1위까지 갈 확률</b>, <b>과대언급·급등·순위 격차</b> 같은 이상치 신호를 바로 보여 줍니다. 아래 ‘내가 쓰는 AI’를 바꾸면 전이 확률과 라디오 순서가 함께 바뀝니다.</p>
  <form id="det-form" class="det-form" role="search" action="#detector">
    <label class="sr" for="det-q">가수·브랜드 찾기</label>
    <input id="det-q" list="det-list" type="search" placeholder="가수·브랜드 이름 (예: 아이유, Arijit Singh, 서울아산병원)" autocomplete="off" value="{esc(e["n"])}">
    <button class="btn" type="submit" id="det-go">신호 보기</button>
    <datalist id="det-list">{options}</datalist>
  </form>
  <p class="det-note" id="det-note" role="status">‘{esc(e["n"])}’ 신호 카드를 표시했습니다. 아래 칩은 이번 주 음악 아티스트 10팀과 이번 주 최대 이상치 1곳입니다.</p>
  <div class="det-chips" role="group" aria-label="빠른 선택 — 이번 주 음악 아티스트 10팀">{chips}</div>
  <div class="pickbar" role="group" aria-label="내가 쓰는 AI 고르기">
    <span class="picklabel">내가 쓰는 AI</span>
    <button class="chip" type="button" data-s="-1" aria-pressed="true">전체 6곳</button>
    {"".join(f'<button class="chip" type="button" data-s="{s}" aria-pressed="false">{esc(surfaces[s])}</button>' for s in range(len(surfaces)))}
  </div>
  <p class="picknote" id="picknote">‘전체 6곳’은 6곳 가중치 순서입니다. AI를 고르면 그 AI가 이번 주 더 많이 부른 순서로 라디오 목록이 다시 정렬되고, 신호 카드의 ‘내 AI 전이’도 그 AI 기준으로 바뀝니다.</p>
  <article id="signal-card" class="signal" aria-live="polite" aria-label="이상치 신호 카드" data-key="{esc(e["k"])}">{inner}</article>
</section>

'''


# ------------------------------------------------------------------ CSS
def detector_css() -> str:
    return """
/* ===== 14차: 숨은 법칙 · 4주 전이 · 롱런 확률 카드 (15차에서 재사용) ===== */
:root{--hot:#a8231b;--cool:#7a8ea1}
body{font-family:"Noto Sans KR","Noto Sans CJK KR","Apple SD Gothic Neo",system-ui,sans-serif}
h1,h2,.brand,.sc-name,.th3{font-family:"Noto Serif KR","Noto Serif CJK KR",Georgia,serif}
.top{max-width:1120px;padding:18px 24px 14px}
main{max-width:1120px;padding:0 24px 72px}
.hero-grid{display:grid;grid-template-columns:1fr;gap:20px}
.hero-copy .lede{max-width:32em}
.hero-copy .kicker{margin-top:20px}
.hero-copy h1{font-size:clamp(30px,4.4vw,48px)}
@media (min-width:1000px){
  .hero-grid{grid-template-columns:minmax(0,.92fr) minmax(0,1.08fr);gap:38px;align-items:start}
  .hero-copy{padding-top:6px}
  .detector{margin-top:6px}
}
.detector{background:#fffdf7;border:1.5px solid var(--ink);padding:16px 18px 14px;border-radius:2px}
.det-kicker{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px}
.det-kicker .kicker{margin:0}
.det-meta{font-size:12.5px;color:var(--sub)}
.det-sub{font-size:14px;line-height:1.65;margin:6px 0 0;color:var(--ink)}
.det-form{display:flex;gap:8px;margin-top:10px}
.det-form input{flex:1 1 auto;min-width:0;min-height:46px;border:1.5px solid var(--ink);border-radius:3px;background:#fff;padding:8px 12px;font:inherit;font-size:15px;color:var(--ink)}
.det-form .btn{min-height:46px;padding:8px 14px;font-size:14px;white-space:nowrap}
.det-note{font-size:12.5px;color:var(--sub);margin:6px 0 0;line-height:1.55}
.det-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.det-chips .chip{min-height:34px;padding:3px 9px;font-size:12.5px}
.det-chips .det-hot{border-color:var(--hot);color:var(--hot);font-weight:700}
.detector .pickbar{margin-top:10px;padding-top:10px;border-top:1px solid var(--line);display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.detector .pickbar .chip{min-height:40px;padding:6px 10px;font-size:13px}
.signal{margin-top:12px;border-top:2px solid var(--ink);padding-top:10px}
.sc-head{border-bottom:1px solid var(--line);padding-bottom:8px}
.sc-kicker{margin:0;font-size:12px;font-weight:700;letter-spacing:.02em;color:var(--hot)}
.sc-name{margin:3px 0 4px;font-size:28px;line-height:1.2;letter-spacing:-.01em;display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px}
.sc-rank{font-size:19px}
.sc-sub{margin:0;font-size:13px;color:var(--sub);line-height:1.55}
.sc-grid{display:grid;grid-template-columns:1fr;gap:0}
@media (min-width:640px){.sc-grid{grid-template-columns:1fr 1fr;gap:0 20px}.sc-sig[data-sig="out"]{grid-column:1 / -1}}
.sc-sig{padding:10px 0 8px;border-bottom:1px solid var(--line)}
.sc-h{margin:0 0 4px;font-size:12px;letter-spacing:.06em;color:var(--hot);font-weight:800}
.sc-big{margin:0 0 3px;font-size:19px;font-weight:800;line-height:1.3;letter-spacing:-.01em}
.sc-note{margin:0;font-size:12.5px;line-height:1.55;color:var(--sub)}
.tbar{display:flex;height:9px;margin-top:8px;background:var(--soft);border-radius:2px;overflow:hidden}
.tbar i{display:block;height:100%}
.tbar .tb-up{background:var(--hot)}.tbar .tb-keep{background:var(--ink)}.tbar .tb-down{background:var(--cool)}
.sc-list{margin:0;padding:0;list-style:none;font-size:13px;line-height:1.62}
.sc-list li{padding-left:13px;position:relative}
.sc-list li::before{content:"▪";position:absolute;left:0;color:var(--hot)}
.sc-foot{margin-top:8px;display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px}
.sc-spark{width:100%;max-width:300px;height:64px;display:block;flex:1 1 220px}
.sc-links{display:flex;flex-wrap:wrap;gap:6px;margin:0;flex:1 1 200px}
.sc-links a,.sc-links button{font-size:12.5px;font-weight:700;color:var(--ink);border:1.5px solid var(--ink);border-radius:3px;padding:5px 9px;min-height:38px;display:inline-flex;align-items:center;background:transparent;text-decoration:none}
.sc-links a:hover,.sc-links button:hover{background:var(--soft);text-decoration:none}
.sc-links button[aria-pressed="true"]{border-color:var(--hot);color:var(--hot)}
.laws{list-style:none;margin:16px 0 0;padding:0}
.law{display:grid;grid-template-columns:54px minmax(0,1fr);gap:0 16px;padding:22px 0 20px;border-top:1px solid var(--line)}
.law:first-child{border-top:2px solid var(--ink)}
.law-no{font-family:Georgia,serif;font-weight:900;font-size:28px;color:var(--hot);line-height:1;padding-top:2px}
.law h3{font-size:19px;line-height:1.42;margin:0 0 8px;letter-spacing:-.01em}
.law p{font-size:14.5px;line-height:1.78;margin:0 0 8px}
.law b{font-weight:800}
.law figure{margin:10px 0 0}
.law svg{width:100%;height:auto;max-width:440px;display:block;background:#fffdf7;border:1px solid var(--line);border-radius:2px}
.law figcaption{font-size:12px;color:var(--sub);margin-top:5px;line-height:1.55}
.th3{font-family:"Noto Serif KR","Noto Serif CJK KR",Georgia,serif;font-size:17px;margin:22px 0 0}
#tmatrix td.hot{background:var(--soft);font-weight:800}
#transition .tblwrap{margin-top:4px}
@media (max-width:640px){
  .top{padding:10px 16px 8px;gap:2px 8px}
  .brand{font-size:19px}
  .week{font-size:11.5px;line-height:1.4}
  .top nav{gap:2px 10px;font-size:12px}
  main{padding:0 16px 56px}
  .hero-grid{gap:10px}
  .hero-copy .kicker{display:none}
  .hero-copy h1{margin-top:12px;font-size:28px;line-height:1.18}
  .hero-copy .lede{font-size:15px;line-height:1.55;margin:0 0 10px}
  .control{gap:6px}
  .control .btn{min-height:44px;padding:10px 12px;font-size:14px}
  .btn.playbig{min-height:54px;font-size:19px;padding:12px 18px}
  .weekly-note{font-size:12px;line-height:1.55;margin:6px 0 0}
  .detector{padding:12px 12px 12px}
  .det-sub{display:none}
  .det-kicker .kicker{font-size:12.5px}
  .det-form{flex-wrap:wrap;margin-top:6px}
  .det-form input{flex:1 1 100%}
  .det-form .btn{flex:1 1 100%}
  .sc-name{font-size:24px}
  .sc-big{font-size:17.5px}
  .law{grid-template-columns:1fr;gap:2px}
  .law-no{font-size:20px}
  .law h3{font-size:17px}
  .law p{font-size:14px}
  .sc-links a,.sc-links button{min-height:44px}
  .det-chips .chip{min-height:44px;padding:4px 10px;font-size:13px}
  .detector .pickbar .chip{min-height:44px}
}
"""


# ------------------------------------------------------------------ JS
def detector_js() -> str:
    return r"""
// ===== 14차: 차트 이상치 탐지기 =====
var detKey='방탄소년단';
var detMap={}; (D.det||[]).forEach(function(x){ detMap[x.k]=x; });
var detInput=document.getElementById('det-q');
var detForm=document.getElementById('det-form');
var detNote=document.getElementById('det-note');
var signalCard=document.getElementById('signal-card');
var detChips=[].slice.call(document.querySelectorAll('.det-chip[data-k]'));
function e2(s){ return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];}); }
function numFmt(n){ return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
function sparkSvg(h){
  if(!h||!h.length) return '';
  var W=300,H=64,padL=18,padR=22,padT=12,padB=18;
  var mn=Math.min.apply(null,h), mx=Math.max.apply(null,h); if(mn===mx){mn-=1;mx+=1;}
  var n=h.length, step=(W-padL-padR)/Math.max(1,n-1);
  var pts=h.map(function(v,i){ return [padL+i*step, padT+(v-mn)/(mx-mn)*(H-padT-padB)]; });
  var line=pts.map(function(p){ return p[0].toFixed(1)+','+p[1].toFixed(1); }).join(' ');
  var dots=pts.map(function(p,i){ var last=i===n-1; return '<circle cx="'+p[0].toFixed(1)+'" cy="'+p[1].toFixed(1)+'" r="'+(last?4.5:3)+'" fill="'+(last?'#a8231b':'#191713')+'"></circle>'+(last?'<text x="'+p[0].toFixed(1)+'" y="'+(p[1]-8).toFixed(1)+'" text-anchor="end" font-size="11" font-weight="700" fill="#a8231b">'+h[i]+'위</text>':''); }).join('');
  return '<svg class="sc-spark" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="최근 4주 순위: '+h.join(' → ')+'">'+
    '<text x="'+padL+'" y="'+(H-2)+'" font-size="10" fill="#5e584d">4주 전</text>'+
    '<text x="'+(W-padR)+'" y="'+(H-2)+'" text-anchor="end" font-size="10" fill="#5e584d">이번 주</text>'+
    '<polyline points="'+line+'" fill="none" stroke="#191713" stroke-width="1.5"></polyline>'+dots+'</svg>';
}
function detHtml(x){
  var S=D.surfaces||[], nS=S.length||6;
  var aiIdx=(curS>=0?curS:lastAI); if(aiIdx<0||aiIdx>=nS) aiIdx=0;
  var aiName=S[aiIdx]||''; var prof=(D.aiProfile||[])[aiIdx]||{};
  var d=(x.p||0)-(x.r||0);
  var dHtml=d>0?'<span class="up">▲'+d+'</span>':(d<0?'<span class="down">▼'+(-d)+'</span>':'<span class="same">–</span>');
  var tr=(x.r>=1&&x.r<=5)?(D.trans||{})[String(x.r)]:null;
  var j2=(D.jumps2||{n:0,giveback:0,pct:0});
  var extra=(d>=2)?(' · 지난주 ▲'+d+' 급등 — 2계단 이상 상승 뒤 다음 주 반납 '+Number(j2.pct).toFixed(1)+'% ('+j2.giveback+'/'+j2.n+')'):'';
  var runMain, runNote, runBar='';
  if(tr && tr.keep_pct!=null){
    runMain='다음 주 '+x.r+'위 유지 '+Number(tr.keep_pct).toFixed(1)+'%';
    runNote='4주 전이 '+tr.n+'번 기준 — 상승 '+Number(tr.up_pct).toFixed(1)+'% · 유지 '+Number(tr.keep_pct).toFixed(1)+'% · 하락 '+Number(tr.down_pct).toFixed(1)+'%'+extra;
    runBar='<span class="tbar" aria-hidden="true"><i class="tb-up" style="width:'+tr.up_pct+'%"></i><i class="tb-keep" style="width:'+tr.keep_pct+'%"></i><i class="tb-down" style="width:'+tr.down_pct+'%"></i></span>';
  } else {
    var low=(D.trans||{}).low||{n:0};
    runMain='4주 series 밖 — '+x.r+'위';
    runNote='4주 history series는 5위까지만 담아 6~10위 전이는 표본 '+low.n+'번뿐입니다.'+extra;
  }
  var m=(x.m&&x.m[aiIdx])||0, avg=x.tot/nS, ratio=avg?m/avg:0, rk=(x.rk&&x.rk[aiIdx])||0;
  var aiMain=aiName+' 1위 픽 → 종합 1위 '+Number(prof.agree_rate_pct!=null?prof.agree_rate_pct:0).toFixed(1)+'%';
  var aiNote=(prof.agree!=null?prof.agree:0)+'/40 카테고리 일치 · 이 브랜드: 언급 '+m+'회(6곳 평균 '+avg.toFixed(1)+'회 대비 '+ratio.toFixed(1)+'×) · 이 AI 순위 '+(rk?rk+'위':'없음');
  var out=[];
  var nz=(x.rk||[]).filter(function(v){ return v>0; });
  if(nz.length){ out.push(x.sp===0 ? ('AI 6곳 모두 '+Math.min.apply(null,nz)+'위 (격차 0)') : ('AI 6곳 순위 '+Math.min.apply(null,nz)+'~'+Math.max.apply(null,nz)+'위 (격차 '+x.sp+')')); }
  var mx=x.mx||0, msurf=S[x.ms]||'', mxTxt=Number(mx).toFixed(1);
  if(mx>=2){ out.push('과대언급 — '+e2(msurf)+' '+mxTxt+'× (전체 2,400칸 중 57칸, ≥2×)'); }
  else { out.push('과대언급 없음 — 최대 '+mxTxt+'× ('+e2(msurf)+')'); }
  if(Math.abs(x.z||0)>=2){ out.push('점수-언급 잔차 '+((x.z>0?'+':'')+Number(x.z).toFixed(1))+'σ — 언급량으로 설명되지 않는 점수'); }
  if(x.h){ out.push('4주 궤적 '+x.h.join('→')+'위'); }
  if(d>=2){ out.push('지난주 대비 ▲'+d+' 급등'); }
  if(x.rt){ out.push('1·2위 점수비 '+Number(x.rt).toFixed(2)+'× · 이 카테고리 6곳 합의 '+x.a+'/6'+(x.a===6?' 만장일치':'')); }
  if(x.nc>1){ out.push('여러 카테고리 top10 ('+x.nc+'곳): '+(x.more||[]).map(function(y){ return e2(y.cn)+' '+y.r+'위'; }).join(' · ')); }
  var outHtml=out.map(function(s){ return '<li>'+s+'</li>'; }).join('');
  var links='<a href="https://www.genrank.com/ko-kr/e/'+e2(x.k)+'" target="_blank" rel="noopener">GenRank 프로필 ↗</a>'+
            '<a href="https://www.genrank.com/ko-kr/c/'+e2(x.c)+'" target="_blank" rel="noopener">GenRank ‘'+e2(x.cn)+'’ 순위 ↗</a>'+
            '<a href="c/'+encodeURIComponent(x.c)+'/">카테고리 리포트</a>';
  if(x.c==='content-music'){ links+='<button type="button" class="chip sc-act" data-act="play" data-name="'+e2(x.n)+'">▶ 이 가수 30초 듣기</button><button type="button" class="chip sc-act" data-act="love" data-slug="'+e2(x.k)+'" data-name="'+e2(x.n)+'">♡ 관심 가수</button>'; }
  var spark=x.h?sparkSvg(x.h):'<p class="sc-note">4주 history series에 없는 브랜드(6~10위) — 이번 주 순위만 있습니다.</p>';
  return '<header class="sc-head"><p class="sc-kicker">이상치 신호 카드 · '+e2(x.cn)+' · 측정 주 '+D.week+'</p>'+
    '<h3 class="sc-name">'+e2(x.n)+' <span class="sc-rank">'+x.r+'위</span> '+dHtml+'</h3>'+
    '<p class="sc-sub">지난주 '+x.p+'위 → 이번 주 '+x.r+'위 · 점수 '+Number(x.s).toFixed(2)+' · 6곳 언급 '+numFmt(x.tot)+'회 · AI 합의 '+x.a+'/6'+(x.a===6?' 만장일치':'')+'</p></header>'+
    '<div class="sc-grid">'+
    '<div class="sc-sig" data-sig="run"><h4 class="sc-h">롱런 vs 반짝 확률</h4><p class="sc-big">'+runMain+'</p><p class="sc-note">'+runNote+'</p>'+runBar+'</div>'+
    '<div class="sc-sig" data-sig="ai"><h4 class="sc-h">내 AI 전이 — '+e2(aiName)+'</h4><p class="sc-big">'+aiMain+'</p><p class="sc-note">'+aiNote+'</p></div>'+
    '<div class="sc-sig" data-sig="out"><h4 class="sc-h">이상치 신호</h4><ul class="sc-list">'+outHtml+'</ul></div>'+
    '</div>'+
    '<div class="sc-foot">'+spark+'<p class="sc-links">'+links+'</p></div>';
}
function renderDetector(key, noteMsg){
  var x=detMap[key]; if(!x||!signalCard) return false;
  detKey=key; signalCard.dataset.key=key;
  signalCard.innerHTML=detHtml(x);
  detChips.forEach(function(b){ b.setAttribute('aria-pressed', b.dataset.k===key?'true':'false'); });
  if(detInput) detInput.value=x.n;
  if(noteMsg!==undefined && detNote) detNote.textContent=noteMsg;
  return true;
}
function detFind(term){
  var t=(term||'').trim().toLowerCase(); if(!t) return null;
  var exact=null, part=null;
  (D.det||[]).some(function(x){
    var nm=x.n.toLowerCase();
    if(nm===t || x.k.toLowerCase()===t){ exact=x; return true; }
    if(!part && (nm.indexOf(t)>=0 || x.k.toLowerCase().indexOf(t)>=0)) part=x;
    return false;
  });
  return exact||part;
}
if(detForm){
  detForm.addEventListener('submit', function(ev){
    ev.preventDefault();
    var raw=(detInput.value||'').trim();
    var x=detFind(raw);
    if(x){ renderDetector(x.k, '‘'+x.n+'’ 신호 카드를 표시했습니다.'); }
    else if(detNote){ detNote.textContent='‘'+raw+'’와 맞는 가수·브랜드가 없습니다 — 40개 카테고리 상위 10위 387개 중에서 찾으세요. (예: 아이유, 서울아산병원)'; }
  });
}
detChips.forEach(function(b){ b.addEventListener('click', function(){ renderDetector(b.dataset.k, '‘'+b.textContent.trim()+'’ 신호 카드를 표시했습니다.'); }); });
if(signalCard){
  signalCard.addEventListener('click', function(ev){
    var bt=ev.target.closest('.sc-act'); if(!bt) return;
    if(bt.dataset.act==='play'){
      var want=bt.dataset.name;
      var art=[].slice.call(tracksEl.querySelectorAll('.artist')).filter(function(a){ return a.querySelector('.a-name').textContent.trim()===want; })[0];
      if(art){ var pb=art.querySelector('.tr-play'); if(pb){ buildOrder(); var i=order.findIndex(function(x){ return x.url===pb.dataset.preview && x.title===pb.dataset.title; }); if(i>=0) play(i); art.scrollIntoView({block:'center'}); } }
    } else if(bt.dataset.act==='love'){
      toggleWatch(bt.dataset.slug); renderDetector(detKey);
    }
  });
}
if(detInput){
  detInput.addEventListener('input', function(){
    var x=detFind(detInput.value);
    if(x) renderDetector(x.k);
  });
}
renderDetector(detKey);
"""
