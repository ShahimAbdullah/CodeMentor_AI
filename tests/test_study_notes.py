"""Exercise the actual export helper without importing Streamlit or ML packages."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from study_notes import study_notes


class TestStudyNotes(unittest.TestCase):
    def test_order_and_cited_references(self):
        answer = SimpleNamespace(answer="Use a dictionary.", verification="Verified", sources=[
            {"source": "unused.txt", "section": "Intro", "text": "candidate"},
            {"source": "notes.md", "section": "Clés", "text": "private chunk", "cited": True},
        ])
        refusal = SimpleNamespace(answer="Not enough evidence.", verification="Low score", sources=[])
        text = study_notes([("How?", answer), ("Why?", refusal)])
        self.assertLess(text.index("How?"), text.index("Why?"))
        self.assertIn("[2] notes.md — Clés", text)
        self.assertIn("Not enough evidence.", text)
        self.assertIn("Low score", text)
        self.assertNotIn("unused.txt", text)
        self.assertNotIn("private chunk", text)

    def test_empty(self):
        self.assertNotIn("Question", study_notes([]))
