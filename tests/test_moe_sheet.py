"""Fabricated table fragments test the parser, never a claim to possess the workbook."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from check_moe_workbook import COLUMNS,count_sheet,NAMES


class Sheet:
    def __init__(self,*rows):
        self.rows=rows

    def iter_rows(self,values_only):
        return iter(self.rows)


class SheetReview(unittest.TestCase):
    def test_aggregate_only(self):
        sheet=Sheet(COLUMNS+('discard',),(10,NAMES[10],1000000001,'A','synthetic'),
                    (11,NAMES[11],1000000002,'B','synthetic'),(30,'other',1000000003,'B','synthetic'))
        full,subset,counts=count_sheet(sheet,{'A':'TH-10','B':'TH-11'})
        self.assertEqual(full,{'TH-10':1,'TH-11':2})
        self.assertEqual(subset,{'TH-10':1,'TH-11':1})
        self.assertEqual(counts,{(10,True):1,(11,False):1})

    def test_reject_ambiguous_sheet(self):
        row=(10,NAMES[10],1000000001,'A')
        for sheet in [Sheet(COLUMNS,row,row),Sheet(COLUMNS+COLUMNS,row),
                      Sheet(COLUMNS,(*row[:3],'unknown')),Sheet(COLUMNS,(*row[:2],'=1','A')),
                      Sheet(COLUMNS,(10,'changed',1000000002,'A'))]:
            with self.assertRaises(ValueError):
                count_sheet(sheet,{'A':'TH-10'})
