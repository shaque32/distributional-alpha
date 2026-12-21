import sys, xlrd, glob, os
for p in sorted(glob.glob(sys.argv[1]+'/TabFig*.xls')):
    wb=xlrd.open_workbook(p); s=wb.sheet_by_index(0)
    print('=====',os.path.basename(p),'| sheet0:',s.name)
    for r in range(s.nrows):
        t=str(s.cell_value(r,0)).strip()
        if t.startswith('Revised') or 'WHAT' in t.upper() or ' 20' in t and ('In ' in t[:4] or 'projected' in t or 'updat' in t.lower() or 'preliminary' in t.lower() or 'estimates' in t.lower()) :
            print('  r%d: %s'%(r+1,t[:230]))
