"""Bundled template metadata and lookup."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from research_repo.errors import InvalidTemplateError


@dataclass(frozen=True)
class TemplateInfo:
    id: str
    description: str
    local_path: Path
    version: str | None = None
    default: bool = False


def _bundled_templates() -> dict[str, TemplateInfo]:
    template_root = Path(__file__).resolve().parent
    research = TemplateInfo(
        id="research",
        description="Python research repo with tests, optional notebooks, and vibe docs structure.",
        local_path=template_root / "research",
        version="v0.1",
        default=True,
    )
    return {research.id: research}


def list_templates() -> list[TemplateInfo]:
    return sorted(_bundled_templates().values(), key=lambda template: template.id)


def get_template(template_id: str) -> TemplateInfo:
    template = _bundled_templates().get(template_id)
    if template is None:
        available = ", ".join(sorted(_bundled_templates()))
        raise InvalidTemplateError(
            f"Unknown template '{template_id}'. Available templates: {available}"
        )
    return template

