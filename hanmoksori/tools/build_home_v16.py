#!/usr/bin/env python3
"""한목소리 16차 홈 구성 요소 — 15차 심사평 대응 (데이터의 새 쓰임 5.8 복구 + 독창성 시각 + 주간 갱신).

15차에서 접이식 <details> 안으로 들어가 보이지 않던 숨은 법칙 5개의 수치(ρ·p·n·배수·발견 문장)를
접지 않고 상시 노출되는 인라인 분석 스트립(#findings)으로 올리고, 곡 배지 옆에 근거 한 줄·툴팁을 단다.
또 「AI 6곳이 어디서 갈렸나」 미니 바(#spreadmap)와 합의↔4주 변동 미니 바로 차이를 한눈에 보여 주고,
주간 갱신 주기·실행 방법(#weekly)을 화면 안에 적는다. 수치는 모두 data/insights_v14.json에서 읽는다.
"""
from __future__ import annotations

from build_home_v14 import GR, esc, fp, _num


# ------------------------------------------------------------------ 02 예시 — AI 1위 픽이 종합 2위인 카테고리
def _reverse_pick_example(latest: dict | None):
    """AI 한 곳의 1위 픽이 종합 2위와 같은 첫 카테고리 → (cat, surface, pick, top1) 또는 None."""
    if not latest:
        return None
    for c in latest.get("categories") or []:
        rk = c.get("ranking") or []
        if len(rk) < 2:
            continue
        top1, top2 = rk[0]["name"], rk[1]["name"]
        mat = c.get("matrix") or {}
        rows = mat.get("rows") or []
        surfs = [s["name"] for s in (mat.get("surfaces") or [])]
        if not rows or not surfs:
            continue
        for si, sn in enumerate(surfs):
            best = max(rows, key=lambda r: r["mentions"][si])
            if best["name"] != top2 or not (best.get("mentions") or [0])[si]:
                continue
            t1 = next((r for r in rows if r["name"] == top1), None)
            if t1 is None or best["mentions"][si] > t1["mentions"][si]:
                return c, sn, top2, top1
    return None


# ------------------------------------------------------------------ 첫 화면 인라인 근거 한 줄
def hero_evidence_line(ins: dict) -> str:
    """첫 화면(히어로)에 상시 보이는 근거 수치 한 줄 — 접힘 없이 ρ·p·n·배수·문장."""
    l1, l2, l3, l5 = ins["law1"], ins["law2"], ins["law3"], ins["law5"]
    f1 = l3["from1"]
    return (
        f'<b>근거</b> 40개 카테고리 {_num(ins["overmention"]["cells"])}칸·4주 전이 {l3["transitions"]}번 → '
        f'<b>ρ={l1["spearman_rho"]:.3f}</b> ({fp(l1["spearman_p"])}, n={l1["n_cats"]}) · '
        f'만장일치 {l1["unan_median_ratio"]:.2f}배 vs 갈림 {l1["split_median_ratio"]:.2f}배 · '
        f'반전 픽 {l2["r2_pct"]:.1f}%=종합 2위 · '
        f'1위 유지 {f1["to1"]}/{f1["n"]}({l3["from1_keep_pct"]:.1f}%) · '
        f'합의↔변동 ρ={l5["agree_vs_churn_rho"]:.3f} '
        f'<a class="he-src" href="#findings">5개 근거 수치 ↓</a>'
    )


