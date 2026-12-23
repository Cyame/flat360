# 0003 · LGPL-3.0-only license and attribution

Accepted · 2026-12-23

License `flat360` under `LGPL-3.0-only` (GNU Lesser General Public License v3.0
only). External applications—including proprietary and commercial tools—may
invoke the CLI or depend on the library under LGPL-3.0 terms without
open-sourcing their own code.

Distributed modifications to `flat360` itself must remain open-sourced under
`LGPL-3.0-only` (or a compatible GPL-3.0 option as permitted by the license),
with copyright and license notices preserved.

Ship the verbatim LGPL-3.0 text in `LICENSE`, the incorporated verbatim GPL-3.0
text in `LICENSES/GPL-3.0-only.txt` (placed under `LICENSES/` so repository
license detection reports `LGPL-3.0` cleanly), and attribution
(`Copyright (c) 2026 Marlon Xu`) in `NOTICE`. Bundle all three through
`license-files` in `pyproject.toml` in every sdist and wheel, and mark
`src/flat360/*.py` with SPDX headers.

External media tools (`ffprobe`, `FFmpeg`, `OpenOSV`, and similar utilities)
remain separate processes and retain their own licenses.
