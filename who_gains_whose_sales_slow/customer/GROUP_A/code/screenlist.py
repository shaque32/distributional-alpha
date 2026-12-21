import csv
G='/home/user/wgs/customer/'
cands=[r for r in csv.DictReader(open(G+'candidates.csv')) if r['group']=='A']
fil=list(csv.DictReader(open(G+'candidate_10k_filings.csv')))
by={}
for f in fil: by.setdefault(f['cik'],[]).append(f)
def screening(cik):
    L=sorted(by[cik],key=lambda f:f['filed'])
    pre=[f for f in L if f['filed']<='2012-04-01']
    return pre[-1] if pre else L[0]
if __name__=='__main__':
    n=0
    for c in cands:
        s=screening(c['cik']); n+=1
    print(n, sum(len(by[c['cik']]) for c in cands))
