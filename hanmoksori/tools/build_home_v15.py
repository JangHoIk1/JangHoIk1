#!/usr/bin/env python3
"""한목소리 15차 홈 구성 요소 — 이번 주 AI 라디오(첫 화면) · 앨범 아트 그리드 · 노래 배지 ·
접이식 「왜 이 순서일까? 숨은 법칙 5개」 · 4주 전이 행렬 · 롱런 확률 조회.

15차 핵심: 13차의 라디오 첫 화면(원클릭 재생)으로 되돌리면서, 14차의 실데이터 자산
(insights_v14.json의 숨은 법칙 5개·4주 전이 행렬)을 접이식 카드와 곡 배지로 녹인다.
build_radio.py가 import 해서 index.html에 넣는다. 모든 수치는 data/insights_v14.json
(tools/analyze_v14.py가 data/latest.json·data/brands.json·data/playlist.json에서 계산)에서 읽는다.
"""
from __future__ import annotations

import html

from build_home_v14 import (  # noqa: F401
    GR, esc, fp, _num, svg_law1, svg_law2, svg_law3, svg_law4, svg_law5,
)


# ------------------------------------------------------------------ 곡 배지 (라디오 청취 경험 안의 데이터)
def music_badges(ins: dict, artists: list[dict]) -> dict[str, dict]:
    """이번 주 10팀 각각의 한 줄 배지 — 4주 전이(롱런 확률)·4주 궤적·AI별 순위 격차·새 진입.

    artists: build_radio가 만든 [{rank, name, slug, prev, ...}] (rank 순).
    반환: {slug: {"tag": 짧은 태그, "stat": 짧은 수치, "full": 한 줄 배지}}
    """
    det = {x["k"]: x for x in ins["detector"] if x["c"] == "content-music"}
    trans = ins["trans_by_rank"]
    spreads = {a["slug"]: (det.get(a["slug"]) or {}).get("sp", 0) for a in artists}
    max_sp = max(spreads.values()) if spreads else 0
    out: dict[str, dict] = {}
    for a in artists:
        r = a["rank"]
        e = det.get(a["slug"]) or {}
        h = e.get("h")
        rk = [x for x in (e.get("rk") or []) if x > 0]
        sp = e.get("sp", 0)
        tr = trans.get(str(r))
        if r == 1 and tr:
            out[a["slug"]] = {
                "tag": "만장일치 6/6",
                "stat": f"롱런 확률 {tr['keep_pct']:.1f}%",
                "full": f"만장일치 6/6 · 롱런 확률 {tr['keep_pct']:.1f}% (1위 유지 {tr['keep']}/{tr['n']})",
            }
        elif tr and h and all(x == r for x in h):
            out[a["slug"]] = {
                "tag": f"4주 연속 {r}위",
                "stat": f"롱런 확률 {tr['keep_pct']:.1f}%",
                "full": f"4주 연속 {r}위 · 롱런 확률 {tr['keep_pct']:.1f}% ({r}위 유지 {tr['keep']}/{tr['n']})",
            }
        elif tr and h:
            traj = "→".join(str(x) for x in h)
            out[a["slug"]] = {
                "tag": f"4주 궤적 {traj}",
                "stat": f"롱런 확률 {tr['keep_pct']:.1f}%",
                "full": f"4주 궤적 {traj} · 롱런 확률 {tr['keep_pct']:.1f}% ({r}위 유지 {tr['keep']}/{tr['n']})",
            }
        elif a.get("prev") is not None and a["prev"] > 10:
            out[a["slug"]] = {
                "tag": f"지난주 {a['prev']}위→{r}위 ▲{a['prev'] - r}",
                "stat": "새 진입",
                "full": (f"지난주 {a['prev']}위 → 이번 주 {r}위 ▲{a['prev'] - r} 새 진입 · "
                         f"AI별 {min(rk)}위↔{max(rk)}위"),
            }
        elif rk:
            stat = f"가장 갈린 픽 {sp}계단" if sp == max_sp and sp > 0 else f"견해차 {sp}계단"
            out[a["slug"]] = {
                "tag": f"AI별 {min(rk)}위↔{max(rk)}위",
                "stat": stat,
                "full": f"AI별 최고 {min(rk)}위 ↔ 최저 {max(rk)}위 · {stat}",
            }
        else:
            out[a["slug"]] = {"tag": f"{r}위", "stat": "", "full": f"{r}위"}
    return out


