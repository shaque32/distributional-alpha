"""Check named recall candidates: does a 2017 prospectus put subscription rights on a US exchange? auditor_miss.py CIK START END FORMS"""
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_efts import *
cik,s,e,forms=sys.argv[1:5]
r,t=search('"subscription rights"',s,e,forms=forms,ciks=cik,maxn=100);print("hits",t)
n=0
for fd,form,fid,_ in sorted(r):
    acc,fn=fid.split(":")
    txt=clean(get(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-','')}/{fn}"))
    h=ctx(txt,r"(subscription |ADS )?rights[^.]{0,200}(trad|list)[^.]{0,160}(New York Stock Exchange|NYSE|ticker|symbol)",80,120,2)
    if h: print(fd,form,acc,"|"," || ".join(x for _,x in h)[:700]);n+=1
    else: print(fd,form,acc,"no match")
    if n>=2: break
