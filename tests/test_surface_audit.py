from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path

from path_helpers import PYTHON


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
AUDIT_SCRIPT = PLUGIN_ROOT / "scripts" / "audit_surface.py"


def run_command(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, encoding="utf-8", check=False)


class SurfaceAuditTests(unittest.TestCase):
    def test_surface_audit_classifies_expected_docs(self) -> None:
        result = run_command([PYTHON, str(AUDIT_SCRIPT), "--json", "--fail-on-uncategorized"])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        report = json.loads(result.stdout)
        categories = report["categories"]

        self.assertIn("README.md", categories["core_surface"])
        self.assertIn("skills/compound-ideation/SKILL.md", categories["core_surface"])
        self.assertIn("skills/compound-ideation-loop/references/quick-trigger-guide.md", categories["core_surface"])
        self.assertIn("agents/axis-mapper.md", categories["optional_prompts"])
        self.assertIn("examples/showcase/weekly-review/30-compound-packet.md", categories["showcase_evidence"])
        legacy_examples = categories.get("legacy_examples", [])
        if legacy_examples:
            self.assertIn("examples/sessions/freelancer-pricing-roadmap/00-brief.md", legacy_examples)
        self.assertIn("assets/ideation-brief-template.md", categories["active_templates"])
        self.assertIn("assets/tradeoff-canvas-template.md", categories["inactive_templates"])
        self.assertIn("tests/fixtures/weekly-review/brief.md", categories["test_fixtures"])
        self.assertNotIn("uncategorized", report["counts"])


if __name__ == "__main__":
    unittest.main()