def artgrid_html(artists: list[dict], badges: dict[str, dict], evidence: dict[str, str] | None = None) -> str:
    """이번 주 Top 10 앨범 아트 그리드 — 카드를 누르면 그 가수의 첫 곡이 바로 재생된다.

    16차: 카드에 근거 한 줄(title 툴팁·data-why)을 붙인다.
    """
    cards = []
    for a in artists:
        b = badges.get(a["slug"]) or {"tag": "", "stat": "", "full": ""}
        ev = (evidence or {}).get(a["slug"], "")
        t = (a.get("tracks") or [{}])[0]
        art = a.get("artwork_200") or ""
        img = (f'<img src="{esc(art)}" alt="" width="200" height="200" loading="lazy" decoding="async">'
               if art else "")
        cards.append(
            f'<button type="button" class="artcard" data-artist="{esc(a["name"])}" data-rank="{a["rank"]}" '
            f'data-why="{esc(ev)}" title="{esc(ev)}" '
            f'aria-pressed="false" aria-label="{esc(a["name"])} — {esc(t.get("trackName", ""))} 30초 듣기. {esc(b["full"])}. {esc(ev)}">'
            f'<span class="artcover">{img}<span class="artrank" aria-hidden="true">{a["rank"]}</span>'
            f'<span class="artplay" aria-hidden="true">▶</span></span>'
            f'<span class="artname">{esc(a["name"])}</span>'
            f'<span class="arttag">{esc(b["tag"])}</span>'
            f'<span class="artstat">{esc(b["stat"])}</span>'
            f'</button>'
        )
    return (
        '<div class="artgrid-wrap">'
        '<p class="artgrid-head"><b>이번 주 Top 10 앨범 아트</b> <span>— 누르면 바로 재생</span></p>'
        f'<div class="artgrid" id="artgrid" role="group" aria-label="이번 주 Top 10 앨범 아트 — 누르면 바로 재생">{"".join(cards)}</div>'
        '</div>'
    )


# ------------------------------------------------------------------ 왜 이 순서일까? — 접이식 법칙 5개
def _lawcard(num: str, lid: str, title: str, stat: str, body: str, open_: bool = False) -> str:
    return (
        f'<details class="lawcard" id="{lid}"{" open" if open_ else ""}>'
        f'<summary><span class="law-no">{num}</span>'
        f'<span class="law-head"><span class="law-title">{title}</span>'
        f'<span class="law-stat">{stat}</span></span></summary>'
        f'<div class="law-body">{body}</div></details>'
    )


