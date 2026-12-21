"""Run from the repository root. Never write a consumer checkout."""

import json
import sys
from pathlib import Path

from flat360 import ErrorResult, ShotRequest, ShotResult

for model in (ShotRequest, ShotResult, ErrorResult):
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        **model.model_json_schema(),
    }
    path = Path("schemas/v1") / f"{model.__name__}.schema.json"
    expected = json.dumps(schema, indent=2, sort_keys=True) + "\n"
    if "--check" in sys.argv:
        if path.read_text() != expected:
            sys.exit(f"Stale schema: {path}")
    else:
        path.write_text(expected)
