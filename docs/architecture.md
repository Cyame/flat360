# Architecture

## Current code

The CLI handles arguments, JSON streams and exit status. The public Python
entry points share the same strict Pydantic models. The media adapter runs
ffprobe against resolved local files with a timeout. It does not infer camera
support. Schemas are exported from these models and bundled in the wheel.
Consumers pin a snapshot and invoke a separately installed executable.

## Planned execution

Select capabilities per operation. An input reader, a compute backend and
codecs need separate checks. Start with a software ERP reference. Compare
OpenOSV on the same OSV segment along two paths.

| Candidate | What to measure |
| --- | --- |
| A · interval ERP file | Repeatable baseline, extra encoding loss, disk use and reuse when reframing |
| B1 · bounded in-memory frames | First-frame latency, CPU/GPU transfers, queue depth and continuity |
| Existing direct renderer | Accept only if pose, audio, time mapping and quality match |

Allow native implementations to retain GPU resources. Compare an isolated
segment with the corresponding portion of a continuous run for seam, IMU
and horizon consistency. Record cold and warm latency, elapsed time, RSS,
GPU or unified memory, I/O, temporary disk peak, actual fallback and quality.
Measure one shot before scaling concurrency. Keep the product independent of
vendor SDKs at its public boundary. Review redistribution rights separately.

For relinking, evaluate a versioned fingerprint over file size and five
512 KiB windows at floor(i × (size − 512 KiB) / 4), i = 0..4. Read files up
to 2.5 MiB in full. Persist algorithm, offsets and lengths. Perform full
verification in bounded blocks only when needed. This is a proposed strategy.
