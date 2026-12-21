"""Hand-reviewed inclusion: US-exchange-listed (NYSE/Nasdaq/Amex) transferable subscription rights with a stated expiry, 2001-2018.
Each key = issuer prefix + expiry month as parsed; reviewed against the redacted listing sentence. Input = pooled refined records."""
import json,csv,collections,datetime as D
INC="""2001 GABELLI EQ|BAY VIEW|WESTCORP|WFS|PENN TREATY|EXCO|CHART HOUSE|HYPERION|CNA|CCC INFO
2002 WFS|WESTCORP|GABELLI UTIL|HARRIS|LIBERTY MEDIA|GABELLI CONV|BOULDER GR
2003 V I TECH|REVLON|BOULDER TOT|FEDDERS|NEW AMERICA|GABELLI UTIL|NTL|1838|JAPAN EQ|BIOTIME
2004 UNITEDGLOBAL|CENTRAL EUROPE|GLOBAL INCOME|MEXICO|GABELLI UTIL|TECHNOLOGY INV
2005 GABELLI EQ|JAPAN SMALL|GREATER CHINA|dELiAs|CENTRAL EUROPE
2006 REVLON|HERCULES|USG|VITRO
2007 KOREA EQ|MEXICO|SWISS HELV|NEW AMERICA|HERZFELD
2008 FX REAL|ARES|MCG|GLADSTONE INV|Kohlberg|TICC|STANDARD PAC|GRIFFON|CANARGO|Gabelli Global Deal
2009 USA TECH|RIVUS|REEDS|Builders
2010 Ruths|PIMCO Income Strategy Fund II|PIMCO INCOME STRATEGY FUND|GREATER CHINA|General Fin|TEJON|EAGLE ROCK|GeoMet|Morgan Stanley China|CREDIT SUISSE HIGH|CONNS|STANLEY
2011 Grifols|GDL|Gabelli Health|GABELLI GLOBAL MULT|CENTRAL PAC|JAPAN SMALL|BlueLinx|Oilsands|Oxford|Blueknight|FIRST BANCORP|DIVIDEND|ICAHN
2012 Rouse|Avenue|SPECIAL OPP|GABELLI EQ|REAVES|MOTRICITY|DNP|Sears Home|HELIOS|McEwen|GABELLI UTIL
2013 CACHE|Avenue|GABELLI GLOBAL UTIL|Asia Ent|Gabelli Health|BIGLARI|DIVIDEND|UNITED BREW|Brookfield|Stereotaxis
2014 Gabelli Health|GABELLI MULT|PAR PET|SEVCON|BIGLARI|BioFuel|GABELLI EQ|HERZFELD|SEARS HOLD
2015 CENTER COAST|TATA|Brookfield|Seritage|DIVIDEND|REAVES
2016 EMPIRE RES|SPECIAL OPP|PAR PAC
2017 ICAHN|Sibanye|RMR|REAVES|LGL|TEJON|RIVERNORTH|KKR|Gabelli Global Small|NEW IRELAND|GABELLI EQ|DIVIDEND
2018 GDL|Cushing|GABELLI UTIL|TORTOISE|GABELLI CONV|FRANKLIN|RIVERNORTH|GABELLI GLOBAL UTIL|OI S.A"""
S=[]; 
for l in open("securities_refined.jsonl"):
    d=json.loads(l)
    if d["exp"] and d["acc"]!="0001144204-08-050921": S.append(d)  # Kohlberg Sept-2008 shelf, not an offering
S.sort(key=lambda r:r["date"])
rows=[]
SP=("GABELLI","GDL","PIMCO","BOULDER","BROOKFIELD","HELIOS","HYPERION")
for ln in INC.splitlines():
    y,k=ln.split(" ",1)
    for p in k.split("|"):
        c=[d for d in S if d["date"][:4]==y and d["name"].upper().startswith(p.upper()) and (p!="PIMCO INCOME STRATEGY FUND" or not d["name"].endswith("II"))]
        c=[d for d in c if d["exp"]]
        if not c: print("MISSING",y,p); continue
        c.sort(key=lambda d:(d["form"][:3]!="424" and d["form"]!="497",-d["transf"]))
        n=set()
        for d in c:
            if d["transf"]<1 and p not in("DIVIDEND",): continue
            m=d["exp"]
            if any(abs((D.date.fromisoformat(m)-D.date.fromisoformat(x)).days)<60 for x in n): continue
            n.add(m)
            N=d["name"]; fam=N
            if N.upper().startswith(("GABELLI","GDL")): fam="Gabelli"
            elif N.upper().startswith("PIMCO"): fam="PIMCO"
            elif N.upper().startswith("BOULDER"): fam="Boulder"
            elif N.upper().startswith(("WESTCORP","WFS")): fam="Westcorp/WFS"
            elif N.upper().startswith(("SEARS","SERITAGE")): fam="Sears/ESL"
            elif N.upper().startswith(("HYPERION","HELIOS","BROOKFIELD")): fam="Hyperion/Brookfield"
            elif N.upper().startswith("PAR P"): fam="Par"
            rows.append(dict(year=y,name=N,family=fam,type="fund" if d["form"]=="497" else "operating",filed=d["date"],form=d["form"],accession=d["acc"],cik=d["cik"].split("|")[0],record=d["rec"],expiry=m))
w=csv.DictWriter(open("securities_listed_rights_events.csv","w"),rows[0].keys()); w.writeheader(); w.writerows(rows)
print("year events fund operating families expiry-weeks")
for y in map(str,range(2001,2019)):
    r=[x for x in rows if x["year"]==y]; wk={D.date.fromisoformat(x["expiry"]).isocalendar()[:2] for x in r}
    print(y,len(r),sum(x["type"]=="fund" for x in r),sum(x["type"]!="fund" for x in r),len({x["family"] for x in r}),len(wk))
T=len(rows);print("total",T,"mean/yr",round(T/18,2)); c=collections.Counter(x["family"] for x in rows); print(c.most_common(8)); b=c.most_common(1)[0][1]; print("drop largest family",T-b,round((T-b)/18,2)); print("fund share",sum(x["type"]=="fund" for x in rows)/T)
print("years to 1000 at mean",round(1000/(T/18),0),"after drop",round(1000/((T-b)/18),0))