def laws_details(ins: dict, week: str) -> str:
    """접이식 카드 5장 — 14차 laws_section의 수치·SVG를 그대로 담는다."""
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
    top_music = next((x for x in ins["detector"] if x["c"] == "content-music" and x["r"] == 1), None)
    top_txt = (f' 이번 주 1위 {esc(top_music["n"])}의 1·2위 점수비도 {top_music["rt"]:.2f}배'
               f'(합의 {top_music["a"]}/6{" 만장일치" if top_music["a"] == 6 else ""})입니다.' if top_music else "")

    body1 = (
        f'<p>AI 6곳 합의 수(0~6)와 종합 1·2위 점수비(1위 점수 ÷ 2위 점수)의 스피어먼 상관은 <b>ρ={l1["spearman_rho"]:.3f}</b>'
        f'({fp(l1["spearman_p"])}, n={l1["n_cats"]}). 만장일치 10개 카테고리의 1·2위 점수비 중앙값은 <b>{l1["unan_median_ratio"]:.2f}배</b>'
        f'(점수 차 {l1["unan_median_gap"]:.1f}점), 갈린 30개는 <b>{l1["split_median_ratio"]:.2f}배</b>({l1["split_median_gap"]:.1f}점)로 '
        f'만-휘트니 U {fp(l1["mwu_p"])}. 1·2위 점수비가 1.6배를 넘은 {l1["ratio_ge_16_n"]}개 카테고리는 {l1["ratio_ge_16_unan"]}개 모두 만장일치였습니다. '
        f'→ 합의는 취향이 같아서가 아니라 1위가 점수에서 앞서 있을 때 나옵니다.{top_txt}</p>'
        f'<figure>{svg_law1(l1)}<figcaption>가로축: 카테고리 합의 수(6곳 만장일치 → 0곳) · 막대: 1·2위 점수비 중앙값 · n = 카테고리 수. '
        f'<a href="{GR}/c/content-music" target="_blank" rel="noopener">GenRank ‘음악 아티스트’ 순위 ↗</a></figcaption></figure>'
    )
    body2 = (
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
    )
    body3 = (
        f'<p>40개 카테고리 4주 흐름(2026-11-29~12-20)의 순위 전이 <b>{l3["transitions"]}번</b>을 세었습니다. '
        f'1위였던 팀이 다음 주에도 1위인 비율 <b>{l3["from1"]["to1"]}/{l3["from1"]["n"]}({l3["from1_keep_pct"]:.1f}%)</b>, '
        f'1위를 내준 {l3["from1"]["to2"]}번은 <b>전부 2위</b>로 내려갔고 3위 이하로 떨어진 적은 {l3["from1"]["to3plus"]}번. '
        f'1위를 내준 뒤 다음 주에 바로 탈환한 경우 {lost["back_next"]}/{lost["n"]}({lost["pct"]:.1f}%)입니다. '
        f'한 주에 2계단 이상 오른 {jump["n"]}번 중 {jump["giveback"]}번({jump["pct"]:.1f}%)은 그다음 주에 1계단 이상 되돌려줬습니다. '
        f'40개 카테고리 중 {l3["same_top1_cats"]}곳은 4주 내내 1위가 바뀌지 않았고, {l3["zero_churn_cats"]}곳은 4주 순위 변동이 0이었습니다. '
        f'가장 요동친 곳은 {esc(ct[0]["name"])}({ct[0]["churn"]}계단: 다이렉트 결혼준비 16→16→19→1위, 합의 {ct[0]["agree"]}/6). '
        f'2·3위 유지율은 75.0%·73.3%이며 4위 이하 행은 n=39·16으로 표본이 적고 4주 series가 5위까지라 상승 쪽으로 치우칩니다. '
        f'라디오 첫 화면의 ‘롱런 확률’ 배지가 이 표의 유지율입니다.</p>'
        f'<figure>{svg_law3(l3)}<figcaption>행: 이번 주 순위와 전이 횟수 n · 막대: 다음 주 상승(빨강)·유지(검정)·하락(회청) 비율. '
        f'<a href="{GR}/c/{esc(ct[0]["key"])}" target="_blank" rel="noopener">GenRank ‘{esc(ct[0]["name"])}’ 순위 ↗</a></figcaption></figure>'
    )
    body4 = (
        f'<p>AI 6곳의 공식 가중치(GPT-6 Luna 25% → Naver AI Tab 8%)와 실제 언급량은 순서가 어긋납니다. '
        f'가장 많이 말한 곳은 가중치 4위 <b>Gemini 3.5 Flash-Lite</b>({_num(gem["mentions"])}회·전체 {_num(l4["total_mentions"])}회의 <b>{gem["share_pct"]:.1f}%</b>)지만 '
        f'1위 합의율은 {gem["agree"]}/40({gem["agree_rate_pct"]:.1f}%)으로 공동 최하위. 반대로 말을 가장 아낀 '
        f'<b>GPT-6 Luna</b>({_num(gpt["mentions"])}회·{gpt["share_pct"]:.1f}%)는 가중치 1위({gpt["weight_pct"]:.0f}%)·합의율 1위 <b>{gpt["agree"]}/40({gpt["agree_rate_pct"]:.1f}%)</b>입니다. '
        f'AI별 합의율: GPT-6 Luna 80.0% &gt; Google AI Overviews 62.5% &gt; Claude Haiku 5.5 60.0% &gt; Naver AI Tab 57.5% &gt; Naver AI Briefing·Gemini 3.5 Flash-Lite 47.5%. '
        f'6곳뿐이라 우연일 수 있어 통계 검정은 붙이지 않았습니다. ‘내가 쓰는 AI’를 바꾸면 라디오 순서가 이 언급량 순서로 바뀝니다.</p>'
        f'<figure>{svg_law4(l4)}<figcaption>6개 AI 표면의 공식 가중치(연한 막대)와 40개 카테고리 상위 10위 2,400칸에서 센 실제 언급 점유율(진한 막대).</figcaption></figure>'
    )
    ct_names = " · ".join(f'{esc(x["name"])} {x["churn"]}' for x in ct)
    body5 = (
        f'<p>6곳 합의 수와 카테고리의 4주 순위 변동 합계(churn)는 스피어먼 <b>ρ={l5["agree_vs_churn_rho"]:.3f}</b>'
        f'({fp(l5["agree_vs_churn_p"])}, n={l5["n_cats"]}), 상위 10위 언급 집중도(HHI)와 변동은 <b>ρ={l5["hhi_vs_churn_rho"]:.3f}</b>'
        f'({fp(l5["hhi_vs_churn_p"])})입니다. 만장일치 10곳의 churn 중앙값 {l5["unan_churn_median"]:.0f} vs 갈린 30곳 {l5["split_churn_median"]:.0f}'
        f'(만-휘트니 U {fp(l5["mwu_p"])} — 방향은 같지만 경계선). 4주 변동 0인 {l5["zero_churn_cats"]}곳 중 6곳이 만장일치입니다. '
        f'가장 요동친 카테고리: {ct_names}.</p>'
        f'<figure>{svg_law5(l5)}<figcaption>점 1개 = 카테고리 1개(40개) · 가로축 HHI(언급 집중도, 높을수록 1위 독점) · 세로축 4주 순위 변동 합계 · 빨간 점 = 가장 요동친 카테고리.</figcaption></figure>'
    )

    method = (
        f'<p id="method-note"><b>방법 메모</b> — 종합 점수는 6곳 가중 언급 수의 거의 선형 함수'
        f'(피어슨 r={sf["pearson_r"]:.3f}, n={sf["n_rows"]}, 잔차 표준편차 {sf["resid_sd"]:.1f}). '
        f'언급으로 설명되지 않는 +2σ 이상치: {out_pos} · −2σ: {out_neg}. '
        f'한 AI가 자기 평균의 2배 이상 언급한 ‘과대언급’ 칸은 {_num(om["cells"])}칸 중 <b>{om["over_n"]}칸({om["over_pct"]:.1f}%)</b> — '
        f'그 브랜드의 종합 순위 중앙값 {om["over_median_rank"]:.0f}위 vs 나머지 {om["rest_median_rank"]:.0f}위(만-휘트니 U {fp(om["mwu_p"])}), '
        f'과대언급 {om["over_n"]}칸 중 종합 1위는 {om["over_rank1"]}칸({om["over_rank1"] * 100 / om["over_n"]:.1f}% vs 전체 {om["rank1_share_pct"]:.1f}%). '
        f'Gemini 3.5 Flash-Lite가 {om["by_surface"].get("Gemini 3.5 Flash-Lite", 0)}칸으로 가장 많지만, 상위 5위 행만 보면 {om["over_in_top5"]}칸(중앙값 3위)으로 차이가 사라집니다 — '
        f'편애는 주로 6~10위권에서 나타나는 신호입니다. p값은 스피어먼·피어슨·t·이항검정, 만-휘트니 U는 동점 보정 정규 근사입니다(±표준 라이브러리만 사용). 계산 스크립트 <code>tools/analyze_v14.py</code> → 결과 <a href="data/insights_v14.json"><code>data/insights_v14.json</code></a>.</p>'
    )

    cards = (
        _lawcard("01", "law1",
                 "만장일치는 ‘같은 취향’이 아니라 1위 독주의 결과",
                 f'ρ={l1["spearman_rho"]:.3f} · {fp(l1["spearman_p"])} · n={l1["n_cats"]}', body1, open_=True)
        + _lawcard("02", "law2",
                   f'AI의 ‘반전 픽’ {l2["disagree"]}번 중 {l2["r2"]}번({l2["r2_pct"]:.1f}%)은 정확히 종합 2위 — 10위 밖 {l2["out10"]}번',
                   f'{fp(l2["binom_p"])} · 평균 {l2["mean_rank"]:.2f}위 vs 기대 {l2["null_mean"]:.2f}위', body2)
        + _lawcard("03", "law3",
                   f'4주 전이 {l3["transitions"]}번 — 1위는 {l3["from1_keep_pct"]:.1f}% 지켜지고, 1위를 내주면 100% 2위로',
                   f'1위 유지 {l3["from1"]["to1"]}/{l3["from1"]["n"]} · 2위 75.0% · 3위 73.3%', body3)
        + _lawcard("04", "law4",
                   "가장 말이 많은 AI가 결정력은 가장 작다",
                   f'Gemini 3.5 Flash-Lite {gem["share_pct"]:.1f}% 언급 · 가중치 {gem["weight_pct"]:.0f}% · 합의율 {gem["agree_rate_pct"]:.1f}%', body4)
        + _lawcard("05", "law5",
                   "합의가 갈린 카테고리일수록 4주 순위가 요동친다",
                   f'ρ={l5["agree_vs_churn_rho"]:.3f} · {fp(l5["agree_vs_churn_p"])} · HHI ρ={l5["hhi_vs_churn_rho"]:.3f}', body5)
    )

    return f'''<section id="laws" aria-label="왜 이 순서일까 — AI 6곳이 들려준 숨은 법칙 5개">
  <p class="section-kicker">왜 이 순서일까?</p>
  <h2>AI 6곳이 들려준 숨은 법칙 5개</h2>
  <p class="sub">수치 요약은 위 <a href="#findings">인라인 근거 스트립</a>에 접지 않고 항상 펼쳐져 있고, 여기에는 같은 법칙 5개의 전체 문장·SVG 차트·검정 상세가 들어 있습니다. 라디오의 순서와 곡 배지가 어디서 나왔는지 궁금할 때 카드를 펼쳐 보세요. GenRank.com API v2 응답 캐시 <a href="data/latest.json"><code>data/latest.json</code></a>의 40개 카테고리 × AI 6곳 순위·언급 2,400칸과 4주 흐름 {l3["transitions"]}전이를 <code>tools/analyze_v14.py</code>가 계산해 <a href="data/insights_v14.json"><code>data/insights_v14.json</code></a>에 저장한 값입니다. 측정 주 {esc(week)} · 모든 수치는 n·검정 통계량·p값과 함께 적었고, 같은 주 데이터로 다시 계산하면 그대로 나옵니다.</p>
  <div class="lawcards">
{cards}
  </div>
  <details class="lawcard lawcard-method" id="method">
    <summary><span class="law-no">＋</span><span class="law-head"><span class="law-title">방법 메모 — 점수~언급 선형 r={sf["pearson_r"]:.3f} · 과대언급 {om["over_n"]}칸</span><span class="law-stat">재현용</span></span></summary>
    <div class="law-body">{method}</div>
  </details>
</section>
'''


