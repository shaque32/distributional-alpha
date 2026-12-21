import sys,csv,re,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sec
def main_doc(adsh,cik,idxhtml):
    t=idxhtml.decode('latin1')
    rows=re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S)
    best=None
    for r in rows:
        cells=re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)
        if len(cells)>=4:
            typ=re.sub('<.*?>','',cells[3]).strip()
            m=re.search(r'href="([^"]+)"',cells[2])
            if typ in('10-K','10-K405','10-K/A') and m and best is None:
                best=m.group(1)
    return best
def fetch(cik,adsh):
    nd=adsh.replace('-','')
    base=f'https://www.sec.gov/Archives/edgar/data/{int(cik)}/{nd}/'
    d=f'{sec.ROOT}/{int(cik)}/{adsh}'
    idx=sec.get(base+adsh+'-index.htm',d+'/index.htm')
    if idx is None: return None,None
    href=main_doc(adsh,cik,idx)
    if not href: return None,None
    href=href.split('?')[0]
    if href.startswith('/ix'): href=href.split('doc=')[-1]
    url=href if href.startswith('http') else 'https://www.sec.gov'+href
    fn=url.split('/')[-1]
    b=sec.get(url,d+'/'+fn)
    return url,d+'/'+fn
if __name__=='__main__':
    print(fetch(sys.argv[1],sys.argv[2]))
