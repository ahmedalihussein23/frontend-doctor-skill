import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"));import frontend_doctor

class FrontendDoctorTests(unittest.TestCase):
 def test_url_requires_http_and_rejects_embedded_credentials(self):
  with self.assertRaises(ValueError):frontend_doctor.safe_url("file:///tmp/site.html")
  with self.assertRaises(ValueError):frontend_doctor.safe_url("https://user:password@example.com")
  self.assertEqual(frontend_doctor.safe_url("https://example.com/path?secret=1#fragment"),"https://example.com/path")
 def test_snapshot_checks_report_specific_bounded_findings(self):
  data={"title":"","h1":2,"missingAlt":1,"unnamedButtons":0,"unnamedLinks":1,"unnamedInputs":0,"brokenFragments":2,"overflow":True,"clientWidth":390,"scrollWidth":500,"reducedMotionQuery":True}
  rules={x["rule"] for x in frontend_doctor.snapshot_findings(data,"mobile")}
  self.assertTrue({"horizontal-overflow","h1-count","image-alt","link-name","fragment-target","document-title"}.issubset(rules))
 def test_three_example_pages_cover_clean_and_known_defects(self):
  files=list((ROOT/"examples").glob("*.html"));self.assertEqual(len(files),3)
  self.assertIn("Intentionally overflowing",(ROOT/"examples/overflow.html").read_text())
  self.assertIn("<input type=\"text\">",(ROOT/"examples/unnamed-controls.html").read_text())
  self.assertIn('alt="Illustration placeholder"',(ROOT/"examples/clean.html").read_text())
 def test_scope_excludes_query_and_fragment_to_reduce_private_url_leakage(self):
  report={"url":frontend_doctor.safe_url("https://example.com/app?auth=private#secret")}
  self.assertNotIn("private",str(report));self.assertNotIn("auth=",str(report))

if __name__=="__main__":unittest.main()
