"""CLI entrypoint for research-repo."""

from __future__ import annotations

import argparse
import importlib
from pathlib import Path
import sys
from typing import Iterable

from .app import (
    InitOptions,
    default_code_layout_for_workspace,
    get_code_layout_catalog,
    get_docs_template_catalog,
    get_workspace_presets,
    init_repo,
)
from .errors import ResearchRepoError

EXAMPLES = """Examples:
  research-repo
  research-repo init ./myproj --workspace-preset research --code-layout package
  research-repo init ./scratch --workspace-preset prototype --code-layout script --docs-template vibe
  research-repo list-workspace-presets
  research-repo list-code-layouts
  research-repo list-docs-templates
"""


class HelpFormatter(argparse.RawDescriptionHelpFormatter):
    pass


def _interactive_terminal() -> bool:
    return sys.stdin.isatty()


def _print_logo() -> None:
    try:
        pyfiglet = importlib.import_module("pyfiglet")
    except ImportError:
        print("research-repo")
        return

    figlet = pyfiglet.Figlet(font="small", width=120)
    logo = figlet.renderText("RESEARCH")
    if sys.stdout.isatty():
        print(f"\033[1;35m{logo}\033[0m")
    else:
        print(logo)


def _print_prompt_header(title: str, detail: str) -> None:
    print(f"\n{title}")
    print(f"  {detail}")


def _display_name(component_id: str, kind: str) -> str:
    names = {
        "workspace preset": {
            "research": "Research workspace",
            "prototype": "Prototype workspace",
        },
        "code layout": {
            "package": "Package layout",
            "script": "Script layout",
        },
        "docs template": {
            "standard": "Standard docs",
            "vibe": "Vibe docs",
            "none": "No docs",
        },
        "build backend": {
            "hatchling": "Hatchling",
            "setuptools": "Setuptools",
        },
    }
    return names.get(kind, {}).get(component_id, component_id)


def _prompt_text(label: str, default: str) -> str:
    if not _interactive_terminal():
        return default

    value = input(f"{label} [{default}]: ").strip()
    return value or default


def _prompt_bool(label: str, default: bool) -> bool:
    if not _interactive_terminal():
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


def _prompt_select(
    label: str,
    kind: str,
    options: list[tuple[str, str, bool]],
    default_id: str,
) -> str:
    if not _interactive_terminal():
        return default_id

    try:
        questionary = importlib.import_module("questionary")
    except ImportError:
        questionary = None

    if questionary is not None:
        display_map = {
            f"{_display_name(option_id, kind)} [{option_id}]": option_id
            for option_id, _, _ in options
        }
        default_display = next(
            display for display, option_id in display_map.items() if option_id == default_id
        )
        result = questionary.select(
            f"{label}:",
            choices=list(display_map),
            default=default_display,
            use_shortcuts=True,
            use_indicator=True,
            instruction="Use arrow keys to move, Enter to select.",
        ).ask()
        if result:
            return display_map[str(result)]

    print(f"{label}:")
    default_index = 1
    for index, (option_id, description, is_default) in enumerate(options, start=1):
        marker = " [default]" if is_default else ""
        print(f"  {index}. {_display_name(option_id, kind)}{marker}")
        print(f"     id: {option_id}")
        print(f"     {description}")
        if option_id == default_id:
            default_index = index

    valid_ids = {option_id for option_id, _, _ in options}
    while True:
        raw = input(f"Select {label.lower()} [{default_index}]: ").strip()
        if not raw:
            return default_id
        if raw.isdigit():
            selected = int(raw)
            if 1 <= selected <= len(options):
                return options[selected - 1][0]
        if raw in valid_ids:
            return raw
        print(f"Invalid selection. Choose 1-{len(options)} or one of: {', '.join(valid_ids)}.")


