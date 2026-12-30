"""Repository integrity and deterministic build tests."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import validate_and_analyze as va  # noqa: E402

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


class RepositoryIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cases_doc = va.load_json(va.CASES_PATH)
        cls.statutes_doc = va.load_json(va.STATUTES_PATH)
        cls.psycho_doc = va.load_json(va.PSYCHO_PATH)

    def test_dataset_validation_passes(self) -> None:
        errors, stats = va.validate_datasets(
            self.cases_doc, self.statutes_doc, self.psycho_doc
        )
        self.assertEqual(errors, [], f"Dataset validation errors: {errors}")
        self.assertEqual(stats["total_cases"], 33)
        self.assertEqual(stats["total_act_types"], 7)
        self.assertEqual(stats["total_tactics"], 9)
        self.assertEqual(stats["total_mullen"], 5)

    def test_category_breakdown_exact_counts(self) -> None:
        _, stats = va.validate_datasets(
            self.cases_doc, self.statutes_doc, self.psycho_doc
        )
        self.assertEqual(stats["category_counts"]["supreme_constitutional"], 17)
        self.assertEqual(stats["category_counts"]["broadcaster_celebrity"], 8)
        self.assertEqual(stats["category_counts"]["ordinary_citizen_criminal"], 5)
        self.assertEqual(stats["category_counts"]["civil_damages"], 3)
        self.assertEqual(stats["verification_counts"]["official_docket_verified"], 26)
        self.assertEqual(
            stats["verification_counts"]["media_verified_docket_undisclosed"], 7
        )

    def test_generated_outputs_in_sync(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "validate_and_analyze.py"), "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}\nstdout: {proc.stdout}")
        self.assertIn("Validated 33 cases", proc.stdout)

    def test_all_case_ids_appear_in_doc02(self) -> None:
        doc02 = (ROOT / "docs" / "02-case-law-analysis.md").read_text(encoding="utf-8")
        for case in self.cases_doc["cases"]:
            self.assertIn(
                case["id"],
                doc02,
                f"Case ID {case['id']} missing from docs/02-case-law-analysis.md",
            )

    def test_markdown_internal_relative_links_exist(self) -> None:
        md_files = list(ROOT.glob("*.md")) + list((ROOT / "docs").glob("*.md")) + list(
            (ROOT / "reports").glob("*.md")
        )
        self.assertGreaterEqual(len(md_files), 8)
        missing: list[str] = []
        for md in md_files:
            text = md.read_text(encoding="utf-8")
            for match in LINK_RE.finditer(text):
                target = match.group(1).strip()
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                rel_path = target.split("#", 1)[0]
                if not rel_path:
                    continue
                resolved = (md.parent / rel_path).resolve()
                if not resolved.exists():
                    missing.append(f"{md.relative_to(ROOT)} -> {target}")
        self.assertEqual(missing, [], f"Broken relative markdown links: {missing}")

    def test_key_precedent_dates_not_corrupted(self) -> None:
        by_number = {c["case_number"]: c for c in self.cases_doc["cases"]}
        self.assertEqual(by_number["2023도11912"]["decision_date"], "2025-01-09")
        self.assertEqual(by_number["2025도36"]["decision_date"], "2025-10-30")
        self.assertEqual(by_number["2026도2108"]["decision_date"], "2026-04-16")
        self.assertEqual(by_number["2025도12709"]["decision_date"], "2026-03-12")
        self.assertEqual(by_number["2025도19827"]["decision_date"], "2026-01-29")

    def test_web_explorer_uses_no_external_cdn(self) -> None:
        html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("https://cdn", html)
        self.assertNotIn("http://cdn", html)
        self.assertNotIn("fonts.googleapis.com", html)
        self.assertIn("data-bundle.js", html)


if __name__ == "__main__":
    unittest.main()
