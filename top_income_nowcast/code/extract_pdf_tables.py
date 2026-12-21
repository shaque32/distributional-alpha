"""Extract top 1% (P99-100) incl/excl CG from printed tables in paper vintages (pdftotext -layout).
Run: python -I code/extract_pdf_tables.py <papers_dir> <out_csv_append>
"""
import sys, os, re, csv, subprocess
NUM=re.compile(r'^-?[\d,]*\.\d+$|^-?\d[\d,]*$')
def pages(pdf):
    t=subprocess.run(['pdftotext','-layout',pdf,'-'],capture_output=True,text=True).stdout
    return t.split('\f')
def rows_on(page_text):
    out={}
    for ln in page_text.splitlines():
        toks=ln.split()
        if len(toks)>=6 and re.fullmatch(r'(19|20)\d\d',toks[0]) and all(NUM.match(x) for x in toks[1:]):
            out[int(toks[0])]=[x.replace(',','') for x in toks[1:]]
    return out
def share_table(pdf, pgs):
    """OUP/NBER appendix tables A1/A3: 11 data columns; years 1913-16 have 7 numbers (P90-100,P95-100,P90-95,P95-99 blank)."""
    P=pages(pdf); res={}
    for pg in pgs:
        for y,v in rows_on(P[pg-1]).items():
            if len(v)==11: x=v[2]
            elif len(v)==7: x=v[0]
            else: raise SystemExit(f'unexpected len {len(v)} {y} p{pg}')
            res[y]=(x,pg)
    return res
def qje_table2(pdf, pgs):
    P=pages(pdf); excl={}; incl={}
    for pg in pgs:
        for y,v in rows_on(P[pg-1]).items():
            if len(v) not in (9,12): raise SystemExit(f'unexpected len {len(v)} {y} p{pg}')
            excl[y]=(v[-6],pg); incl[y]=(v[-1],pg)
    return excl,incl
def find_pages(pdf, needle):
    return [i+1 for i,p in enumerate(pages(pdf)) if needle in p]
if __name__=='__main__':
    d, outp = sys.argv[1], sys.argv[2]
    rows=[]
    def emit(vid, incl, excl, sheet, ci, ce):
        for y in sorted(set(incl)|set(excl)):
            vi,pi=incl.get(y,('',0)); ve,pe=excl.get(y,('',0))
            rows.append([vid,y,vi,ve,sheet,f'{ci} p.{pi} row {y}',f'{ce} p.{pe} row {y}'])
    # NBER 8467
    f=os.path.join(d,'w8467.pdf')
    pa1=find_pages(f,'Table A1: Top fractiles income shares'); pa3=find_pages(f,'Table A3: Top fractiles income shares')
    pa1=[pa1[0],pa1[0]+1]; pa3=[pa3[0],pa3[0]+1]; print('w8467 pages',pa1,pa3)
    a1=share_table(f,pa1); a3=share_table(f,pa3)
    emit('PS_NBER8467_2001-09',a3,a1,'printed Tables A3 / A1 (appendix)','Table A3 col(3) P99-100','Table A1 col(3) P99-100')
    # QJE 2003
    f=os.path.join(d,'pikettyqje.pdf'); pq=find_pages(f,'TOP INCOME SHARES, 1913')
    print('qje pages',pq)
    pq=list(range(pq[0],pq[0]+3))
    ex,inc=qje_table2(f,pq)
    emit('PS_QJE_2003-02',inc,ex,'printed Table II','Table II col(11) Rank and share P99-100','Table II col(6) P99-100 excl CG')
    # OUP 2004
    f=os.path.join(d,'piketty-saezOUP04US.pdf')
    pa1=find_pages(f,'Table A1: Top fractiles income shares'); pa3=find_pages(f,'Table A3: Top fractiles income shares'); print('oup pages',pa1,pa3)
    a1=share_table(f,[pa1[0],pa1[0]+1]); a3=share_table(f,[pa3[0],pa3[0]+1])
    emit('PS_OUP04_2004-11',a3,a1,'printed Tables A3 / A1 (appendix)','Table A3 col(3) P99-100','Table A1 col(3) P99-100')
    with open(outp,'a',newline='',encoding='utf-8') as fh: csv.writer(fh).writerows(rows)
    import collections; c=collections.Counter(r[0] for r in rows)
    for k,v in c.items(): ys=[r[1] for r in rows if r[0]==k]; print(k,v,min(ys),max(ys), 'blank incl',sum(1 for r in rows if r[0]==k and not r[2]),'blank excl',sum(1 for r in rows if r[0]==k and not r[3]))
