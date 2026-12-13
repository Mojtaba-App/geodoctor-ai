# Changelog

## 0.7.1 — Live bilingual UI

- Header language toggle (فا / EN) with whitelist-only persistence
- Back + icon navigation from Settings / Account / Help
- Persian catalog + `retranslate_ui()` (no restart required)
- Docs: ops checklist for DB/API connection testing

Follow-up, still version 0.7.1:

- Account cards, non-blocking device-code poll, and a password-style API key dialog (the key is never echoed back)
- Plugin rejects HTTP redirects and reuses a token only when its stored origin matches the API base URL
- Persian UI keeps logical order (no blanket right-to-left mark). Rule type, severity, and origin show Persian labels; saved rule codes stay English
- HTML report is RTL in Persian, with Latin codes isolated. CSV stays English
- Workflow steps scroll the next control into view after a selection
- Report step no longer shows an Official PDF/DOCX (coming soon) control; export is HTML and CSV

## 0.7.0 — Phase 7–9 cloud hooks

- Account: device-code sign-in, balance refresh, logout
- API client for `/api/v1` with bearer token in QgsAuthManager
- Settings field for API base URL (FILL_IN until domain is live)
- Private server (`web/`, not in public zip): auth, credits ledger, jobs, Zarinpal v4 sandbox + gated production

## 0.6.0 — Phase 6 rule extraction

- User-owned OpenAI-compatible HTTP provider via QGIS network stack
- Consent dialog with exact outbound payload
- QgsAuthManager for API keys
- AI proposals forced inactive; unmatched clauses → manual checks

## 0.5.0 — Phase 5 free beta

- Persian cleanup (Yeh/Kaf, digits, ZWNJ/whitespace) + Jalali validation helper
- Safe fix preview/apply to a new GeoPackage with changelog
- Free HTML/CSV compliance report with escaping and score formula
- Sample `intentional_errors.gpkg`

## 0.4.0 — Phase 4 checks & profiling

- Layer snapshots safe for background tasks
- Profiling (CRS, geometry, nulls, distinct, numeric stats)
- All 10 deterministic checks with `not_checked` semantics
- QgsTask runner with progress/cancel
- Domain/geometry presets and zoom-to-finding

## 0.3.0 — Phase 3 skeleton

- Package layout under `geodoctor/` (core, checks, rules, fixes, report, ai, api, ui, i18n)
- Main dock with Data → Rules → Check → Fix → Report plus Settings / Account / Help
- UI language preference (fa/en), RTL/LTR direction, bundled Vazirmatn (+ OFL)
- metadata: QGIS 3.40–4.99
- Bundled `rules.schema.json` v1.0
- AIProvider / PaymentProvider interface placeholders
- No deterministic check engines yet (Phase 4)

## 0.1.0 — Repository bootstrap

- Initial public scaffold, gitignore, README, GitHub setup docs
