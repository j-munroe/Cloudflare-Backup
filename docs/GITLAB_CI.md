# GitLab CI

Use `.gitlab-ci.yml` to launch Cloudflare backup activities from GitLab.

## CI/CD variables

Settings → CI/CD → Variables:

| Variable | Required | Notes |
| --- | --- | --- |
| `CLOUDFLARE_API_TOKEN` | Yes (backup/restore) | Masked + Protected |
| `CLOUDFLARE_ACCOUNT_ID` | No | Scope discovery |
| `CLOUDFLARE_ZONE_IDS` | No | Comma-separated zone IDs |

Optional **pipeline / job** variables (CI/CD → Run pipeline → Variables):

| Variable | Used by | Purpose |
| --- | --- | --- |
| `CF_COMPARE_BASELINE` | `compare:manual` | Older run id (default role value: `latest`) |
| `CF_COMPARE_CANDIDATE` | `compare:manual` | Newer run id (required) |
| `CF_RESTORE_ZONE` | `restore:manual` | Zone name to restore |
| `CF_RESTORE_RUN` | `restore:manual` | Backup run id (default: `latest`) |
| `CLOUDFLARE_RESTORE_DRY_RUN` | `restore:manual` | `true` (default) or `false` |
| `CF_RESTORE_CONFIRM` | `restore:manual` | Must be `yes` when applying (`dry_run=false`) |

## Jobs

| Job | Stage | When |
| --- | --- | --- |
| `validate` | validate | MRs and branch pushes (syntax + offline compare unit test) |
| `backup:scheduled` | backup | Scheduled pipelines only |
| `backup:manual` | backup | Manual play (web / API / default branch) |
| `compare:manual` | audit | Manual — needs compare variables + backup tree |
| `restore:manual` | restore | Manual — dry-run by default |

`resource_group: cloudflare-backup` prevents overlapping backup jobs.

## Schedule a daily backup

1. CI/CD → Schedules → New schedule
2. Cron example: `15 6 * * *` (06:15 UTC daily)
3. Target branch: default branch
4. Ensure `CLOUDFLARE_API_TOKEN` is available to that branch (Protected variable + protected branch if used)

## Manual backup from the UI

1. CI/CD → Pipelines → Run pipeline
2. Play **`backup:manual`**
3. Download the `backups/` job artifact (30-day expiry)

## Compare / restore

After a backup artifact exists in the same pipeline (or you re-run with needed files present):

1. Run pipeline with variables, e.g. `CF_COMPARE_CANDIDATE=20260730T011500Z`
2. Play **`compare:manual`** or **`restore:manual`**

For apply restores, set `CLOUDFLARE_RESTORE_DRY_RUN=false` and `CF_RESTORE_CONFIRM=yes`. Prefer a protected environment / protected variables for write tokens.
