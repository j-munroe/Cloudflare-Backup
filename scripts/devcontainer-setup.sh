#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}"

echo "==> Installing Ansible collections"
ansible-galaxy collection install -r ansible/requirements.yml

echo "==> Making scripts executable"
chmod +x scripts/*.sh ansible/roles/cloudflare_compare/files/compare_backups.py || true

echo "==> Devcontainer setup complete"
echo "    export CLOUDFLARE_API_TOKEN=..."
echo "    make backup"
