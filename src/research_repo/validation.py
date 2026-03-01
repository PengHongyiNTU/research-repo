"""Validation helpers for CLI inputs and execution options."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlparse
import re

from .errors import TargetPathError, TemplateSourceError

PYTHON_VERSION_RE = re.compile(r"^\d+\.\d+(?:\.\d+)?$")
SUPPORTED_BUILD_BACKENDS = {"hatchling", "setuptools"}


def normalize_python_version(value: object) -> str:
    candidate = str(value).strip()
    if not PYTHON_VERSION_RE.match(candidate):
        raise ValueError(
            f"Invalid python version '{value}'. Expected format like 3.12 or 3.12.1."
        )
    return candidate


def validate_target_path(target_path: Path, force: bool) -> None:
    if target_path.exists() and not target_path.is_dir():
        raise TargetPathError(f"Target path exists and is not a directory: {target_path}")

    if target_path.exists() and any(target_path.iterdir()) and not force:
        raise TargetPathError(
            f"Target directory is not empty: {target_path}. Pass --force to continue."
        )


def validate_template_source(source: str) -> str:
    candidate = source.strip()
    if not candidate:
        raise TemplateSourceError("Template source cannot be empty.")

    if candidate.startswith("git@"):
        return candidate

    parsed = urlparse(candidate)
    if parsed.scheme in {"https", "ssh", "git", "file"}:
        return candidate

    raise TemplateSourceError(
        "Template source must be a Git URL (https://, ssh://, git://, file://) or git@..."
    )


def normalize_build_backend(value: object) -> str:
    candidate = str(value).strip().lower()
    if candidate not in SUPPORTED_BUILD_BACKENDS:
        allowed = ", ".join(sorted(SUPPORTED_BUILD_BACKENDS))
        raise ValueError(f"Invalid build backend '{value}'. Expected one of: {allowed}.")
    return candidate
