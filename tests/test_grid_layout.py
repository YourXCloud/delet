"""The responsive video grid must follow info.py: 1 column on mobile, 3 on desktop."""
import os
import subprocess
import sys
import unittest
from pathlib import Path

for key, value in {
    "API_ID": "1", "API_HASH": "test", "BOT_TOKEN": "1:test", "ADMINS": "1",
    "LOG_CHANNEL": "-1001", "BIN_CHANNEL": "-1002",
    "DATABASE_URL": "mongodb://localhost:27017", "URL": "https://example.com",
}.items():
    os.environ.setdefault(key, value)

from info import GRID_DESKTOP_BREAKPOINT, GRID_DESKTOP_COLUMNS, GRID_MOBILE_COLUMNS, WEB_GRID_CSS

ROOT = Path(__file__).resolve().parents[1]


class GridLayoutTests(unittest.TestCase):
    def test_defaults_are_one_mobile_and_three_desktop(self):
        self.assertEqual(GRID_MOBILE_COLUMNS, 1)
        self.assertEqual(GRID_DESKTOP_COLUMNS, 3)
        self.assertIn("repeat(1,minmax(0,1fr))", WEB_GRID_CSS)
        self.assertIn(f"min-width:{GRID_DESKTOP_BREAKPOINT}px", WEB_GRID_CSS)
        self.assertIn("repeat(3,minmax(0,1fr))", WEB_GRID_CSS)

    def test_dashboard_and_miniapp_serve_the_info_driven_grid(self):
        assets = (ROOT / "web" / "web_assets.py").read_text()
        self.assertIn("__WEB_GRID_CSS__", assets)
        self.assertIn('CSS.replace("__WEB_GRID_CSS__", WEB_GRID_CSS)', assets)
        self.assertNotIn("repeat(3,1fr)", assets)
        miniapp = (ROOT / "web" / "miniapp.html").read_text()
        self.assertIn("__MINI_GRID_CSS__", miniapp)
        self.assertNotIn("repeat(2,1fr)", miniapp)
        api = (ROOT / "web" / "search_api.py").read_text()
        self.assertIn('.replace("__MINI_GRID_CSS__", WEB_GRID_CSS.replace(".res-grid", ".rg"))',
                      api)

    def test_env_override_changes_desktop_columns(self):
        env = os.environ.copy()
        env["GRID_DESKTOP_COLUMNS"] = "5"
        result = subprocess.run(
            [sys.executable, "-c", "import info; print(info.WEB_GRID_CSS)"],
            cwd=ROOT, env=env, capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("repeat(5,minmax(0,1fr))", result.stdout)


if __name__ == "__main__":
    unittest.main()
