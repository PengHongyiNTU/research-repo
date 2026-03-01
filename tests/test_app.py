from __future__ import annotations

import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from research_repo.app import (
    InitOptions,
    get_code_layout_catalog,
    get_docs_template_catalog,
    get_workspace_presets,
    init_repo,
)


class InitRepoTests(unittest.TestCase):
    def test_list_workspace_presets_contains_expected_items(self) -> None:
        preset_ids = [preset.id for preset in get_workspace_presets()]
        self.assertIn("research", preset_ids)
        self.assertIn("prototype", preset_ids)

    def test_list_code_layouts_contains_expected_items(self) -> None:
        layout_ids = [layout.id for layout in get_code_layout_catalog()]
        self.assertIn("package", layout_ids)
        self.assertIn("script", layout_ids)

    def test_list_docs_templates_contains_expected_items(self) -> None:
        template_ids = [template.id for template in get_docs_template_catalog()]
        self.assertIn("standard", template_ids)
        self.assertIn("none", template_ids)
        self.assertIn("vibe", template_ids)

    def test_research_package_standard_combination(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "research-package"
            result = init_repo(
                InitOptions(
                    target_path=target,
                    workspace_preset_id="research",
                    code_layout_id="package",
                    docs_template_id="standard",
                    project_name="research-package",
                    python_version="3.12",
                    build_backend="hatchling",
                )
            )

            self.assertTrue((target / "src" / "research_package" / "__init__.py").exists())
            self.assertTrue((target / "tests" / "test_smoke.py").exists())
            self.assertTrue((target / "data").exists())
            self.assertTrue((target / "scripts").exists())
            self.assertTrue((target / "configs" / "config.yaml").exists())
            self.assertTrue((target / "artifacts" / "figures").exists())
            self.assertTrue((target / "experiments").exists())
            self.assertTrue((target / "docs" / "specs").exists())
            self.assertTrue((target / "notebooks").exists())
            self.assertTrue((target / "scripts" / "run.sh").exists())
            self.assertTrue(os.access(target / "scripts" / "run.sh", os.X_OK))
            self.assertTrue((target / "data" / "README.md").exists())
            self.assertTrue((target / "experiments" / "README.md").exists())
            self.assertEqual(result.code_layout_id, "package")
            self.assertIn("uv run pytest", result.next_steps)

    def test_research_script_none_combination(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "research-script"
            result = init_repo(
                InitOptions(
                    target_path=target,
                    workspace_preset_id="research",
                    code_layout_id="script",
                    docs_template_id="none",
                    project_name="research-script",
                    python_version="3.12",
                )
            )

            self.assertTrue((target / "main.py").exists())
            self.assertTrue((target / "data").exists())
            self.assertTrue((target / "configs" / "config.yaml").exists())
            self.assertFalse((target / "src").exists())
            self.assertFalse((target / "tests").exists())
            self.assertFalse((target / "docs").exists())
            self.assertNotIn("uv run pytest", result.next_steps)
            self.assertIn("./scripts/run.sh", result.next_steps)

    def test_prototype_script_standard_combination(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "prototype-script"
            init_repo(
                InitOptions(
                    target_path=target,
                    workspace_preset_id="prototype",
                    code_layout_id="script",
                    docs_template_id="standard",
                    project_name="prototype-script",
                    python_version="3.12",
                )
            )

            self.assertTrue((target / "main.py").exists())
            self.assertTrue((target / "notebooks").exists())
            self.assertTrue((target / "scripts" / "run.sh").exists())
            self.assertTrue((target / "docs" / "prompts").exists())
            self.assertFalse((target / "data").exists())
            self.assertFalse((target / "src").exists())

    def test_prototype_script_vibe_combination_uses_vibe_docs(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "prototype-vibe"
            init_repo(
                InitOptions(
                    target_path=target,
                    workspace_preset_id="prototype",
                    code_layout_id="script",
                    docs_template_id="vibe",
                    project_name="prototype-vibe",
                    python_version="3.12",
                )
            )

            prompts_text = (target / "docs" / "prompts" / "README.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("target files", prompts_text)

    def test_prototype_package_none_combination(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "prototype-package"
            result = init_repo(
                InitOptions(
                    target_path=target,
                    workspace_preset_id="prototype",
                    code_layout_id="package",
                    docs_template_id="none",
                    project_name="prototype-package",
                    python_version="3.12",
                    build_backend="setuptools",
                )
            )

            pyproject_text = (target / "pyproject.toml").read_text(encoding="utf-8")
            self.assertTrue((target / "src" / "prototype_package" / "hello.py").exists())
            self.assertTrue((target / "tests" / "test_smoke.py").exists())
            self.assertFalse((target / "data").exists())
            self.assertFalse((target / "docs").exists())
            self.assertIn('"jupyter>=1.0.0"', pyproject_text)
            self.assertIn('"ipykernel>=6.0.0"', pyproject_text)
            self.assertIn('build-backend = "setuptools.build_meta"', pyproject_text)
            self.assertEqual(result.build_backend, "setuptools")

    def test_script_layout_puts_notebook_deps_in_default_dependencies(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "prototype-script-deps"
            init_repo(
                InitOptions(
                    target_path=target,
                    workspace_preset_id="prototype",
                    code_layout_id="script",
                    docs_template_id="none",
                    project_name="prototype-script-deps",
                    python_version="3.12",
                )
            )

            pyproject_text = (target / "pyproject.toml").read_text(encoding="utf-8")
            self.assertIn('"jupyter>=1.0.0"', pyproject_text)
            self.assertIn('"ipykernel>=6.0.0"', pyproject_text)
            self.assertNotIn("[dependency-groups]", pyproject_text)

    def test_invalid_build_backend_fails(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "invalid"
            with self.assertRaises(ValueError):
                init_repo(
                    InitOptions(
                        target_path=target,
                        workspace_preset_id="research",
                        code_layout_id="package",
                        docs_template_id="standard",
                        project_name="invalid",
                        python_version="3.12",
                        build_backend="poetry",
                    )
                )

    def test_build_backend_not_allowed_for_script_layout(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "invalid-script"
            with self.assertRaises(ValueError):
                init_repo(
                    InitOptions(
                        target_path=target,
                        workspace_preset_id="prototype",
                        code_layout_id="script",
                        docs_template_id="none",
                        project_name="invalid-script",
                        python_version="3.12",
                        build_backend="setuptools",
                    )
                )

    def test_template_source_override_uses_remote_workspace_source(self) -> None:
        calls: list[dict[str, object]] = []

        def fake_runner(
            source: str,
            destination: Path,
            data: dict,
            overwrite: bool,
            dry_run: bool,
        ) -> None:
            calls.append(
                {
                    "source": source,
                    "destination": destination,
                    "data": data,
                    "overwrite": overwrite,
                    "dry_run": dry_run,
                }
            )

        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "remote"
            init_repo(
                InitOptions(
                    target_path=target,
                    workspace_preset_id="research",
                    code_layout_id="script",
                    docs_template_id="none",
                    template_source="https://github.com/example/workspace-template.git",
                    project_name="remote",
                    python_version="3.12",
                    dry_run=True,
                ),
                copy_runner=fake_runner,
            )

        sources = [call["source"] for call in calls]
        self.assertIn("https://github.com/example/workspace-template.git", sources)
        self.assertEqual(len(calls), 3)

    def test_dry_run_does_not_create_project_directory(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "dry-run"
            init_repo(
                InitOptions(
                    target_path=target,
                    workspace_preset_id="prototype",
                    code_layout_id="script",
                    docs_template_id="none",
                    project_name="dry-run",
                    python_version="3.12",
                    dry_run=True,
                )
            )

            self.assertFalse(target.exists())

    def test_next_steps_use_full_target_path(self) -> None:
        with TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "full-path"
            result = init_repo(
                InitOptions(
                    target_path=target,
                    workspace_preset_id="prototype",
                    code_layout_id="script",
                    docs_template_id="none",
                    project_name="full-path",
                    python_version="3.12",
                    dry_run=True,
                )
            )

            self.assertEqual(result.next_steps[0], f"cd {target.resolve()}")


if __name__ == "__main__":
    unittest.main()
