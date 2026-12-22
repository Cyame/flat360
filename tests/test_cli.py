import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

from jsonschema import Draft202012Validator
from pydantic import ValidationError

from flat360 import ShotRequest, validate_shot
from flat360.cli import main
from flat360.media import MissingToolError, ProbeError, probe

ROOT = Path(__file__).resolve().parents[1] / "schemas" / "v1"


def schema(name):
    definition = json.loads((ROOT / f"{name}.schema.json").read_bytes())
    Draft202012Validator.check_schema(definition)
    return Draft202012Validator(definition)


def cli(*args, stdin=None):
    return subprocess.run(["flat360", *args], input=stdin, capture_output=True, timeout=40)


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.shot = json.loads((ROOT.parents[1] / "examples" / "shot.json").read_bytes())

    def test_sample(self):
        schema("ShotRequest").validate(self.shot)
        run = cli("validate-shot", ROOT.parents[1] / "examples" / "shot.json")
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        schema("ShotResult").validate(result)
        self.assertEqual(result["length"], 30)
        self.assertEqual(result["source"], self.shot["source"])

    def test_frames(self):
        for start, end in [(0, 1), (0, 30), (30, 60)]:
            self.shot["source"].update(start=start, endExclusive=end)
            self.assertEqual(validate_shot(ShotRequest(**self.shot)).length, end - start)

    def test_ticks(self):
        self.shot["source"] = {
            "unit": "tick",
            "start": 12,
            "endExclusive": 15,
            "timeBase": {"numerator": 1001, "denominator": 30000},
        }
        result = validate_shot(ShotRequest(**self.shot))
        self.assertEqual(result.length, 3)
        self.assertEqual(result.source.model_dump(), self.shot["source"])
        self.shot["source"]["timeBase"]["denominator"] = 0
        with self.assertRaises(ValidationError):
            ShotRequest(**self.shot)

    def test_precise_time(self):
        def ticks(start, end, n, d):
            self.shot["source"] = {
                "unit": "tick",
                "start": start,
                "endExclusive": end,
                "timeBase": {"numerator": n, "denominator": d},
            }
            result = validate_shot(ShotRequest(**self.shot))
            self.assertEqual(result.source.model_dump(), self.shot["source"])
            return result.source

        self.assertEqual(ticks(0, 30, 1000, 30000).seconds(), ticks(0, 1000, 1, 1000).seconds())
        span = ticks(20, 100, 1, 1000)

        def durations(bounds):
            return [
                span.overlap(Fraction(a, 1000), Fraction(b, 1000)) * 1000
                for a, b in zip(bounds[:-1], bounds[1:], strict=True)
            ]

        self.assertEqual(durations([0, 40, 80, 120, 160]), [20, 40, 20, 0])
        self.assertEqual(durations([0, 20, 65, 100, 160]), [0, 45, 35, 0])
        adjacent = ticks(100, 120, 1, 1000)
        self.assertEqual(
            span.overlap(Fraction(2, 25), Fraction(3, 25))
            + adjacent.overlap(Fraction(2, 25), Fraction(3, 25)),
            Fraction(1, 25),
        )

    def test_static_angles(self):
        for field in ("yaw", "roll"):
            for value in (-180, 179.99):
                self.shot["camera"][field] = value
                ShotRequest(**self.shot)
            for value in (-180.1, 180, 1e308):
                self.shot["camera"][field] = value
                with self.assertRaises(ValidationError):
                    ShotRequest(**self.shot)
                self.assertFalse(schema("ShotRequest").is_valid(self.shot))
            self.shot["camera"][field] = 0

    def test_invalid(self):
        for field, value in [
            ("source", [0, 30]),
            ("source", {"unit": "tick", "start": 1, "endExclusive": 2}),
            ("contractVersion", "2"),
            ("assetId", " "),
            ("unexpected", True),
            ("camera", {**self.shot["camera"], "hfov": 180}),
        ]:
            with self.subTest(field=field), self.assertRaises(ValidationError):
                ShotRequest.model_validate({**self.shot, field: value})
        for start, end in [(1, 1), (3, 2), (-1, 2), (True, 2), (0, 2**53), (0, "1")]:
            self.shot["source"].update(start=start, endExclusive=end)
            with self.subTest(start=start, end=end), self.assertRaises(ValidationError):
                ShotRequest(**self.shot)

    def test_errors(self):
        self.shot["source"]["start"] = 30
        for data in [b"{", json.dumps(self.shot).encode()]:
            run = cli("validate-shot", "-", stdin=data)
            self.assertEqual((run.returncode, run.stdout), (2, b""))
            error = json.loads(run.stderr)
            schema("ErrorResult").validate(error)
            self.assertEqual(error["code"], "invalid_request")

    def test_usage(self):
        for args in [[], ["probe"], ["unknown"]]:
            run = cli(*args)
            self.assertEqual((run.returncode, run.stdout), (2, b""))
            error = json.loads(run.stderr)
            schema("ErrorResult").validate(error)
            self.assertEqual(error["code"], "invalid_usage")
        self.assertEqual(cli("probe", "--help").returncode, 0)

    def test_bytes(self):
        raw = json.dumps(self.shot).encode()
        limit = raw.ljust(1024 * 1024)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "request.json"
            for data, expected in [
                (limit, 0),
                (limit + b" ", 2),
                (raw.replace(b"look", b"\xff"), 2),
            ]:
                path.write_bytes(data)
                for run in [cli("validate-shot", path), cli("validate-shot", "-", stdin=data)]:
                    self.assertEqual(run.returncode, expected, run.stderr)
                    if expected:
                        self.assertEqual(json.loads(run.stderr)["code"], "invalid_request")

    def test_probe_failure_origin(self):
        with patch("flat360.media.shutil.which", return_value=None):
            with self.assertRaises(MissingToolError):
                probe(Path(__file__))
        with patch("flat360.media.shutil.which", return_value="ffprobe") as lookup:
            with patch(
                "flat360.media.subprocess.run", side_effect=subprocess.TimeoutExpired("ffprobe", 30)
            ):
                with self.assertRaises(ProbeError):
                    probe(Path(__file__))
                lookup.assert_called_once()

    def test_exit_codes(self):
        for cause, code, status in [
            (MissingToolError("missing"), "missing_tool", 2),
            (ProbeError("timeout"), "probe_failed", 2),
            (RuntimeError("unexpected"), "internal_error", 1),
        ]:
            with (
                patch("flat360.cli.execute", side_effect=cause),
                redirect_stderr(io.StringIO()) as err,
            ):
                self.assertEqual(main(), status)
                error = json.loads(err.getvalue())
                schema("ErrorResult").validate(error)
                self.assertEqual(error["code"], code)

    def test_doctor(self):
        report = json.loads(cli("doctor").stdout)
        self.assertEqual(report["tools"]["ffprobe"]["status"], "available")

    def test_probe(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / (
                "synthetic ERP.mkv" if sys.platform == "win32" else "CAM:12:30 ERP.mkv"
            )
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "testsrc2=size=320x160:rate=30",
                    "-f",
                    "lavfi",
                    "-i",
                    "sine=frequency=440",
                    "-t",
                    "1",
                    "-metadata",
                    "comment=untrusted-test",
                    "-c:v",
                    "ffv1",
                    "-c:a",
                    "pcm_s16le",
                    str(path),
                ],
                check=True,
                timeout=20,
            )
            run = cli("probe", path)
            self.assertEqual(run.returncode, 0, run.stderr)
            video, audio = json.loads(run.stdout)["streams"]
            self.assertEqual((video["width"], video["height"]), (320, 160))
            self.assertEqual(audio["codec_type"], "audio")
            self.assertIn(b"untrusted-test", run.stdout)
            summary = cli("probe", "--summary", path)
            self.assertNotIn(b"untrusted-test", summary.stdout)
            self.assertEqual(json.loads(summary.stdout)["streams"][0]["width"], 320)
            path.unlink()
            self.assertEqual(json.loads(cli("probe", path).stderr)["code"], "io_error")