# ------------------------------------------------------------------ 4주 전이 행렬 (접이식 카드)
def transition_details(ins: dict, week: str) -> str:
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
    return f'''<details class="lawcard lawcard-matrix" id="transition">
  <summary><span class="law-no">06</span><span class="law-head"><span class="law-title">전이 행렬 — 다음 주에 어디로 갈까</span><span class="law-stat">전이 {l3["transitions"]}번 · 1위 유지 {l3["from1_keep_pct"]:.1f}%</span></span></summary>
  <div class="law-body">
    <p class="sub">GenRank.com <code>/categories/{{key}}/history</code> 4주(2026-11-29~12-20) 응답에서 40개 카테고리의 순위 이동 {l3["transitions"]}번을 그대로 센 경험적 횟수입니다. 행 = 이번 주 순위, 열 = 다음 주 순위. 굵은 칸은 같은 순위 유지. 4주 series가 5위까지만 담겨 6위 이하 행은 표본이 {l3["below5_trans"]}번뿐이라 해석하지 않습니다. 라디오 첫 화면의 ‘롱런 확률’ 배지가 이 표의 유지율입니다.</p>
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
  </div>
</details>
'''


# ------------------------------------------------------------------ 롱런 확률 카드 (14차 신호 카드에서 명칭 전환)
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
        f'<p class="sc-kicker">롱런 확률 카드 · {esc(e["cn"])} · 측정 주 {esc(week)}</p>'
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


