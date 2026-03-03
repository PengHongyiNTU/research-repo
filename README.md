# Research Repo

`research-repo` is a lightweight CLI for bootstrapping research and prototype repositories from reusable scaffold components.

It provides a small product-layer on top of `Copier` and `uv`: choose a workspace preset, choose a code layout, optionally add a docs overlay, and generate a usable repo quickly.

## Install

Install `uv` first if it is not already available:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Install `research-repo` from GitHub as a tool:

```bash
uv tool install git+https://github.com/PengHongyiNTU/research-repo.git
```

Run it without installing:

```bash
uvx --from git+https://github.com/PengHongyiNTU/research-repo.git research-repo
```

For local development from a checkout:

```bash
uv sync
uv run research-repo --help
```

## Scaffold model

The generated repo is defined by three independent choices:
- workspace preset: `research` or `prototype`
- code layout: `package` or `flat`
- docs template: `standard`, `vibe`, or `none`

This keeps repo structure, Python packaging, and workflow docs independent.

## CLI

Product shape:
- `research-repo` with no args launches the interactive prompt flow
- `research-repo init` remains the explicit command form
- `research-repo list-workspace-presets`
- `research-repo list-code-layouts`
- `research-repo list-docs-templates`

Compatibility aliases may be kept where useful:
- `research-repo list-templates`
- `research-repo list-vibe-docs-templates`

## Usage

Launch the interactive prompt flow:

```bash
research-repo
```

Generate a research package explicitly:

```bash
research-repo init ./myproj \
  --workspace-preset research \
  --code-layout package \
  --docs-template standard \
  --python-version 3.12 \
  --build-backend hatchling
```

Generate a minimal prototype in flat layout:

```bash
research-repo init ./scratch \
  --workspace-preset prototype \
  --code-layout flat \
  --docs-template none \
  --python-version 3.12
```

Inspect available scaffold options:

```bash
research-repo list-workspace-presets
research-repo list-code-layouts
research-repo list-docs-templates
```

## Specification

Implementation-level scope and architecture are tracked in [docs/PROJECT_SPEC.md](docs/PROJECT_SPEC.md).
