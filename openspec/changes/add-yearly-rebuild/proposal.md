# Change: Add a yearly rebuild

## Why

The footer year comes from the build date. A site with no deploy in January keeps showing last year. The `security.txt` expiry also needs renewal each year.

## What Changes

- Add `.github/workflows/new-year.yml`, which runs twice a month and rebuilds the site when the deployed footer year or `security.txt` expiry is stale
- Add `/.well-known/security.txt` (RFC 9116)

## Impact

- Affected specs: `yearly-rebuild` (new)
- Affected code: `.github/workflows/new-year.yml`, `static/.well-known/security.txt`
- The workflow commits to `main` about twice a year
