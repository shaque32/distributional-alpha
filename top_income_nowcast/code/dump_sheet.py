import sys, xlrd
p, name = sys.argv[1], sys.argv[2]
r0=int(sys.argv[3]) if len(sys.argv)>3 else 0
r1=int(sys.argv[4]) if len(sys.argv)>4 else 10**6
wb=xlrd.open_workbook(p)
s=wb.sheet_by_name(name)
for r in range(r0,min(r1,s.nrows)):
    row=[s.cell_value(r,c) for c in range(s.ncols)]
    print(r+1, [ (round(v,6) if isinstance(v,float) else v) for v in row])
