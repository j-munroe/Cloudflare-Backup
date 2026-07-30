#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "${TMP}"' EXIT

BASE="${TMP}/base"
CAND="${TMP}/cand"
mkdir -p "${BASE}/zones/example.com__abc" "${CAND}/zones/example.com__abc"

cat >"${BASE}/zones/example.com__abc/dns_records.json" <<'EOF'
[
  {"id": "1", "type": "A", "name": "example.com", "content": "1.1.1.1", "ttl": 300},
  {"id": "2", "type": "TXT", "name": "example.com", "content": "v=spf1", "ttl": 300}
]
EOF

cat >"${CAND}/zones/example.com__abc/dns_records.json" <<'EOF'
[
  {"id": "1", "type": "A", "name": "example.com", "content": "1.0.0.1", "ttl": 300},
  {"id": "3", "type": "CNAME", "name": "www.example.com", "content": "example.com", "ttl": 300}
]
EOF

OUT="${TMP}/report.json"
python3 "${ROOT}/ansible/roles/cloudflare_compare/files/compare_backups.py" \
  --baseline "${BASE}" \
  --candidate "${CAND}" \
  --output "${OUT}"

python3 - <<PY
import json
from pathlib import Path
report = json.loads(Path("${OUT}").read_text())
assert report["summary"]["files_with_content_changes"] == 1, report
changes = report["content_changes"][0]["changes"]
kinds = {c["change"] for c in changes}
assert "modified" in kinds, changes
assert "added" in kinds or "removed" in kinds, changes
print("selfcheck-compare: ok")
PY