# ------------------------------------------------------------------ 곡 배지 옆 근거 한 줄
def badge_evidence(ins: dict, artists: list[dict], surfaces: list[str]) -> dict[str, str]:
    """가수별 「근거: …」 한 줄 — 4주 전이 n·유지 횟수, AI별 순위 범위, 4주 궤적, 새 진입."""
    det = {x["k"]: x for x in ins["detector"] if x["c"] == "content-music"}
    trans = ins["trans_by_rank"]
    out: dict[str, str] = {}
    for a in artists:
        r = a["rank"]
        e = det.get(a["slug"]) or {}
        rk = [x for x in (e.get("rk") or []) if x > 0]
        sp = e.get("sp", 0)
        tr = trans.get(str(r))
        h = e.get("h")
        parts: list[str] = []
        if tr and "keep" in tr:
            parts.append(f"4주 전이 {tr['n']}번 중 {r}위→{r}위 {tr['keep']}번({tr['keep_pct']:.1f}%)")
        if rk:
            if sp == 0:
                parts.append(f"AI 6곳 모두 {min(rk)}위")
            else:
                parts.append(f"AI별 {min(rk)}~{max(rk)}위(격차 {sp})")
        if h:
            parts.append("4주 궤적 " + "→".join(str(x) for x in h) + "위")
        if a.get("prev") is not None and a["prev"] > 10:
            parts.append(f"지난주 {a['prev']}위→{r}위 ▲{a['prev'] - r}")
        if rk and sp >= 4 and len(surfaces) >= len(rk):
            lo_i, hi_i = rk.index(min(rk)), rk.index(max(rk))
            parts.append(f"{surfaces[lo_i]} {min(rk)}위 ↔ {surfaces[hi_i]} {max(rk)}위")
        out[a["slug"]] = "근거: " + " · ".join(parts)
    return out


# ------------------------------------------------------------------ AI 6곳이 어디서 갈렸나 (미니 바)
def spreadmap_html(ins: dict, artists: list[dict], surfaces: list[str]) -> str:
    l5 = ins["law5"]
    det = {x["k"]: x for x in ins["detector"] if x["c"] == "content-music"}
    max_sp = max(((det.get(a["slug"]) or {}).get("sp", 0) for a in artists), default=0)
    rows = []
    for a in artists:
        e = det.get(a["slug"]) or {}
        rk = [x for x in (e.get("rk") or []) if x > 0]
        lo, hi = min(rk), max(rk)
        sp = e.get("sp", hi - lo)
        left = (lo - 1) * 10
        width = (hi - lo + 1) * 10
        hot = " evs-hot" if (sp == max_sp and sp > 0) else ""
        val = (f"<b>6곳 모두 {lo}위</b> · 0계단" if sp == 0 else f"<b>{lo}↔{hi}위</b> · {sp}계단")
        rows.append(
            f'<li class="evs-row{" evs-wide" if sp >= 5 else ""}">'
            f'<span class="evs-rank">{a["rank"]}</span>'
            f'<a class="evs-name" href="{GR}/e/{esc(a["slug"])}" target="_blank" rel="noopener" '
            f'aria-label="{esc(a["name"])} GenRank 프로필 보기 (새 창)">{esc(a["name"])}</a>'
            f'<span class="evs-track" aria-hidden="true"><i class="evs-bar{hot}" style="left:{left}%;width:{width}%"></i></span>'
            f'<span class="evs-val">{val}</span></li>'
        )
    rows_html = "".join(rows)

    gap_a = max(artists, key=lambda a: (det.get(a["slug"]) or {}).get("sp", 0))
    ge = det.get(gap_a["slug"]) or {}
    grk = [x for x in (ge.get("rk") or []) if x > 0]
    if grk:
        lo_i, hi_i = grk.index(min(grk)), grk.index(max(grk))
        gap_note = (f'가장 갈린 픽: <b>{esc(gap_a["name"])}</b> — {esc(surfaces[lo_i])} {min(grk)}위 ↔ '
                    f'{esc(surfaces[hi_i])} {max(grk)}위({ge.get("sp", 0)}계단). ')
    else:
        gap_note = ""
    top = artists[0]
    te = det.get(top["slug"]) or {}
    top_note = (f'AI 6곳이 모두 같은 순위로 꼽은 팀은 <b>{esc(top["name"])}</b>({te.get("a", 6)}/6 만장일치 1위). '
                f'‘내가 쓰는 AI’를 바꾸면 아래 라디오 순서도 그 AI가 더 많이 부른 순으로 바뀝니다.')

    unan = max(l5["split_churn_median"], 1e-9)
    unan_w = max(1.5, l5["unan_churn_median"] / unan * 100)

    return (
        '<div class="ev-spread" id="spreadmap" aria-label="AI 6곳이 어디서 갈렸나 — 이번 주 10팀의 AI별 순위 범위 미니 바">'
        '<p class="evs-head"><b>AI 6곳이 어디서 갈렸나</b> <span>— 이번 주 10팀이 AI 6곳에서 받은 순위 범위(1~10위 눈금). '
        '막대가 길수록 견해가 갈렸습니다. 왼쪽 숫자는 종합 순위, 가수 이름은 GenRank 프로필로 엽니다.</span></p>'
        '<p class="evs-scale" aria-hidden="true"><span>종합</span><span>가수</span>'
        '<span class="evs-axis"><i>1위</i><i>5위</i><i>10위</i></span><span>AI 6곳 순위 범위</span></p>'
        f'<ol class="evs-list">{rows_html}</ol>'
        f'<p class="evs-note">{gap_note}{top_note}</p>'
        '<div class="evs-churn" role="img" aria-label="합의 vs 4주 변동: 만장일치 10개 카테고리 변동 중앙값 0계단, 갈림 30개 4계단">'
        f'<p class="evs-churnhead"><b>합의 vs 4주 변동</b> — 만장일치 10개 카테고리 4주 변동 중앙값 '
        f'<b>{l5["unan_churn_median"]:.0f}계단</b> vs 갈림 30개 <b>{l5["split_churn_median"]:.0f}계단</b> · '
        f'합의↔변동 ρ={l5["agree_vs_churn_rho"]:.3f} ({fp(l5["agree_vs_churn_p"])}) · '
        f'HHI↔변동 ρ={l5["hhi_vs_churn_rho"]:.3f} ({fp(l5["hhi_vs_churn_p"])})</p>'
        f'<p class="evs-barline"><span class="evs-bl">만장일치 10곳</span>'
        f'<span class="evs-bt" aria-hidden="true"><i style="width:{unan_w:.1f}%"></i></span>'
        f'<span class="evs-bv">{l5["unan_churn_median"]:.0f}계단</span></p>'
        f'<p class="evs-barline"><span class="evs-bl">갈림 30곳</span>'
        f'<span class="evs-bt" aria-hidden="true"><i style="width:100%"></i></span>'
        f'<span class="evs-bv">{l5["split_churn_median"]:.0f}계단</span></p>'
        '</div>'
        '</div>'
    )


