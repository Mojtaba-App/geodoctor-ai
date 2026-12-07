# GeoDoctor AI: project rules

Full specification: `web/docs/MASTER_PROMPT.md`. Read it before planning.
Reply in Persian. Code, comments and commit messages in English.

## Layout
This workspace holds two independent Git repositories. The workspace root is not a repository.

- `plugin/` : PUBLIC repository, GPL-2.0-or-later
  - `plugin/geodoctor/` : the only folder packaged into the QGIS zip (include LICENSE and metadata.txt)
  - `plugin/tests/`
  - `plugin/docs/openapi.yaml` : single source of truth for the API contract
- `web/` : PRIVATE repository
  - `web/public/` : the only web document root
  - `web/app/`, `web/database/migrations/`, `web/cron/`, `web/tests/`
  - `web/docs/` : specification, threat model, deployment notes
  - `web/.env.example` : variable names only, no values

## Boundaries
- Never copy server code, secrets or private documents into `plugin/`.
- `plugin/` must not import or read files from `web/`. They communicate only over the HTTPS API.
- An API change updates `plugin/docs/openapi.yaml`, both sides and their tests.
- Never read, print or commit real `.env` files, merchant IDs, tokens or user data.
- Use fake data and the payment sandbox during development.

## Working rules
- Start every phase in plan mode and wait for my approval.
- One phase at a time. Do not build items marked LATER.
- Ask before: adding a dependency, deleting files, changing the database schema, running git push, or deploying.
- Never claim a test passed unless you ran it. List what you could not run.
- Do not invent APIs. Mark unverified items `UNVERIFIED`.
- Before each commit, check the diff for secrets.

## Commands
To be filled in after phase 3 (lint, tests, package, local server). Do not guess them.
