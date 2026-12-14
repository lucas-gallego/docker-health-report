import json
import unittest
from pathlib import Path
from unittest.mock import patch
from report import collect, render


class TestReport(unittest.TestCase):
    def test_summary(self):
        data = json.loads(Path("demo.json").read_text())
        page = render(data)
        self.assertIn("2 à vérifier", page)
        self.assertNotIn("demo-web", page)
        data[0]["name"] = "<test>"
        self.assertIn("&lt;test&gt;", render(data, True))

    @patch("report.docker", side_effect=["abc\n", '"/demo" "running" "-" 1 2\n'])
    def test_parse(self, docker):
        self.assertEqual(collect(), [dict(name="demo", state="running", health="-", restarts=1, mounts=2)])

    @patch("report.docker", return_value="")
    def test_empty(self, docker):
        self.assertEqual(collect(), [])
