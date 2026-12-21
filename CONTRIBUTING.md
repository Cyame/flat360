# Contributing

Run `uv sync --locked` then `uv run python scripts/check.py` and `uv build`.
See [test coverage](docs/testing.md). Use `uv run ruff format .` to format.
Change the models first, regenerate with `uv run python scripts/contracts.py`
and review schemas and examples together. Version breaking changes separately.
Document behavioral decisions under docs/adr and state remaining evidence gaps.
Use English Conventional Commits and exclude private media and local paths.
