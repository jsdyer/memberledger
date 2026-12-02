from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build
from profiles import groups, slug
from refresh import read_csv, merge_history


class LedgerTests(unittest.TestCase):
    def test_snapshot_and_profiles(self):
        data = json.loads((ROOT / "web/data/catalogue.json").read_text())
        config = json.loads((ROOT / "web/config.json").read_text())
        periods = data["reports"]
        self.assertEqual(periods, sorted(periods, key=lambda p: p["start"]))
        self.assertEqual(len(periods), len(set(p["id"] for p in periods)))
        self.assertEqual(periods[0]["start"], "2020-07-01")
        self.assertTrue(all(p["start"] < p["end"] for p in periods))
        lookup = groups(data)
        self.assertGreater(len(lookup), len(config["examples"]))
        self.assertEqual(build.build(), len(config["examples"]) + 3)
        for p in config["examples"]:
            page = (ROOT / "dist/results" / slug(p) / "index.html").read_text()
            self.assertIn("Quarterly spending history", page)
            self.assertIn(lookup[tuple(p)][0][0]["end"], page)

    def test_cents_and_identity(self):
        header = "Name,Constituency,Caucus,Salaries,Travel,Hospitality,Contracts\n"
        row = '"New, Hon. Jo",Riding West,Caucus,100.01,-0.05,0,2\n'
        actual = read_csv(header + row + row.replace("Riding West", "Riding East"))
        self.assertEqual(
            actual[0], ["Jo New", "Riding West", "Caucus", 10001, -5, 0, 200]
        )
        self.assertEqual(len(actual), 2)
        with self.assertRaises(ValueError):
            read_csv(header + row + row)

    def test_rolling_source_keeps_archive_and_detects_gaps(self):
        reports = json.loads((ROOT / "web/data/catalogue.json").read_text())["reports"][:4]
        self.assertEqual(merge_history(reports[:3], reports[1:]), reports)
        with self.assertRaises(ValueError):
            merge_history(reports, [reports[0], reports[2], reports[3]])
        with self.assertRaises(ValueError):
            merge_history(reports, reports[:2])
