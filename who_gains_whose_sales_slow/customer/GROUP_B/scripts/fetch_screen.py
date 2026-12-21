import sys,csv,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import fetch_main
rows=list(csv.DictReader(open('/home/user/wgs/customer/GROUP_B/screen_targets.csv')))
out=csv.writer(open('/home/user/wgs/customer/GROUP_B/screen_urls.csv','a',newline=''))
done={l.split(',')[0] for l in open('/home/user/wgs/customer/GROUP_B/progress.txt')} if os.path.exists('/home/user/wgs/customer/GROUP_B/progress.txt') else set()
for r in rows:
    try: url,path=fetch_main.fetch(r['cik'],r['adsh'])
    except Exception as e: url,path=None,None
    out.writerow([r['cik'],r['adsh'],url,path]); 
    open('/home/user/wgs/customer/GROUP_B/progress.txt','a').write(f"{r['cik']},screen_fetch\n")
