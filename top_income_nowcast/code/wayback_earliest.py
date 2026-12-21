"""Query the Internet Archive availability API for the earliest capture of each MTS URL pattern (timestamp hint 1996-01-01 so the 'closest' snapshot is the earliest).
SEAL: any snapshot timestamp >= 20190329 is discarded unseen (metadata only, nothing fetched). Only 1998-2018 monthly files are queried.
Run: python3 -I code/wayback_earliest.py"""
import json, time, urllib.request, urllib.parse, os, datetime
ROOT="/home/user/distributional-alpha/top_income_nowcast"
PATS=["http://www.fms.treas.gov/mts/{f}","http://fms.treas.gov/mts/{f}","https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/{f}","https://fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/{f}","https://www.fiscal.treasury.gov/files/reports-statements/mts/{f}","https://fiscal.treasury.gov/files/reports-statements/mts/{f}"]
res={}
log=open(f"{ROOT}/logs/url_attempts.tsv","a")
for y in range(1998,2019):
    for m in (6,9):
        f=f"mts{m:02d}{y%100:02d}.pdf"; best=None; tries=[]
        for p in PATS:
            u=p.format(f=f)
            q="https://archive.org/wayback/available?"+urllib.parse.urlencode({"url":u.split("://",1)[1],"timestamp":"19960101"})
            try:
                d=json.load(urllib.request.urlopen(urllib.request.Request(q,headers={"User-Agent":"research-retrieval/1.0"}),timeout=60))
                snap=d.get("archived_snapshots",{}).get("closest")
                ts=snap["timestamp"] if snap else None
                status="no_snapshot" if not snap else ("discarded_seal" if ts>="20190329" else "snapshot_ok")
                if snap and ts<"20190329":
                    tries.append({"pattern":u,"timestamp":ts,"snapshot_url":snap["url"],"http":snap.get("status")})
            except Exception as e:
                status="error:"+repr(e)[:60]; ts=None
            log.write(f"{datetime.datetime.utcnow():%Y-%m-%dT%H:%M:%SZ}\t{q}\t200\tapplication/json\t\twayback_availability_{status}\t{('capture '+ts) if ts and status!='discarded_seal' else ''}\n")
            time.sleep(0.25)
        tries.sort(key=lambda t:t["timestamp"])
        res[f"{y}-{m:02d}"]=tries
        print(y,m,tries[0]["timestamp"] if tries else None, tries[0]["pattern"] if tries else "")
json.dump(res,open(f"{ROOT}/data/_wayback_earliest.json","w"),indent=1)