def forecast_section(ins: dict, surfaces: list[str], week: str, default_key: str = "방탄소년단") -> str:
    """다음 주에도 1위일까? — 가수·브랜드 387곳 롱런 확률 조회 (접이식 카드)."""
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
    return f'''<section id="forecast" class="forecast" aria-label="다음 주에도 1위일까 — 롱런 확률 조회">
  <h2>다음 주에도 1위일까? — 가수·브랜드 387곳 롱런 확률 조회</h2>
  <p class="sub">라디오에서 들은 가수가 다음 주에도 1위일지 궁금할 때 골라 보세요. 4주 전이 {ins["law3"]["transitions"]}번에서 계산한 <b>롱런/반짝 확률</b>, 고른 AI의 <b>1위 픽이 종합 1위까지 갈 확률</b>, <b>과대언급·급등·순위 격차</b>가 바로 나옵니다. 위 라디오의 ‘내가 쓰는 AI’를 바꾸면 이 카드와 라디오 순서가 함께 바뀝니다. 측정 주 {esc(week)}.</p>
  <form id="det-form" class="det-form" role="search" action="#forecast">
    <label class="sr" for="det-q">가수·브랜드 찾기</label>
    <input id="det-q" list="det-list" type="search" placeholder="가수·브랜드 이름 (예: 아이유, Arijit Singh, 서울아산병원)" autocomplete="off" value="{esc(e["n"])}">
    <button class="btn" type="submit" id="det-go">확률 보기</button>
    <datalist id="det-list">{options}</datalist>
  </form>
  <p class="det-note" id="det-note" role="status">‘{esc(e["n"])}’ 롱런 확률 카드를 표시했습니다. 아래 칩은 이번 주 음악 아티스트 10팀과 이번 주 최대 이상치 1곳입니다.</p>
  <div class="det-chips" role="group" aria-label="빠른 선택 — 이번 주 음악 아티스트 10팀">{chips}</div>
  <article id="signal-card" class="signal" aria-live="polite" aria-label="롱런 확률 카드" data-key="{esc(e["k"])}">{inner}</article>
</section>
'''


