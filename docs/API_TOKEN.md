# API token permissions

Create a Cloudflare **API Token** (My Profile → API Tokens → Create Token). Prefer least privilege.

## Backup (read-only)

Use a custom token with at least:

| Scope | Permissions |
| --- | --- |
| Account | Account Settings:Read, Account Filter Lists:Read (if used), Workers Scripts:Read, Workers Tail:Read (optional), Account Rulesets:Read, Load Balancing:Read, Access: Read, Cloudflare Tunnel:Read, Notifications:Read, Pages:Read, Workers R2 Storage:Read (optional) |
| Zone | Zone:Read, Zone Settings:Read, DNS:Read, Firewall Services:Read, Page Rules:Read, Cache Purge:Read (optional), SSL and Certificates:Read, Workers Routes:Read, Bot Management:Read (if entitled), Waiting Rooms:Read, Logs:Read |

If you only need DNS + settings + rulesets, start with:

- Account — Account Rulesets:Read
- Zone — Zone:Read, Zone Settings:Read, DNS:Read, Firewall Services:Read, SSL and Certificates:Read, Page Rules:Read, Workers Routes:Read

Optional endpoints that your plan/token cannot access are recorded as **soft errors** and do not fail the backup.

## Restore

Add write permissions for the resources you restore:

- Zone — DNS:Edit (for `dns_records`)
- Zone — Zone Settings:Edit (for `zone_settings`)

## Scoping

- `CLOUDFLARE_ACCOUNT_ID` — only back up that account (and its zones)
- `CLOUDFLARE_ZONE_IDS` — comma-separated zone IDs

## Rotation

Store the token in your secret manager or Dev Container secrets. Rotate regularly. This project never logs token values (`no_log` on API calls).
