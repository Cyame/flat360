"""Local file inspection. No implicit projection or stabilization assumptions."""

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


class ProbeError(Exception):
    pass


def probe(path: Path) -> dict[str, Any]:
    source = path.resolve(strict=True)
    if not source.is_file():
        raise OSError("Expected a local file")
    tool = shutil.which("ffprobe")
    if not tool:
        raise ProbeError("ffprobe is unavailable")
    result = subprocess.run(
        [
            tool,
            "-v",
            "error",
            "-protocol_whitelist",
            "file",
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            str(source),
        ],
        capture_output=True,
        timeout=30,
        check=False,
    )
    if result.returncode:
        raise ProbeError(result.stderr.decode(errors="replace").strip() or "ffprobe failed")
    try:
        data = json.loads(result.stdout)
    except ValueError as exc:
        raise ProbeError("Invalid ffprobe JSON") from exc
    if not isinstance(data, dict) or not data.get("streams"):
        raise ProbeError("No media streams found")
    return {"streams": data["streams"], "format": data.get("format", {})}
