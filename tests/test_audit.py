import json
import tempfile
import unittest
from pathlib import Path
from audit import audit, render
ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT/'data/schema.json').read_text())

class AuditTests(unittest.TestCase):
    def test_demo_counts(self):
        r = audit(ROOT/'data/demo.csv', SCHEMA)
        self.assertEqual(r['records'], 8)
        self.assertEqual(r['records_with_issues'], 4)
        self.assertEqual(r['fields']['breakfast_days'], {'missing':1,'invalid':1})
    def test_duplicate(self):
        r = audit(ROOT/'data/demo.csv', SCHEMA)
        self.assertIn({'record':5,'field':'respondent_id','issue':'duplicate_key'}, r['issues'])
    def test_required_vs_optional(self):
        r = audit(ROOT/'data/demo.csv', SCHEMA)
        self.assertIn({'record':4,'field':'age','issue':'required_missing'}, r['issues'])
        self.assertFalse(any(i['record']==8 for i in r['issues']))
    def test_missing_header(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.csv'; p.write_text('age\n20\n')
            with self.assertRaises(ValueError): audit(p, SCHEMA)
    def test_nonfinite_and_fractional(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.csv'; p.write_text('respondent_id,age,breakfast_days,consent\na,NaN,1.5,yes\n')
            r=audit(p, SCHEMA); self.assertEqual(len(r['issues']),2)
    def test_html_escaping(self):
        r={'records':0,'records_with_issues':0,'fields':{'<script>':{'missing':0,'invalid':0}},'issues':[]}
        self.assertIn('&lt;script&gt;',render(r))
        self.assertNotIn('<script>',render(r))

if __name__=='__main__': unittest.main()
