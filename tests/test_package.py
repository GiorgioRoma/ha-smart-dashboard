import json, unittest, ast
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'custom_components/ha_smart_dashboard'
class PackageTests(unittest.TestCase):
 def test_manifest(self):
  m=json.loads((P/'manifest.json').read_text()); self.assertEqual(m['domain'],P.name); self.assertEqual(m['version'],'1.0.0-beta.1'); self.assertIn('panel_custom',m['dependencies']); self.assertTrue(m['config_flow'])
 def test_translations(self):
  for lang in ('it','en'):
   t=json.loads((P/'translations'/f'{lang}.json').read_text()); self.assertEqual(set(t['options']['step']['init']['data']),{'auto_refresh','battery_threshold'}); self.assertIn('already_configured',t['config']['abort'])
 def test_hacs(self):
  self.assertEqual(json.loads((ROOT/'hacs.json').read_text())['name'],'HA Smart Dashboard')
 def test_python(self):
  for path in P.glob('*.py'): ast.parse(path.read_text())
if __name__=='__main__': unittest.main()
