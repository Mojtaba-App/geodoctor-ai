# -*- coding: utf-8 -*-
"""Create a small intentional-error sample GeoPackage for the free beta."""

from __future__ import annotations

import os
import sys

from qgis.core import (
    QgsFeature,
    QgsField,
    QgsFields,
    QgsGeometry,
    QgsProject,
    QgsVectorFileWriter,
    QgsVectorLayer,
)
from qgis.PyQt.QtCore import QVariant


def main() -> int:
    out_dir = os.path.abspath(
        os.path.join(os.path.dirname(__file__), os.pardir, "geodoctor", "sample_data")
    )
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "intentional_errors.gpkg")
    if os.path.exists(out_path):
        os.remove(out_path)

    layer = QgsVectorLayer("Polygon?crs=EPSG:32639", "parcels_bad", "memory")
    fields = QgsFields()
    fields.append(QgsField("parcel_id", QVariant.String))
    fields.append(QgsField("owner", QVariant.String))
    fields.append(QgsField("note", QVariant.String))
    provider = layer.dataProvider()
    provider.addAttributes(fields.toList())
    layer.updateFields()

    features = []

    def add(fid_hint, wkt, parcel_id, owner, note):
        feat = QgsFeature(layer.fields())
        feat.setGeometry(QgsGeometry.fromWkt(wkt))
        feat.setAttributes([parcel_id, owner, note])
        features.append(feat)

    # Valid parcel
    add(1, "POLYGON((0 0,10 0,10 10,0 10,0 0))", "P-1", "مالک یک", "ok")
    # Overlap with first
    add(2, "POLYGON((5 5,15 5,15 15,5 15,5 5))", "P-1", "مالك دو", "duplicate id + Arabic kaf/yeh")
    # Null geometry carrier via empty
    feat_null = QgsFeature(layer.fields())
    feat_null.setAttributes(["P-3", "Owner 3", "null geom"])
    features.append(feat_null)
    # Persian digit / whitespace / ZWNJ issues
    add(
        4,
        "POLYGON((20 0,30 0,30 10,20 10,20 0))",
        "P-۴",
        "  علي\u200c\u200cرضا  ",
        "١٢٣ mixed",
    )
    # Duplicate geometry of parcel 4
    add(5, "POLYGON((20 0,30 0,30 10,20 10,20 0))", "P-5", "DuplicateGeom", "dup geom")

    provider.addFeatures(features)

    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = "GPKG"
    options.layerName = "parcels_bad"
    options.fileEncoding = "UTF-8"
    err = QgsVectorFileWriter.writeAsVectorFormatV3(
        layer,
        out_path,
        QgsProject.instance().transformContext(),
        options,
    )
    code = err[0] if isinstance(err, tuple) else err
    if code != QgsVectorFileWriter.NoError:
        print("WRITE ERROR", err, file=sys.stderr)
        return 1
    print("Wrote", out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
