# DECISIONS

Date: 2026-02-26
Status: Active

## 1) CLI surface is intentionally minimal in v0.1
- Decision: expose only `list-templates` and `init`.
- Rationale: keep behavior stable and implementation focused on bootstrap reliability.
- Consequence: lifecycle commands (`doctor`, `update`, migrations) are deferred.

## 2) Copier is the rendering engine
- Decision: use Copier via a thin adapter (`copier_runner.py`).
- Rationale: leverage mature template rendering while keeping app-level policies in `research-repo`.
- Consequence: template behavior follows Copier semantics; errors are wrapped into domain exceptions.

## 3) Template source policy: bundled first, remote override optional
- Decision: default to bundled `research` template; allow `--template_source` for Git URLs.
- Rationale: local reliability by default with flexibility for advanced usage.
- Consequence: remote template trust/safety policy is intentionally minimal in v0.1.

## 4) Interactive defaults with non-interactive fallbacks
- Decision: prompt for key values in TTY; use defaults in non-interactive runs.
- Defaults: Python `3.12`, notebooks enabled, vibe docs enabled.
- Rationale: works for both interactive and automation workflows.

## 5) Project scaffold conventions are opinionated
- Decision: generate a baseline research layout (`src/`, `tests/`, optional `notebooks/`, vibe docs folders).
- Rationale: reduce repetitive setup and standardize collaboration structure.
- Consequence: generated repos start with conventions that teams can later customize.

## 6) Post-init behavior is non-side-effecting
- Decision: `init` prints next steps (`uv sync`, kernel registration command, `uv run pytest`) but does not execute them.
- Rationale: avoid hidden environment mutations and improve predictability.
- Consequence: users must run setup commands explicitly.

## 7) Optional features are handled via cleanup after render
- Decision: render from one template, then remove optional directories when disabled.
- Rationale: simpler template maintenance and explicit feature toggles.
- Consequence: post-render cleanup logic exists in app layer (`_cleanup_optional_dirs`).

## 8) Generated `pyproject.toml` uses a practical baseline
- Decision: include dev tooling baseline (`pytest`, `ruff`) and conditional notebook deps (`jupyter`, `ipykernel`).
- Rationale: new projects should be testable/lintable immediately with minimal bloat.
- Consequence: strict typing/docs/CI presets are not included by default.

## 9) Error model is domain-typed and CLI-mapped
- Decision: validation and runtime failures use typed exceptions (`InvalidTemplateError`, `TargetPathError`, `TemplateSourceError`, `CopierExecutionError`) mapped to exit code `1`.
- Rationale: deterministic user-facing failures.
- Consequence: CLI output remains concise and actionable.

## 10) Test strategy is stdlib-first for now
- Decision: use `unittest`-based tests to validate app and CLI behaviors.
- Rationale: no extra test dependency required in this repo phase.
- Consequence: can migrate to `pytest` test runner style later if desired.
