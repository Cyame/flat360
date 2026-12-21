# Spherical shot specification

## Implemented boundary · contract 1

The Python models define [request](schemas/v1/ShotRequest.schema.json),
[result](schemas/v1/ShotResult.schema.json) and [error](schemas/v1/ErrorResult.schema.json).
The command `flat360 validate-shot FILE|-` accepts one UTF-8 JSON object.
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

The v1 camera is a single absolute rectilinear pose in degrees. Face the
normalized front at yaw 0, look right with positive yaw and up with positive
pitch. Positive roll rotates the picture clockwise as seen by the viewer.
Pitch is in [-90, 90]. Horizontal field of view is strictly between 0 and 180.
Validation reads no asset. Media bounds, front reference, stabilization and
actual suitability require a separate media-aware step.

Doctor checks paths and version invocations only. Probe returns ffprobe streams
and container metadata. These diagnostic outputs are separate from the shot
contract. A 2:1 aspect ratio alone cannot establish spherical projection.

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
