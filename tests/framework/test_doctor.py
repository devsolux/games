"""Regression tests for doctor's engine-reference freshness observations."""

from __future__ import annotations

from datetime import date
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import games_cli  # noqa: E402
from support import temporary_directory  # noqa: E402

TODAY = date(2026, 10, 20)


class ReferenceFreshnessTests(unittest.TestCase):
    def setUp(self):
        self.temporary = temporary_directory(prefix="games-doctor-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def reference(self, folder: str, version: str, verified: str | None) -> None:
        path = self.root / "docs/engine-reference" / folder / "VERSION.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = [f"| **Engine Version** | {version} |"]
        if verified:
            rows.append(f"| **Last Docs Verified** | {verified} |")
        path.write_text("| Field | Value |\n|---|---|\n" + "\n".join(rows) + "\n", encoding="utf-8")

    def notes(self, engine=None, version=None):
        data = {"engine": {"name": engine, "version": version}} if engine else {}
        return games_cli.reference_freshness(self.root, data, TODAY)

    def test_age_beyond_the_limit_warns_and_within_it_passes(self):
        self.reference("godot", "Godot 4.6", "2026-02-12")
        self.reference("unity", "Unity 6.3 LTS", "2026-09-01")
        notes = self.notes()
        self.assertTrue(any(n.startswith("WARNING: Godot reference (4.6)") and "250 days" in n for n in notes), notes)
        self.assertTrue(any(n.startswith("OK: Unity reference (6.3)") for n in notes), notes)
        self.assertTrue(any(n.startswith("NOT ASSESSED") and "unreal" in n for n in notes), notes)

    def test_missing_date_is_not_assessed_never_ok(self):
        self.reference("godot", "Godot 4.6", None)
        self.assertEqual([n.split(":")[0] for n in self.notes("Godot", "4.6.1")], ["NOT ASSESSED"])

    def test_selected_engine_is_the_only_one_checked(self):
        for folder in ("godot", "unity", "unreal"):
            self.reference(folder, "Engine 1.0", "2026-10-01")
        notes = self.notes("Unreal", "1.0.0")
        self.assertEqual(len(notes), 1)
        self.assertIn("Unreal", notes[0])

    def test_configured_version_outside_the_reference_series_warns(self):
        self.reference("godot", "Godot 4.6", "2026-10-01")
        self.reference("unity", "Unity 6.3 LTS", "2026-10-01")
        self.assertFalse(any("not covered" in n for n in self.notes("Godot", "4.6.1")))
        self.assertTrue(any("not covered" in n for n in self.notes("Godot", "4.5.1")))
        # Unity editor 6000.3.x is the "Unity 6.3" series.
        self.assertFalse(any("not covered" in n for n in self.notes("Unity", "6000.3.2f1")))
        self.assertTrue(any("not covered" in n for n in self.notes("Unity", "6000.2.9f1")))


if __name__ == "__main__":
    unittest.main()
