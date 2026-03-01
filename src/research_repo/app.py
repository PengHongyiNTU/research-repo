"""Application orchestration for the research-repo CLI."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Callable

from .copier_runner import run_template
from .post_init_instructions import build_next_steps
from .templates.catalog import (
    ComponentInfo,
    get_code_layout,
    get_common_base,
    get_docs_template,
    get_workspace_preset,
    list_code_layouts,
    list_docs_templates,
    list_workspace_presets,
)
from .validation import (
    normalize_build_backend,
    normalize_python_version,
    validate_target_path,
    validate_template_source,
)


@dataclass(frozen=True)
class InitOptions:
    target_path: Path
    workspace_preset_id: str = "research"
    code_layout_id: str = ""
    docs_template_id: str = "standard"
    template_source: str | None = None
    force: bool = False
    dry_run: bool = False
    project_name: str = ""
    python_version: str = "3.12"
    build_backend: str = ""


@dataclass(frozen=True)
class InitResult:
    target_path: Path
    project_name: str
    python_version: str
    workspace_preset_id: str
    code_layout_id: str
    docs_template_id: str
    build_backend: str | None
    template_source: str | None
    next_steps: list[str]


def _package_name(project_name: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9_]+", "_", project_name.strip().lower())
    normalized = normalized.strip("_")
    return normalized or "research_project"


def default_code_layout_for_workspace(workspace_preset_id: str) -> str:
    return "package" if workspace_preset_id == "research" else "script"


def _render_component(
    component: ComponentInfo | None,
    target_path: Path,
    data: dict[str, object],
    *,
    force: bool,
    dry_run: bool,
    runner: Callable[[str, Path, dict, bool, bool], None],
) -> None:
    if component is None or component.local_path is None:
        return
    runner(str(component.local_path), target_path, data, force, dry_run)


def resolve_workspace_preset(
    workspace_preset_id: str,
    template_source: str | None,
) -> tuple[str | None, ComponentInfo | None]:
    if template_source:
        return validate_template_source(template_source), None
    preset = get_workspace_preset(workspace_preset_id)
    return str(preset.local_path) if preset.local_path else None, preset


def get_workspace_presets() -> list[ComponentInfo]:
    return list_workspace_presets()


def get_code_layout_catalog() -> list[ComponentInfo]:
    return list_code_layouts()


def get_docs_template_catalog() -> list[ComponentInfo]:
    return list_docs_templates()


def init_repo(
    options: InitOptions,
    *,
    copy_runner: Callable[[str, Path, dict, bool, bool], None] | None = None,
) -> InitResult:
    runner = copy_runner or (
        lambda source, destination, data, overwrite, dry_run: run_template(
            source,
            destination,
            data,
            overwrite=overwrite,
            dry_run=dry_run,
        )
    )

    target_path = options.target_path.expanduser().resolve()
    validate_target_path(target_path, options.force)

    workspace_preset_id = options.workspace_preset_id
    code_layout_id = options.code_layout_id or default_code_layout_for_workspace(workspace_preset_id)
    docs_template_id = options.docs_template_id or "standard"

    python_version = normalize_python_version(options.python_version)
    if code_layout_id != "package" and str(options.build_backend).strip():
        raise ValueError("--build-backend is only valid when --code-layout package is selected.")

    build_backend = (
        normalize_build_backend(options.build_backend or "hatchling")
        if code_layout_id == "package"
        else None
    )
    project_name = options.project_name.strip() or target_path.name
    package_name = _package_name(project_name)

    workspace_source, workspace_preset = resolve_workspace_preset(
        workspace_preset_id, options.template_source
    )
    code_layout = get_code_layout(code_layout_id)
    docs_template = get_docs_template(docs_template_id)
    common_base = get_common_base()

    data = {
        "project_name": project_name,
        "package_name": package_name,
        "python_version": python_version,
        "build_backend": build_backend or "",
        "workspace_preset": workspace_preset_id,
        "code_layout": code_layout_id,
        "docs_template": docs_template_id,
    }

    _render_component(
        common_base,
        target_path,
        data,
        force=options.force,
        dry_run=options.dry_run,
        runner=runner,
    )

    if workspace_source:
        runner(workspace_source, target_path, data, options.force, options.dry_run)
    else:
        _render_component(
            workspace_preset,
            target_path,
            data,
            force=options.force,
            dry_run=options.dry_run,
            runner=runner,
        )

    _render_component(
        code_layout,
        target_path,
        data,
        force=options.force,
        dry_run=options.dry_run,
        runner=runner,
    )
    _render_component(
        docs_template,
        target_path,
        {"project_name": project_name},
        force=options.force,
        dry_run=options.dry_run,
        runner=runner,
    )

    next_steps = build_next_steps(
        target_path=target_path,
        project_name=project_name,
        notebooks_enabled=True,
        code_layout_id=code_layout_id,
    )
    return InitResult(
        target_path=target_path,
        project_name=project_name,
        python_version=python_version,
        workspace_preset_id=workspace_preset_id,
        code_layout_id=code_layout_id,
        docs_template_id=docs_template_id,
        build_backend=build_backend,
        template_source=workspace_source,
        next_steps=next_steps,
    )
