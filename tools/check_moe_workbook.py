"""Optional local audit for a future school68.xlsx. No uploads or output files.

Run outside of the routine offline build. Refuse ambiguous sheets/rows and drift.
This checks internal consistency, not the authenticity or licence of an input.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

from validate import read,require
from verify_moe_2568 import ALL,CONTROL,NAMES

COLUMNS=('รหัสสังกัด','ชื่อสังกัด','รหัสสถานศึกษา','จังหวัด')


def count_sheet(sheet, provinces):
    rows=sheet.iter_rows(values_only=True)
    headers=[str(v).strip() for v in next(rows,())]
    require(all(headers.count(col)==1 for col in COLUMNS),'Missing or repeated headers')
    indices=[headers.index(col) for col in COLUMNS]
    seen=set()
    subtotal=Counter()
    overall=Counter()
    targets=Counter()
    for row in rows:
        if all(x is None for x in row):
            continue
        require(len(row)>max(indices),'Incomplete row')
        code,name,school,province=(str(row[i]).strip() for i in indices)
        require(school.isascii() and school.isdigit() and len(school)==10 and school not in seen,
                'Duplicate, missing or ambiguous school code')
        require(province in provinces and code.isascii() and code.isdigit(),'Unknown province or agency format')
        seen.add(school)
        area=provinces[province]
        overall[area]+=1
        agency=int(code)
        if agency in CONTROL:
            require(name==NAMES[agency],'MOE agency changed')
            subtotal[area]+=1
            targets[agency,area=='TH-10']+=1
    return overall,subtotal,targets


def audit(path):
    from openpyxl import load_workbook
    require(path.suffix.lower()=='.xlsx','Use only the original XLSX')
    book=load_workbook(path,read_only=True,data_only=False,keep_links=False)
    try:
        require(len(book.sheetnames)==1 and len(book.worksheets)==1,'Inspect all worksheets before selecting a table')
        geo={p['th']:p['id'] for p in read('data/geography/provinces.json')}
        full,subset,targets=count_sheet(book.worksheets[0],geo)
    finally:
        book.close()
    require(set(full)==set(geo.values()),'Province coverage changed')
    require(dict(subset)==read('data/review/moe-2568.json')['provinces'],'MOE subset changed')
    for key,target in CONTROL.items():
        capital,rest=targets[key,True],targets[key,False]
        require((capital,rest,capital+rest)==target,'MOE agency subtotal changed')
    total=sum(full.values())
    require((full['TH-10'],total-full['TH-10'],total)==ALL,'All-agency controls differ from table 1')
    print('Source SHA-256',sha256(path.read_bytes()).hexdigest())
    print('77 provinces, 55,628 distinct codes, five MOE subtotals match. No import or release.')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
