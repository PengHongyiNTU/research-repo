"""Catalogs for scaffold components."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from research_repo.errors import InvalidTemplateError


@dataclass(frozen=True)
class ComponentInfo:
    id: str
    description: str
    local_path: Path | None
    version: str | None = None
    default: bool = False


def _templates_root() -> Path:
    return Path(__file__).resolve().parent


def _workspace_presets() -> dict[str, ComponentInfo]:
    root = _templates_root()
    research = ComponentInfo(
        id="research",
        description="Research workspace with data, configs, artifacts, experiments, scripts, and notebooks.",
        local_path=root / "workspace_research",
        version="v0.2",
        default=True,
    )
    prototype = ComponentInfo(
        id="prototype",
        description="Minimal workspace with notebooks and no extra research folders.",
        local_path=None,
        version="v0.2",
        default=False,
    )
    return {research.id: research, prototype.id: prototype}


def _code_layouts() -> dict[str, ComponentInfo]:
    root = _templates_root()
    package = ComponentInfo(
        id="package",
        description="src-layout Python package with tests and build backend support.",
        local_path=root / "layout_package",
        version="v0.2",
        default=True,
    )
    script = ComponentInfo(
        id="script",
        description="Single-file Python script layout with main.py and a simple run.sh.",
        local_path=root / "layout_script",
        version="v0.2",
        default=False,
    )
    return {package.id: package, script.id: script}


def _docs_templates() -> dict[str, ComponentInfo]:
    root = _templates_root()
    none_template = ComponentInfo(
        id="none",
        description="No docs overlay.",
        local_path=None,
        version="v0.2",
        default=False,
    )
    standard = ComponentInfo(
        id="standard",
        description="Workflow docs with specs, prompts, notes, and decisions.",
        local_path=root / "docs_standard",
        version="v0.2",
        default=True,
    )
    vibe = ComponentInfo(
        id="vibe",
        description="Vibe-coding docs with prompt-first specs, notes, and decisions.",
        local_path=root / "docs_vibe",
        version="v0.2",
        default=False,
    )
    return {
        none_template.id: none_template,
        standard.id: standard,
        vibe.id: vibe,
    }


def _common_base() -> ComponentInfo:
    root = _templates_root()
    return ComponentInfo(
        id="common",
        description="Shared files for all generated projects.",
        local_path=root / "common_base",
        version="v0.2",
        default=True,
    )


def _get_component(component_id: str, catalog: dict[str, ComponentInfo], kind: str) -> ComponentInfo:
    component = catalog.get(component_id)
    if component is None:
        available = ", ".join(sorted(catalog))
        raise InvalidTemplateError(
            f"Unknown {kind} '{component_id}'. Available {kind}s: {available}"
        )
    return component


def get_common_base() -> ComponentInfo:
    return _common_base()


def list_workspace_presets() -> list[ComponentInfo]:
    return sorted(_workspace_presets().values(), key=lambda item: item.id)


def get_workspace_preset(preset_id: str) -> ComponentInfo:
    return _get_component(preset_id, _workspace_presets(), "workspace preset")


def list_code_layouts() -> list[ComponentInfo]:
    return sorted(_code_layouts().values(), key=lambda item: item.id)


def get_code_layout(layout_id: str) -> ComponentInfo:
    return _get_component(layout_id, _code_layouts(), "code layout")


def list_docs_templates() -> list[ComponentInfo]:
    return sorted(_docs_templates().values(), key=lambda item: item.id)


def get_docs_template(template_id: str) -> ComponentInfo:
    return _get_component(template_id, _docs_templates(), "docs template")


# Backward-compatible aliases while the CLI surface transitions.
TemplateInfo = ComponentInfo


def list_project_templates() -> list[ComponentInfo]:
    return list_workspace_presets()


def list_vibe_docs_templates() -> list[ComponentInfo]:
    return list_docs_templates()
