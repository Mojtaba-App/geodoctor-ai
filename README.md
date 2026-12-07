# GeoDoctor AI

QGIS plugin for checking spatial data against a client specification before delivery.

**Promise:** profile layers, run deterministic quality checks, optionally extract rules from specification text, preview safe fixes on a copy, and produce a compliance report.

This is **not** a general chatbot.

## Status

Plugin **0.7.1**: free offline core (Phases 3–6), live bilingual UI (fa/en), optional Account device-code hooks for the private HTTPS API. Paid production payment stays server-gated until domain / eNamad / go-no-go FILL_IN items are completed.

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
| HTML / CSV report | Yes | — |
| Device-code account + credits API client | — | After private server + domain |
| Server AI + official PDF/DOCX + production payment | — | After go/no-go + FILL_IN launch flags |

## Translations (fa / en)

- Header toggle **فا / EN** plus Settings → Apply language (whitelist only).
- Live `retranslate_ui()` via `geodoctor/i18n/catalog_fa.py` (no QGIS restart required).
- Optional Qt `.qm` tooling: `scripts/compile_i18n.md`.
- Persian UI uses bundled **Vazirmatn** (`geodoctor/fonts/Vazirmatn/`, SIL OFL 1.1) on the dock only.

## Security notes

- Never commit `.env`, API keys, tokens, merchant IDs, or real user data.
- AI keys and API bearer tokens use **QgsAuthManager** — never plain QgsSettings values.
- Fixes must write to a **new GeoPackage**, never the source dataset.
- Public repo must never contain `web/` server code or payment secrets.

## Tomorrow / ops checklist (local)

1. Create MySQL DB and copy `web/.env.example` → `web/.env` (FILL_IN → real values; keep local).
2. Apply `web/database/migrations/001_init.sql`.
3. Point vhost document root at `web/public/`.
4. Run `php web/tests/test_config_gates.php`.
5. Plugin Settings → API base URL `https://YOUR_DOMAIN/api/v1` → device-code login.
6. Offline GIS sanity still works with empty API URL.

## Tests runnable without QGIS

```bash
python -m unittest tests.test_rules_schema tests.test_api_client_fill_in tests.test_i18n_catalog
```

QGIS dock / GIS integration tests: run manually on QGIS 3.40+ (and a 4.x build when available).

## Author

program4dev — seyedmojtaba.abbasi@gmail.com
