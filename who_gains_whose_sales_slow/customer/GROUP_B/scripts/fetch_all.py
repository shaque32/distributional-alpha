import sys,csv,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import fetch_main
B='/home/user/wgs/customer/GROUP_B/'
rows=list(csv.DictReader(open(B+'proceed_filings.csv')))
done=set()
if os.path.exists(B+'filing_urls.csv'): done={r[1] for r in csv.reader(open(B+'filing_urls.csv'))}
out=csv.writer(open(B+'filing_urls.csv','a',newline=''))
for r in rows:
    if r['adsh'] in done: continue
    try: url,path=fetch_main.fetch(r['cik'],r['adsh'])
    except Exception as e: url,path=None,None
    out.writerow([r['cik'],r['adsh'],url,path])
    open(B+'progress.txt','a').write(f"{r['cik']},{r['adsh']},fetched\n")
