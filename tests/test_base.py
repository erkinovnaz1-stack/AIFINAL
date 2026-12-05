import json, pathlib, unittest
D=json.loads((pathlib.Path(__file__).resolve().parents[1]/'docs/data/base.json').read_text(encoding='utf8'))
class BaseTests(unittest.TestCase):
 def test_counts(self):
  o=D['overview'];self.assertEqual(o['orders'],96470);self.assertEqual(o['late_orders']+o['on_time_orders'],o['orders']);self.assertEqual(sum(x['customers'] for x in D['segments']),93350)
 def test_routes(self):
  self.assertEqual(sum(r['Total_Orders'] for r in D['routes']),94113)
  for r in D['routes']:self.assertAlmostEqual(r['Late_Rate'],100*r['Late_Orders']/r['Total_Orders'],places=2)
 def test_model(self):
  for r in D['model']:self.assertEqual(r['TP']+r['FP'],1000);self.assertEqual(r['TP']+r['FP']+r['FN']+r['TN'],19294)
 def test_finance(self):
  self.assertAlmostEqual(133*.2*50-1000*.5,830);self.assertAlmostEqual(58*.2*50-1000*.5,80)
if __name__=='__main__':unittest.main()
