import sys, xlrd
p=sys.argv[1]
wb=xlrd.open_workbook(p, formatting_info=False)
for i,s in enumerate(wb.sheets()):
    print(i, repr(s.name), s.nrows, s.ncols)
