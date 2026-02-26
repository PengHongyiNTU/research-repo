"""CLI entrypoint for research-repo."""

from __future__ import annotations

import os
from pathlib import Path
import sys

import fire

from .app import InitOptions, get_templates, init_repo
from .errors import ResearchRepoError


def _prompt_text(label: str, default: str) -> str:
    if not sys.stdin.isatty():
        return default

    value = input(f"{label} [{default}]: ").strip()
    return value or default


def _coerce_bool(value: object, *, default: bool, label: str) -> bool:
    if value is None:
        if not sys.stdin.isatty():
            return default

        suffix = "Y/n" if default else "y/N"
        raw = input(f"{label}? [{suffix}]: ").strip().lower()
        if not raw:
            return default
        if raw in {"y", "yes", "true", "1"}:
            return True
        if raw in {"n", "no", "false", "0"}:
            return False
        return default

    if isinstance(value, bool):
        return value

    normalized = str(value).strip().lower()
    if normalized in {"1", "true", "yes", "y"}:
        return True
    if normalized in {"0", "false", "no", "n"}:
        return False
    raise ValueError(f"Invalid boolean value '{value}'")


class ResearchRepoCLI:
    """Commands for creating and inspecting research templates."""

    def list_templates(self) -> None:
        templates = get_templates()
        for template in templates:
            default_marker = " (default)" if template.default else ""
            print(f"{template.id}{default_marker}: {template.description}")

    def init(
        self,
        target_path: str,
        template: str = "research",
        template_source: str | None = None,
        force: bool = False,
        dry_run: bool = False,
        project_name: str | None = None,
        python_version: str | None = None,
        author_name: str | None = None,
        include_notebooks: bool | str | None = None,
        include_vibe_docs: bool | str | None = None,
    ) -> None:
        project = project_name or Path(target_path).name
        py_version = python_version or _prompt_text("Python version", "3.12")
        author = author_name or _prompt_text("Author", os.getenv("USER", ""))
        notebooks_enabled = _coerce_bool(
            include_notebooks, default=True, label="Include notebooks"
        )
        vibe_docs_enabled = _coerce_bool(
            include_vibe_docs, default=True, label="Include vibe docs"
        )

        options = InitOptions(
            target_path=Path(target_path),
            template_id=template,
            template_source=template_source,
            force=force,
            dry_run=dry_run,
            project_name=project,
            python_version=py_version,
            author_name=author,
            include_notebooks=notebooks_enabled,
            include_vibe_docs=vibe_docs_enabled,
        )

        try:
            result = init_repo(options)
        except ResearchRepoError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            raise SystemExit(1) from exc
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            raise SystemExit(1) from exc

        print(f"Initialized {result.project_name} at {result.target_path}")
        print("Next steps:")
        for idx, step in enumerate(result.next_steps, start=1):
            print(f"  {idx}. {step}")


def main() -> None:
    fire.Fire(ResearchRepoCLI)


if __name__ == "__main__":
    main()

