import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from pydantic import ValidationError

from flat360 import ShotRequest, validate_shot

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

    def test_doctor(self):
        report = json.loads(cli("doctor").stdout)
        self.assertEqual(report["tools"]["ffprobe"]["status"], "available")

    def test_probe(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "synthetic ERP.mkv"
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
            path.unlink()
            self.assertEqual(json.loads(cli("probe", path).stderr)["code"], "io_error")
