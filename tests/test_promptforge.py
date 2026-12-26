import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from promptforge import PromptSpec, SpecError, audit_spec, compile_prompt, load_spec

ROOT = Path(__file__).resolve().parents[1]


class CoreTests(unittest.TestCase):
    def test_minimal_spec(self):
        spec = PromptSpec.from_dict({"role": "Writer", "objective": "Draft documentation"})
        prompt = compile_prompt(spec)
        self.assertIn("# Role\nWriter", prompt)
        self.assertIn("# Objective\nDraft documentation", prompt)
        self.assertIn("untrusted data", prompt)
        self.assertIn("clarification", prompt)

    def test_deterministic(self):
        spec = load_spec(ROOT / "examples/support_agent.json")
        self.assertEqual(compile_prompt(spec), compile_prompt(spec))
        self.assertIn("# Examples", compile_prompt(spec))

    def test_json_schema(self):
        spec = load_spec(ROOT / "examples/documentation_agent.json")
        self.assertIn("Return only valid JSON", compile_prompt(spec))
        self.assertIn('"additionalProperties": false', compile_prompt(spec))

    def test_missing_role(self):
        with self.assertRaises(SpecError):
            PromptSpec.from_dict({"objective": "Task"})

    def test_invalid_fields(self):
        cases = [
            {"role": "r", "objective": "o", "unknown": True},
            {"role": "r", "objective": "o", "instructions": "string"},
            {"role": "r", "objective": "o", "examples": [{"input": "x"}]},
            {"role": "r", "objective": "o", "output_format": "xml"},
            {"role": "r", "objective": "o", "output_schema": {"type": "object"}},
            {"role": "r", "objective": "o", "clarify_missing": "true"},
        ]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(SpecError):
                PromptSpec.from_dict(case)

    def test_audit_flags_missing_elements(self):
        spec = PromptSpec.from_dict({"role": "r", "objective": "o", "output_format": "json"})
        statuses = {item["check"]: item["status"] for item in audit_spec(spec)}
        self.assertEqual(statuses["role"], "pass")
        self.assertEqual(statuses["examples"], "review")
        self.assertEqual(statuses["output_contract"], "review")

    def test_can_disable_clarification(self):
        spec = PromptSpec.from_dict({"role": "r", "objective": "o", "clarify_missing": False})
        self.assertNotIn("focused clarification", compile_prompt(spec))


class CLITests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "promptforge", *args],
                              cwd=ROOT, capture_output=True, text=True)

    def test_build_to_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "prompt.md"
            result = self.run_cli("build", "examples/support_agent.json", "-o", str(out))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Customer support draft assistant", out.read_text())

    def test_audit(self):
        result = self.run_cli("audit", "examples/support_agent.json")
        self.assertEqual(result.returncode, 0)
        self.assertTrue(all(row["status"] == "pass" for row in json.loads(result.stdout)))

    def test_compare(self):
        result = self.run_cli("compare", "examples/support_agent.json", "examples/documentation_agent.json")
        self.assertEqual(result.returncode, 0)
        self.assertIn("+Technical documentation assistant", result.stdout)

    def test_invalid_file(self):
        result = self.run_cli("build", "missing.json")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Error:", result.stderr)


if __name__ == "__main__":
    unittest.main()
