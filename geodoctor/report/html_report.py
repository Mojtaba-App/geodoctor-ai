# -*- coding: utf-8 -*-
"""HTML compliance report writer."""

from __future__ import annotations

from .builder import ComplianceReport
from .escape import html_escape


def render_html(report: ComplianceReport, locale: str = "en") -> str:
    disclaimer = report.disclaimer_fa if locale == "fa" else report.disclaimer_en
    direction = "rtl" if locale == "fa" else "ltr"
    rows_html = []
    for row in report.rows:
        rows_html.append(
            "<tr>"
            f"<td>{html_escape(row.layer_name)}</td>"
            f"<td>{html_escape(row.requirement)}</td>"
            f"<td>{html_escape(row.source_clause)}</td>"
            f"<td>{html_escape(row.status)}</td>"
            f"<td>{html_escape(row.evidence)}</td>"
            f"<td>{html_escape(row.affected_features)}</td>"
            "</tr>"
        )
    datasets = "".join(
        "<li><span dir='ltr'>{name}</span> — CRS <span dir='ltr'>{crs}</span></li>".format(
            name=html_escape(d.get("name", "")),
            crs=html_escape(d.get("crs", "")),
        )
        for d in report.datasets
    )
    score = "—" if report.score is None else str(report.score)
    return f"""<!DOCTYPE html>
<html lang="{html_escape(locale)}" dir="{direction}">
<head>
<meta charset="utf-8"/>
<title>{html_escape(report.title)}</title>
<style>
body {{ font-family: Tahoma, Segoe UI, sans-serif; margin: 24px; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #ccc; padding: 6px 8px; vertical-align: top; }}
th {{ background: #f3f3f3; }}
.meta {{ margin-bottom: 16px; }}
.disclaimer {{ margin-top: 20px; padding: 12px; background: #fff8e1; border: 1px solid #ffe082; }}
code {{ direction: ltr; unicode-bidi: isolate; }}
</style>
</head>
<body>
<h1>{html_escape(report.title)}</h1>
<div class="meta">
<p><b>UTC:</b> <code>{html_escape(report.generated_at_utc)}</code></p>
<p><b>Plugin:</b> <code>{html_escape(report.plugin_version)}</code>
 &nbsp; <b>QGIS:</b> <code>{html_escape(report.qgis_version)}</code>
 &nbsp; <b>Rule set:</b> <code>{html_escape(report.rule_set_version)}</code></p>
<p><b>Score:</b> {html_escape(score)}<br/>
<small>{html_escape(report.score_formula)}</small></p>
<p><b>Datasets</b></p>
<ul>{datasets or "<li>—</li>"}</ul>
</div>
<table>
<thead>
<tr>
<th>Layer</th><th>Requirement</th><th>Source clause</th>
<th>Status</th><th>Evidence</th><th>Affected features</th>
</tr>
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
