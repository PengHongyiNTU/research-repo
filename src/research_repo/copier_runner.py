"""Thin wrapper around Copier's copy API."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from copier import run_copy

from .errors import CopierExecutionError


def run_template(
    source: str,
    destination: Path,
    data: dict[str, Any],
    *,
    overwrite: bool,
    dry_run: bool,
) -> None:
    try:
        run_copy(
            src_path=source,
            dst_path=destination,
            data=data,
            overwrite=overwrite,
            pretend=dry_run,
            defaults=True,
            quiet=True,
            skip_tasks=True,
        )
    except Exception as exc:
        raise CopierExecutionError(f"Copier failed to render template: {exc}") from exc

