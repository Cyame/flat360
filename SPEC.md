# Spherical shot specification

## Implemented boundary · contract 1

The Python models define [request](schemas/v1/ShotRequest.schema.json),
[result](schemas/v1/ShotResult.schema.json) and [error](schemas/v1/ErrorResult.schema.json).
The command `flat360 validate-shot FILE|-` accepts one UTF-8 JSON object
of at most 1 MiB (1,048,576 bytes including whitespace), from file or stdin.
Unknown fields and unknown versions fail. Numbers crossing into JavaScript
must be finite. Integer magnitudes must fit the safe integer range.

A shot names a stable shotId and assetId and one source interval. Coordinates
start at zero. Every interval is **[start, endExclusive)**. The CLI additionally
enforces endExclusive > start, a cross-field condition outside the schema.
The result echoes shotId and source. Length is the difference in source units.

| unit | Meaning | Example |
| --- | --- | --- |
| frame | Display-order frame number | [0, 1) is one frame. [0, 30) and [30, 60) share no frames. |
| tick | Offset in a positive rational timeBase, in seconds per tick | 30 ticks at 1001/30000 last 1.001 seconds. |

## Source time

Frame zero and tick zero coincide at the first visible instant of the selected
video after applying container edits once. Preserve the original mapping,
including negative PTS. Exclude decode preroll. Offset audio by that same
origin. Never independently zero the audio track.

Select whole display frames for frame ranges. For ticks, multiply each endpoint
by the supplied seconds per tick using exact rational arithmetic. Accept and
echo unreduced bases. Compare and cache by reduced endpoints in seconds within
the same source mapping. Intersect the request with each display interval,
including partial display time at either end. Adjacent cuts may use different
portions of the same picture. Leave output frame quantization to composition.
See [ADR 0002](docs/adr/0002-source-time-and-cli.md) for examples and limits.

## Pose

The v1 camera is a single absolute rectilinear pose in degrees. Face the
normalized front at yaw 0, look right with positive yaw and up with positive
pitch. Positive roll rotates the picture clockwise as seen by the viewer.
Yaw and roll are in [-180, 180). Pitch is in [-90, 90]. Horizontal field of
view is strictly between 0 and 180.
Validation reads no asset. Media bounds, front reference, stabilization and
actual suitability require a separate media-aware step.

## CLI

Successful operations write JSON to stdout with exit 0. Help and version
write text with exit 0. Missing commands, usage and expected failures return
2. Unexpected internal failures return 1. Failures leave stdout empty and
write one JSON error to stderr, for example
`{"errorVersion":"1","origin":"flat360","code":"invalid_request","message":"Field required"}`.
Use code for branching. See the error schema for all codes. Software version,
shot contractVersion and errorVersion evolve separately.

Doctor checks paths and version invocations only. Probe returns ffprobe streams
and container metadata. Use `probe --summary FILE` for a smaller set of
technical fields without tags. Treat all returned values as untrusted data.
These diagnostic outputs are separate from the shot contract. A 2:1 aspect ratio alone cannot establish spherical projection.

## Requirements for later backends

- Preserve originals. Accept files directly, independently of a catalog. Map
  source display order through actual PTS, including VFR and nonzero origins.
  Use the next display timestamp or reliable tail duration. Fail on unknown
  bounds. Only a closed-frame adapter may map [a, b) to a through b−1.
  Never subtract a tick from a time endpoint to simulate frame selection.
- CameraTrack will use shot-local time, absolute poses, a declared front and
  stabilization reference. Default to shortest rotation. Explicit unwrapped
  paths preserve intentional turns. Resolve tracking suggestions before replay.
- Distinguish observation, preview and master. Preserve original audio by
  default and expose its time mapping. Report any change to projection, bit
  depth, color, stabilization or audio. A proxy cannot silently serve as master.
- Distinguish requested, decoded and delivered ranges. Bound concurrency,
  preroll and queued frames. Never cache a full raw stream by default.
  Key reusable artifacts by content evidence, interval, pose, output,
  calibration, stabilization, algorithms and color pipeline versions.
- A stable ID survives a move. File times, inode, volume and path are hints.
  Probe metadata assists a match. A sampled fingerprint can miss edits.
  Cross-source master reuse requires comparable full content evidence or an
  explicit decision. Do not traverse a NAS automatically.
