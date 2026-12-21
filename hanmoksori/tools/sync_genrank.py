#!/usr/bin/env python3
"""GenRank.com API v2 -> data/latest.json 동기화 스크립트.

- API 키는 환경변수 GENRANK_API_KEY 로만 받습니다. 저장소·화면·로그에 남기지 않습니다.
- 브라우저는 GenRank API를 직접 호출할 수 없고(CORS 없음), 키도 서버에만 둬야 하므로
  이 스크립트가 미리 받아 캐시(JSON)를 만들고 정적 페이지는 그 캐시만 읽습니다.
- 호출 한도(대회 참가 키: 분당 20건 / 하루 1,000건 / 한 달 10,000건)를 지키기 위해
  요청 사이에 기본 3.2초를 쉽니다. 429/503 은 Retry-After 만큼 기다렸다 다시 시도합니다.

사용 예:
  GENRANK_API_KEY=... python3 tools/sync_genrank.py --limit 40 --out data/latest.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

BASE = "https://www.genrank.com/api/v2"
KST = dt.timezone(dt.timedelta(hours=9))


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(f"{status} {code}: {message}")
        self.status = status
        self.code = code


class Client:
    def __init__(self, key: str, pause: float = 3.2, timeout: float = 40.0):
        self.key = key
        self.pause = pause
        self.timeout = timeout
        self.calls = 0
        self._last = 0.0

    def _wait(self) -> None:
        now = time.monotonic()
        gap = self.pause - (now - self._last)
        if gap > 0:
            time.sleep(gap)

    def get(self, path: str, params: dict[str, Any] | None = None, retries: int = 3) -> dict[str, Any]:
        url = BASE + path
        if params:
            q = {k: v for k, v in params.items() if v is not None}
            url += "?" + urllib.parse.urlencode(q)
        last_err: Exception | None = None
        for attempt in range(retries):
            self._wait()
            req = urllib.request.Request(
                url,
                headers={
                    "Authorization": f"Bearer {self.key}",
                    "Accept": "application/json",
                    "User-Agent": "hanmoksori-sync/1.0 (GenRank contest entry)",
                },
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    self.calls += 1
                    self._last = time.monotonic()
                    return json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                self.calls += 1
                self._last = time.monotonic()
                body = e.read().decode("utf-8", "replace")
                code, msg = "", body[:300]
                try:
                    j = json.loads(body)
                    code, msg = j.get("code", ""), j.get("error", msg)
                except Exception:
                    pass
                if e.code in (429, 503) and attempt < retries - 1:
                    retry_after = e.headers.get("Retry-After")
                    try:
                        wait = float(retry_after) if retry_after else min(60.0, 5.0 * (attempt + 1))
                    except ValueError:
                        wait = 5.0 * (attempt + 1)
                    wait = max(2.0, min(wait, 120.0))
                    print(f"[sync] {e.code} {code} on {path}; waiting {wait:.1f}s", file=sys.stderr)
                    time.sleep(wait)
                    self._last = time.monotonic()
                    continue
                raise ApiError(e.code, code, msg) from None
            except Exception as e:  # network timeout 등
                last_err = e
                self._last = time.monotonic()
                if attempt < retries - 1:
                    time.sleep(3.0 * (attempt + 1))
                    continue
                raise
        raise last_err or RuntimeError("request failed")


def top_names(rows: list[dict[str, Any]], limit: int = 10) -> list[dict[str, Any]]:
    out = []
    for r in rows[:limit]:
        out.append(
            {
                "rank": r.get("rank"),
                "name": r.get("name"),
                "slug": r.get("slug"),
                "score": r.get("score"),
                "previous_rank": r.get("previous_rank"),
            }
        )
    return out


def build_matrix(matrix_resp: dict[str, Any]) -> dict[str, Any]:
    surfaces_raw = matrix_resp.get("surfaces") or []
    rows_raw = matrix_resp.get("rows") or []
    surfaces = [
        {"model_id": s.get("model_id"), "name": s.get("name") or s.get("model_id"), "weight": s.get("weight")}
        for s in surfaces_raw
    ]
    rows = []
    for row in rows_raw:
        cells = row.get("cells") or []
        mentions = []
        for c in cells:
            try:
                mentions.append(int(c.get("mentions") or 0))
            except (TypeError, ValueError):
                mentions.append(0)
        rows.append(
            {
                "name": row.get("name"),
                "slug": row.get("slug"),
                "rank": row.get("rank"),
                "mentions": mentions,
                "total": sum(mentions),
            }
        )
    return {"surfaces": surfaces, "rows": rows, "window": matrix_resp.get("window") or {}}


def compute_surfaces(matrix: dict[str, Any], consensus_name: str | None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    surfaces = matrix["surfaces"]
    rows = matrix["rows"]
    per_surface = []
    for j, s in enumerate(surfaces):
        best = None
        best_m = 0
        for row in rows:
            m = row["mentions"][j] if j < len(row["mentions"]) else 0
            if m > best_m:
                best_m = m
                best = row["name"]
        per_surface.append(
            {
                "model_id": s.get("model_id"),
                "name": s.get("name"),
                "top_name": best,
                "mentions": best_m,
                "agrees": bool(best is not None and consensus_name is not None and best == consensus_name),
            }
        )
    named = [p["top_name"] for p in per_surface if p["top_name"]]
    agreeing = sum(1 for p in per_surface if p["agrees"])
    agreement = {
        "count": agreeing,
        "total": len(surfaces),
        "distinct_tops": len(set(named)),
        "consensus_name": consensus_name,
        "missing_surfaces": len(surfaces) - len(named),
    }
    return per_surface, agreement


def build_history(history_resp: dict[str, Any]) -> dict[str, Any]:
    """실제 v2 응답: entities[] 와 별도 배열 points[](week_start, entity_id, rank, score).

    문서(v2) 기준으로 points 가 최상위 배열이라 entity_id 로 이어 붙인다.
    (혹시 entities[].points 로 오는 응답도 함께 받아 준다.)
    """
    weeks = [w.get("week_start") for w in (history_resp.get("weeks") or [])]
    by_entity: dict[str, dict[str, Any]] = {}
    for p in history_resp.get("points") or []:
        by_entity.setdefault(p.get("entity_id"), {})[p.get("week_start")] = p.get("rank")
    series = []
    for ent in history_resp.get("entities") or []:
        pts = by_entity.get(ent.get("id"), {})
        nested = ent.get("points") or []
        if nested and not pts:
            pts = {p.get("week_start"): p.get("rank") for p in nested}
        series.append(
            {
                "name": ent.get("name"),
                "current_rank": ent.get("current_rank"),
                "ranks": [pts.get(w) for w in weeks],
            }
        )
    return {"weeks": weeks, "series": series}


def pick_categories(cats: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    """대회 앱이 다룰 카테고리 선정: 질문·브랜드가 충분한 하위 카테고리를 질문 수 기준으로.

    level 1(제품·서비스·소프트웨어·콘텐츠 같은 최상위 묶음)은 subtree 합산이라
    /matrix 가 빈 rows 로 와서(AI 표면별 언급 수가 없음) 제외하고 level 2 이하만 고른다.
    실측(2026-12-21): products(level 1) matrix rows=[] / services-health(level 2) rows=10.
    """
    def ok(c: dict[str, Any]) -> bool:
        return (
            (c.get("level") or 0) >= 2
            and (c.get("questions") or 0) >= 3
            and (c.get("brands") or 0) >= 5
        )

    pool = [c for c in cats if ok(c)]
    pool.sort(key=lambda c: (-(c.get("questions") or 0), -(c.get("brands") or 0), c.get("key") or ""))
    # 상위권 카테고리 중 부모-자식 중복을 줄이기 위해 같은 key 중복은 없음. 그대로 상위 limit 개.
    return pool[:limit]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/latest.json")
    ap.add_argument("--limit", type=int, default=40, help="동기화할 카테고리 수")
    ap.add_argument("--pause", type=float, default=3.2, help="요청 간 최소 간격(초). 분당 20건 제한 대응")
    ap.add_argument("--categories", default="", help="쉼표로 구분한 카테고리 key 를 직접 지정 (선택)")
    ap.add_argument("--debug", action="store_true")
    args = ap.parse_args()

    key = os.environ.get("GENRANK_API_KEY", "").strip()
    if not key:
        print("GENRANK_API_KEY 환경변수가 없습니다.", file=sys.stderr)
        return 2

    cli = Client(key, pause=args.pause)

    # 1) 지표면(AI 서비스) 목록과 최신 측정 주
    models_resp = cli.get("/models", {"language": "ko"})
    models = [
        {"model_id": m.get("model_id"), "name": m.get("name"), "provider": m.get("provider"), "weight": m.get("weight")}
        for m in (models_resp.get("models") or [])
    ]
    runs_resp = cli.get("/runs", {"language": "ko", "weeks": 4})
    runs = runs_resp.get("runs") or []
    completed = [r for r in runs if r.get("status") == "completed" and r.get("scope", "national") == "national"]
    completed.sort(key=lambda r: r.get("week_start") or "")
    latest_week = completed[-1].get("week_start") if completed else None
    prev_week = completed[-2].get("week_start") if len(completed) > 1 else None

    # 2) 카테고리 목록
    cats_resp = cli.get("/categories", {"language": "ko", "limit": 1000})
    cats = cats_resp.get("categories") or []
    by_key = {c.get("key"): c for c in cats if c.get("key")}
    if args.categories:
        chosen = [by_key[k] for k in args.categories.split(",") if k in by_key]
    else:
        chosen = pick_categories(cats, args.limit)

    errors: list[dict[str, Any]] = []
    out_cats: list[dict[str, Any]] = []
    window: dict[str, Any] = {}

    for i, c in enumerate(chosen):
        k = c.get("key")
        if not k:
            continue
        print(f"[sync] ({i + 1}/{len(chosen)}) {k}", file=sys.stderr)
        try:
            rk = cli.get(f"/categories/{urllib.parse.quote(k)}/rankings", {"language": "ko", "limit": 10})
            mx = cli.get(f"/categories/{urllib.parse.quote(k)}/matrix", {"language": "ko", "limit": 10})
            try:
                hs = cli.get(f"/categories/{urllib.parse.quote(k)}/history", {"language": "ko", "weeks": 4, "top": 3})
            except ApiError as e:
                hs = None
                errors.append({"key": k, "part": "history", "error": str(e)})
            ranking = top_names(rk.get("rankings") or [])
            matrix = build_matrix(mx)
            if matrix.get("window") and not window:
                window = matrix["window"]
            cat_meta = rk.get("category") or {}
            week_start = rk.get("week_start") or cat_meta.get("week_start") or (rk.get("meta") or {}).get("week_start")
            previous_week = rk.get("previous_week") or cat_meta.get("previous_week")
            methodology = rk.get("methodology_version") or cat_meta.get("methodology_version")
            consensus = ranking[0]["name"] if ranking else None
            per_surface, agreement = compute_surfaces(matrix, consensus)
            history = build_history(hs) if hs else {"weeks": [], "series": []}
            out_cats.append(
                {
                    "key": k,
                    "name": c.get("name_ko") or c.get("name_en") or k,
                    "level": c.get("level"),
                    "parent_key": c.get("parent_key"),
                    "questions": c.get("questions"),
                    "brands": c.get("brands"),
                    "week_start": week_start,
                    "previous_week": previous_week,
                    "methodology_version": methodology,
                    "ranking": ranking,
                    "matrix": matrix,
                    "surfaces": per_surface,
                    "agreement": agreement,
                    "history": history,
                }
            )
        except Exception as e:  # 실패 카테고리는 남기고 계속
            errors.append({"key": k, "part": "ranking/matrix", "error": str(e)})
            print(f"[sync] failed {k}: {e}", file=sys.stderr)

    data = {
        "meta": {
            "source": "GenRank.com",
            "api": "v2",
            "language": "ko",
            "is_sample": False,
            "generated_at": dt.datetime.now(KST).isoformat(timespec="seconds"),
            "week_start": latest_week,
            "previous_week": prev_week,
            "window": window,
            "category_count": len(out_cats),
            "surfaces_total": models,
            "errors": errors,
            "api_calls": cli.calls,
        },
        "categories": out_cats,
    }

    out_path = args.out
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    tmp = out_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, out_path)
    print(f"[sync] wrote {out_path}: {len(out_cats)} categories, {cli.calls} API calls", file=sys.stderr)
    if args.debug:
        print(json.dumps(data["meta"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
