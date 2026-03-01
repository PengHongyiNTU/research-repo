"""Generate deterministic post-init next-step instructions."""

from __future__ import annotations

from pathlib import Path


def build_next_steps(
    target_path: Path,
    project_name: str,
    notebooks_enabled: bool,
    code_layout_id: str,
) -> list[str]:
    steps = [
        f"cd {target_path}",
        "uv sync",
    ]
    if notebooks_enabled:
        steps.append(
            f"uv run python -m ipykernel install --user --name {project_name.replace(' ', '-').lower()}"
        )
    steps.append("./scripts/run.sh")
    if code_layout_id == "package":
        steps.append("uv run pytest")
    return steps
