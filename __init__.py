# -*- coding: utf-8 -*-
"""QGIS discovers this module at the plugin folder root.

The installable package content lives in ``geodoctor/`` (zip root for releases).
"""


def classFactory(iface):  # pylint: disable=invalid-name
    """Delegate to the GeoDoctor package via relative import.

    QGIS puts the *plugins* directory on ``sys.path`` and loads this folder as
    the ``geodoctor_ai`` package, so absolute ``import geodoctor`` fails.
    """
    from .geodoctor import classFactory as _class_factory

    return _class_factory(iface)
