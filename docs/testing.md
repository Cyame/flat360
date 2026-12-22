# Verification

The check script runs Ruff, strict mypy on src, schema drift detection and
unittest. FFmpeg with lavfi, FFV1 and PCM plus ffprobe must be on PATH.
The tests generate a one-second 320×160 test pattern with a tone in a temporary
directory, then run the actual console script. Check the v1 example, adjacent
cuts, rational ticks, invalid ranges, bad JSON and missing media.

Install the wheel in a fresh environment and run the example from outside the
checkout. Inspect LICENSE, LICENSES/GPL-3.0-only.txt, NOTICE and the three schemas in the archive. For a consumer
check, point vvlog's FLAT360_BIN to the installed executable. Real acceptance
requires recorded footage, known orientation, synchronization and resource
measurements. Record device, tool versions and fallback paths with the result.

Also exercise exact tick intersections, unreduced bases, static angle limits,
usage errors, invalid UTF-8, both request size boundaries, probe failures,
tag omission and POSIX paths with colons. For media acceptance compare an
edit-list clip with a negative or nonzero first PTS against its expected
display order and signed audio offset. Verify a subframe cut before and
after output quantization. The fraction tests alone cannot verify a decoder.