class ResearchRepoCLI:
    """Commands for creating and inspecting scaffold components."""

    @staticmethod
    def _validate_component_id(label: str, selected_id: str, components: list) -> None:
        valid_ids = {component.id for component in components}
        if selected_id not in valid_ids:
            available = ", ".join(sorted(valid_ids))
            raise SystemExit(f"Error: unknown {label} '{selected_id}'. Available values: {available}")

    @staticmethod
    def _print_components(components: Iterable) -> None:
        rows = list(components)
        labels = [
            f"{component.id}{' (default)' if component.default else ''}" for component in rows
        ]
        width = max((len(label) for label in labels), default=0)
        for component, label in zip(rows, labels):
            print(f"{label.ljust(width)}  {component.description}")

    @staticmethod
    def _prompt_component_choice(label: str, components: list, default_id: str) -> str:
        options = [
            (component.id, component.description, component.id == default_id)
            for component in components
        ]
        return _prompt_select(label, label.lower(), options, default_id)

    @staticmethod
    def _print_summary(
        *,
        target_path: str,
        workspace_preset: str,
        code_layout: str,
        docs_template: str,
        project_name: str,
        python_version: str,
        build_backend: str | None,
        dry_run: bool,
    ) -> None:
        print("\nScaffold summary:")
        print(f"  Target path:      {target_path}")
        print(
            f"  Workspace preset: {_display_name(workspace_preset, 'workspace preset')} ({workspace_preset})"
        )
        print(f"  Code layout:      {_display_name(code_layout, 'code layout')} ({code_layout})")
        print(
            f"  Docs template:    {_display_name(docs_template, 'docs template')} ({docs_template})"
        )
        print(f"  Project name:     {project_name}")
        print(f"  Python version:   {python_version}")
        if build_backend is not None:
            print(
                f"  Build backend:    {_display_name(build_backend, 'build backend')} ({build_backend})"
            )
        print(f"  Dry run:          {'yes' if dry_run else 'no'}")
        print("  Note:             Enter accepted the recommended default where you did not override it.")

    def list_workspace_presets(self) -> None:
        self._print_components(get_workspace_presets())

    def list_code_layouts(self) -> None:
        self._print_components(get_code_layout_catalog())

    def list_docs_templates(self) -> None:
        self._print_components(get_docs_template_catalog())

    # Backward-compatible aliases.
    def list_templates(self) -> None:
        self.list_workspace_presets()

    def list_vibe_docs_templates(self) -> None:
        self.list_docs_templates()

    def run_wizard(self) -> None:
        if not _interactive_terminal():
            raise SystemExit("Interactive prompts require a TTY. Use `research-repo init ...`.")
        _print_logo()
        print("Bootstrap a repo from workspace, code layout, and docs template components.")
        print("Press Enter to accept the recommended default.\n")
        target_path = _prompt_text("Target path", "./my-project")
        self.init(target_path=target_path)

    def init(
        self,
        target_path: str,
        workspace_preset: str | None = None,
        code_layout: str | None = None,
        docs_template: str | None = None,
        template_source: str | None = None,
        force: bool = False,
        dry_run: bool = False,
        project_name: str | None = None,
        python_version: str | None = None,
        build_backend: str | None = None,
    ) -> None:
        presets = get_workspace_presets()
        layouts = get_code_layout_catalog()
        docs_templates = get_docs_template_catalog()
        prompted = False

        selected_workspace = workspace_preset
        if selected_workspace is None:
            prompted = True
            _print_prompt_header(
                "Workspace preset",
                "Choose the overall repo structure. `research` is the recommended default.",
            )
            selected_workspace = self._prompt_component_choice(
                "Workspace preset", presets, "research"
            )
        else:
            self._validate_component_id("workspace preset", selected_workspace, presets)

        selected_layout = code_layout
        if selected_layout is None:
            prompted = True
            _print_prompt_header(
                "Code layout",
                "Choose how Python code is organized. The suggested default follows the workspace preset.",
            )
            selected_layout = self._prompt_component_choice(
                "Code layout",
                layouts,
                default_code_layout_for_workspace(selected_workspace),
            )
        else:
            self._validate_component_id("code layout", selected_layout, layouts)
        selected_docs_template = docs_template
        if selected_docs_template is None:
            prompted = True
            _print_prompt_header(
                "Docs template",
                "Choose optional workflow docs. `standard` is the safest default; `none` keeps the repo lean.",
            )
            selected_docs_template = self._prompt_component_choice(
                "Docs template", docs_templates, "standard"
            )
        else:
            self._validate_component_id("docs template", selected_docs_template, docs_templates)

        project = project_name
        if project is None:
            prompted = True
            _print_prompt_header(
                "Project name",
                "Used in generated files. The folder name is the default.",
            )
            project = _prompt_text("Project name", Path(target_path).name)

        py_version = python_version
        if py_version is None:
            prompted = True
            _print_prompt_header(
                "Python version",
                "Pin the runtime in .python-version. `3.12` is the recommended default.",
            )
            py_version = _prompt_text("Python version", "3.12")

        backend = build_backend or "hatchling"
        if selected_layout == "package":
            if build_backend is None:
                prompted = True
                _print_prompt_header(
                    "Build backend",
                    "`hatchling` is recommended for straightforward pure-Python projects.",
                )
                backend = _prompt_select(
                    "Build backend",
                    "build backend",
                    [
                        ("hatchling", "Modern default for simple pure-Python packages.", True),
                        ("setuptools", "Flexible legacy-compatible backend.", False),
                    ],
                    "hatchling",
                )
        else:
            if build_backend is not None:
                print(
                    "Error: --build-backend is only valid when --code-layout package is selected.",
                    file=sys.stderr,
                )
                raise SystemExit(1)
            backend = ""

        if prompted:
            self._print_summary(
                target_path=target_path,
                workspace_preset=selected_workspace,
                code_layout=selected_layout,
                docs_template=selected_docs_template,
                project_name=project,
                python_version=py_version,
                build_backend=backend or None,
                dry_run=dry_run,
            )
            if not _prompt_bool("Generate this scaffold", True):
                print("Cancelled.")
                return

        options = InitOptions(
            target_path=Path(target_path),
            workspace_preset_id=selected_workspace,
            code_layout_id=selected_layout,
            docs_template_id=selected_docs_template,
            template_source=template_source,
            force=force,
            dry_run=dry_run,
            project_name=project,
            python_version=py_version,
            build_backend=backend,
        )

        try:
            result = init_repo(options)
        except (ResearchRepoError, ValueError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            raise SystemExit(1) from exc

        print(f"Initialized {result.project_name} at {result.target_path}")
        print("Next steps:")
        for idx, step in enumerate(result.next_steps, start=1):
            print(f"  {idx}. {step}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="research-repo",
        description=(
            "Bootstrap research and prototype repositories from workspace, code-layout, and docs components."
        ),
        epilog=EXAMPLES,
        formatter_class=HelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser(
        "list-workspace-presets",
        help="List available workspace presets.",
        description="Show bundled workspace presets and what repo folders each one contributes.",
        epilog="Example:\n  research-repo list-workspace-presets",
        formatter_class=HelpFormatter,
    )
    subparsers.add_parser(
        "list-code-layouts",
        help="List available code layouts.",
        description="Show supported Python code layouts, including package and script modes.",
        epilog="Example:\n  research-repo list-code-layouts",
        formatter_class=HelpFormatter,
    )
    subparsers.add_parser(
        "list-docs-templates",
        help="List available docs templates.",
        description="Show workflow/docs overlays that can be applied to a generated project.",
        epilog="Example:\n  research-repo list-docs-templates",
        formatter_class=HelpFormatter,
    )
    subparsers.add_parser("list-templates", help="Compatibility alias for list-workspace-presets.")
    subparsers.add_parser(
        "list-vibe-docs-templates",
        help="Compatibility alias for list-docs-templates.",
    )
    subparsers.add_parser(
        "wizard",
        help="Launch the interactive prompt flow explicitly.",
        description="Launch the guided prompt flow for scaffold generation.",
        epilog="Example:\n  research-repo wizard",
        formatter_class=HelpFormatter,
    )

    init_parser = subparsers.add_parser(
        "init",
        help="Generate a project from scaffold components.",
        description=(
            "Generate a repository by combining a workspace preset, a code layout, and a docs template.\n"
            "If options are omitted in an interactive terminal, research-repo will prompt for them."
        ),
        epilog=(
            "Examples:\n"
            "  research-repo init ./myproj --workspace-preset research --code-layout package\n"
            "  research-repo init ./scratch --workspace-preset prototype --code-layout script --docs-template vibe\n"
            "  research-repo init ./analysis --workspace-preset research --code-layout script --docs-template none --dry-run\n"
        ),
        formatter_class=HelpFormatter,
    )
    init_parser.add_argument("target_path", help="Directory to create or populate with the generated scaffold.")
    init_parser.add_argument(
        "--workspace-preset",
        "--template",
        dest="workspace_preset",
        help="Workspace preset to apply: research or prototype.",
    )
    init_parser.add_argument(
        "--code-layout",
        help="Code layout to apply: package or script.",
    )
    init_parser.add_argument(
        "--docs-template",
        "--vibe-docs-template",
        dest="docs_template",
        help="Docs overlay to apply: standard, vibe, or none.",
    )
    init_parser.add_argument(
        "--template-source",
        "--template_source",
        dest="template_source",
        help="Optional remote override for the workspace preset component.",
    )
    init_parser.add_argument(
        "--force",
        action="store_true",
        help="Allow generation into a non-empty target directory.",
    )
    init_parser.add_argument(
        "--dry-run",
        "--dry_run",
        dest="dry_run",
        action="store_true",
        help="Resolve and simulate generation without writing files.",
    )
    init_parser.add_argument(
        "--project-name",
        "--project_name",
        dest="project_name",
        help="Override the displayed/generated project name.",
    )
    init_parser.add_argument(
        "--python-version",
        "--python_version",
        dest="python_version",
        help="Python version to pin in .python-version. Default: 3.12.",
    )
    init_parser.add_argument(
        "--build-backend",
        "--build_backend",
        dest="build_backend",
        help="Build backend for package layout: hatchling or setuptools.",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    cli = ResearchRepoCLI()
    if argv is None:
        argv = sys.argv[1:]
    if not argv:
        if not sys.stdin.isatty():
            build_parser().print_help()
            return
        cli.run_wizard()
        return

    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command in {"list-workspace-presets", "list-templates"}:
        cli.list_workspace_presets()
        return
    if args.command == "list-code-layouts":
        cli.list_code_layouts()
        return
    if args.command in {"list-docs-templates", "list-vibe-docs-templates"}:
        cli.list_docs_templates()
        return
    if args.command == "wizard":
        cli.run_wizard()
        return
    if args.command == "init":
        cli.init(
            target_path=args.target_path,
            workspace_preset=args.workspace_preset,
            code_layout=args.code_layout,
            docs_template=args.docs_template,
            template_source=args.template_source,
            force=args.force,
            dry_run=args.dry_run,
            project_name=args.project_name,
            python_version=args.python_version,
            build_backend=args.build_backend,
        )
        return

    parser.error(f"Unknown command: {args.command}")


if __name__ == "__main__":
    main()
