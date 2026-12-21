import csv,re,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import txt
B='/home/user/wgs/customer/GROUP_B/'
tg=list(csv.DictReader(open(B+'screen_targets.csv')))
urls={r[0]:r for r in csv.reader(open(B+'screen_urls.csv'))}
dec={}
for l in open(B+'decisions_screen.txt'):
    p=l.rstrip('\n').split('|')
    if len(p)<5: continue
    dec[int(p[0])]=p[1:]
rows=[];miss=[]
for i,r in enumerate(tg):
    d=dec.get(i)
    if not d: miss.append(i);continue
    u=urls[r['cik']];t=re.sub(r'\s+',' ',txt.totext(u[3]))
    try: m=re.search(d[2],t,re.I)
    except re.error: m=None
    if not m: q='';miss.append((i,'noanchor',d[2][:40]))
    else:
        s=max(0,m.start()-60);q=t[s:s+300]
    rows.append([r['cik'],r['name'],r['sic'][:4],r['adsh'],r['filed'],u[2],d[0],d[1],q])
w=csv.writer(open(B+'screen.csv','w',newline='',encoding='utf-8'))
w.writerow(['cik','name','sic','adsh','filed','url','decision','reason_code','evidence_quote']);w.writerows(rows)
print(len(rows),len(miss),miss[:60])
