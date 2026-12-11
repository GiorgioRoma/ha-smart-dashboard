import importlib.util, unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('settings',Path(__file__).resolve().parents[1]/'custom_components/ha_smart_dashboard/settings.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class SettingsTests(unittest.TestCase):
 def test_legacy(self):
  old={'devices':{'a':{'control':False,'order':'2'}},'entities':{'sensor.a':{'dest':'header'}}}; result=m.validate_settings(old);self.assertEqual(result['schemaVersion'],1);self.assertEqual(result['devices'],old['devices']);self.assertNotIn('schemaVersion',old)
 def test_roundtrip(self):
  a=m.validate_settings({'wizardComplete':True,'energy':{'Produzione FV':'sensor.pv'},'logical':{'a':{'name':'A'}},'entities':{'sensor.a':{'logical':'a'}}});self.assertEqual(m.validate_settings(a),a)
 def test_invalid(self):
  for x in [{'schemaVersion':2},{'devices':{'a':{'control':'false'}}},{'entities':{'x':{'logical':'missing'}}},{'categories':{'light':'x'}},{'energy':{'bad':'sensor.a'}},{'energy':{'Produzione FV':'bad'}},{'devices':{'a':{'active_w':float('nan')}}},{'layout':{'nested':{'__proto__':{}}}},{'floors':{'a':{'light':'false'}}},{'wizardComplete':'true'},{'entities':{'a':{'dest':'bad'}}}]:
   with self.subTest(x=x),self.assertRaises(ValueError):m.validate_settings(x)
 def test_size(self):
  with self.assertRaises(ValueError):m.validate_settings({'x':'a'*2000001})
