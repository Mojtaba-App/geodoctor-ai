# GeoDoctor AI: project rules

Full specification: `web/docs/MASTER_PROMPT.md`. Read it before planning.
Reply in Persian. Code, comments and commit messages in English.

## Layout
This workspace holds two independent Git repositories. The workspace root **is** the public plugin repository (GPL-2.0-or-later). `web/` is a nested private repository and is gitignored here.

- Public repo (this folder): https://github.com/Mojtaba-App/geodoctor-ai
  - `geodoctor/` : the installable package (include LICENSE and metadata.txt when zipping)
  - `tests/`
  - `docs/openapi.yaml` : single source of truth for the API contract
- `web/` : PRIVATE repository https://github.com/Mojtaba-App/geodoctor-ai-web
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

Plugin tests that do not import QGIS, from this folder:

```bash
python -m unittest tests.test_i18n_catalog tests.test_persian_and_report tests.test_ui_strings_translated tests.test_bidi tests.test_key_policy tests.test_api_client_redirect tests.test_api_config_local
```

Web tests, from `web/`:

```bash
php tests/run_all.php
```

Local site, from `web/public/` (loopback only):

```bash
php -S 127.0.0.1:8765 router.php
```

No lint or zip-packaging command is defined in the repo. QGIS-importing tests need the QGIS Python.