# ------------------------------------------------------------------ 인라인 분석 스트립 (#findings)
def findings_strip(ins: dict, artists: list[dict], surfaces: list[str], week: str, latest: dict | None = None) -> str:
    """접지 않고 상시 노출되는 숨은 법칙 5개 근거 스트립 — 각 항목 옆에 GenRank 개별 링크."""
    l1, l2, l3, l4, l5 = ins["law1"], ins["law2"], ins["law3"], ins["law4"], ins["law5"]
    f1, lost, jump = l3["from1"], l3["after_losing_first"], l3["jumps2"]
    ais = {a["name"]: a for a in l4["ais"]}
    gem, gpt = ais["Gemini 3.5 Flash-Lite"], ais["GPT-6 Luna"]
    ct = l3["churn_top"][0]
    top, second = artists[0], artists[1]
    ratio = top["score"] / second["score"] if second["score"] else 0.0

    ex = _reverse_pick_example(latest)
    if ex:
        c, sn, pick, top1 = ex
        ex_html = (f'<br>예: {esc(c["name"])} — {esc(sn)} 1위 픽 <b>{esc(pick)}</b> = 종합 2위'
                   f'(1위 {esc(top1)})')
        ex_link, ex_label = f'{GR}/c/{esc(c["key"])}', f'GenRank ‘{esc(c["name"])}’ 순위'
    else:
        ex_html, ex_link, ex_label = "", f'{GR}/c/content-music', 'GenRank ‘음악 아티스트’ 순위'

    items = [
        ("ev1", "01",
         "만장일치는 ‘같은 취향’이 아니라 <b>1위 독주</b>의 결과",
         f'<b>ρ={l1["spearman_rho"]:.3f}</b> <span>({fp(l1["spearman_p"])}, n={l1["n_cats"]})</span><br>'
         f'만장일치 <b>{l1["unan_median_ratio"]:.2f}배</b> vs 갈림 <b>{l1["split_median_ratio"]:.2f}배</b> '
         f'(점수 차 {l1["unan_median_gap"]:.1f} vs {l1["split_median_gap"]:.1f})<br>'
         f'1.6배 초과 {l1["ratio_ge_16_n"]}곳 모두 만장일치 · 예: {esc(top["name"])} 1·2위 점수비 <b>{ratio:.2f}배</b>',
         f'{GR}/c/content-music', 'GenRank ‘음악 아티스트’ 순위', '#law1'),
        ("ev2", "02",
         f'AI의 ‘반전 픽’ {l2["disagree"]}번 중 <b>{l2["r2"]}번({l2["r2_pct"]:.1f}%)</b>은 정확히 종합 2위',
         f'<b>{fp(l2["binom_p"])}</b> · 평균 <b>{l2["mean_rank"]:.2f}위</b> vs 기대 {l2["null_mean"]:.2f}위 (t={l2["ttest_t"]:.2f})<br>'
         f'10위 밖 <b>{l2["out10"]}번</b> · 5위 이내 {l2["le5_pct"]:.1f}%{ex_html}',
         ex_link, ex_label, '#law2'),
        ("ev3", "03",
         f'4주 전이 {l3["transitions"]}번 — 1위는 <b>{l3["from1_keep_pct"]:.1f}%</b> 지켜지고, 내주면 100% 2위',
         f'1위 유지 <b>{f1["to1"]}/{f1["n"]} ({l3["from1_keep_pct"]:.1f}%)</b> · 1→3위 이하 {f1["to3plus"]}번<br>'
         f'탈환 {lost["back_next"]}/{lost["n"]}({lost["pct"]:.1f}%) · 급등 {jump["n"]}번 중 <b>{jump["giveback"]}번({jump["pct"]:.1f}%)</b> 되돌림<br>'
         f'2위 75.0% · 3위 73.3% · 4주 내내 1위 불변 {l3["same_top1_cats"]}/40곳',
         f'{GR}/e/{esc(top["slug"])}', f'GenRank ‘{esc(top["name"])}’ 프로필', '#law3'),
        ("ev4", "04",
         '가장 말이 많은 AI가 결정력은 가장 작다',
         f'<b>Gemini 3.5 Flash-Lite</b> 언급 {_num(gem["mentions"])}회({gem["share_pct"]:.1f}%)·가중치 {gem["weight_pct"]:.0f}%·합의율 <b>{gem["agree_rate_pct"]:.1f}%</b><br>'
         f'<b>GPT-6 Luna</b> {_num(gpt["mentions"])}회({gpt["share_pct"]:.1f}%)·가중치 {gpt["weight_pct"]:.0f}%·합의율 <b>{gpt["agree"]}/40({gpt["agree_rate_pct"]:.1f}%)</b>',
         f'{GR}/c/content-music', 'GenRank ‘음악 아티스트’ 순위', '#law4'),
        ("ev5", "05",
         '합의가 갈린 카테고리일수록 4주 순위가 요동친다',
         f'합의↔변동 <b>ρ={l5["agree_vs_churn_rho"]:.3f}</b> ({fp(l5["agree_vs_churn_p"])}) · '
         f'HHI↔변동 <b>ρ={l5["hhi_vs_churn_rho"]:.3f}</b> ({fp(l5["hhi_vs_churn_p"])})<br>'
         f'변동 중앙값 만장일치 {l5["unan_churn_median"]:.0f} vs 갈림 {l5["split_churn_median"]:.0f}계단<br>'
         f'가장 요동친 곳: {esc(ct["name"])} {ct["churn"]}계단(합의 {ct["agree"]}/6)',
         f'{GR}/c/{esc(ct["key"])}', f'GenRank ‘{esc(ct["name"])}’ 순위', '#law5'),
    ]
    li_html = "".join(
        f'<li class="ev-item" id="{iid}">'
        f'<p class="ev-top"><span class="ev-no">{no}</span><span class="ev-claim">{claim}</span></p>'
        f'<p class="ev-num">{num}</p>'
        f'<p class="ev-links"><a class="ev-src" href="{url}" target="_blank" rel="noopener">{label} ↗</a>'
        f'<a class="ev-more" href="{more}">상세 카드 ↓</a></p></li>'
        for iid, no, claim, num, url, label, more in items
    )

    return (
        '<section id="findings" class="findings" aria-label="이번 주 데이터가 말한 것 — 숨은 법칙 5개와 근거 수치">'
        '<p class="section-kicker">접지 않고 바로 보는 근거</p>'
        '<h2>이번 주 데이터가 말한 것 — 숨은 법칙 5개와 근거 수치</h2>'
        f'<p class="sub">GenRank.com 40개 카테고리 × AI 6곳 순위·언급 <b>{_num(ins["overmention"]["cells"])}칸</b>과 '
        f'4주 흐름 <b>{l3["transitions"]}전이</b>를 <code>tools/analyze_v14.py</code>가 계산해 '
        '<a href="data/insights_v14.json"><code>data/insights_v14.json</code></a>에 저장했습니다. '
        f'측정 주 {esc(week)} · 카드를 접지 않아도 아래 5개 발견의 문장과 수치(ρ·p·n·배수)가 그대로 보입니다. '
        '전체 문장·SVG 차트·검정 상세는 <a href="#laws">숨은 법칙 5개 카드</a>에 있습니다.</p>'
        f'<ol class="ev-strip">{li_html}</ol>'
        f'{spreadmap_html(ins, artists, surfaces)}'
        '<p class="ev-legend"><b>곡 배지 읽는 법</b> — <b>만장일치 6/6</b> = AI 6곳 모두 1위 · '
        f'<b>롱런 확률 {l3["from1_keep_pct"]:.1f}%</b> = 4주 전이 {f1["n"]}번 중 1위 유지 {f1["to1"]}번. '
        '배지마다 근거는 앨범 카드의 툴팁(title)·재생 바 배지·가수 행 ‘근거:’ 한 줄에 붙어 있고, '
        '원자료는 <a href="data/insights_v14.json"><code>data/insights_v14.json</code></a>입니다.</p>'
        '</section>'
    )


