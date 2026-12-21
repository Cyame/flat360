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
