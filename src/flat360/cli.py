import argparse
import json
import shutil
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

from pydantic import ValidationError

from .contracts import ErrorResult, ShotRequest, validate_shot
from .media import ProbeError, probe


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


def main() -> int:
    parser = argparse.ArgumentParser(prog="flat360")
    parser.add_argument("--version", action="version", version=version("flat360"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="Check tool paths and versions")
    commands.add_parser("probe", help="Inspect a local file").add_argument("path", type=Path)
    commands.add_parser(
        "validate-shot", help="Validate a v1 shot without reading media"
    ).add_argument("request", help="JSON file or - for stdin")
    args = parser.parse_args()
    try:
        if args.command == "doctor":
            print(json.dumps(doctor()))
        elif args.command == "probe":
            print(json.dumps(probe(args.path)))
        else:
            raw = (
                sys.stdin.buffer.read() if args.request == "-" else Path(args.request).read_bytes()
            )
            print(validate_shot(ShotRequest.model_validate_json(raw)).model_dump_json())
        return 0
    except ValidationError as exc:
        error = ErrorResult(
            contractVersion="1",
            code="invalid_request",
            message=str(exc.errors(include_input=False, include_url=False)[0]["msg"]),
        )
    except OSError as exc:
        error = ErrorResult(contractVersion="1", code="io_error", message=str(exc))
    except (ProbeError, subprocess.TimeoutExpired) as exc:
        error = ErrorResult(
            contractVersion="1",
            code="probe_failed" if shutil.which("ffprobe") else "missing_tool",
            message=str(exc),
        )
    print(error.model_dump_json(), file=sys.stderr)
    return 2
