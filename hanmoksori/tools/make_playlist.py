#!/usr/bin/env python3
"""data/playlist.json — GenRank.com '음악 아티스트' 1~10위 팀의 Apple iTunes 30초 미리듣기 수집.

  python3 tools/make_playlist.py
  python3 tools/make_playlist.py --data data/latest.json --out data/playlist.json

각 가수 이름으로 iTunes Search API(media=music, entity=song, country=US)를 1회 호출해
가수 이름이 정확히 같은(없으면 포함하는) 곡 중 최신 발매 2곡을 고른다. API 키 없음.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = timezone(timedelta(hours=9))
CAT_KEY = "content-music"


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9가-힣]", "", (s or "").lower())


def search(name: str) -> list[dict]:
    q = urllib.parse.urlencode({"term": name, "media": "music", "entity": "song", "country": "US", "limit": 50, "lang": "ko_kr"})
    req = urllib.request.Request("https://itunes.apple.com/search?" + q, headers={"User-Agent": "hanmoksori-radio/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r).get("results") or []


def pick(name: str, results: list[dict]) -> list[dict]:
    pool0 = [x for x in results if x.get("previewUrl") and x.get("trackName")]
    if not pool0:
        return []
    canon = Counter(x["artistName"] for x in pool0).most_common(1)[0][0]
    cn = norm(canon)
    exact = [x for x in pool0 if norm(x["artistName"]) == cn]
    loose = [x for x in pool0 if cn in norm(x["artistName"])]
    pool = exact if len(exact) >= 2 else (loose if len(loose) >= 2 else pool0)
    seen, out = set(), []
    for x in sorted(pool, key=lambda x: x.get("releaseDate", ""), reverse=True):
        if x["trackName"] in seen:
            continue
        seen.add(x["trackName"])
        out.append(x)
        if len(out) >= 2:
            break
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "latest.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "playlist.json"))
    args = ap.parse_args()
    latest = json.load(open(args.data, encoding="utf-8"))
    cat = next(c for c in latest["categories"] if c["key"] == CAT_KEY)
    rows = {r["rank"]: r for r in cat["matrix"]["rows"]}
    artists = []
    for r in cat["ranking"][:10]:
        res = search(r["name"])
        tracks = pick(r["name"], res)
        artists.append({
            "rank": r["rank"], "name": r["name"], "slug": r["slug"], "mentions": rows[r["rank"]]["mentions"],
            "total": rows[r["rank"]].get("total"),
            "tracks": [{
                "trackName": t["trackName"], "artistName": t["artistName"], "collectionName": t.get("collectionName"),
                "releaseDate": (t.get("releaseDate") or "")[:10], "ms": t.get("trackTimeMillis"),
                "previewUrl": t["previewUrl"], "artwork": (t.get("artworkUrl100") or "").replace("100x100", "400x400"),
                "trackViewUrl": t.get("trackViewUrl"),
            } for t in tracks],
        })
        print(r["rank"], r["name"], "→", [t["trackName"] for t in tracks])
        time.sleep(1.0)  # iTunes 부담을 줄이는 요청 간격
    out = {
        "source": "GenRank.com + Apple iTunes Search API", "api": "v2", "language": "ko",
        "generated_at": datetime.now(KST).isoformat(timespec="seconds"), "week_start": cat["week_start"],
        "category": {"key": cat["key"], "name": cat["name"]},
        "surfaces": [s["name"] for s in cat["matrix"]["surfaces"]], "artists": artists,
    }
    json.dump(out, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", args.out, len(artists), "artists")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
