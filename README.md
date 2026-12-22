# flat360

[简体中文](README.zh-CN.md) · [Specification](SPEC.md) · [Architecture](docs/architecture.md) · [Roadmap](docs/roadmap.md)

Inspect a local media file and validate the framing of a spherical shot before
spending time on a render. This development build provides a Python API, a CLI
and [v1 JSON schemas](schemas/v1). Stitching, tracking, observation and rendering
are future work. No Remotion project or model account is required.

## Try it from a checkout

Install uv and Python 3.12 or later. Media inspection requires ffprobe on PATH.
Tests also use FFmpeg. The sample request needs neither a media file nor FFmpeg.

```sh
uv sync --locked
uv run flat360 doctor
uv run flat360 validate-shot examples/shot.json
uv run flat360 probe "/path/to/clip.mov"
```

The [example](examples/shot.json) turns 30° right with a 90° horizontal field of
view. The result reports a length of **30 frames** for [0, 30). It makes no
claim about the length or projection of the original. Use `-` to read a shot
from stdin. Requests are limited to 1 MiB of UTF-8. Use `probe --summary FILE`
to omit tags. Commands return JSON on stdout. Help and version print text.
Usage and expected failures return 2, internal failures 1, with JSON on stderr.

**Development v1 change.** Yaw and roll must be in [-180, 180). Errors now
carry errorVersion and origin in place of contractVersion. Update consumers
with the [revised schemas](schemas/v1). Ticks allow partial picture durations
from the first visible video frame after container edits. See [ADR 0002](docs/adr/0002-source-time-and-cli.md).

```python
from pathlib import Path
from flat360 import ShotRequest, validate_shot

shot = ShotRequest.model_validate_json(Path("examples/shot.json").read_bytes())
assert validate_shot(shot).length == 30
```

See [contributing](CONTRIBUTING.md) for checks and [distribution](packaging/README.md)
for build and installation plans. Licensed under [LGPL-3.0-only](LICENSE)
([GPL-3.0](LICENSES/GPL-3.0-only.txt), [NOTICE](NOTICE)).
Third-party tools retain their own licenses.
