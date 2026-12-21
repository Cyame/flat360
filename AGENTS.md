# Development guide

Read SPEC.md, docs/architecture.md and docs/roadmap.md before changing behavior.
Keep this repository independent of editing tools. Never write to original media.
Use English for maintained specs, code comments, CLI output and commits.
Keep README.md and README.zh-CN.md aligned.

Run `uv sync --locked`, `uv run python scripts/check.py` and `uv build`.
Regenerate v1 schemas with `uv run python scripts/contracts.py`. Review the
wire diff and test consumers before shipping. Never silently replace a contract.
Distinguish a proposal, an implementation, an automated check and a real shoot.

Discuss product direction first. Record significant decisions in docs/adr.
After verifying each independent task, stage only your changes and make a local
Conventional Commit. Preserve existing staged work. Never push, publish or
change remotes automatically. Keep drafts and private media out of Git.
