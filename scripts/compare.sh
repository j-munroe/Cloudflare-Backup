#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}/ansible"

if [[ -z "${CF_COMPARE_CANDIDATE:-}" && "$*" != *cloudflare_compare_candidate* ]]; then
  echo "Set CF_COMPARE_CANDIDATE (and optionally CF_COMPARE_BASELINE)" >&2
  exit 1
fi

exec ansible-playbook playbooks/compare.yml "$@"
