"""Targeted redacted snippets from one sampled filing: auditor_probe.py ROW PATTERN [n] [width_after]"""
import sys,os,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
S={s["row"]:s for s in json.load(open("/mnt/project-files/patient-buyer/data/auditor_sample_snippets.json"))}
cache={}
def doc(row):
    raw=get(S[row]["url"]); body=raw[raw.find("<DOCUMENT>"):]; return clean(body[:body.find("</DOCUMENT>")])
for spec in sys.argv[1:]:
    row,pat,n,w=spec.split("::"); t=doc(int(row))
    print(f"--- row {row} /{pat}/")
    for pos,x in ctx(t,pat,100,int(w),int(n)): print(f"  @{pos*100//max(len(t),1)}% {x}")
