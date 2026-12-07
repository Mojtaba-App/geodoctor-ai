# -*- coding: utf-8 -*-
"""Load the versioned rules JSON schema bundled with the plugin."""

from __future__ import annotations

import json
import os
from typing import Any, Dict


SCHEMA_VERSION = "1.0"


def schema_path() -> str:
    return os.path.join(os.path.dirname(__file__), "schemas", "rules.schema.json")


def load_rules_schema() -> Dict[str, Any]:
    with open(schema_path(), encoding="utf-8") as handle:
        return json.load(handle)
