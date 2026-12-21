# NYSE regular-session calendar built from rules (used only for counting sessions between wage releases; no prices).
import datetime as dt
def easter(y):
    a=y%19;b=y//100;c=y%100;d=b//4;e=b%4;f=(b+8)//25;g=(b-f+1)//3;h=(19*a+b-d-g+15)%30;i=c//4;k=c%4;l=(32+2*e+2*i-h-k)%7;m=(a+11*h+22*l)//451
    mo=(h+l-7*m+114)//31;da=((h+l-7*m+114)%31)+1
    return dt.date(y,mo,da)
def nth_wd(y,m,wd,n):
    d=dt.date(y,m,1); 
    while d.weekday()!=wd: d+=dt.timedelta(1)
    return d+dt.timedelta(7*(n-1))
def last_wd(y,m,wd):
    d=dt.date(y+(m==12),(m%12)+1,1)-dt.timedelta(1)
    while d.weekday()!=wd: d-=dt.timedelta(1)
    return d
def obs(d):
    if d.weekday()==5: return d-dt.timedelta(1)
    if d.weekday()==6: return d+dt.timedelta(1)
    return d
def holidays(y):
    H=set()
    H.add(obs(dt.date(y,1,1)))
    if y>=1998: H.add(nth_wd(y,1,0,3))
    H.add(nth_wd(y,2,0,3)); H.add(easter(y)-dt.timedelta(2)); H.add(last_wd(y,5,0))
    if y>=2022: H.add(obs(dt.date(y,6,19)))
    H.add(obs(dt.date(y,7,4))); H.add(nth_wd(y,9,0,1)); H.add(nth_wd(y,11,3,4)); H.add(obs(dt.date(y,12,25)))
    return H
SPECIAL={dt.date(2004,6,11),dt.date(2007,1,2),dt.date(2012,10,29),dt.date(2012,10,30),dt.date(2018,12,5),dt.date(2025,1,9)}
_cache={}
def is_session(d):
    if d.weekday()>=5 or d in SPECIAL: return False
    y=d.year
    if y not in _cache: _cache[y]=holidays(y)|holidays(y+1)  # next-year Jan 1 observed on Dec 31 handled below
    if d in _cache[y]: return False
    if d.month==12 and d.day==31 and d.weekday()==4 and dt.date(y+1,1,1).weekday()==5: return True  # NYSE trades Dec 31 when Jan 1 is Saturday
    return True
def sessions(start,end):  # inclusive
    d=start;n=0;out=[]
    while d<=end:
        if is_session(d): out.append(d)
        d+=dt.timedelta(1)
    return out
def prev_session(d):
    d-=dt.timedelta(1)
    while not is_session(d): d-=dt.timedelta(1)
    return d
def next_session(d):
    while not is_session(d): d+=dt.timedelta(1)
    return d
