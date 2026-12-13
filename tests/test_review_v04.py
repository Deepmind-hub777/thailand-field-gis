import copy, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build_review_v04 import review_data, check, render_review

class Review(unittest.TestCase):
    def test_coverage_and_scope(self):
        d=review_data()
        self.assertEqual(len(d['health']['provinces']),77)
        self.assertEqual(d['education']['coverage'],'country-bangkok-rest')
        self.assertEqual(d['taxonomy']['links']['TH-10']['nso2018'],'bangkok')
        self.assertEqual(d['taxonomy']['links']['TH-10']['study'],'central')
        self.assertNotIn('nso2018',d['taxonomy']['links']['TH-41'])
        self.assertEqual(d['religion']['rows']['country'][3] - sum(v[3] for k,v in d['religion']['rows'].items() if k!='country'),1)
    def test_deny_unreviewed_joins(self):
        for change in (
            lambda d:d['taxonomy']['links']['TH-41'].update(nso2018='northeastern'),
            lambda d:d['religion']['rows'].update({'TH-41':[100,90,8,2]}),
            lambda d:d['health']['provinces']['TH-41'].append('sample private address'),
            lambda d:d['education'].update(provinces={'TH-41':99}),
            lambda d:d['religion']['rows']['country'].__setitem__(3,767623)
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                d=copy.deepcopy(review_data()); change(d); check(d)
    def test_moe_distinct_scope(self):
        d=check(review_data())
        m=d['moe']['provinces']
        self.assertEqual(set(m),set(d['health']['provinces']))
        self.assertEqual([sum(m.values()),m['TH-10'],m['TH-41'],m['TH-90']], [34856,945,921,701])
        self.assertEqual(d['education']['country'],55030)

    def test_moe_fail_closed(self):
        for mutate in (
            lambda m:m.update(scope='all-schools'),
            lambda m:m.update(contact='synthetic'),
            lambda m:m['provinces'].pop('TH-41'),
            lambda m:m['provinces'].update({'TH-41':920,'TH-90':702}),
            lambda m:m['provinces'].update({'TH-10':1425}),
            lambda m:m['provinces'].update({'TH-41':True}),
        ):
            d=review_data()
            mutate(d['moe'])
            with self.assertRaises(ValueError):check(d)

    def test_build(self):
        h=render_review()
        for marker in ('religionProfile','officialServices','historyReading','regionalPilot'):
            self.assertIn(marker,h)
