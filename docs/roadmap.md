# Roadmap and acceptance

| Stage | Exit condition |
| --- | --- |
| Bootstrap | Build sdist and wheel, test synthetic probe, v1 pose and range validation, and a real CLI consumer. |
| ERP software baseline | Probe projection and color, sample directions, render a reproducible moving shot with mapped audio, compare first and last frames including VFR and seam crossings. |
| DJI OSV | Compare interval ERP and bounded memory on the same real footage. Verify stabilization, sound, latency and resource ceilings. |
| Distribution | Exercise setup, channel ownership, upgrades, rollback guidance and uninstall on each target before release. |

Initial hardware targets are macOS Apple Silicon (CPU, Metal, optional MPS,
VideoToolbox) and Windows x86-64 (Intel CPU, NVIDIA CUDA, NVDEC and NVENC).
Verify compute and codecs separately. Neither matrix is certified by synthetic
tests. Linux, INSV, APMP, GoPro .360 and rotating spatial audio are deferred.

## OpenOSV v0.6.5 verification checklist (pending)

**Frame mapping.** In this version, [render indices](https://github.com/Kemerd/OpenOSV/blob/v0.6.5/tools/osvtool/CmdRender.cpp#L26-L30)
for `render --frame` and `render --range` follow the nominal presentation
timeline. The renderer [holds the previous image](https://github.com/Kemerd/OpenOSV/blob/v0.6.5/tools/osvtool/CmdRender.cpp#L1699-L1754)
through camera dropouts. `extract --frame` counts recorded samples. Convert
`[a, b)` to inclusive `a-(b-1)` only after mapping both boundaries to render
frame indices.

- [ ] Log source PTS, recorded sample number and render index side by side.
  Compare joined renders of `[a, b)` and `[b, c)` with one render of `[a, c)`.
  Check frame count, image sequence and audio sync at the cut and end.
- [ ] Repeat with a cut inside a camera dropout. Identify each held image
  and the first resumed sample. Check for unintended gaps, repeats or drift.

**Apple Silicon.** The [release assets](https://github.com/Kemerd/OpenOSV/releases/expanded_assets/v0.6.5)
lack a macOS arm64 binary. The [CI run](https://github.com/Kemerd/OpenOSV/actions/runs/44448393720)
was canceled because the runner was unsupported. The [Mac build guide](https://github.com/Kemerd/OpenOSV/blob/v0.6.5/docs/BUILDING_MAC.md)
documents arm64 support. Real OSV playback and rendering remain unverified.

- [ ] In an isolated native arm64 build, record the tool version and probe
  a short real OSV clip. Render the same frame at yaw 0° and 90° to separate
  stills (`yaw-0.png` and `yaw-90.png`). Check scene direction, stitching seams
  and horizon before introducing a video encoder.
