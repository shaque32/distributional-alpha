"""Structural (non-price) flags for the 148 listed-rights events."""
import csv,json,re,time,collections
from concurrent.futures import ThreadPoolExecutor
g={}; src=open("/mnt/project-files/patient-buyer/code/securities_refine.py").read(); exec(src[:src.index("def work(d)")],g)
doc={json.loads(l)["acc"]:json.loads(l)["doc"] for l in open("securities_refined.jsonl")}
E=list(csv.DictReader(open("securities_listed_rights_events.csv")))
F={"dealer_mgr_or_affil_may_trade_or_exercise_rights":r"(dealer manager|soliciting dealer|underwriter)[^.]{0,200}(buy|purchase|acquire|exercis|bid for)[^.]{0,80}rights",
"standby_or_backstop":r"standby (purchas|agreement|commitment)|backstop",
"oversub_record_holders_only":r"(record date (share|stock)?holders?[^.]{0,120}(fully exercise|over-?subscri))|(purchasers? of rights|rights acquired in the secondary market|holders other than record date)[^.]{0,120}(not|only)",
"price_fixed_only_at_expiry":r"estimated subscription price|subscription price will be determined|final subscription price",
"agent_sells_foreign_holder_rights":r"(outside (of )?the united states|foreign (share|stock)?holders)[^.]{0,600}\.?[^.]{0,300}(sell|sale)[^.]{0,80}rights",
"holder_can_have_agent_sell":r"(subscription|rights) agent[^.]{0,160}(sell|sale)[^.]{0,80}rights",
"exercise_irrevocable":r"irrevocable|may not (be )?(cancel|revoke|rescind)|no right to (rescind|cancel)|cannot (be )?(revoke|cancel)"}
def work(e):
    t=g["clean"](g["get"](f"https://www.sec.gov/Archives/edgar/data/{int(e['cik'])}/{e['accession'].replace('-','')}/{doc[e['accession']]}")); time.sleep(.6)
    return {**{k:e[k] for k in("year","name","type","accession")},"len":len(t),**{k:bool(re.search(p,t,re.I)) for k,p in F.items()}}
with ThreadPoolExecutor(3) as ex: O=list(ex.map(work,E))
w=csv.DictWriter(open("securities_structure_flags.csv","w"),O[0].keys()); w.writeheader(); w.writerows(O)
for ty in("fund","operating"):
    r=[o for o in O if o["type"]==ty and o["len"]>3000]; print(ty,len(r),{k:sum(o[k] for o in r) for k in F})
