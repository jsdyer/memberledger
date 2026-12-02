from pathlib import Path
import json
import unittest

class TravelTest(unittest.TestCase):
    def test_2025_reconciles_to_commissioner_release(self):
        rows=json.loads((Path(__file__).resolve().parents[1]/'web/data/sponsored-travel-2025.json').read_text())['trips']
        self.assertEqual(len(rows),19)
        self.assertEqual(len({r['member'] for r in rows}),15)
        self.assertEqual(sum(v for r in rows for v in r['benefits'] if v is not None),7872159)
        self.assertTrue(all(len(r['benefits'])==4 and r['start']<=r['end'] for r in rows))
