#!/usr/bin/env python3
"""GenRank.com API v2 -> data/questions.json (카테고리별 질문 목록) 동기화.

- data/latest.json의 40개 카테고리 각각에 대해 GET /categories/{key}/questions?language=ko&limit=200 을 호출해
  질문 slug·질문 문장·질문 랭킹 점수를 저장한다.
- 화면에서는 카테고리 리포트의 "이 카테고리의 질문" 섹션에서 질문별 개별 페이지(q/{slug}/)와
  GenRank.com 질문 페이지(/ko-kr/q/{slug})로 연결하는 데 쓴다.
- API 키는 환경변수 GENRANK_API_KEY 로만 받는다. 저장소·화면·로그에 남기지 않는다.

사용 예:
  GENRANK_API_KEY=... python3 tools/sync_questions.py --data data/latest.json --out data/questions.json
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


def get(url: str, key: str, timeout: float = 40.0) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {key}",
            "Accept": "application/json",
            "User-Agent": "hanmoksori-sync/1.0 (GenRank contest entry)",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/latest.json", help="latest.json (카테고리 key 목록)")
    ap.add_argument("--out", default="data/questions.json")
    ap.add_argument("--pause", type=float, default=3.2)
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--per-category", type=int, default=10, help="저장할 질문 수 상한(랭킹 점수 순)")
    args = ap.parse_args()

    key = os.environ.get("GENRANK_API_KEY", "").strip()
    if not key:
        print("GENRANK_API_KEY 환경변수가 없습니다.", file=sys.stderr)
        return 2

    with open(args.data, encoding="utf-8") as fh:
        data = json.load(fh)

    cats = data.get("categories") or []
    out: dict[str, Any] = {}
    errors: list[dict[str, str]] = []
    calls = 0
    last = 0.0

    for i, c in enumerate(cats):
        k = c.get("key")
        if not k:
            continue
        wait = args.pause - (time.monotonic() - last)
        if wait > 0:
            time.sleep(wait)
        url = f"{BASE}/categories/{urllib.parse.quote(k)}/questions?language=ko&limit={args.limit}"
        try:
            resp = get(url, key)
            calls += 1
            last = time.monotonic()
            qs = resp.get("questions") or []
            rows = []
            for q in qs:
                if not q.get("slug") or not q.get("text"):
                    continue
                if (q.get("status") or "active") != "active":
                    continue
                rank = q.get("rank") or {}
                rows.append(
                    {
                        "slug": q.get("slug"),
                        "text": q.get("text"),
                        "intent": q.get("intent"),
                        "rank_score": rank.get("score"),
                        "search_component": rank.get("search_component"),
                        "estimate_component": rank.get("estimate_component"),
                    }
                )
            # 질문 랭킹 점수 내림차순 → 이름
            rows.sort(key=lambda r: (-(r.get("rank_score") or 0), str(r.get("text") or "")))
            out[k] = {
                "total": resp.get("total", len(qs)),
                "questions": rows[: args.per_category],
            }
            print(f"[questions] ({i + 1}/{len(cats)}) {k}: {len(qs)} -> {len(out[k]['questions'])} kept", file=sys.stderr)
        except Exception as e:  # 실패한 카테고리는 비워 두고 계속
            calls += 1
            last = time.monotonic()
            errors.append({"key": k, "error": str(e)[:200]})
            print(f"[questions] failed {k}: {e}", file=sys.stderr)
            out[k] = {"total": 0, "questions": []}

    payload = {
        "meta": {
            "source": "GenRank.com",
            "api": "v2",
            "language": "ko",
            "generated_at": dt.datetime.now(KST).isoformat(timespec="seconds"),
            "category_count": len(out),
            "api_calls": calls,
            "errors": errors,
            "per_category": args.per_category,
        },
        "categories": out,
    }
    tmp = args.out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, args.out)
    print(f"[questions] wrote {args.out}: {len(out)} categories, {calls} API calls, {len(errors)} errors", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
