# research-repo Project Spec

Status: Implemented scaffold core; prompt-driven CLI UX is the target interaction model

## 1. Summary

`research-repo` is a small orchestration CLI for bootstrapping Python research and prototype repositories.

It owns:
- user-facing CLI and prompts
- selection of workspace preset, code layout, and docs template
- rendering of the selected components into a target directory

It does not try to replace:
- `uv` for environment management
- `Copier` for template rendering

## 2. Product model

The repository scaffold is defined by three independent choices.

### 2.1 Workspace preset
Controls the non-code workspace structure.

Bundled presets:
- `research`
- `prototype`

`research` preset includes:
- `data/`
- `experiments/`
- `scripts/`
- `configs/`
- `artifacts/figures/`
- `artifacts/tables/`
- `notebooks/`

`prototype` preset includes:
- no extra research folders beyond the common base

### 2.2 Code layout
Controls how Python code is organized.

Options:
- `package`
- `script`

`package` layout includes:
- `src/<package_name>/`
- package-capable `pyproject.toml`
- tests skeleton
- `scripts/run.sh`

`script` layout includes:
- `main.py`
- minimal `pyproject.toml`
- `scripts/run.sh`
- no `src/` package assumptions

### 2.3 Docs template
Controls workflow/spec docs overlay.

Bundled options:
- `none`
- `standard`
- `vibe`

`standard` includes:
- `docs/specs/`
- `docs/prompts/`
- `docs/notes/`
- `docs/decisions/`

`vibe` includes the same folders with more prompt-first, iteration-oriented guidance.

## 3. CLI UX

### 3.1 Commands

Implemented command behavior:
- `research-repo` with no arguments launches the interactive prompt flow
- `research-repo init` runs the explicit command form
- `research-repo list-workspace-presets`
- `research-repo list-code-layouts`
- `research-repo list-docs-templates`

Compatibility aliases:
- `research-repo list-templates`
- `research-repo list-vibe-docs-templates`

### 3.2 Prompt flow for `init`

Prompt order:
1. `workspace_preset` (`research` default)
2. `code_layout` (default derived from workspace preset)
3. `docs_template` (`standard` default through yes/no + template selection)
4. `project_name`
5. `python_version` (default `3.12`)
6. `build_backend` only when `code_layout=package`
   - `hatchling` default
   - `setuptools` optional

### 3.3 Interactive prompt behavior

When `research-repo` is run with no arguments, it should:
1. render a branded welcome/header
2. prompt for missing values step by step
3. show defaults clearly so Enter accepts the recommended value
4. use arrow-key selection prompts for enumerated choices where possible
5. show a short summary before generation
5. call the same underlying app orchestration used by subcommands

If values are already provided through flags, the CLI should skip those prompts.
If the process is non-interactive and required values are missing, the CLI should fail clearly instead of trying to prompt.

### 3.4 Non-interactive flags

`init` should accept:
- `--workspace-preset`
- `--code-layout`
- `--docs-template`
- `--python-version`
- `--build-backend`
- `--template-source`
- plus compatibility aliases for older flag names

## 4. Rendering architecture

The implementation is component-based.

Render order:
1. common base component
2. workspace preset component
3. code layout component
4. docs template component

This avoids a matrix explosion of full templates and keeps fast-changing docs conventions isolated.

## 5. Implemented components

### Common base
Includes:
- `README.md`
- `.python-version`
- `.gitignore`
- `notebooks/`

### Workspace preset: `research`
Includes:
- `data/`
- `scripts/`
- `configs/config.yaml`
- `artifacts/`
- `experiments/`

### Workspace preset: `prototype`
Includes no extra folders beyond the common base.

### Code layout: `package`
Includes:
- `pyproject.toml` with backend-specific build config
- `src/<package_name>/`
- `tests/test_smoke.py`
- `scripts/run.sh`

### Code layout: `script`
Includes:
- `pyproject.toml`
- `main.py`
- `scripts/run.sh`

### Docs template: `standard`
Includes:
- `docs/specs/`
- `docs/prompts/`
- `docs/notes/`
- `docs/decisions/`

## 6. Internal architecture

Modules:
- `research_repo/cli.py`: command entrypoint and subcommand wiring
- `research_repo/app.py`: shared backend orchestration for component selection and render order
- `research_repo/templates/catalog.py`: catalogs for workspace presets, code layouts, and docs templates
- `research_repo/copier_runner.py`: thin wrapper around Copier
- `research_repo/validation.py`: option/path validation
- `research_repo/post_init_instructions.py`: next-step output based on code layout
- `research_repo/errors.py`: typed user-facing failures

Frontend architecture:
- parser/subcommands: argparse-based command frontend
- interactive UX: prompt-driven CLI flow
- command help/output: structured command docs and polished help text

Possible future change:
- improve the prompt presentation and styling further if the current terminal prompts become too limited

Design rule:
- the interactive prompt flow and explicit CLI subcommands must both call the same app-layer functions
- CLI interaction and explicit CLI commands are both frontends; `app.py` and related services are the backend

## 7. Acceptance criteria

The refactor is accepted when:
- users can independently choose workspace preset, code layout, and docs template
- `package` layouts generate `src/`-based importable projects
- `script` layouts generate `main.py`-based projects without package assumptions
- `research` preset includes the research workspace folders regardless of code layout
- `prototype` preset stays minimal regardless of code layout
- docs templates can be listed and omitted independently
- CLI listing commands clearly show available options and defaults

## 8. Testing strategy

Covered combinations:
- `research + package + standard`
- `research + script + none`
- `prototype + script + standard`
- `prototype + package + none`

Also covered:
- listing workspace presets
- listing code layouts
- listing docs templates
- package layout backend selection (`hatchling`, `setuptools`)
- post-init next-step output
- dry-run behavior
- workspace template-source override routing

Planned additional coverage:
- no-args interactive prompt routing
- prompt-default behavior
- confirmation summary rendering
- CLI help coverage for primary commands

## 9. Defaults

Defaults:
- workspace preset: `research`
- code layout: `package` for `research`, `script` for `prototype`
- docs template: `standard`
- build backend: `hatchling`
- Python version: `3.12`

## 10. Out of scope

Still out of scope:
- shared/existing env management
- global env registry
- CUDA/Torch-specific shared env handling
- CI generation
- project update/migration commands