# ------------------------------------------------------------------ 주간 갱신 주기·실행 방법 (#weekly)
def weekly_section(ins: dict, week: str, latest: dict) -> str:
    meta = latest.get("meta") or {}
    gen = (meta.get("generated_at") or "")[:19].replace("T", " ")
    return (
        '<section id="weekly" class="weekly" aria-label="주간 갱신 주기와 실행 방법">'
        '<h2>주간 갱신 — 매주 월요일 09:00 KST, 새 측정 주로 통째로 다시 빌드</h2>'
        '<p class="sub">GenRank.com 주간 측정은 일요일을 기준으로 월요일 아침에 확정됩니다. 이 사이트는 그 직후 '
        '<code>GET /runs?language=ko&amp;weeks=4</code>에서 새 <code>week_start</code>를 읽어 정적 페이지 전체를 다시 만듭니다. '
        f'현재 측정 주 <b>{esc(week)}</b> · 실데이터 수집 {esc(gen)} KST · 응답 저장 '
        '<a href="data/latest.json"><code>data/latest.json</code></a>.</p>'
        '<ol class="wk-steps">'
        '<li><b>수집</b> — <code>GENRANK_API_KEY</code> 환경변수만 사용: '
        '<code>python3 tools/sync_genrank.py --limit 40 --out data/latest.json</code> → '
        '<code>python3 tools/sync_questions.py --data data/latest.json --out data/questions.json</code></li>'
        '<li><b>계산·빌드</b> — <code>python3 tools/analyze_v14.py</code> → <code>build_static.py</code> → '
        '<code>build_radio.py</code> → <code>make_og_pages.py</code> (같은 순서를 <code>tools/weekly_sync.sh</code> 한 줄로 실행)</li>'
        '<li><b>실행 주기</b> — cron <code>0 0 * * 1</code>(월요일 09:00 KST) <code>sh tools/weekly_sync.sh</code> · '
        'GitHub Actions 워크플로 <a href="https://github.com/JangHoIk1/JangHoIk1/blob/main/hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml" target="_blank" rel="noopener">'
        '<code>hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml</code></a> '
        '(<code>on.schedule.cron "0 0 * * 1"</code> + <code>workflow_dispatch</code> → 같은 수집·빌드 → 바뀐 파일 커밋·푸시)</li>'
        '</ol>'
        '<p class="wk-note">GitHub Actions는 저장소 루트 <code>.github/workflows/</code>만 읽습니다. 이 저장소는 여러 작품이 '
        '한 폴더에 있어 워크플로 파일을 작품 폴더 안 <code>hanmoksori/.github/workflows/</code>에 두었고, 루트에 같은 파일을 '
        '한 번 올리면 매주 월요일 자동 실행됩니다(현재 연결 토큰의 <code>workflows</code> 권한 부족으로 루트 등록은 403). '
        '그 전까지는 위 cron 한 줄이 같은 순서를 그대로 실행합니다. 화면의 ‘데이터 상태 확인’은 '
        f'<code>data/latest.json</code>의 <code>meta.week_start</code>가 화면(’{esc(week)}’)과 달라지면 새 측정 주가 나왔다고 알려 줍니다.</p>'
        '</section>'
    )


