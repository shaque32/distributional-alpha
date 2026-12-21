import os,time,urllib.request,urllib.error,hashlib,ssl,re,json,threading
UA=os.environ['SEC_UA']
ROOT='/home/user/wgs/raw/edgar/10k'
_last=[0.0]; _lock=threading.Lock()
def get(url,dest,tries=5):
    """fetch url to dest (cache). returns bytes. rate-limited ~2.5 req/s; never logs UA"""
    if os.path.exists(dest) and os.path.getsize(dest)>0:
        return open(dest,'rb').read()
    # date guard: only archive paths
    assert url.startswith('https://www.sec.gov/Archives/edgar/data/')
    for i in range(tries):
        with _lock:
            w=0.4-(time.time()-_last[0])
            if w>0: time.sleep(w)
            _last[0]=time.time()
        try:
            req=urllib.request.Request(url,headers={'User-Agent':UA,'Accept-Encoding':'identity'})
            with urllib.request.urlopen(req,timeout=60) as r:
                b=r.read()
            os.makedirs(os.path.dirname(dest),exist_ok=True)
            open(dest,'wb').write(b)
            return b
        except urllib.error.HTTPError as e:
            if e.code in (429,503,500,502): time.sleep(5*(i+1)); continue
            if e.code==404: return None
            raise
        except Exception as e:
            time.sleep(3*(i+1))
    return None
