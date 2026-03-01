from __future__ import annotations

from io import StringIO
from pathlib import Path
import contextlib
import sys
from unittest import mock
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import research_repo.cli as cli_module
from research_repo.cli import ResearchRepoCLI, build_parser, main


class CLITests(unittest.TestCase):
    def test_prompt_select_uses_questionary_when_available(self) -> None:
        class FakePrompt:
            def ask(self) -> str:
                return "Prototype workspace [prototype]"

        class FakeQuestionary:
            @staticmethod
            def select(*_args, **_kwargs) -> FakePrompt:
                return FakePrompt()

        with mock.patch("sys.stdin.isatty", return_value=True):
            with mock.patch("research_repo.cli.importlib.import_module", return_value=FakeQuestionary()):
                result = cli_module._prompt_select(
                    "Workspace preset",
                    "workspace preset",
                    [
                        ("research", "Research workspace", True),
                        ("prototype", "Prototype workspace", False),
                    ],
                    "research",
                )

        self.assertEqual(result, "prototype")

    def test_list_workspace_presets_prints_expected_items(self) -> None:
        cli = ResearchRepoCLI()
        buffer = StringIO()
        with contextlib.redirect_stdout(buffer):
            cli.list_workspace_presets()

        output = buffer.getvalue()
        self.assertIn("research (default)", output)
        self.assertIn("prototype", output)

    def test_list_code_layouts_prints_expected_items(self) -> None:
        cli = ResearchRepoCLI()
        buffer = StringIO()
        with contextlib.redirect_stdout(buffer):
            cli.list_code_layouts()

        output = buffer.getvalue()
        self.assertIn("package (default)", output)
        self.assertIn("script", output)

    def test_list_docs_templates_prints_expected_items(self) -> None:
        cli = ResearchRepoCLI()
        buffer = StringIO()
        with contextlib.redirect_stdout(buffer):
            cli.list_docs_templates()

        output = buffer.getvalue()
        self.assertIn("standard (default)", output)
        self.assertIn("none", output)
        self.assertIn("vibe", output)

    def test_main_without_args_launches_wizard(self) -> None:
        with mock.patch("sys.stdin.isatty", return_value=True):
            with mock.patch.object(ResearchRepoCLI, "run_wizard") as run_wizard:
                main([])

        run_wizard.assert_called_once_with()

    def test_run_wizard_prints_logo_and_bootstrap_text(self) -> None:
        cli = ResearchRepoCLI()
        buffer = StringIO()
        with mock.patch("sys.stdin.isatty", return_value=True):
            with mock.patch("research_repo.cli._print_logo") as print_logo:
                with mock.patch("research_repo.cli._prompt_text", return_value="./demo"):
                    with mock.patch.object(cli, "init") as init_mock:
                        with contextlib.redirect_stdout(buffer):
                            cli.run_wizard()

        print_logo.assert_called_once_with()
        init_mock.assert_called_once_with(target_path="./demo")
        self.assertIn("Bootstrap a repo", buffer.getvalue())

    def test_init_prompted_flow_can_cancel_before_generation(self) -> None:
        cli = ResearchRepoCLI()
        buffer = StringIO()
        with mock.patch("sys.stdin.isatty", return_value=True):
            with mock.patch.object(cli, "_prompt_component_choice", side_effect=["research", "package", "standard"]):
                with mock.patch("research_repo.cli._prompt_text", side_effect=["demo", "3.12"]):
                    with mock.patch("research_repo.cli._prompt_select", return_value="hatchling"):
                        with mock.patch("research_repo.cli._prompt_bool", return_value=False):
                            with contextlib.redirect_stdout(buffer):
                                cli.init(target_path="./demo")

        output = buffer.getvalue()
        self.assertIn("Scaffold summary:", output)
        self.assertIn("recommended default", output)
        self.assertIn("Cancelled.", output)

    def test_init_help_includes_examples_and_option_explanations(self) -> None:
        parser = build_parser()
        with self.assertRaises(SystemExit):
            with contextlib.redirect_stdout(StringIO()) as stdout:
                parser.parse_args(["init", "--help"])

        help_text = stdout.getvalue()
        self.assertIn("Generate a repository by combining a workspace preset", help_text)
        self.assertIn("research-repo init ./myproj", help_text)
        self.assertIn("--workspace-preset", help_text)


if __name__ == "__main__":
    unittest.main()
