"""EDGAR full-text search, date-filtered at the server (enddt never after 2019-03-28).
Usage: python securities_fts.py out.csv startdt enddt forms 'query'   (SEC_UA from env, never logged)"""
import sys,os,json,time,csv,subprocess,urllib.parse
out,s,e,forms,q=sys.argv[1:6]
assert e<="2019-03-28"
rows=[];frm=0
while True:
    u="https://efts.sec.gov/LATEST/search-index?"+urllib.parse.urlencode(dict(q=q,dateRange="custom",startdt=s,enddt=e,forms=forms,**{"from":frm}))
    r=subprocess.run(["curl","-sS","-m","60","-A",os.environ["SEC_UA"],u],capture_output=True,text=True).stdout
    try: d=json.loads(r)
    except Exception:
        print("ERR",r[:200].replace(os.environ["SEC_UA"],"***"));
        time.sleep(3)
        break
    if "hits" not in d: print("nohits",str(d)[:200]); break
    tot=d["hits"]["total"]["value"]; H=d["hits"]["hits"]
    for h in H:
        x=h["_source"]; rows.append([x["file_date"],x["form"],h["_id"].split(":")[0],h["_id"].split(":")[1],"|".join(x["ciks"]),"|".join(x["display_names"])])
    frm+=len(H); time.sleep(.3)
    if not H or frm>=tot or frm>=9900: break
rows.sort()
with open(out,"a",newline="") as f: csv.writer(f).writerows(rows)
print(q,s,e,forms,"total",tot if 'tot' in dir() else None,"got",len(rows))
