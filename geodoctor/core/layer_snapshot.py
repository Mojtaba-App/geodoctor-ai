# -*- coding: utf-8 -*-
"""Build thread-safe layer snapshots on the GUI thread."""

from __future__ import annotations

from typing import Iterable, List, Optional

from qgis.core import (
    QgsFeatureRequest,
    QgsField,
    QgsVectorLayer,
    QgsWkbTypes,
)

from .models import FeatureRecord, FieldInfo, LayerSnapshot


class WorkCancelled(Exception):
    """The user cancelled a main-thread read or write."""


def _field_info(field: QgsField) -> FieldInfo:
    type_name = field.typeName()
    is_numeric = field.isNumeric()
    return FieldInfo(name=field.name(), type_name=type_name, is_numeric=is_numeric)


def build_layer_snapshot(
    layer: QgsVectorLayer,
    selected_fids: Optional[Iterable[int]] = None,
    on_progress=None,
    should_cancel=None,
) -> LayerSnapshot:
    """Copy geometries/attributes needed for offline checks.

    Must run on the main thread. The returned object must not hold layer refs.
    """
    if not isinstance(layer, QgsVectorLayer):
        raise TypeError("Only vector layers are supported for snapshots")

    fields = [_field_info(f) for f in layer.fields()]
    field_names = [f.name for f in fields]
    wkb = layer.wkbType()
    geom_name = QgsWkbTypes.displayString(wkb)
    is_polygon = QgsWkbTypes.geometryType(wkb) == QgsWkbTypes.PolygonGeometry
    is_line = QgsWkbTypes.geometryType(wkb) == QgsWkbTypes.LineGeometry
    is_point = QgsWkbTypes.geometryType(wkb) == QgsWkbTypes.PointGeometry

    crs = layer.crs()
    crs_authid = crs.authid() if crs.isValid() else ""

    extent = layer.extent()
    extent_tuple = (
        float(extent.xMinimum()),
        float(extent.yMinimum()),
        float(extent.xMaximum()),
        float(extent.yMaximum()),
    )

    request = QgsFeatureRequest()
    request.setSubsetOfAttributes(field_names, layer.fields())

    fid_filter = set(selected_fids) if selected_fids is not None else None
    features: List[FeatureRecord] = []
    total = int(layer.featureCount()) if fid_filter is None else len(fid_filter)
    seen = 0
    for feature in layer.getFeatures(request):
        if should_cancel is not None and should_cancel():
            raise WorkCancelled()
        seen += 1
        if on_progress is not None and (seen == 1 or seen % 250 == 0):
            on_progress(seen, total if total >= 0 else None)
        if fid_filter is not None and feature.id() not in fid_filter:
            continue
        geom = feature.geometry()
        wkt = None
        if geom is not None and not geom.isNull() and not geom.isEmpty():
            wkt = geom.asWkt()
        elif geom is not None and (geom.isNull() or geom.isEmpty()):
            wkt = ""
        attrs = {}
        for name in field_names:
            attrs[name] = feature.attribute(name)
        features.append(FeatureRecord(fid=int(feature.id()), wkt=wkt, attrs=attrs))

    if on_progress is not None:
        on_progress(seen, total if total >= 0 else seen)

    return LayerSnapshot(
        layer_id=layer.id(),
        layer_name=layer.name(),
        crs_authid=crs_authid,
        wkb_type_name=geom_name,
        is_polygon=is_polygon,
        is_line=is_line,
        is_point=is_point,
        extent=extent_tuple,
        feature_count=len(features),
        fields=fields,
        features=features,
    )
