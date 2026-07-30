# Cloudflare-Backup

Dev Container + Ansible routine that snapshots **Cloudflare account and zone configuration** for audit comparisons, restore, and disaster recovery.

## What it does

- Opens a reproducible Dev Container with Ansible, `jq`, and Python tooling
- Discovers accounts/zones visible to your API token (optional filters)
- Exports configuration artifacts as versioned JSON (plus BIND DNS export)
- Writes `MANIFEST.json` + `SHA256SUMS` for each run
- Diffs two runs for audit (`make compare`)
- Dry-run / apply restore for DNS and zone settings (`make restore`)

## Quick start

### 1. Open the Dev Container

In VS Code / Cursor: **Reopen in Container** (uses `.devcontainer/`).

Or build locally:

```bash
make setup
```

### 2. Configure credentials

```bash
cp .env.example .env
# edit .env — set CLOUDFLARE_API_TOKEN
set -a && source .env && set +a
```

See [docs/API_TOKEN.md](docs/API_TOKEN.md) for required permissions.

### 3. Run a backup

```bash
make backup
```

Artifacts land in `backups/<UTC_TIMESTAMP>/` with `backups/latest` pointing at the newest run. Layout details: [docs/BACKUP_LAYOUT.md](docs/BACKUP_LAYOUT.md).

### 4. List / compare / restore

```bash
make list-backups

export CF_COMPARE_BASELINE=20260729T120000Z
export CF_COMPARE_CANDIDATE=latest
make compare

export CF_RESTORE_ZONE=example.com
export CF_RESTORE_RUN=latest
make restore   # dry-run by default
```

DR playbook: [docs/DISASTER_RECOVERY.md](docs/DISASTER_RECOVERY.md).

## Repository layout

```text
.devcontainer/          # Ansible-ready container
.gitlab-ci.yml          # GitLab pipeline (schedule + manual backup)
ansible/
  playbooks/            # backup, compare, restore, list-backups
  roles/
    cloudflare_backup/  # API snapshot engine + endpoint catalog
    cloudflare_compare/ # audit diff
    cloudflare_restore/ # guided DNS/settings restore
backups/                # local runs (gitignored payloads)
docs/
scripts/
Makefile
```

## Endpoint coverage

The backup role walks a curated catalog of **account** and **zone** GET endpoints (DNS, settings, rulesets + detail, firewall legacy APIs, SSL, workers routes, load balancers, Access/Zero Trust, tunnels, pages, R2 metadata, notifications, and more). See:

- `ansible/roles/cloudflare_backup/defaults/main.yml`

Unavailable endpoints (plan/permission) become soft errors; core discovery and DNS/settings remain required.

## Safety

- Backup uses read-only token scopes when possible
- Restore defaults to **dry-run** and requires `cloudflare_restore_confirm=yes` to mutate
- Tokens are not written into backup artifacts; API calls use Ansible `no_log`

## Validation without Cloudflare credentials

```bash
make check-compare-unit
make syntax
```

## CI schedule

### GitHub Actions

`.github/workflows/cloudflare-backup.yml` runs on demand and daily. Configure repository secrets:

- `CLOUDFLARE_API_TOKEN` (required)
- `CLOUDFLARE_ACCOUNT_ID` / `CLOUDFLARE_ZONE_IDS` (optional)

Each run uploads the `backups/` tree as a workflow artifact (30-day retention). For long-term DR, forward that artifact to durable storage.

### GitLab CI

`.gitlab-ci.yml` drives the same Ansible targets from GitLab:

- **`validate`** on merge requests / pushes
- **`backup:scheduled`** on CI schedules
- **`backup:manual`**, **`compare:manual`**, **`restore:manual`** as playable jobs

See [docs/GITLAB_CI.md](docs/GITLAB_CI.md) for variables and how to launch pipelines.
