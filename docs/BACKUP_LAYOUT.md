# Backup layout

Each run creates `backups/<UTC_TIMESTAMP>/`:

```text
backups/20260730T011500Z/
  MANIFEST.json          # run metadata, scope, artifact index, soft errors
  SHA256SUMS             # integrity checksums
  meta/
    discovery.json
    errors.json
  accounts/<account_id>/
    _account_meta.json
    account.json
    members.json
    rulesets.json
    rulesets_detail/<id>.json
    ...
  zones/<zone_name>__<zone_id>/
    _zone_meta.json
    zone.json
    settings.json
    dns_records.json
    dns_records.bind     # BIND export when available
    rulesets.json
    rulesets_detail/<id>.json
    page_rules.json
    firewall_rules.json
    ...
backups/latest -> 20260730T011500Z
backups/_reports/compare_<a>_vs_<b>.json
```

## Soft errors

Endpoints that return 403/404/405 (plan, entitlement, or permission gaps) are listed in `meta/errors.json` and `MANIFEST.json` → `soft_errors`. Required endpoints (token verify, accounts, zones, zone settings, DNS) fail the run.

## Retention

Controlled by `cloudflare_backup_retain` (default `30` runs). Set `0` to disable pruning.

## Offsite copies

Treat `backups/` as sensitive configuration data. Sync to encrypted object storage or a restricted git remote as part of your DR process—for example after `make backup`:

```bash
tar -C backups -czf "/secure/cf-backup-$(readlink backups/latest).tgz" "$(readlink backups/latest)"
```
