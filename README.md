# GeoDoctor AI

QGIS plugin for checking spatial data against a client specification before delivery.

**Promise:** profile layers, run deterministic quality checks, optionally extract rules from specification text, preview safe fixes on a copy, and produce a compliance report.

This is **not** a general chatbot.

## Status

Early development / MVP. The current tree still contains a Plugin Builder skeleton and will be restructured during later phases.

- License: GPL-2.0-or-later (planned; `LICENSE` file to be added before release)
- QGIS target: 3.40–4.x (Qt5 and Qt6 via `qgis.PyQt`)
- Repository: https://github.com/Mojtaba-App/geodoctor-ai
- Issues: https://github.com/Mojtaba-App/geodoctor-ai/issues

## Free vs paid (product intent)

| Capability | Offline free | User’s own AI / local model | Paid credits (server) |
|---|---|---|---|
| Profiling, 10 checks, manual rules, Persian cleanup, safe fixes | Yes | — | — |
| HTML / CSV report | Yes | — | — |
| Specification → proposed rules | — | Yes | Yes |
| Official PDF/DOCX report with organization logo | — | — | Yes |

Paid features are enforced on the server. Credits, prices, and payment status from the client are never trusted.

## Repository layout (target)

This public repository is for the **plugin** only. The website, accounts, credits, and payment code live in a **separate private** repository and must not be copied here.

Planned packaging root for the QGIS zip: `geodoctor/` (to be introduced during the skeleton phase).

## Install (development)

1. Clone or copy this folder into your QGIS plugins directory, or work directly from:

   `.../QGIS3/profiles/default/python/plugins/geodoctor_ai`

2. Restart QGIS (or reload plugins).
3. Enable **GeoDoctor AI** in Plugin Manager.

Exact packaging and test commands will be documented after the plugin skeleton phase.

## Security notes

- Never commit `.env`, API keys, tokens, merchant IDs, or real user data.
- Store secrets with `QgsAuthManager` in the plugin; never in plain settings, projects, logs, or reports.
- Fixes must write to a **new GeoPackage**, never the source dataset.

## Contributing

Public issues and pull requests are welcome once the free beta structure is in place. Please do not open PRs that add private server code, secrets, or payment credentials to this repository.

## Author

program4dev — seyedmojtaba.abbasi@gmail.com
