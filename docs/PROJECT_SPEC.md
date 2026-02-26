# research-repo Project Spec (v0.1)

Status: Approved for implementation

## 1. Problem and goals

`research-repo` provides a fast, consistent way to bootstrap Python research repos with conventions that support modern spec-driven and vibe-coding workflows.

Goals:
- generate a working research project skeleton from a single CLI command
- prompt for key project choices (python version, notebooks, vibe docs)
- keep defaults reproducible and low-friction
- expose a minimal, stable CLI surface in v0.1

Non-goals (v0.1):
- project lifecycle commands (`update`, `sync`, migrations)
- automatic environment bootstrap with side effects
- advanced plugin ecosystems

## 2. Scope

In scope:
- `list-templates`
- `init`
- bundled template `research`
- optional template source override via Git URL
- post-init next-step instructions (printed, not executed)

Out of scope:
- update existing generated projects
- remote template trust/sandbox policy beyond Copier defaults
- strict typing/CI scaffolding presets

## 3. User experience

### Commands

- `research-repo list-templates`
- `research-repo init <target_path> [--template research] [--template-source <git_url>] [--force] [--dry-run]`

### Behavior

- `list-templates` prints bundled template ids and descriptions.
- `init` validates target path + options, renders template, prints next steps.
- defaults are interactive in TTY; in non-interactive runs defaults are auto-selected.

### Exit behavior

- success returns exit code `0`
- validation/generation failures return exit code `1` with actionable error text

## 4. Template prompts

Core prompts:
- `project_name`
- `package_name` (derived default)
- `python_version` (default `3.12`)
- `author_name`
- `include_notebooks` (default `true`)
- `include_vibe_docs` (default `true`)

## 5. Generated project layout

Default scaffold:
- `src/<package_name>/__init__.py`
- `tests/test_smoke.py`
- `README.md`
- `.python-version`
- `.gitignore`
- `pyproject.toml`

Conditional/optional areas:
- `notebooks/` (removed when notebooks disabled)
- `docs/specs/`
- `docs/prompts/`
- `docs/notes/`
- `docs/decisions/`
  - docs tree is removed when vibe docs are disabled

## 6. Generated pyproject baseline

Generated `pyproject.toml` includes:
- project metadata
- `requires-python` pinned from prompt
- dev dependency group baseline:
  - always: `pytest`, `ruff`
  - optional: `jupyter`, `ipykernel` (when notebooks enabled)
- minimal tool settings:
  - pytest `testpaths`
  - ruff line length and target version

## 7. Architecture

Modules:
- `research_repo/cli.py`: Fire-based command interface + prompting
- `research_repo/app.py`: use-case orchestration
- `research_repo/templates/catalog.py`: template metadata and lookup
- `research_repo/validation.py`: option/path/source validation
- `research_repo/copier_runner.py`: Copier adapter
- `research_repo/post_init_instructions.py`: deterministic next-step commands
- `research_repo/errors.py`: typed user-facing errors

Control flow for `init`:
1. Parse CLI args/prompts into `InitOptions`
2. Validate target path and options
3. Resolve template source (bundled or Git override)
4. Render via Copier
5. Apply optional directory cleanup for disabled features
6. Print deterministic next-step commands

## 8. Error model

Typed domain errors:
- `InvalidTemplateError`
- `TargetPathError`
- `TemplateSourceError`
- `CopierExecutionError`

CLI maps these to user-readable output and exit code `1`.

## 9. Testing strategy

Unit/integration coverage targets:
- template catalog includes default `research`
- `init` default generation creates expected files/folders
- notebooks disabled removes `notebooks/` and notebook deps from `pyproject.toml`
- template-source override uses provided Git source
- dry-run does not create project directory
- CLI `list-templates` prints expected default template label

## 10. Acceptance criteria

v0.1 is accepted when:
- users can run `research-repo init myproj` and get a valid scaffold
- generated structure reflects notebook/vibe toggles
- pyproject baseline is reproducible and aligned with prompts
- failure modes are deterministic and actionable
- tests cover the core flow and pass locally

## 11. Assumptions and defaults

- Fire is retained for CLI parsing in v0.1
- Copier is the rendering backend
- bundled template id `research` is the default
- init does not auto-run `uv sync` or kernel registration; it prints next steps
- lifecycle/update workflows are deferred to future versions

## 12. Future work (v0.2+)

- `doctor` command for local environment checks
- update/regenerate command for existing projects
- optional strict lint/type/CI presets
- safer policy for remote template execution
