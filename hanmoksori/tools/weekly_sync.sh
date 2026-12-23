#!/bin/sh
# 한목소리 주간 자동 갱신 — 매주 월요일 09:00 KST (UTC 월요일 00:00)
#
# 설치 (cron):  crontab -e  →  아래 한 줄 추가
#   0 0 * * 1  cd /path/to/hanmoksori && GENRANK_API_KEY=... sh tools/weekly_sync.sh >> sync.log 2>&1
#   (또는 키를 ~/.config/hanmoksori/env 에 두고:  0 0 * * 1  cd /path/to/hanmoksori && . ~/.config/hanmoksori/env && sh tools/weekly_sync.sh >> sync.log 2>&1)
#
# GitHub Actions 판본: hanmoksori/.github/workflows/hanmoksori-weekly-sync.yml
#   on.schedule.cron "0 0 * * 1" + workflow_dispatch. 단 이 파일은 저장소 루트 .github/workflows/ 가
#   아니라 hanmoksori/ 안에 있어 GitHub Actions가 자동으로 읽지 않는다(루트 등록은 연결 토큰의
#   workflows 권한 부족으로 403). 루트에 올리면 이 스크립트와 같은 순서로 자동 실행된다.
#
# 흐름: GenRank API v2 /runs 로 최신 측정 주(week_start)를 확인 → rankings·matrix·history·questions 동기화
#       → data/latest.json 저장 → 정적 827장 + 홈(인덱스) 빌드 → 바뀐 파일 커밋·푸시
set -eu
cd "$(dirname "$0")/.."

if [ -z "${GENRANK_API_KEY:-}" ]; then
  echo "GENRANK_API_KEY 환경변수가 없습니다 — 동기화를 건너뜁니다." >&2
  exit 1
fi

python3 tools/sync_genrank.py --limit 40 --out data/latest.json
python3 tools/sync_questions.py --data data/latest.json --out data/questions.json
python3 tools/analyze_v14.py
python3 tools/build_static.py
python3 tools/build_radio.py
python3 tools/make_og_pages.py || echo "make_og_pages 건너뜀 — Pillow 필요(python3 -m pip install pillow)"

if [ -d .git ]; then
  git add -A data index.html ai-radio.ics og-image.png c b q w sitemap.xml robots.txt
  if git diff --cached --quiet; then
    echo "변경 없음 — 커밋 생략"
  else
    git commit -m "한목소리 주간 자동 갱신: $(date -u +%Y-%m-%d) 측정 주"
    git push
  fi
fi

python3 - <<'EOF'
import json
j = json.load(open("data/latest.json", encoding="utf-8"))
print("week_start:", (j.get("meta") or {}).get("week_start"), "| generated_at:", (j.get("meta") or {}).get("generated_at"))
EOF
