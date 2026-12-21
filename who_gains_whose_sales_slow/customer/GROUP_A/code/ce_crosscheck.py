import openpyxl,csv
ws=openpyxl.load_workbook('/home/user/wgs/raw/ce/cu-income-quintiles-before-taxes-2010.xlsx',data_only=True).active
x={}
for r in ws.iter_rows(values_only=True):
    if r[0] and isinstance(r[2],(int,float)): x.setdefault(str(r[0]).strip(),(r[2],r[3]))
bad=0
for r in csv.DictReader(open('/home/user/wgs/customer/GROUP_A/ce_weights.csv')):
    a=x[r['category']]; h=round((a[0]+a[1])/100-0.213,4)
    ok=abs(h-float(r['H']))<1e-9 and a[0]==float(r['q1_share_lowest20']) and a[1]==float(r['q2_share_second20'])
    if not ok: bad+=1; print('MISMATCH',r['category'],a,r['H'],h)
print('rows checked',len(list(csv.DictReader(open('/home/user/wgs/customer/GROUP_A/ce_weights.csv')))),'mismatches',bad)
