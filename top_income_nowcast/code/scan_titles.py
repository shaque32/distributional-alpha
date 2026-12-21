import sys, xlrd, glob, os
for p in sorted(glob.glob(sys.argv[1]+'/*.xls')):
    wb=xlrd.open_workbook(p)
    print('=====',os.path.basename(p), len(wb.sheets()),'sheets')
    for s in wb.sheets():
        txt=' | '.join(str(s.cell_value(r,c)) for r in range(min(3,s.nrows)) for c in range(min(2,s.ncols)) if str(s.cell_value(r,c)).strip())
        if 'share' in txt.lower() and ('fractile' in txt.lower() or 'top' in txt.lower()) :
            print('  ',repr(s.name),s.nrows,s.ncols,'::',txt[:230])
