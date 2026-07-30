# Disaster recovery and restore

## Goals

1. **Audit** — detect drift between two snapshots (`make compare`).
2. **Restore** — put critical zone config back after accidental change.
3. **DR** — rebuild from last known-good backup after loss of Cloudflare-side config.

## Recommended cadence

- Daily automated `make backup` from CI or a scheduled Dev Container/job agent.
- Retain ≥ 30 local runs; ship `latest` tarball offsite daily.
- Weekly compare of `latest` vs previous week for unexpected drift.

## Restore workflow (DNS / settings)

1. Identify the good run: `make list-backups`
2. Dry-run:

```bash
export CLOUDFLARE_API_TOKEN=...   # needs write scopes
export CF_RESTORE_ZONE=example.com
export CF_RESTORE_RUN=20260729T120000Z
make restore
```

3. Apply:

```bash
ansible-playbook ansible/playbooks/restore.yml \
  -e cloudflare_restore_zone_name=example.com \
  -e cloudflare_restore_run=20260729T120000Z \
  -e cloudflare_restore_resources='["dns_records","zone_settings"]' \
  -e cloudflare_restore_dry_run=false \
  -e cloudflare_restore_confirm=yes
```

4. Re-run `make backup` and `make compare` against the pre-incident baseline.

## What automated restore covers today

| Resource | Support |
| --- | --- |
| DNS records | Upsert (create/update) |
| Zone settings | PATCH editable settings |
| Rulesets / WAF / Access / Workers / LB | **Manual / API** from JSON artifacts |

Complex resources (rulesets phases, Zero Trust apps, Workers script content, custom certs) are fully **captured** for DR evidence and manual replay. Automating them is intentionally limited to avoid destructive overwrites—extend `cloudflare_restore` carefully per resource.

## Full account loss

1. Recreate the zone in Cloudflare (or wait for account recovery).
2. Point restore at the new zone id by updating `_zone_meta.json` / using a zone that matches the backed-up name, or by adapting the restore role to accept `cloudflare_restore_zone_id`.
3. Restore DNS first (traffic), then settings, then replay rulesets from `rulesets_detail/*.json` via API/`wrangler`/Terraform as appropriate.
4. Re-validate with a fresh backup + compare.
