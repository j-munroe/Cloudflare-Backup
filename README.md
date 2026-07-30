# Cloudflare Backup

Snapshot **Cloudflare account and zone configuration** for audit, restore, and disaster recovery — driven by a Dev Container and Ansible.

| | |
| --- | --- |
| **Stack** | Dev Container · Ansible · Cloudflare API |
| **Outputs** | Versioned JSON · BIND DNS export · manifests · checksums |
| **CI** | [GitHub Actions](.github/workflows/cloudflare-backup.yml) · [GitLab CI](.gitlab-ci.yml) |

---

## Features

| Capability | Command | Notes |
| --- | --- | --- |
| Full config snapshot | `make backup` | Account + zone endpoints → `backups/<timestamp>/` |
| Inventory of runs | `make list-backups` | Local backup catalog |
| Audit diff | `make compare` | Deep-compare two runs |
| Guided restore | `make restore` | DNS / settings; **dry-run by default** |

Also included:

- Reproducible Dev Container (Ansible, `jq`, Python tooling)
- Optional account / zone filters via environment variables
- Soft-fail on plan- or permission-gated endpoints
- `MANIFEST.json` + `SHA256SUMS` per run

---

## Quick start

### 1 · Environment

**Dev Container** (recommended): open the repo in VS Code / Cursor → *Reopen in Container*.

**Local:**

```bash
make setup
```

### 2 · Credentials

```bash
cp .env.example .env
# set CLOUDFLARE_API_TOKEN in .env
set -a && source .env && set +a
```

Token scopes: [docs/API_TOKEN.md](docs/API_TOKEN.md)

### 3 · Backup

```bash
make backup
```

Writes `backups/<UTC_TIMESTAMP>/` and updates `backups/latest`.  
Layout: [docs/BACKUP_LAYOUT.md](docs/BACKUP_LAYOUT.md)

### 4 · Compare & restore

```bash
make list-backups

export CF_COMPARE_BASELINE=20260729T120000Z
export CF_COMPARE_CANDIDATE=latest
make compare

export CF_RESTORE_ZONE=example.com
export CF_RESTORE_RUN=latest
make restore          # plan only — no Cloudflare writes
```

Disaster recovery: [docs/DISASTER_RECOVERY.md](docs/DISASTER_RECOVERY.md)

---

## Workflow

```text
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  API token      │────▶│  make backup     │────▶│  backups/<ts>/  │
│  (+ optional    │     │  (Ansible role)  │     │  MANIFEST.json  │
│   account/zone) │     └────────┬─────────┘     │  SHA256SUMS     │
└─────────────────┘              │               └────────┬────────┘
                                 │                        │
                    ┌────────────┴────────────┐           │
                    ▼                         ▼           ▼
             make compare              make restore   CI artifacts
             (audit drift)             (dry-run /     (GH / GitLab)
                                        apply)
```

---

## Repository layout

```text
.devcontainer/     Dev Container definition
.gitlab-ci.yml     GitLab schedules + manual jobs
.github/workflows/ GitHub Actions backup workflow
ansible/
  playbooks/       backup · compare · restore · list-backups
  roles/
    cloudflare_backup/    API snapshot + endpoint catalog
    cloudflare_compare/   audit diff engine
    cloudflare_restore/   DNS / settings restore
backups/           Local runs (payloads gitignored)
docs/              Token scopes · layout · DR · GitLab CI
scripts/           Thin wrappers around Make targets
Makefile
```

---

## Endpoint coverage

The backup role walks a curated catalog of **account** and **zone** GET APIs, including:

DNS · zone settings · rulesets (+ detail) · firewall · SSL · workers routes · load balancers · Access / Zero Trust · tunnels · Pages · R2 metadata · notifications · and more

Catalog source: [`ansible/roles/cloudflare_backup/defaults/main.yml`](ansible/roles/cloudflare_backup/defaults/main.yml)

Unavailable endpoints (plan or permission) are recorded as soft errors. Discovery, DNS, and zone settings remain required.

---

## Safety

| Guardrail | Behavior |
| --- | --- |
| Least privilege | Prefer a read-only token for backup |
| Restore default | Dry-run unless explicitly confirmed |
| Apply restore | Requires `cloudflare_restore_confirm=yes` |
| Secrets | Tokens never written into artifacts; API tasks use `no_log` |

---

## Continuous integration

### GitHub Actions

[`.github/workflows/cloudflare-backup.yml`](.github/workflows/cloudflare-backup.yml) — manual + daily schedule.

| Secret | Required |
| --- | --- |
| `CLOUDFLARE_API_TOKEN` | Yes |
| `CLOUDFLARE_ACCOUNT_ID` | No |
| `CLOUDFLARE_ZONE_IDS` | No |

Uploads `backups/` as a workflow artifact (30-day retention). Ship offsite for long-term DR.

### GitLab CI

[`.gitlab-ci.yml`](.gitlab-ci.yml) exposes the same Ansible targets:

| Job | Trigger |
| --- | --- |
| `validate` | Merge requests / pushes |
| `backup:scheduled` | CI schedules |
| `backup:manual` | Manual play |
| `compare:manual` | Manual play |
| `restore:manual` | Manual play (dry-run by default) |

Variables and launch steps: [docs/GITLAB_CI.md](docs/GITLAB_CI.md)

---

## Validation (no Cloudflare token)

```bash
make check-compare-unit
make syntax
```

---

## Documentation

| Doc | Topic |
| --- | --- |
| [API_TOKEN.md](docs/API_TOKEN.md) | Token permissions for backup / restore |
| [BACKUP_LAYOUT.md](docs/BACKUP_LAYOUT.md) | On-disk structure, retention, offsite tips |
| [DISASTER_RECOVERY.md](docs/DISASTER_RECOVERY.md) | Restore and DR procedures |
| [GITLAB_CI.md](docs/GITLAB_CI.md) | GitLab variables, schedules, and jobs |
