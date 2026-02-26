from __future__ import annotations

from io import StringIO
from pathlib import Path
import contextlib
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from research_repo.cli import ResearchRepoCLI


class CLITests(unittest.TestCase):
    def test_list_templates_prints_default_template(self) -> None:
        cli = ResearchRepoCLI()
        buffer = StringIO()
        with contextlib.redirect_stdout(buffer):
            cli.list_templates()

        output = buffer.getvalue()
        self.assertIn("research (default)", output)


if __name__ == "__main__":
    unittest.main()
