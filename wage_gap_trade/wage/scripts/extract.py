# Extract all-occupation (00-0000) rows from every nat3d/nat4d (and owner) workbook in work/x. Run: python3 -I scripts/extract.py
import os, sys, csv, glob, re
import xlrd, openpyxl
ROOT='/home/user/wgt/wage/work/x'; OUT='/home/user/wgt/wage/work/csv/allocc_rows.csv'
KEEP=['naics','naics_title','ownership','own_code','i_group','group','occ_code','occ_title','tot_emp','emp_prse','pct_total','pct_rpt','h_mean','a_mean','mean_prse','h_pct10','h_pct25','h_median','h_pct75','h_pct90','a_pct10','a_pct25','a_median','a_pct75','a_pct90','annual','hourly']
def rows_of(path):
    if path.endswith('.xls'):
        wb=xlrd.open_workbook(path,on_demand=True); sh=wb.sheet_by_index(0)
        for i in range(sh.nrows): yield sh.name, i+1, sh.row_values(i)
    else:
        wb=openpyxl.load_workbook(path,read_only=True,data_only=True); ws=wb[wb.sheetnames[0]]
        for i,r in enumerate(ws.iter_rows(values_only=True)): yield ws.title, i+1, list(r)
def norm(v):
    if v is None: return ''
    if isinstance(v,float) and v==int(v) and abs(v)>=1: return str(int(v)) if False else repr(v)
    return str(v)
files=[]
for p in glob.glob(ROOT+'/**/*',recursive=True):
    b=os.path.basename(p).lower()
    if not b.endswith(('.xls','.xlsx')): continue
    if re.match(r'(nat3d|nat4d|national)',b) or b.startswith('nat4d'): files.append(p)
files.sort()
with open(OUT,'w',newline='') as f:
    w=csv.writer(f); w.writerow(['zip','file','sheet','excel_row']+KEEP)
    for p in files:
        rel=os.path.relpath(p,ROOT); z=rel.split('/')[0]
        hdr=None; n=0
        for sheet,rn,vals in rows_of(p):
            if hdr is None:
                hdr=[str(x).strip().lower() for x in vals]; idx={h:i for i,h in enumerate(hdr)}; continue
            oc=str(vals[idx['occ_code']]).strip() if 'occ_code' in idx else ''
            if oc!='00-0000': continue
            w.writerow([z,os.path.basename(p),sheet,rn]+[norm(vals[idx[k]]) if k in idx else '' for k in KEEP]); n+=1
        print(rel,n,flush=True)
