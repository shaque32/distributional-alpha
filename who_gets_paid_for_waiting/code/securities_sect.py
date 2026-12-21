"""Print amount-redacted context around regexes from one EDGAR document. args: cik acc doc before after max regex..."""
import sys,importlib.util
g={}; src=open("/mnt/project-files/patient-buyer/code/securities_refine.py").read()
exec(src[:src.index("def work(d)")],g)
cik,acc,doc,a,b,n=sys.argv[1:7]
t=g["clean"](g["get"](f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-','')}/{doc}")); print("len",len(t))
for p in sys.argv[7:]:
    print("##",p)
    for c in g["ctx"](t,p,int(a),int(b),int(n)): print("  >",c)
