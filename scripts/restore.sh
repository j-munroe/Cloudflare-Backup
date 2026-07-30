#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}/ansible"

if [[ -z "${CLOUDFLARE_API_TOKEN:-}" ]]; then
  echo "CLOUDFLARE_API_TOKEN is required" >&2
  exit 1
fi

if [[ -z "${CF_RESTORE_ZONE:-}" && "$*" != *cloudflare_restore_zone_name* ]]; then
  echo "Set CF_RESTORE_ZONE (zone name) for restore" >&2
  exit 1
fi

exec ansible-playbook playbooks/restore.yml "$@"
