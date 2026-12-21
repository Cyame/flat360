"""Run inside the synchronized uv environment."""

from subprocess import run

for command in [
    "ruff check .",
    "ruff format --check .",
    "mypy",
    "python scripts/contracts.py --check",
    "python -m unittest discover -s tests -v",
]:
    run(command.split(), check=True)
