# Research Repo

`research-repo` is a lightweight CLI for bootstrapping research repositories from opinionated Copier templates.

It narrows Copier to a research-focused workflow: predictable structure, minimal setup, optional notebooks, and a vibe-coding docs layout.

## Why this exists

Starting a new research repo usually means repeating the same setup:
- base Python package structure (`src/`, `tests/`)
- notebook setup and environment pinning
- docs folders for specs/prompts/notes/decisions
- baseline `pyproject.toml` for test/lint tooling

`research-repo` turns that into a single command with sane defaults.

## Install and run

```bash
uvx --from research-repo research-repo list-templates
uvx --from research-repo research-repo init myproj --template research
```

Then:

```bash
cd myproj
uv sync
uv run pytest
```

## CLI

- `research-repo list-templates`
- `research-repo init <target_path> [--template research] [--template-source <git_url>] [--force] [--dry-run]`

### `init` prompts

`init` will prompt (or use defaults) for:
- project name
- python version (default `3.12`)
- author
- include notebooks
- include vibe docs

## Specification

Implementation-level scope and architecture are tracked in [docs/PROJECT_SPEC.md](docs/PROJECT_SPEC.md).
