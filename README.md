# GeoDoctor AI

QGIS plugin for checking spatial data against a client specification before delivery.

**Promise:** profile layers, run deterministic quality checks, optionally extract rules from specification text, preview safe fixes on a copy, and produce a compliance report.

This is **not** a general chatbot.

## Status

Plugin **0.7.1**: free offline core (Phases 3–6), live bilingual UI (fa/en), optional Account device-code hooks for the private HTTPS API. Paid production payment stays server-gated until domain / eNamad / go-no-go FILL_IN items are completed.

Persian labels cover the rules table, the rule editor, and the HTML report. Stored rule `type`, `severity`, and `origin` stay English codes so checks keep working. CSV export stays English.

- License: GPL-2.0-or-later (`LICENSE`, also under `geodoctor/LICENSE`)
- QGIS: **3.40–4.99** (`qgisMinimumVersion` / `qgisMaximumVersion`)
- Repository: https://github.com/Mojtaba-App/geodoctor-ai
- Issues: https://github.com/Mojtaba-App/geodoctor-ai/issues

## Install (development)

This folder is already inside the QGIS plugins directory when cloning in-place:

`.../QGIS3/profiles/default/python/plugins/geodoctor_ai`

1. Restart QGIS (or use Plugin Reloader).
2. Enable **GeoDoctor AI** in Plugin Manager.
3. Open the dock from the toolbar or Plugins menu.

Release zip packaging will contain only the `geodoctor/` folder (plus root `metadata.txt` / `LICENSE` as required by your packaging script).

## Layout

| Path | Role |
|---|---|
| `geodoctor/` | Installable plugin package (zip root) |
| `docs/openapi.yaml` | API contract (plugin ↔ private server) |
| `docs/schemas/rules.schema.json` | Public rule schema copy |
| `tests/` | Unit tests (no QGIS required for most) |
| `web/` | **Private** server/site tree — gitignored here; repo: https://github.com/Mojtaba-App/geodoctor-ai-web |

## Free vs paid (product intent)

| Capability | Offline free | Optional cloud |
|---|---|---|
| Profiling, 10 checks, manual rules, Persian cleanup, safe fixes | Yes | — |
| HTML / CSV report (not an official certificate; no PDF/DOCX in the plugin) | Yes | — |
| Device-code account + credits API client | — | After private server + domain |
| Server AI + production payment | — | After go/no-go + FILL_IN launch flags |

## Translations (fa / en)

- Header toggle **فا / EN** plus Settings → Apply language (whitelist only).
- Live `retranslate_ui()` via `geodoctor/i18n/catalog_fa.py` (no QGIS restart required). Changing language redraws the rules, findings, and report tables.
- Persian layout uses widget direction plus leading alignment. Latin tokens (URLs, EPSG, JSON parameters) stay in logical order.
- Optional Qt `.qm` tooling: `scripts/compile_i18n.md`.
- Persian UI uses bundled **Vazirmatn** (`geodoctor/fonts/Vazirmatn/`, SIL OFL 1.1) on the dock only.

## Security notes

- Never commit `.env`, API keys, tokens, merchant IDs, or real user data.
- AI keys and API bearer tokens use **QgsAuthManager**. The key dialog does not prefill or repeat the secret.
- A stored API token is used only when its origin matches the current API base URL.
- The API client does not follow redirects.
- Developer-only settings stay hidden unless developer mode is already on or `GEODOCTOR_DEV` is `1`, `true`, `yes`, or `on`.
- Fixes must write to a **new GeoPackage**, never the source dataset.
- Public repo must never contain `web/` server code or payment secrets.

## Tomorrow / ops checklist (local)

1. Create MySQL DB and copy `web/.env.example` → `web/.env` (FILL_IN → real values; keep local).
2. Apply `web/database/migrations/001_init.sql`.
3. Point vhost document root at `web/public/`.
4. Run `php web/tests/test_config_gates.php`.
5. Plugin Settings → API base URL `https://YOUR_DOMAIN/api/v1` → device-code login. Approve the code on the website (review, then confirm).
6. Offline GIS sanity still works with empty API URL.

## Tests runnable without QGIS

From this repository root, with system Python (no QGIS import):

```bash
python -m unittest tests.test_i18n_catalog tests.test_persian_and_report tests.test_ui_strings_translated tests.test_bidi tests.test_key_policy tests.test_api_client_redirect tests.test_api_config_local
```

Modules that import `qgis` need the QGIS Python for this install (for example `python-qgis-ltr.bat` on Windows) and `QT_QPA_PLATFORM=offscreen`. There is no packaging script in this repo yet.

## Author

program4dev — seyedmojtaba.abbasi@gmail.com
