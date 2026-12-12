"""Regression fixtures use only the existing public snapshot and fabricated negatives."""
import copy
import unittest
from tools.validate import load, check, unique

class Snapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = check(load())

    def test_inherited(self):
        x = self.base
        self.assertEqual([len(x[k]) for k in ('attendance','institutions','seats','regions','events','towns')], [77,42,11,4,30,20])
        self.assertEqual([sum(r[k] for r in x['attendance']) for k in ('idCardPopulation','churches','attenders')], [65729098,16549,398803])
        self.assertEqual(sum(s['archdiocese'] for s in x['seats']),2)
        self.assertEqual({p['cwt'] for p in x['provinces'] if p['legacyId']=='3446'}, {'95'})

    def reject(self, layer, mutation, reason):
        d=copy.deepcopy(self.base)
        d[layer][0].update(mutation)
        with self.assertRaisesRegex(ValueError,reason):
            check(d)

    def test_no_extra_fields(self):
        for layer,field in [('attendance','household'),('institutions','privateAddress'),('regions','attendersByLanguage'),('events','contact'),('attendance','riskScore')]:
            with self.subTest(layer=layer,field=field):
                self.reject(layer,{field:'synthetic'},'Schema')

    def test_invalid_values(self):
        self.reject('institutions',{'en':'<synthetic>'},'Schema')
        self.reject('institutions',{'zh':'test@example.invalid'},'contact')
        self.reject('attendance',{'ratePct':99.99},'denominator')
        self.reject('events',{'province':'TH-99'},'unknown province')
        self.reject('provinces',{'source':'imaginary'},'unresolved')
        self.reject('institutions',{'en':'Unreviewed example'},'unreviewed')
