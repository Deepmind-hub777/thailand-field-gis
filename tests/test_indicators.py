import unittest
from tools.validate import load,check

class IndicatorTests(unittest.TestCase):
    def test_reconciliation(self):
        d = check(load())
        for layer,key,total in [
            ('population','registered',65951210),
            ('population','municipal',22629249),
            ('services','licensedSales2025',19206),
            ('services','insured332024',12081112)
        ]:
            self.assertEqual(sum(r[key] for r in d[layer]),total)
        for year,total in [(2021,16186633),(2022,17378002),(2023,17954667)]:
            self.assertLessEqual(abs(sum(r['gppMillionBaht'] for r in d['economy'] if r['year']==year)-total),4)

    def test_time_and_units(self):
        d=load()
        d['economy'].pop()
        with self.assertRaisesRegex(ValueError,'time series'):check(d)
        d=load()
        d['population'][0]['municipal']=99999999
        with self.assertRaisesRegex(ValueError,'denominator'):check(d)
        d=load()
        d['services'][0]['faith']='synthetic'
        with self.assertRaisesRegex(ValueError,'Schema'):check(d)
