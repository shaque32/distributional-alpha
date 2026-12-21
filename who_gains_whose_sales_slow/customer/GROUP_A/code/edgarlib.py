import os,re,time,subprocess,hashlib,csv,html,sys
CACHE='/home/user/wgs/raw/edgar/10k'
_last=[0.0]
def _get(url,out):
    for attempt in range(6):
        d=0.4-(time.time()-_last[0])
        if d>0: time.sleep(d)
        _last[0]=time.time()
        r=subprocess.run(['curl','-s','-m','90','-A',os.environ['SEC_UA'],'-o',out,'-w','%{http_code}',url],capture_output=True,text=True)
        code=r.stdout.strip()
        if code=='200': return 200
        if code in('429','503','000','500','502','504'):
            time.sleep(2**attempt*2); continue
        return int(code) if code.isdigit() else 0
    return 0
def idx_url(cik,adsh): return f'https://www.sec.gov/Archives/edgar/data/{int(cik)}/{adsh.replace("-","")}/{adsh}-index.htm'
def fetch(cik,adsh,filed=None):
    """returns (text_path, doc_url) for the main 10-K doc; caches raw html and text"""
    base=f'{CACHE}/{int(cik)}_{adsh}'
    meta=base+'.meta'
    if os.path.exists(meta) and os.path.exists(base+'.txt'):
        return base+'.txt',open(meta).read().strip()
    ip=base+'.index.htm'
    if not os.path.exists(ip):
        c=_get(idx_url(cik,adsh),ip)
        if c!=200: return None,f'index_http_{c}'
    t=open(ip,encoding='utf-8',errors='replace').read()
    rows=re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S)
    doc=None
    for r in rows:
        m=re.search(r'<a href="([^"]+)"[^>]*>',r)
        tds=re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)
        if m and len(tds)>=4 and re.sub('<[^>]+>','',tds[3]).strip() in('10-K','10-K405','10-KT'):
            doc=m.group(1);break
    if not doc: return None,'no_main_doc'
    url='https://www.sec.gov'+doc if doc.startswith('/') else doc
    url=re.sub(r'^https://www.sec.gov/ix\?doc=','https://www.sec.gov',url)
    hp=base+'.html'
    if not os.path.exists(hp):
        c=_get(url,hp)
        if c!=200: return None,f'doc_http_{c}'
    raw=open(hp,'rb').read()
    open(base+'.sha256','w').write(hashlib.sha256(raw).hexdigest()+'\n')
    txt=html2text(raw.decode('utf-8',errors='replace'))
    open(base+'.txt','w').write(txt)
    open(meta,'w').write(url+'\n')
    return base+'.txt',url
def _cell(m):
    inner=re.sub(r'(?i)<br\s*/?>|</?p[^>]*>|</?div[^>]*>|</?h\d[^>]*>|</?li[^>]*>',' ',m.group(2))
    return m.group(1)+inner+m.group(3)
def html2text(h):
    h=h.replace('\r',' ').replace('\n',' ')
    h=re.sub(r'(?is)<(script|style).*?</\1>','',h)
    h=re.sub(r'(?is)(<t[dh][^>]*>)(.*?)(</t[dh]>)',_cell,h)
    h=re.sub(r'(?i)</(tr)>','\n',h)
    h=re.sub(r'(?i)</(td|th)>',' | ',h)
    h=re.sub(r'(?i)<br\s*/?>|</p>|</div>|</h\d>|</li>','\n',h)
    h=re.sub(r'<[^>]+>',' ',h)
    h=html.unescape(h).replace('\xa0',' ')
    h=re.sub(r'[ \t]+',' ',h)
    h=re.sub(r'(\|\s*)+\|','|',h)
    h=re.sub(r'\n\s*\n+','\n',h)
    return h
