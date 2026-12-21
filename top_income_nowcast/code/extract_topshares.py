"""Extract top1 (P99-100) shares incl/excl CG from each pre-seal TabFig workbook.
incl = Table A3 (fractiles ranked by income incl. CG; shares of income incl. CG)
excl = Table A1 (ranked by income excl. CG; shares of income excl. CG)
Run: python -I code/extract_topshares.py <raw_dir> <out_csv>
"""
import sys, os, csv, xlrd
from xlrd.formula import cellname

VINTAGES = [  # vintage_id, filename
 ('TabFig2004prel','TabFig2004prel.xls'),('TabFig2004','TabFig2004.xls'),
 ('TabFig2005prel','TabFig2005prel.xls'),('TabFig2005','TabFig2005.xls'),
 ('TabFig2006prel','TabFig2006prel.xls'),('TabFig2006','TabFig2006.xls'),
 ('TabFig2007','TabFig2007.xls'),('TabFig2008','TabFig2008.xls'),('TabFig2010','TabFig2010.xls'),
 ('TabFig2011prel','TabFig2011prel.xls'),('TabFig2012prel','TabFig2012prel.xls'),
 ('TabFig2013prel','TabFig2013prel.xls'),('TabFig2014prel','TabFig2014prel.xls'),
 ('TabFig2015prel','TabFig2015prel.xls'),('TabFig2016','TabFig2016.xls'),('TabFig2017prel','TabFig2017prel.xls'),
]
def table(wb, sheet):
    s=wb.sheet_by_name(sheet)
    hdr=None
    for r in range(min(12,s.nrows)):
        for c in range(s.ncols):
            if str(s.cell_value(r,c)).strip()=='P99-100':
                hdr=(r,c); break
        if hdr: break
    assert hdr, (sheet,'no P99-100 header')
    out={}
    notes=[]
    for r in range(hdr[0]+1,s.nrows):
        y=s.cell_value(r,0); v=s.cell_value(r,hdr[1])
        if isinstance(y,float) and 1900<y<2100 and float(y)==int(y):
            out[int(y)]=(v, cellname(r,hdr[1]))
        elif str(y).strip() and not isinstance(y,float):
            ys=str(y).strip()
            if ys[:4].isdigit(): notes.append((r+1,ys,v))
    return out, hdr, notes
if __name__=='__main__':
    raw, outp = sys.argv[1], sys.argv[2]
    rows=[]
    for vid,fn in VINTAGES:
        wb=xlrd.open_workbook(os.path.join(raw,fn))
        a1,h1,n1=table(wb,'Table A1'); a3,h3,n3=table(wb,'Table A3')
        yrs=sorted(set(a1)|set(a3))
        for y in yrs:
            v3,c3=a3.get(y,('',''));v1,c1=a1.get(y,('',''))
            f=lambda v: repr(v) if isinstance(v,float) else ''
            rows.append([vid,y,f(v3),f(v1),'Table A3 (incl) / Table A1 (excl)',c3,c1])
        print(vid,min(yrs),max(yrs),len(yrs),'A1hdr',cellname(*h1),'A3hdr',cellname(*h3),'yearnotes',n1[:3],n3[:3],
              'blank incl',[y for y in yrs if not isinstance(a3.get(y,('',))[0],float)],'blank excl',[y for y in yrs if not isinstance(a1.get(y,('',))[0],float)])
    with open(outp,'w',newline='',encoding='utf-8') as fh:
        w=csv.writer(fh); w.writerow(['vintage_id','year','top1_incl_cg','top1_excl_cg','sheet','cell_incl','cell_excl']); w.writerows(rows)
    print(len(rows),'rows')
