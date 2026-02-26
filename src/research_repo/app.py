"""Application orchestration for the research-repo CLI."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from shutil import rmtree
import re
from typing import Callable

from .copier_runner import run_template
from .post_init_instructions import build_next_steps
from .templates.catalog import TemplateInfo, get_template, list_templates
from .validation import normalize_python_version, validate_target_path, validate_template_source


@dataclass(frozen=True)
class InitOptions:
    target_path: Path
    template_id: str = "research"
    template_source: str | None = None
    force: bool = False
    dry_run: bool = False
    project_name: str = ""
    python_version: str = "3.12"
    author_name: str = ""
    include_notebooks: bool = True
    include_vibe_docs: bool = True


@dataclass(frozen=True)
class InitResult:
    target_path: Path
    project_name: str
    python_version: str
    notebooks_enabled: bool
    template_source: str
    next_steps: list[str]


def _package_name(project_name: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9_]+", "_", project_name.strip().lower())
    normalized = normalized.strip("_")
    return normalized or "research_project"


def _cleanup_optional_dirs(target_path: Path, include_notebooks: bool, include_vibe_docs: bool) -> None:
    if not include_notebooks:
        notebooks = target_path / "notebooks"
        if notebooks.exists():
            rmtree(notebooks)

    if not include_vibe_docs:
        vibe_dirs = [
            target_path / "docs" / "specs",
            target_path / "docs" / "prompts",
            target_path / "docs" / "notes",
            target_path / "docs" / "decisions",
        ]
        for vibe_dir in vibe_dirs:
            if vibe_dir.exists():
                rmtree(vibe_dir)

        docs_dir = target_path / "docs"
        if docs_dir.exists() and not any(docs_dir.iterdir()):
            docs_dir.rmdir()


def resolve_template(template_id: str, template_source: str | None) -> tuple[str, TemplateInfo | None]:
    if template_source:
        return validate_template_source(template_source), None

    template = get_template(template_id)
    return str(template.local_path), template


def get_templates() -> list[TemplateInfo]:
    return list_templates()


def init_repo(
    options: InitOptions,
    *,
    copy_runner: Callable[[str, Path, dict, bool, bool], None] | None = None,
) -> InitResult:
    runner = copy_runner or (lambda source, destination, data, overwrite, dry_run: run_template(
        source,
        destination,
        data,
        overwrite=overwrite,
        dry_run=dry_run,
    ))

    target_path = options.target_path.expanduser().resolve()
    validate_target_path(target_path, options.force)

    source, _template_info = resolve_template(options.template_id, options.template_source)
    python_version = normalize_python_version(options.python_version)
    project_name = options.project_name.strip() or target_path.name
    package_name = _package_name(project_name)

    data = {
        "project_name": project_name,
        "package_name": package_name,
        "python_version": python_version,
        "author_name": options.author_name,
        "include_notebooks": options.include_notebooks,
        "include_vibe_docs": options.include_vibe_docs,
    }

    runner(source, target_path, data, options.force, options.dry_run)

    if not options.dry_run:
        _cleanup_optional_dirs(target_path, options.include_notebooks, options.include_vibe_docs)

    next_steps = build_next_steps(
        target_path=target_path,
        project_name=project_name,
        notebooks_enabled=options.include_notebooks,
    )
    return InitResult(
        target_path=target_path,
        project_name=project_name,
        python_version=python_version,
        notebooks_enabled=options.include_notebooks,
        template_source=source,
        next_steps=next_steps,
    )
