# Research Repo

`research-repo` is a lightweight CLI for bootstrapping research and prototype repositories from reusable scaffold components.

It provides a small product-layer on top of `Copier` and `uv`: choose a workspace preset, choose a code layout, optionally add a docs overlay, and generate a usable repo quickly.

## Scaffold model

The generated repo is defined by three independent choices:
- workspace preset: `research` or `prototype`
- code layout: `package` or `script`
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

## Implementation status

- command frontend: argparse-based subcommands with improved help text
- interactive frontend: prompt-driven CLI flow on `research-repo` with defaults, arrow-key selection for enumerated choices, and confirmation before generation
- rendering layer: `Copier`
- environment workflow: standard project-local `uv`
- prompt implementation: `questionary` for arrow-key selection and `pyfiglet` for the startup logo

## Specification

Implementation-level scope and architecture are tracked in [docs/PROJECT_SPEC.md](docs/PROJECT_SPEC.md).
