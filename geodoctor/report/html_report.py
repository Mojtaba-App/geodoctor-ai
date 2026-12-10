# -*- coding: utf-8 -*-
"""HTML compliance report writer (RTL for Persian, LTR for English)."""

from __future__ import annotations

import re

from ..core.i18n import t
from ..core.persian import localize_ui_number
from .builder import ComplianceReport
from .escape import html_escape

# Letters only — Persian digits live in the same block and must not count as prose.
_ARABIC_LETTER = re.compile(r"[\u0621-\u064A\u067E\u0686\u0698\u06A9\u06AF\u06CC]")
_PLAIN_NUMBER = re.compile(r"^[+-]?\d+(?:[.,]\d+)?$")


def _inline(text: object, locale: str) -> str:
    """Right-align via the cell; keep codes and numbers in logical order."""
    raw = "" if text is None else str(text)
    if locale == "fa" and _PLAIN_NUMBER.match(raw.strip()):
        raw = localize_ui_number(raw.strip(), "fa")
    escaped = html_escape(raw)
    if raw and not _ARABIC_LETTER.search(raw):
        return f"<bdi dir=\"ltr\">{escaped}</bdi>"
    return escaped


def _label(source: str, locale: str) -> str:
    return html_escape(t(source, locale))


def render_html(report: ComplianceReport, locale: str = "en") -> str:
    disclaimer = report.disclaimer_fa if locale == "fa" else report.disclaimer_en
    direction = "rtl" if locale == "fa" else "ltr"
    align = "right" if locale == "fa" else "left"
    rows_html = []
    for row in report.rows:
        rows_html.append(
            "<tr>"
            f"<td>{_inline(row.layer_name, locale)}</td>"
            f"<td>{_inline(t(row.requirement, locale), locale)}</td>"
            f"<td>{_inline(t(row.source_clause, locale) if row.source_clause else '', locale)}</td>"
            f"<td>{_inline(t(row.status, locale), locale)}</td>"
            f"<td>{_inline(row.evidence, locale)}</td>"
            f"<td>{_inline(row.affected_features, locale)}</td>"
            "</tr>"
        )
    datasets = "".join(
        "<li>{name} — CRS {crs}</li>".format(
            name=_inline(d.get("name", ""), locale),
            crs=_inline(d.get("crs", ""), locale),
        )
        for d in report.datasets
    )
    score = "—" if report.score is None else _inline(report.score, locale)
    title = t("GeoDoctor AI Compliance Report", locale)
    headers = "".join(
        f"<th>{_label(name, locale)}</th>"
        for name in (
            "Layer",
            "Requirement",
            "Source clause",
            "Status",
            "Evidence",
            "Affected features",
        )
    )
    return f"""<!DOCTYPE html>
<html lang="{html_escape(locale)}" dir="{direction}">
<head>
<meta charset="utf-8"/>
<title>{html_escape(title)}</title>
<style>
body {{
  font-family: Tahoma, "Segoe UI", sans-serif;
  margin: 24px;
  direction: {direction};
  text-align: {align};
}}
h1 {{ font-size: 1.4rem; margin: 0 0 12px; text-align: {align}; }}
table {{ border-collapse: collapse; width: 100%; direction: {direction}; }}
th, td {{
  border: 1px solid #ccc;
  padding: 6px 8px;
  vertical-align: top;
  text-align: {align};
}}
th {{ background: #f3f3f3; }}
.meta {{ margin-bottom: 16px; }}
.meta p {{ margin: 6px 0; }}
.disclaimer {{ margin-top: 20px; padding: 12px; background: #fff8e1; border: 1px solid #ffe082; text-align: {align}; }}
bdi {{ unicode-bidi: isolate; }}
</style>
</head>
<body>
<h1>{html_escape(title)}</h1>
<div class="meta">
<p><b>{_label("Generated (UTC)", locale)}:</b> {_inline(report.generated_at_utc, locale)}</p>
<p><b>{_label("Plugin", locale)}:</b> {_inline(report.plugin_version, locale)}
 &nbsp; <b>QGIS:</b> {_inline(report.qgis_version, locale)}
 &nbsp; <b>{_label("Rule set", locale)}:</b> {_inline(report.rule_set_version, locale)}</p>
<p><b>{_label("Score", locale)}:</b> {score}<br/>
<small>{_inline(report.score_formula, locale)}</small></p>
<p><b>{_label("Datasets", locale)}</b></p>
<ul>{datasets or "<li>—</li>"}</ul>
</div>
<table>
<thead>
<tr>{headers}</tr>
</thead>
<tbody>
{''.join(rows_html)}
</tbody>
</table>
<div class="disclaimer">{html_escape(disclaimer)}</div>
</body>
</html>
"""


def write_html(path: str, report: ComplianceReport, locale: str = "en") -> str:
    content = render_html(report, locale=locale)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content)
    return path
