"""Withdrawn registrations (form RW) mentioning a rights offering, 2001-2018, and recall test sources."""
import sys,os,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_efts import *
P="/mnt/project-files/patient-buyer/data/"
r,t=search('"rights offering"',"2001-01-01","2018-12-31",forms="RW",maxn=2000)
print("RW hits",t,len(r))
u={}
for fd,form,fid,n in r: u.setdefault((n,fd[:4]),(fd,form,fid))
print("distinct filer-years",len(u))
print(sorted(collections.Counter(k[1] for k in u).items()))
json.dump(r,open(P+"auditor_rw_hits.json","w"))
