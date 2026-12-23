#!/usr/bin/env python3
"""한목소리 14차 — 차트 이상치 탐지기용 통계 분석 (실데이터만 계산, 추정·하드코딩 없음).

입력: data/latest.json (GenRank API v2 캐시, 40개 카테고리 × AI 6곳 × 상위 10위, 4주 history)
      data/brands.json  (상위 10위 387개 브랜드 인덱스, AI별 언급·순위)
      data/playlist.json (음악 아티스트 10팀 × iTunes 곡 2개 = 20곡)
출력: data/insights_v14.json

계산 항목
  law1: 6곳 합의 수 ↔ 1·2위 점수비(1위 점수 ÷ 2위 점수) — Spearman ρ·Mann-Whitney
  law2: AI 6곳 1위 픽 240개의 '이견 거리' — 이견 98번의 종합 순위 분포·무작위 대비 검정
  law3: 4주 전이 행렬(420 전이) — 1위 유지율·1위 상실 뒤 탈환율·2계단 이상 급등 뒤 반납률
  law4: AI 6곳의 가중치 · 실제 언급량 · 1위 합의율 비교
  law5: 합의 수 ↔ 4주 순위 변동(churn) · 언급 집중도(HHI) ↔ 변동
  score_fit: 종합 점수 ~ 6곳 가중 언급 수 선형 적합(피어슨 r)과 잔차 ±2σ 이상치
  overmention: 한 AI가 자기 평균의 2배 이상 언급한 칸(과대언급)과 종합 순위 관계
  detector: 387개 브랜드(상위 10위)의 신호 카드 데이터
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
import statistics as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------------------------------------------------------- 통계 도구 (표준 라이브러리만)
def _rankdata(v):
    """평균 순위(동점은 같은 순위) — 스피어먼·만-휘트니용."""
    order = sorted(range(len(v)), key=lambda i: v[i])
    ranks = [0.0] * len(v)
    i, n = 0, len(v)
    while i < n:
        j = i
        while j + 1 < n and v[order[j + 1]] == v[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def _pearson(x, y):
    mx, my = st.mean(x), st.mean(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return num / den if den else 0.0


def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 200, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < EPS:
            break
    return h


def _betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1 - x) / b


def _t_sf(t, df):
    """t분포 상단 꼬리 확률 P(T > t), t ≥ 0."""
    return 0.5 * _betai(df / 2.0, 0.5, df / (df + t * t))


def spearman(x, y):
    """스피어먼 상관과 t 근사 p값(양측)."""
    r = _pearson(_rankdata(x), _rankdata(y))
    n = len(x)
    if abs(r) >= 1:
        return r, 0.0
    t = r * math.sqrt((n - 2) / (1 - r * r))
    return r, 2 * _t_sf(abs(t), n - 2)


def mannwhitney(a, b):
    """만-휘트니 U(동점 보정 정규 근사) — U와 양측 p값."""
    n1, n2 = len(a), len(b)
    allv = list(a) + list(b)
    r = _rankdata(allv)
    R1 = sum(r[:n1])
    U1 = R1 - n1 * (n1 + 1) / 2
    U2 = n1 * n2 - U1
    cnt = collections.Counter(allv)
    tie = sum(t ** 3 - t for t in cnt.values() if t > 1)
    N = n1 + n2
    mu = n1 * n2 / 2
    sd = math.sqrt(n1 * n2 / 12 * ((N + 1) - tie / (N * (N - 1)))) if N > 1 else 1.0
    z = (U1 - mu) / sd if sd else 0.0
    return min(U1, U2), math.erfc(abs(z) / math.sqrt(2))


def ttest1(x, mu0):
    """단일표본 t검정(양측)."""
    n = len(x)
    t = (st.mean(x) - mu0) / (st.stdev(x) / math.sqrt(n))
    return t, 2 * _t_sf(abs(t), n - 1)


def binom_ge(k, n, p):
    """이항검정 상단 꼬리 P(X ≥ k)."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))



def _r(x, n=3):
    if x is None:
        return None
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return None
    return round(float(x), n)


