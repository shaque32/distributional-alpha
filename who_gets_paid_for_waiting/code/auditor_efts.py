"""EDGAR full-text search with server-side date filter; enddt can never pass 2018-12-31. search(q, start, end, forms, ciks) -> list of (file_date, form, id, names)."""
import sys,os,json,urllib.parse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
def search(q,start,end,forms="",ciks="",maxn=1000):
    assert end<="2018-12-31"
    rows=[];frm=0;tot=None
    while True:
        p=dict(q=q,dateRange="custom",startdt=start,enddt=end,**{"from":frm})
        if forms: p["forms"]=forms
        if ciks: p["ciks"]=ciks
        d=None
        for k in range(4):
            try:
                d=json.loads(get("https://efts.sec.gov/LATEST/search-index?"+urllib.parse.urlencode(p)));d["hits"];break
            except Exception: time.sleep(3)
        if d is None or "hits" not in d: return rows,None
        tot=d["hits"]["total"]["value"];H=d["hits"]["hits"]
        for h in H:
            x=h["_source"];rows.append((x["file_date"],x["form"],h["_id"],"|".join(x["display_names"])))
        frm+=len(H)
        if not H or frm>=tot or frm>=maxn: break
    return rows,tot