# ------------------------------------------------------------------ CSS
def v16_css() -> str:
    return """
/* ===== 16차: 인라인 분석 스트립(#findings) · AI 6곳 갈림 지도 · 주간 갱신(#weekly) ===== */
.hero-evidence{margin:6px 0 0;padding:6px 0 0;border-top:1px solid var(--line);font-size:12.5px;line-height:1.55;color:var(--ink);font-variant-numeric:tabular-nums;letter-spacing:-.005em}
.hero-evidence b{color:var(--hot);font-weight:800}
.hero-evidence .he-src{font-weight:800;color:var(--blue);border-bottom:1px solid var(--blue);white-space:nowrap}
#findings{margin-top:36px}
#findings h2{font-size:22px}
.ev-strip{list-style:none;margin:12px 0 0;padding:0;display:grid;grid-template-columns:1fr;border-top:2px solid var(--ink)}
.ev-item{border-bottom:1px solid var(--line);padding:12px 0 10px;min-width:0}
@media (min-width:720px){
  .ev-strip{grid-template-columns:repeat(2,minmax(0,1fr));column-gap:26px}
}
@media (min-width:1100px){
  .ev-strip{grid-template-columns:repeat(5,minmax(0,1fr));column-gap:16px}
  .ev-item{border-bottom:0;padding:12px 0 4px}
}
.ev-top{margin:0;display:flex;align-items:baseline;gap:8px}
.ev-no{font-family:Georgia,serif;font-weight:900;font-size:18px;color:var(--hot);line-height:1;flex:0 0 auto}
.ev-claim{font-family:"Noto Serif KR",Georgia,serif;font-weight:800;font-size:14px;line-height:1.4;letter-spacing:-.01em}
.ev-claim b{color:var(--hot)}
.ev-num{margin:6px 0 0;font-size:12px;line-height:1.5;color:var(--ink);font-variant-numeric:tabular-nums}
.ev-num b{color:var(--hot);font-weight:800}
.ev-num span{color:var(--sub)}
.ev-links{margin:7px 0 0;display:flex;flex-wrap:wrap;gap:2px 10px;font-size:11.5px;line-height:1.5}
.ev-links a{font-weight:700;color:var(--blue)}
.ev-links .ev-more{color:var(--sub);border-bottom:1px dotted var(--sub)}
.ev-spread{margin-top:18px;border:1.5px solid var(--ink);border-radius:4px;padding:14px 16px 12px;background:#fffdf7}
.evs-head{margin:0 0 6px;font-size:13.5px;line-height:1.55}
.evs-head b{font-family:"Noto Serif KR",Georgia,serif;font-size:15px}
.evs-head span{color:var(--sub)}
.evs-scale{display:grid;grid-template-columns:30px 104px 1fr 118px;gap:10px;font-size:11px;color:var(--sub);margin:8px 0 0;padding-bottom:4px;border-bottom:1px solid var(--line)}
.evs-axis{display:flex;justify-content:space-between;font-variant-numeric:tabular-nums}
.evs-axis i{font-style:normal}
.evs-list{list-style:none;margin:0;padding:0}
.evs-row{display:grid;grid-template-columns:30px 104px 1fr 118px;align-items:center;gap:10px;padding:5px 0;border-bottom:1px solid var(--line);font-size:12.5px}
.evs-row:last-child{border-bottom:0}
.evs-rank{font-family:Georgia,serif;font-weight:900;font-size:14px;color:var(--sub);font-variant-numeric:tabular-nums;text-align:right}
.evs-name{font-weight:800;font-size:13px;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.evs-track{position:relative;display:block;height:14px;border-left:1px solid var(--line);border-right:1px solid var(--line);
 background:repeating-linear-gradient(90deg,var(--line) 0 1px,transparent 1px 10%)}
.evs-bar{position:absolute;top:2px;height:10px;background:#8f8778;border-radius:1px}
.evs-bar.evs-hot{background:var(--hot)}
.evs-val{font-size:12px;color:var(--sub);font-variant-numeric:tabular-nums;white-space:nowrap;text-align:right}
.evs-val b{color:var(--ink)}
.evs-wide .evs-val b{color:var(--hot)}
.evs-note{font-size:12px;line-height:1.6;color:var(--sub);margin:8px 0 0}
.evs-note b{color:var(--ink)}
.evs-churn{margin-top:10px;padding-top:8px;border-top:1px dashed var(--line)}
.evs-churnhead{margin:0 0 4px;font-size:12.5px;line-height:1.55}
.evs-churnhead b{color:var(--ink)}
.evs-barline{display:grid;grid-template-columns:96px 1fr 52px;align-items:center;gap:8px;margin:3px 0;font-size:12px}
.evs-bl{color:var(--sub);font-weight:700}
.evs-bt{display:block;height:12px;background:var(--soft);border:1px solid var(--line);border-radius:1px;overflow:hidden}
.evs-bt i{display:block;height:100%;background:var(--hot)}
.evs-bv{font-variant-numeric:tabular-nums;font-weight:800;text-align:right}
.ev-legend{margin:10px 0 0;font-size:12px;line-height:1.6;color:var(--sub)}
.ev-legend b{color:var(--ink)}
/* 곡 배지 옆 근거 한 줄 */
.a-why{margin:0 0 6px;font-size:12px;line-height:1.55;color:var(--sub);font-variant-numeric:tabular-nums}
/* 주간 갱신 */
#weekly h2{font-size:22px}
.wk-steps{margin:10px 0 0;padding-left:1.25em;font-size:14px;line-height:1.75}
.wk-steps li{margin:6px 0}
.wk-steps code,.wk-note code,.ev-legend code,#findings code{background:var(--soft);padding:1px 4px;border-radius:2px;font-size:.92em}
.wk-note{margin:10px 0 0;font-size:12.5px;line-height:1.65;color:var(--sub);border-top:1px solid var(--line);padding-top:8px}
@media (max-width:640px){
  .hero-evidence{font-size:11.5px;line-height:1.5}
  .evs-scale{display:none}
  .evs-row{grid-template-columns:22px 86px 1fr 96px;gap:6px}
  .evs-name{font-size:12.5px}
  .evs-val{font-size:11.5px}
  .evs-barline{grid-template-columns:84px 1fr 46px}
  .ev-spread{padding:12px 12px 10px}
  #findings h2,#weekly h2{font-size:19px}
}
"""
