# SPDX-FileCopyrightText: 2026 Marlon Xu
# SPDX-License-Identifier: LGPL-3.0-only

import argparse
import json
import shutil
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path
from typing import Never

from pydantic import ValidationError

from .contracts import ErrorCode, ErrorResult, ShotRequest, validate_shot
from .media import MissingToolError, ProbeError, probe

MAX_REQUEST = 1024 * 1024


class RequestError(Exception):
    pass


class UsageError(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> Never:
        raise UsageError(f"{self.prog}: {message}")


def read_shot(path: str) -> ShotRequest:
    if path == "-":
        raw = sys.stdin.buffer.read(MAX_REQUEST + 1)
    else:
        with Path(path).open("rb") as stream:
            raw = stream.read(MAX_REQUEST + 1)
    if len(raw) > MAX_REQUEST:
        raise RequestError("Shot request exceeds 1 MiB")
    return ShotRequest.model_validate_json(raw.decode("utf-8"))


def doctor() -> dict[str, object]:
    tools = {}
    for name in ("ffmpeg", "ffprobe"):
        path = shutil.which(name)
        if not path:
            tools[name] = {"status": "missing"}
            continue
        try:
            run = subprocess.run([path, "-version"], capture_output=True, timeout=5, check=True)
            line = run.stdout.decode(errors="replace").splitlines()[0]
            tools[name] = {"status": "available", "path": path, "version": line}
        except (OSError, subprocess.SubprocessError, IndexError):
            tools[name] = {"status": "failed", "path": path}
    return {"version": version("flat360"), "tools": tools, "check": "version only"}


def execute() -> None:
    parser = Parser(prog="flat360")
    parser.add_argument("--version", action="version", version=version("flat360"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="Check tool paths and versions")
    inspect = commands.add_parser("probe", help="Inspect a local file")
    inspect.add_argument("--summary", action="store_true", help="Omit tags and free-form metadata")
    inspect.add_argument("path", type=Path)
    commands.add_parser(
        "validate-shot", help="Validate a v1 shot without reading media"
    ).add_argument("request", help="JSON file or - for stdin")
    args = parser.parse_args()
    if args.command == "doctor":
        print(json.dumps(doctor()))
    elif args.command == "probe":
        print(json.dumps(probe(args.path, summary=args.summary)))
    else:
        print(validate_shot(read_shot(args.request)).model_dump_json())


def main() -> int:
    code: ErrorCode
    try:
        execute()
        return 0
    except UsageError as exc:
        code, message = "invalid_usage", str(exc)
    except ValidationError as exc:
        code = "invalid_request"
        message = str(exc.errors(include_input=False, include_url=False)[0]["msg"])
    except (RequestError, UnicodeDecodeError) as exc:
        code, message = "invalid_request", str(exc)
    except OSError as exc:
        code, message = "io_error", str(exc)
    except MissingToolError as exc:
        code, message = "missing_tool", str(exc)
    except ProbeError as exc:
        code, message = "probe_failed", str(exc)
    except Exception:
        code, message = "internal_error", "Unexpected flat360 failure"
    error = ErrorResult(errorVersion="1", origin="flat360", code=code, message=message)
    print(error.model_dump_json(), file=sys.stderr)
    return 1 if code == "internal_error" else 2
