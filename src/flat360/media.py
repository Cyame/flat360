# SPDX-FileCopyrightText: 2026 Marlon Xu
# SPDX-License-Identifier: LGPL-3.0-only

"""Local file inspection. No implicit projection or stabilization assumptions."""

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


class ProbeError(Exception):
    pass


class MissingToolError(ProbeError):
    pass


def probe(path: Path, *, summary: bool = False) -> dict[str, Any]:
    source = path.resolve(strict=True)
    if not source.is_file():
        raise OSError("Expected a local file")
    tool = shutil.which("ffprobe")
    if not tool:
        raise MissingToolError("ffprobe is unavailable")
    fields = ["-show_streams", "-show_format"]
    if summary:
        fields = [
            "-show_entries",
            "stream=index,codec_type,codec_name,width,height,time_base,start_time,duration,"
            "sample_rate,channels:format=format_name,duration,start_time,size",
        ]
    try:
        result = subprocess.run(
            [
                tool,
                "-v",
                "error",
                "-protocol_whitelist",
                "file",
                *fields,
                "-of",
                "json",
                str(source),
            ],
            capture_output=True,
            timeout=30,
            check=False,
        )
    except FileNotFoundError as exc:
        raise MissingToolError("ffprobe is unavailable") from exc
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ProbeError(str(exc)) from exc
    if result.returncode:
        raise ProbeError(result.stderr.decode(errors="replace").strip() or "ffprobe failed")
    try:
        data = json.loads(result.stdout)
    except ValueError as exc:
        raise ProbeError("Invalid ffprobe JSON") from exc
    if not isinstance(data, dict) or not data.get("streams"):
        raise ProbeError("No media streams found")
    return {"streams": data["streams"], "format": data.get("format", {})}
