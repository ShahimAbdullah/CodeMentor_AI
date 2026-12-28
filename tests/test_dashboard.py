"""Dashboard regressions without model downloads."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dashboard import dashboard_html


class TestDashboard(unittest.TestCase):
    def test_empty_index(self):
        html = dashboard_html([], None, [])
        self.assertIn("Open Documents", html)
        self.assertIn("No responses yet", html)
        self.assertIn("width:0%", html)

    def test_recent_and_coverage(self):
        ok = SimpleNamespace(refused=False, sources=[{"cited": True}, {"cited": True}])
        no = SimpleNamespace(refused=True, sources=[])
        messages = [("oldest", ok), ("one", no), ("two", ok), ("three", ok), ("<b>four</b>", no)]
        html = dashboard_html([], SimpleNamespace(chunks=[1, 2]), messages)
        self.assertNotIn("oldest", html)
        self.assertIn("3 of 5 responses", html)
        self.assertIn("width:60%", html)
        self.assertIn("&lt;b&gt;four&lt;/b&gt;", html)
        self.assertLess(html.index("four&lt;"), html.index("three"))
        self.assertNotIn("<b>four</b>", html)
