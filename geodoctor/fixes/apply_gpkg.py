# -*- coding: utf-8 -*-
"""Apply selected fixes into a brand-new GeoPackage (never the source)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, Iterable, List, Tuple

from qgis.core import (
    QgsFeature,
    QgsFields,
    QgsGeometry,
    QgsProject,
    QgsVectorFileWriter,
    QgsVectorLayer,
    QgsWkbTypes,
)

from ..core.layer_snapshot import WorkCancelled
from .models import ChangeLogEntry, FixPreviewItem


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def apply_fixes_to_new_gpkg(
    source_layers: Iterable[QgsVectorLayer],
    fixes: Iterable[FixPreviewItem],
    output_path: str,
    on_progress=None,
    should_cancel=None,
) -> Tuple[str, List[ChangeLogEntry]]:
    """Write copies of source layers into ``output_path`` with selected fixes applied.

    Returns (output_path, changelog).
    """
    selected = [f for f in fixes if f.selected]
    by_layer: Dict[str, List[FixPreviewItem]] = {}
    for item in selected:
        by_layer.setdefault(item.layer_id, []).append(item)

    changelog: List[ChangeLogEntry] = []
    timestamp = _utc_now()
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = "GPKG"
    options.fileEncoding = "UTF-8"

    first = True
    for layer in source_layers:
        if not isinstance(layer, QgsVectorLayer) or not layer.isValid():
            continue
        layer_fixes = { (f.feature_id, f.field): f for f in by_layer.get(layer.id(), []) }

        # Create a memory layer clone then write, so source stays untouched.
        memory = QgsVectorLayer(
            f"{QgsWkbTypes.displayString(layer.wkbType())}?crs={layer.crs().authid()}",
            layer.name(),
            "memory",
        )
        provider = memory.dataProvider()
        fields = QgsFields()
        for field in layer.fields():
            fields.append(field)
        provider.addAttributes(fields.toList())
        memory.updateFields()

        out_features: List[QgsFeature] = []
        seen = 0
        for feature in layer.getFeatures():
            if should_cancel is not None and should_cancel():
                raise WorkCancelled()
            seen += 1
            if on_progress is not None and (seen == 1 or seen % 250 == 0):
                on_progress(layer.name(), seen)
            new_feature = QgsFeature(memory.fields())
            new_feature.setAttributes(feature.attributes())
            geom = feature.geometry()
            fid = int(feature.id())

            geom_fix = layer_fixes.get((fid, "__geometry__"))
            if geom_fix is not None:
                fixed_geom = QgsGeometry.fromWkt(str(geom_fix.new_value))
                new_feature.setGeometry(fixed_geom)
                changelog.append(
                    ChangeLogEntry(
                        feature_id=fid,
                        field="__geometry__",
                        old_value=geom.asWkt() if geom and not geom.isNull() else None,
                        new_value=str(geom_fix.new_value),
                        rule=geom_fix.rule,
                        timestamp=timestamp,
                        layer_id=layer.id(),
                        layer_name=layer.name(),
                    )
                )
            else:
                new_feature.setGeometry(QgsGeometry(geom) if geom else QgsGeometry())

            for field in layer.fields():
                key = (fid, field.name())
                fix = layer_fixes.get(key)
                if fix is None:
                    continue
                idx = memory.fields().indexOf(field.name())
                if idx < 0:
                    continue
                attrs = new_feature.attributes()
                old_val = attrs[idx]
                attrs[idx] = fix.new_value
                new_feature.setAttributes(attrs)
                changelog.append(
                    ChangeLogEntry(
                        feature_id=fid,
                        field=field.name(),
                        old_value=old_val,
                        new_value=fix.new_value,
                        rule=fix.rule,
                        timestamp=timestamp,
                        layer_id=layer.id(),
                        layer_name=layer.name(),
                    )
                )
            out_features.append(new_feature)

        provider.addFeatures(out_features)

        if first:
            options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteFile
            first = False
        else:
            options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteLayer
        options.layerName = layer.name()

        err = QgsVectorFileWriter.writeAsVectorFormatV3(
            memory,
            output_path,
            QgsProject.instance().transformContext(),
            options,
        )
        # writeAsVectorFormatV3 returns (errorCode, errorMessage, newFileName, newLayerName) depending on version
        code = err[0] if isinstance(err, tuple) else err
        if code != QgsVectorFileWriter.NoError:
            message = err[1] if isinstance(err, tuple) and len(err) > 1 else str(err)
            raise RuntimeError(f"Failed writing GeoPackage layer '{layer.name()}': {message}")

    return output_path, changelog