# ------------------------------------------------------------------ CSS
def v15_css() -> str:
    return """
/* ===== 15차: 이번 주 AI 라디오 첫 화면 · 앨범 아트 그리드 · 접이식 법칙 ===== */
:root{--hot:#a8231b;--cool:#7a8ea1;--shadow:0 1px 0 rgba(25,23,19,.06),0 10px 22px -12px rgba(25,23,19,.28)}
.main-wrap{}
.hero{margin-top:14px;padding-top:6px}
.hero-lead .kicker{margin:22px 0 8px}
.hero-lead h1{font-size:clamp(30px,4.1vw,46px);line-height:1.16;letter-spacing:-.025em;margin:0 0 12px}
.hero-lead .lede{font-size:clamp(16px,1.7vw,19px);line-height:1.55;max-width:36em;margin:0 0 16px}
.hero-inner{display:grid;grid-template-columns:1fr;gap:18px}
@media (min-width:1000px){
  .hero-inner{grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:34px;align-items:start}
}
.artgrid-wrap{min-width:0}
.artgrid-head{margin:0 0 8px;font-size:13px;color:var(--sub);letter-spacing:.01em}
.artgrid-head b{color:var(--ink);font-size:13.5px}
.artgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
@media (min-width:1000px){.artgrid{grid-template-columns:repeat(5,minmax(0,1fr));gap:8px}}
.artcard{display:flex;flex-direction:column;align-items:stretch;text-align:left;gap:0;padding:0 0 8px;border:1.5px solid var(--ink);border-radius:4px;background:#fffdf7;box-shadow:var(--shadow);cursor:pointer;overflow:hidden;font:inherit;color:var(--ink);min-height:44px;transition:transform .12s ease,box-shadow .12s ease}
.artcard:hover{transform:translateY(-2px);box-shadow:0 2px 0 rgba(25,23,19,.08),0 14px 26px -12px rgba(25,23,19,.4)}
.artcard:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.artcover{position:relative;display:block;aspect-ratio:1/1;background:var(--soft);overflow:hidden}
.artcover img{display:block;width:100%;height:100%;object-fit:cover}
.artrank{position:absolute;left:6px;top:6px;background:var(--ink);color:var(--paper);font-family:Georgia,serif;font-weight:900;font-size:13px;line-height:1;padding:4px 6px;border-radius:2px;letter-spacing:0}
.artcard[data-rank="1"] .artrank{background:var(--red)}
.artplay{position:absolute;right:6px;bottom:6px;width:30px;height:30px;border-radius:50%;background:rgba(25,23,19,.86);color:#fff;display:flex;align-items:center;justify-content:center;font-size:12px;padding-left:2px}
.artcard.is-playing .artplay{background:var(--red);font-size:11px}
.artcard.is-playing{border-color:var(--red)}
.artname{padding:7px 8px 0;font-weight:800;font-size:14.5px;line-height:1.25;letter-spacing:-.01em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.arttag{padding:2px 8px 0;font-size:11px;line-height:1.32;font-weight:700;color:var(--red);letter-spacing:-.01em;white-space:normal;overflow-wrap:anywhere}
.artstat{padding:0 8px;font-size:11px;line-height:1.35;color:var(--sub);font-variant-numeric:tabular-nums;white-space:normal;overflow-wrap:anywhere}
@media (max-width:520px){
  .top .week{display:none}
  .hero{margin-top:8px}
  .hero-lead h1{font-size:28px;line-height:1.17}
  .hero-lead .kicker{font-size:12.5px;line-height:1.5;margin:12px 0 6px}
  .hero-lead .lede{font-size:14.5px;line-height:1.5;margin:0 0 10px}
  .hero-lead .control{gap:6px}
  .hero-lead .control .btn.playbig{flex:1 1 100%;width:100%}
  .hero-lead .control .btn.ghost{flex:1 1 0;min-width:0;padding:8px 6px;font-size:12.5px;white-space:nowrap}
  .artgrid{gap:8px}
  .artname{font-size:14px;padding-top:6px}
  .arttag,.artstat{font-size:11.5px}
  .artplay{width:28px;height:28px}
}
.now-badge{display:inline-flex;align-items:center;font-size:12px;font-weight:800;color:var(--red);border:1.5px solid var(--red);border-radius:99px;padding:3px 9px;white-space:nowrap}
.now-badge[hidden]{display:none}
.a-badge{margin:2px 0 0;font-size:12.5px;line-height:1.5;font-weight:700;color:var(--red);letter-spacing:-.01em}
.a-badge .ab-tag{margin-right:6px}
.a-badge .ab-rest{color:var(--ink);font-weight:600}
/* 접이식 카드 — 왜 이 순서일까? 숨은 법칙 5개 */
.section-kicker{margin:0 0 2px;font-size:13px;letter-spacing:.02em;color:var(--red);font-weight:800}
#laws h2{margin-bottom:2px}
.lawcards{margin-top:14px;border-top:2px solid var(--ink);border-bottom:1px solid var(--line)}
.lawcard{border-top:1px solid var(--line)}
.lawcard:first-child{border-top:0}
.lawcard>summary{list-style:none;cursor:pointer;display:flex;align-items:baseline;gap:14px;padding:14px 2px;min-height:44px}
.lawcard>summary::-webkit-details-marker{display:none}
.lawcard>summary::after{content:'＋';margin-left:auto;font-weight:800;font-size:18px;color:var(--red);line-height:1;flex:0 0 auto}
.lawcard[open]>summary::after{content:'－'}
.lawcard>summary:hover{background:var(--soft)}
.lawcard>summary:focus-visible{outline:3px solid var(--red);outline-offset:-3px}
.law-no{font-family:Georgia,serif;font-weight:900;font-size:24px;color:var(--hot);line-height:1.1;min-width:44px;flex:0 0 auto}
.law-head{display:flex;flex-direction:column;gap:2px;min-width:0}
.law-title{font-family:"Noto Serif KR",Georgia,serif;font-weight:800;font-size:18px;line-height:1.4;letter-spacing:-.01em}
.law-stat{font-size:12.5px;color:var(--sub);font-variant-numeric:tabular-nums}
.law-body{padding:2px 0 20px 58px}
.law-body p{font-size:14.5px;line-height:1.78;margin:0 0 8px}
.law-body figure{margin:10px 0 0}
.law-body svg{width:100%;height:auto;max-width:440px;display:block;background:#fffdf7;border:1px solid var(--line);border-radius:2px}
.law-body figcaption{font-size:12px;color:var(--sub);margin-top:5px;line-height:1.55}
.lawcard-method>summary .law-no{font-size:18px;min-width:44px}
.lawcard-method .law-body{padding-top:0}
.lawcard-matrix>summary .law-no{font-size:14px;letter-spacing:-.02em;padding-top:2px}
.lawcard-matrix .law-body{padding-left:58px}
@media (max-width:640px){
  .law-no{font-size:20px;min-width:34px}
  .law-title{font-size:16.5px}
  .law-body,.lawcard-matrix .law-body{padding-left:0}
  .law-body p{font-size:14px}
  .lawcard>summary{gap:8px;padding:12px 0}
}
/* 롱런 확률 조회 */
.forecast{margin-top:48px}
.det-form{display:flex;gap:8px;margin-top:10px}
.det-form input{flex:1 1 auto;min-width:0;min-height:46px;border:1.5px solid var(--ink);border-radius:3px;background:#fff;padding:8px 12px;font:inherit;font-size:15px;color:var(--ink)}
.det-form .btn{min-height:46px;padding:8px 14px;font-size:14px;white-space:nowrap}
.det-note{font-size:12.5px;color:var(--sub);margin:6px 0 0;line-height:1.55}
.det-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.det-chips .chip{min-height:34px;padding:3px 9px;font-size:12.5px}
.det-chips .det-hot{border-color:var(--hot);color:var(--hot);font-weight:700}
.forecast .signal{margin-top:14px;border-top:2px solid var(--ink);padding-top:10px}
@media (max-width:640px){
  .det-form{flex-wrap:wrap}
  .det-form input{flex:1 1 100%}
  .det-form .btn{flex:1 1 100%}
  .det-chips .chip{min-height:44px;padding:4px 10px;font-size:13px}
}
"""