def _p(x):
    """p값 — 아주 작으면 지수 표기."""
    return float(f"{x:.3g}")


def analyze(latest: dict, brands_doc: dict, playlist: dict) -> dict:
    cats = latest["categories"]
    meta = latest.get("meta") or {}
    S = [s["name"] for s in meta["surfaces_total"]]
    W = {s["name"]: float(s["weight"]) for s in meta["surfaces_total"]}
    nC = len(cats)
    nS = len(S)

    # ---------- 공통: 카테고리별 기본값
    def ratio(c):
        return c["ranking"][0]["score"] / c["ranking"][1]["score"]

    def churn(c):
        return sum(abs(b - a) for s in c["history"]["series"] for a, b in zip(s["ranks"], s["ranks"][1:]))

    agree_cnt = [int(c["agreement"]["count"]) for c in cats]
    ratios = [ratio(c) for c in cats]

    # ---------- law1: 합의 수 ↔ 1·2위 점수비
    rho1, p1 = spearman(ratios, agree_cnt)
    unan = [c for c in cats if int(c["agreement"]["count"]) == nS]
    split = [c for c in cats if int(c["agreement"]["count"]) < nS]
    _u1, mwu_p1 = mannwhitney([ratio(c) for c in unan], [ratio(c) for c in split])
    gap1 = [c["ranking"][0]["score"] - c["ranking"][1]["score"] for c in unan]
    gap2 = [c["ranking"][0]["score"] - c["ranking"][1]["score"] for c in split]
    ge16 = [c for c in cats if ratio(c) >= 1.6]
    groups1 = []
    for k in range(nS, -1, -1):
        xs = [ratio(c) for c in cats if int(c["agreement"]["count"]) == k]
        if xs:
            groups1.append({"agree": k, "n": len(xs), "median": _r(st.median(xs), 2),
                            "min": _r(min(xs), 2), "max": _r(max(xs), 2)})
    law1 = {
        "n_cats": nC, "n_surfaces": nS,
        "spearman_rho": _r(rho1, 3), "spearman_p": _p(p1),
        "unan_median_ratio": _r(st.median([ratio(c) for c in unan]), 2),
        "split_median_ratio": _r(st.median([ratio(c) for c in split]), 2),
        "mwu_p": _p(mwu_p1),
        "unan_median_gap": _r(st.median(gap1), 1),
        "split_median_gap": _r(st.median(gap2), 1),
        "ratio_ge_16_n": len(ge16),
        "ratio_ge_16_unan": sum(1 for c in ge16 if int(c["agreement"]["count"]) == nS),
        "groups": groups1,
    }

    # ---------- law2: 이견 픽의 종합 순위 (240 픽 = 40 카테고리 × 6 AI)
    picks = []           # (cat, surface, top_name, overall_rank, agrees)
    per_ai_dis = collections.defaultdict(list)
    for c in cats:
        rk = {r["name"]: r["rank"] for r in c["ranking"]}
        for s in c["surfaces"]:
            r = rk[s["top_name"]]
            picks.append((c, s["name"], s["top_name"], r, bool(s["agrees"])))
            if not s["agrees"]:
                per_ai_dis[s["name"]].append(r)
    dis_ranks = [p[3] for p in picks if not p[4]]
    n_dis = len(dis_ranks)
    rank_counts = collections.Counter(p[3] for p in picks)
    r2 = sum(1 for r in dis_ranks if r == 2)
    le3 = sum(1 for r in dis_ranks if r <= 3)
    le5 = sum(1 for r in dis_ranks if r <= 5)
    out10 = sum(1 for r in dis_ranks if r > 10)
    null_mean = (sum(range(1, 11)) - 1) / 9.0   # 종합 1위를 뺀 9개 순위의 균등 기대 평균 = 6.00
    t2, ttest_p2 = ttest1(dis_ranks, null_mean)
    binom_p2 = binom_ge(r2, n_dis, 1 / 9)
    per_ai2 = []
    for sn in S:
        xs = per_ai_dis[sn]
        per_ai2.append({
            "name": sn, "disagree": len(xs), "agree": nC - len(xs),
            "median_rank": _r(st.median(xs), 1) if xs else None,
            "mean_rank": _r(st.mean(xs), 2) if xs else None,
            "le2": sum(1 for x in xs if x <= 2),
        })
    law2 = {
        "picks_total": len(picks), "agree": len(picks) - n_dis, "disagree": n_dis,
        "agree_pct": _r((len(picks) - n_dis) * 100 / len(picks), 1),
        "r2": r2, "r2_pct": _r(r2 * 100 / n_dis, 1),
        "le3": le3, "le3_pct": _r(le3 * 100 / n_dis, 1),
        "le5": le5, "le5_pct": _r(le5 * 100 / n_dis, 1),
        "gt5": n_dis - le5, "out10": out10,
        "median_rank": _r(st.median(dis_ranks), 1),
        "mean_rank": _r(st.mean(dis_ranks), 2),
        "null_mean": _r(null_mean, 2),
        "ttest_t": _r(t2, 2), "ttest_p": _p(ttest_p2),
        "binom_p": _p(binom_p2),
        "rank_counts": {str(k): v for k, v in sorted(rank_counts.items())},
        "per_ai": per_ai2,
    }

    # ---------- law3: 4주 전이 행렬 (420 전이)
    trans = collections.Counter()
    seqs = []
    for c in cats:
        for s in c["history"]["series"]:
            seqs.append((c["name"], s["name"], list(s["ranks"])))
            for a, b in zip(s["ranks"], s["ranks"][1:]):
                trans[(a, b)] += 1
    n_trans = sum(trans.values())
    rows3 = []
    for r in range(1, 6):
        tot = sum(v for (a, _b), v in trans.items() if a == r)
        up = sum(v for (a, b), v in trans.items() if a == r and b < r)
        keep = trans.get((r, r), 0)
        down = sum(v for (a, b), v in trans.items() if a == r and b > r)
        rows3.append({"rank": r, "n": tot, "up": up, "keep": keep, "down": down,
                      "keep_pct": _r(keep * 100 / tot, 1) if tot else None,
                      "up_pct": _r(up * 100 / tot, 1) if tot else None,
                      "down_pct": _r(down * 100 / tot, 1) if tot else None})
    from1 = {"n": sum(v for (a, _b), v in trans.items() if a == 1),
             "to1": trans.get((1, 1), 0), "to2": trans.get((1, 2), 0),
             "to3plus": sum(v for (a, b), v in trans.items() if a == 1 and b >= 3)}
    # 1위 상실(1→2) 뒤 다음 주 탈환 — 연속 시퀀스 안에서만 센다(카테고리 경계 제외)
    lost = 0
    back_next = 0
    for _cn, _nm, rs in seqs:
        for i in range(len(rs) - 1):
            if rs[i] == 1 and rs[i + 1] > 1:
                lost += 1
                if i + 2 < len(rs) and rs[i + 2] == 1:
                    back_next += 1
    # 2계단 이상 상승 뒤 다음 주 되돌림
    jumps = 0
    giveback = 0
    for _cn, _nm, rs in seqs:
        for i in range(len(rs) - 2):
            if rs[i] - rs[i + 1] >= 2:
                jumps += 1
                if rs[i + 2] > rs[i + 1]:
                    giveback += 1
    churn_by_cat = [(c["name"], churn(c), int(c["agreement"]["count"]), c["key"]) for c in cats]
    zero_churn = [x for x in churn_by_cat if x[1] == 0]
    churn_top = sorted(churn_by_cat, key=lambda x: (-x[1], x[0]))[:5]
    # 4주 내내 같은 1위: 1위 series가 [1,1,1,1]인 카테고리
    same_top1 = 0
    for c in cats:
        s1 = [s for s in c["history"]["series"] if 1 in s["ranks"]]
        if s1 and all(x == 1 for x in s1[0]["ranks"]):
            same_top1 += 1
    law3 = {
        "transitions": n_trans,
        "keep_rows": rows3,
        "matrix_rows": [
            {"rank": r, "n": sum(v for (a, _b), v in trans.items() if a == r),
             "counts": {**{str(k): trans.get((r, k), 0) for k in range(1, 6)},
                        "6+": sum(v for (a, b), v in trans.items() if a == r and b >= 6)}}
            for r in range(1, 6)
        ],
        "from1": from1,
        "below5_trans": sum(v for (a, _b), v in trans.items() if a >= 6),
        "from1_keep_pct": _r(from1["to1"] * 100 / from1["n"], 1),
        "after_losing_first": {"n": lost, "back_next": back_next,
                               "pct": _r(back_next * 100 / lost, 1) if lost else None},
        "jumps2": {"n": jumps, "giveback": giveback,
                   "pct": _r(giveback * 100 / jumps, 1) if jumps else None},
        "same_top1_cats": same_top1,
        "zero_churn_cats": len(zero_churn),
        "zero_churn_unan": sum(1 for x in zero_churn if x[2] == nS),
        "churn_top": [{"name": n, "churn": ch, "agree": ag, "key": k} for n, ch, ag, k in churn_top],
    }

    # ---------- law4: AI별 가중치·언급량·합의율
    ment = collections.Counter()
    ag = collections.Counter()
    for c in cats:
        m = c["matrix"]
        names = [x["name"] for x in m["surfaces"]]
        for i, sn in enumerate(names):
            ment[sn] += sum(int(r["mentions"][i]) for r in m["rows"])
        for s in c["surfaces"]:
            if s["agrees"]:
                ag[s["name"]] += 1
    all_ment = sum(ment.values())
    ais4 = []
    for sn in S:
        ais4.append({
            "name": sn, "weight_pct": _r(W[sn] * 100, 0),
            "mentions": ment[sn], "share_pct": _r(ment[sn] * 100 / all_ment, 1),
            "agree": ag[sn], "agree_rate_pct": _r(ag[sn] * 100 / nC, 1),
            "disagree": nC - ag[sn],
        })
    law4 = {"total_mentions": all_ment, "ais": ais4,
            "weight_order": [x["name"] for x in sorted(ais4, key=lambda x: -x["weight_pct"])],
            "mention_order": [x["name"] for x in sorted(ais4, key=lambda x: -x["mentions"])],
            "agree_order": [x["name"] for x in sorted(ais4, key=lambda x: -x["agree"])]}

    # ---------- law5: 합의 수 ↔ 4주 변동, HHI ↔ 변동
    churns = [churn(c) for c in cats]
    hhis = []
    for c in cats:
        tot = sum(r["total"] for r in c["matrix"]["rows"]) or 1
        hhis.append(sum((r["total"] / tot) ** 2 for r in c["matrix"]["rows"]) * 10000)
    rho5a, p5a = spearman(agree_cnt, churns)
    rho5b, p5b = spearman(hhis, churns)
    _u5, mwu_p5 = mannwhitney([churn(c) for c in unan], [churn(c) for c in split])
    law5 = {
        "n_cats": nC,
        "agree_vs_churn_rho": _r(rho5a, 3), "agree_vs_churn_p": _p(p5a),
        "hhi_vs_churn_rho": _r(rho5b, 3), "hhi_vs_churn_p": _p(p5b),
        "unan_churn_median": _r(st.median([churn(c) for c in unan]), 1),
        "split_churn_median": _r(st.median([churn(c) for c in split]), 1),
        "mwu_p": _p(mwu_p5),
        "zero_churn_cats": len(zero_churn),
        "points": [{"hhi": _r(hhis[i], 0), "churn": churns[i], "a": agree_cnt[i], "name": cats[i]["name"]}
                   for i in range(nC)],
    }

    # ---------- score_fit: 점수 ~ 6곳 가중 언급 수
    xs, ys, row_meta = [], [], []
    for c in cats:
        for r in c["matrix"]["rows"]:
            wm = sum(W[S[i]] * r["mentions"][i] for i in range(nS))
            score = next(x["score"] for x in c["ranking"] if x["name"] == r["name"])
            xs.append(wm)
            ys.append(score)
            row_meta.append((r["name"], c["name"], r["slug"]))
    pr = _pearson(xs, ys)
    k = sum((xi - st.mean(xs)) * (yi - st.mean(ys)) for xi, yi in zip(xs, ys)) / sum((xi - st.mean(xs)) ** 2 for xi in xs)
    b = st.mean(ys) - k * st.mean(xs)
    resid = [y - (k * x + b) for x, y in zip(xs, ys)]
    sd = st.pstdev(resid)
    zrows = sorted([(resid[i] / sd, row_meta[i][0], row_meta[i][1]) for i in range(len(xs))],
                   key=lambda t: -abs(t[0]))
    score_fit = {
        "n_rows": len(xs), "pearson_r": _r(pr, 3), "pearson_p": 0.0,
        "slope": _r(k, 2), "intercept": _r(b, 1), "resid_sd": _r(sd, 1),
        "outliers": [{"z": _r(z, 1), "name": nm, "cat": cn} for z, nm, cn in zrows if abs(z) >= 2.0],
    }

    # ---------- overmention: 한 AI가 자기 평균의 2배 이상 언급한 칸
    cells = []
    for c in cats:
        for r in c["matrix"]["rows"]:
            tot = sum(r["mentions"]) or 0
            for i, x in enumerate(r["mentions"]):
                ratio_i = (x / (tot / nS)) if tot else 0
                cells.append({"rank": r["rank"], "ratio": ratio_i, "x": int(x), "tot": int(tot),
                              "surf": S[i], "cat": c["name"], "brand": r["name"],
                              "cat_key": c["key"]})
    over = [c for c in cells if c["ratio"] >= 2]
    rest = [c for c in cells if c["ratio"] < 2]
    _uo, mwu_po = mannwhitney([c["rank"] for c in over], [c["rank"] for c in rest])
    over_rank1 = sum(1 for c in over if c["rank"] == 1)
    rank1_share = sum(1 for c in cells if c["rank"] == 1) / len(cells) * 100
    overmention = {
        "cells": len(cells), "over_n": len(over), "over_pct": _r(len(over) * 100 / len(cells), 1),
        "over_median_rank": _r(st.median([c["rank"] for c in over]), 1),
        "rest_median_rank": _r(st.median([c["rank"] for c in rest]), 1),
        "mwu_p": _p(mwu_po),
        "over_rank1": over_rank1, "rank1_share_pct": _r(rank1_share, 1),
        "over_in_top5": sum(1 for c in over if c["rank"] <= 5),
        "by_surface": dict(collections.Counter(c["surf"] for c in over)),
        "top_examples": [{"ratio": _r(c["ratio"], 1), "brand": c["brand"], "cat": c["cat"],
                          "surf": c["surf"], "rank": c["rank"], "x": c["x"]}
                         for c in sorted(over, key=lambda c: -c["ratio"])[:5]],
    }

    # ---------- detector: 387개 브랜드 신호 카드 데이터
    hist_by_cat_name = {}
    for c in cats:
        for s in c["history"]["series"]:
            hist_by_cat_name[(c["key"], s["name"])] = list(s["ranks"])
    trans_by_rank = {}
    for r in range(1, 6):
        row = next(x for x in rows3 if x["rank"] == r)
        trans_by_rank[str(r)] = row
    # 5위 이하 pooled(시리즈에 잡힌 6위 이상 전이 3번: 6→4, 6→5, 19→1 — 표본 부족 표시용)
    pool_low = [t for (a, b), v in trans.items() if a >= 6 for t in [(a, b)] * v]
    trans_by_rank["low"] = {"n": len(pool_low), "note": "4주 history series는 5위까지 — 6위 이상에서 출발한 전이는 표본 수가 적음"}

    brands = brands_doc["brands"]
    ratio_by_key = {c["key"]: _r(ratio(c), 2) for c in cats}
    ag_by_key = {c["key"]: int(c["agreement"]["count"]) for c in cats}
    det = []
    for key, bra in sorted(brands.items(), key=lambda kv: (kv[1]["cats"][0]["rank"], kv[1]["name"])):
        # 가장 높은 순위의 카테고리를 대표로
        cat0 = sorted(bra["cats"], key=lambda x: (x["rank"], x["name"]))[0]
        ai = cat0["ai"]
        ms = [a["mentions"] for a in ai]
        rks = [a["rank"] if a["rank"] is not None else 0 for a in ai]  # 0 = 이 AI 언급 0회(순위 없음)
        tot = sum(ms) or 0
        ratios_i = [(m / (tot / nS)) if tot else 0 for m in ms]
        mx = max(ratios_i) if ratios_i else 0
        msi = ratios_i.index(mx) if ratios_i else 0
        # 점수 잔차 z (같은 카테고리·행에서 다시 계산해 전역 fit 사용)
        wm = sum(W[S[i]] * ms[i] for i in range(nS))
        zscore = (float(cat0["score"]) - (k * wm + b)) / sd
        h = hist_by_cat_name.get((cat0["key"], bra["name"]))
        entry = {
            "k": key, "n": bra["name"], "c": cat0["key"], "cn": cat0["name"],
            "r": cat0["rank"], "p": cat0["previous_rank"], "s": _r(cat0["score"], 2),
            "a": int(cat0["agreement"]["count"]), "d": int(cat0["agreement"]["distinct_tops"]),
            "cons": cat0["agreement"]["consensus_name"],
            "m": ms, "rk": rks, "tot": tot,
            "mx": _r(mx, 1), "ms": msi, "sp": (max(rks) - min(rks)) if any(rks) else 0,
            "zero": [i for i, r in enumerate(rks) if r == 0],
            "z": _r(zscore, 1), "h": h,
            "rt": ratio_by_key.get(cat0["key"]),
            "nc": len(bra["cats"]),
            "more": [{"cn": x["name"], "r": x["rank"]} for x in bra["cats"] if x is not cat0],
        }
        det.append(entry)

    # 4주 series에 잡혀 있는 브랜드 수
    det_with_hist = sum(1 for d in det if d["h"])

    # ---------- music artists (10) — playlist와 ranking 맞추기
    music = next(c for c in cats if c["key"] == "content-music")
    music_by_name = {r["name"]: r for r in music["ranking"]}
    artists = []
    for a in playlist["artists"]:
        rr = music_by_name[a["name"]]
        artists.append({"rank": rr["rank"], "name": rr["name"], "slug": rr["slug"], "prev": rr["previous_rank"],
                        "score": _r(rr["score"], 2), "mentions": rr["mentions"] if "mentions" in rr else None})

    # 날짜 기준(측정 주) — 곡 나이
    return {
        "meta": {"source": "GenRank.com", "api": "v2", "week_start": meta.get("week_start"),
                 "previous_week": meta.get("previous_week"), "generated_at": meta.get("generated_at"),
                 "categories": nC, "surfaces": S, "is_sample": meta.get("is_sample")},
        "law1": law1, "law2": law2, "law3": law3, "law4": law4, "law5": law5,
        "score_fit": score_fit, "overmention": overmention,
        "detector": det, "detector_with_history": det_with_hist,
        "trans_by_rank": trans_by_rank,
        "music_artists": artists,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "insights_v14.json"))
    args = ap.parse_args()
    latest = json.load(open(os.path.join(ROOT, "data", "latest.json"), encoding="utf-8"))
    brands_doc = json.load(open(os.path.join(ROOT, "data", "brands.json"), encoding="utf-8"))
    playlist = json.load(open(os.path.join(ROOT, "data", "playlist.json"), encoding="utf-8"))
    ins = analyze(latest, brands_doc, playlist)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(ins, fh, ensure_ascii=False, separators=(",", ":"))
    print("analyze_v14:", args.out, os.path.getsize(args.out), "bytes")
    print("  law1 rho=%.3f p=%.3g | law2 이견 %d/%d r2=%d | law3 1위유지 %s%% | law5 rho=%s p=%s | over %d칸 | detector %d" % (
        ins["law1"]["spearman_rho"], ins["law1"]["spearman_p"], ins["law2"]["disagree"], ins["law2"]["picks_total"],
        ins["law2"]["r2"], ins["law3"]["from1_keep_pct"], ins["law5"]["agree_vs_churn_rho"], ins["law5"]["agree_vs_churn_p"],
        ins["overmention"]["over_n"], len(ins["detector"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
