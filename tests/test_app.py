from __future__ import annotations

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from research_repo.app import InitOptions, get_templates, init_repo


class InitRepoTests(unittest.TestCase):
    def test_list_templates_contains_research(self) -> None:
        templates = get_templates()
        template_ids = [template.id for template in templates]
        self.assertIn("research", template_ids)

    def test_init_generates_project_defaults(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "demo-project"
            result = init_repo(
                InitOptions(
                    target_path=target,
                    template_id="research",
                    project_name="demo-project",
                    python_version="3.12",
                    author_name="tester",
                    include_notebooks=True,
                    include_vibe_docs=True,
                )
            )

            self.assertTrue((target / "pyproject.toml").exists())
            self.assertTrue((target / ".python-version").exists())
            self.assertTrue((target / "src" / "demo_project" / "__init__.py").exists())
            self.assertTrue((target / "docs" / "specs").exists())
            self.assertTrue((target / "notebooks").exists())
            self.assertIn("uv sync", result.next_steps)

    def test_init_without_notebooks_removes_notebook_dir(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "demo-no-notebooks"
            init_repo(
                InitOptions(
                    target_path=target,
                    template_id="research",
                    project_name="demo-no-notebooks",
                    python_version="3.12",
                    author_name="tester",
                    include_notebooks=False,
                    include_vibe_docs=True,
                )
            )

            self.assertFalse((target / "notebooks").exists())
            pyproject_text = (target / "pyproject.toml").read_text(encoding="utf-8")
            self.assertNotIn("jupyter", pyproject_text)
            self.assertNotIn("ipykernel", pyproject_text)

    def test_template_source_override_uses_remote_source(self) -> None:
        captured: dict[str, object] = {}

        def fake_runner(
            source: str,
            destination: Path,
            data: dict,
            overwrite: bool,
            dry_run: bool,
        ) -> None:
            captured["source"] = source
            captured["destination"] = destination
            captured["data"] = data
            captured["overwrite"] = overwrite
            captured["dry_run"] = dry_run

        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "remote"
            init_repo(
                InitOptions(
                    target_path=target,
                    template_id="research",
                    template_source="https://github.com/example/research-template.git",
                    project_name="remote",
                    python_version="3.12",
                    author_name="tester",
                    include_notebooks=True,
                    include_vibe_docs=True,
                    dry_run=True,
                ),
                copy_runner=fake_runner,
            )

        self.assertEqual(
            captured.get("source"),
            "https://github.com/example/research-template.git",
        )

    def test_init_without_vibe_docs_removes_docs_tree(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "demo-no-vibe"
            init_repo(
                InitOptions(
                    target_path=target,
                    template_id="research",
                    project_name="demo-no-vibe",
                    python_version="3.12",
                    author_name="tester",
                    include_notebooks=True,
                    include_vibe_docs=False,
                )
            )

            self.assertFalse((target / "docs").exists())

    def test_dry_run_does_not_create_project_directory(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "dry-run"
            init_repo(
                InitOptions(
                    target_path=target,
                    template_id="research",
                    project_name="dry-run",
                    python_version="3.12",
                    author_name="tester",
                    include_notebooks=True,
                    include_vibe_docs=True,
                    dry_run=True,
                )
            )

            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
