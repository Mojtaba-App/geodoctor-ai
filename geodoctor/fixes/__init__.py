# -*- coding: utf-8 -*-
"""Safe fixes applied to a new GeoPackage."""

from .apply_gpkg import apply_fixes_to_new_gpkg
from .propose import propose_make_valid_fixes, propose_persian_cleanup_fixes

__all__ = [
    "apply_fixes_to_new_gpkg",
    "propose_make_valid_fixes",
    "propose_persian_cleanup_fixes",
]