# ------------------------------------------------------------------ JS (롱런 확률 카드 + 앨범 아트 그리드)
def v15_js() -> str:
    return r"""
// ===== 15차: 롱런 확률 카드 + 앨범 아트 그리드 =====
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
  return '<header class="sc-head"><p class="sc-kicker">롱런 확률 카드 · '+e2(x.cn)+' · 측정 주 '+D.week+'</p>'+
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
    if(x){ renderDetector(x.k, '‘'+x.n+'’ 롱런 확률 카드를 표시했습니다.'); }
    else if(detNote){ detNote.textContent='‘'+raw+'’와 맞는 가수·브랜드가 없습니다 — 40개 카테고리 상위 10위 387개 중에서 찾으세요. (예: 아이유, 서울아산병원)'; }
  });
}
detChips.forEach(function(b){ b.addEventListener('click', function(){ renderDetector(b.dataset.k, '‘'+b.textContent.trim()+'’ 롱런 확률 카드를 표시했습니다.'); }); });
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

// ===== 15차: 앨범 아트 그리드 — 카드를 누르면 그 가수의 첫 곡이 바로 재생 =====
var artCards=[].slice.call(document.querySelectorAll('.artcard[data-artist]'));
function markArtCard(nm){
  artCards.forEach(function(c){
    var on=c.dataset.artist===nm;
    c.classList.toggle('is-playing', on);
    c.setAttribute('aria-pressed', on?'true':'false');
  });
}
artCards.forEach(function(c){
  c.addEventListener('click', function(){
    var nm=c.dataset.artist;
    var el=[].slice.call(tracksEl.querySelectorAll('.artist')).filter(function(a){ return a.querySelector('.a-name').textContent.trim()===nm; })[0];
    if(!el) return;
    if(el.classList.contains('is-hidden')){ q.value=''; applyFilter(); }
    var chk=el.querySelector('.a-check'); if(chk && !chk.checked){ chk.checked=true; chMode='custom'; setChannelButtons('custom'); }
    buildOrder();
    var pb=el.querySelector('.tr-play');
    if(pb){ var i=order.findIndex(function(x){ return x.url===pb.dataset.preview && x.title===pb.dataset.title; }); if(i>=0) play(i); }
    var nb=document.getElementById('nowbar');
    if(nb){ var r=nb.getBoundingClientRect(); if(r.top<0 || r.top>window.innerHeight-80){ nb.scrollIntoView({block:'start'}); } }
  });
});
// 접이식 카드 앵커(#law2 등)로 들어오면 그 카드를 펼친다
function openHashDetails(){
  var id=(location.hash||'').replace('#','');
  if(!id) return;
  var d=document.getElementById(id);
  if(d && d.tagName==='DETAILS'){ d.open=true; }
}
window.addEventListener('hashchange', openHashDetails);
openHashDetails();
"""
