# Deployment

## Hosting plan

- API: Render, free web service, KSh 0 a month
- Database: Neon, free project, KSh 0 a month
- Front end: Netlify, free plan, KSh 0 a month

## Live

- API: https://dawa-ledger-api.onrender.com, health path /api/ping
- Front end: https://dawa-ledger.netlify.app
- Uploads: the stored_file table, 2 MB at most
- Free services sleep: the first request may take a minute

## When the site is down

1. Confirm on mobile data.
2. Look at Render, Neon and Sentry.
3. Roll back, unless a migration is in between.
4. Tell users.
5. Write it up under Incidents.

## CI

- api: pyflakes, the migrations on an empty PostgreSQL, pytest
- web: oxlint, Vitest, type check and build
- Runs: the Actions tab. VITE_API_URL is a repository variable.

## Branch protection

Ruleset "Protect main": pull requests only, api and web green and up to date,
no deletions, no force pushes, nobody on the bypass list.

## Docker

- Start: docker compose up --build -d
- Migrate: docker compose exec api flask --app app db upgrade
- CI builds the image and calls /api/ping (the image job).

## Continuous deployment

Auto-Deploy is Off on Render. The deploy job calls the deploy hook of each environment
(production, preview) after green checks, then runs scripts/smoke.sh.

## Migrations under continuous deployment

Expand, then contract: every migration works with the code that is live now.

## Preview environment

Previews call https://dawa-ledger-api-preview.onrender.com and its own Neon database, app_preview.
