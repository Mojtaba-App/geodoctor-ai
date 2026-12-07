# Compile Qt translations

From a shell where QGIS/Qt `lrelease` is on `PATH`:

```bash
lrelease geodoctor/i18n/geodoctor_fa.ts -qm geodoctor/i18n/geodoctor_fa.qm
lrelease geodoctor/i18n/geodoctor_en.ts -qm geodoctor/i18n/geodoctor_en.qm
```

Live UI bilingual does **not** require `.qm`: `geodoctor/i18n/catalog_fa.py` + `retranslate_ui()` update labels immediately. `.qm` remains optional for Qt `tr()` tooling.

Language values are whitelist-only (`fa`|`en`) via `normalize_language()`.
