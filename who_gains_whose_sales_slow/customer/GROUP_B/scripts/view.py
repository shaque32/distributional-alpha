import sys,csv,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import txt
urls={r[0]:r for r in csv.reader(open('/home/user/wgs/customer/GROUP_B/screen_urls.csv'))}
tg=list(csv.DictReader(open('/home/user/wgs/customer/GROUP_B/screen_targets.csv')))
a,b=int(sys.argv[1]),int(sys.argv[2])
PCT=re.compile(r'(?i)(\d{1,3}(\.\d)?\s?%|percent)')
for r in tg[a:b]:
    u=urls.get(r['cik'])
    print(f"=== [{tg.index(r)}] {r['cik']} {r['name']} SIC{r['sic'][:4]} {r['adsh']} nfil{r['nfil']}")
    if not u or not u[3] or u[3]=='None' or not os.path.exists(u[3]): print('NOFILE'); continue
    t=txt.totext(u[3]); i1=txt.item1(t,900)
    print(re.sub(r'\s+',' ',i1)[:int(sys.argv[3]) if len(sys.argv)>3 else 600])
    n=0
    for s in txt.kwsnips(t,60,110):
        if PCT.search(s) and re.search(r'(?i)united states|international|franchis|wholesale|residential|net sales|revenue',s):
            print('  >',s); n+=1
            if n>=int(sys.argv[4]) if len(sys.argv)>4 else n>=3: break
