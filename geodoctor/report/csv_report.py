# -*- coding: utf-8 -*-
"""CSV compliance report writer."""

from __future__ import annotations

import csv

from .builder import ComplianceReport
from .escape import csv_neutralize


def write_csv(path: str, report: ComplianceReport) -> str:
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "layer",
                "requirement",
                "source_clause",
                "status",
                "evidence",
                "affected_features",
                "rule_id",
            ]
        )
        for row in report.rows:
            writer.writerow(
                [
                    csv_neutralize(row.layer_name),
                    csv_neutralize(row.requirement),
                    csv_neutralize(row.source_clause),
                    csv_neutralize(row.status),
                    csv_neutralize(row.evidence),
                    csv_neutralize(row.affected_features),
                    csv_neutralize(row.rule_id),
                ]
            )
        writer.writerow([])
        writer.writerow([csv_neutralize("# meta")])
        writer.writerow([csv_neutralize("generated_at_utc"), csv_neutralize(report.generated_at_utc)])
        writer.writerow([csv_neutralize("plugin_version"), csv_neutralize(report.plugin_version)])
        writer.writerow([csv_neutralize("qgis_version"), csv_neutralize(report.qgis_version)])
        writer.writerow([csv_neutralize("rule_set_version"), csv_neutralize(report.rule_set_version)])
        writer.writerow([csv_neutralize("score"), csv_neutralize(report.score)])
        writer.writerow([csv_neutralize("score_formula"), csv_neutralize(report.score_formula)])
        writer.writerow([csv_neutralize("disclaimer_en"), csv_neutralize(report.disclaimer_en)])
        writer.writerow([csv_neutralize("disclaimer_fa"), csv_neutralize(report.disclaimer_fa)])
    return path
