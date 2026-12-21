import sys, xlrd
p=sys.argv[1]; wb=xlrd.open_workbook(p)
for name in sys.argv[2:]:
    s=wb.sheet_by_name(name); print('--',name)
    last=0
    for r in range(s.nrows):
        if isinstance(s.cell_value(r,0),float): last=r
    for r in range(last+1,s.nrows):
        t=' '.join(str(s.cell_value(r,c)) for c in range(s.ncols) if str(s.cell_value(r,c)).strip())
        if t: print(r+1,t[:400])
