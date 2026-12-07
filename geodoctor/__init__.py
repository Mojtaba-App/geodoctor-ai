# -*- coding: utf-8 -*-
"""GeoDoctor AI QGIS plugin package."""

from __future__ import annotations


def classFactory(iface):  # pylint: disable=invalid-name
    """Load the plugin class for QGIS Plugin Manager.

    :param iface: QGIS interface instance.
    """
    from .plugin import GeoDoctorPlugin

    return GeoDoctorPlugin(iface)
