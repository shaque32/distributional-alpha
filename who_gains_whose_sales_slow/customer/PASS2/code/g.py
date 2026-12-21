import sys,re,glob
# usage: g.py cik adsh-or-yy regex [width] [maxhits]
cik,a,pat=sys.argv[1:4]; w=int(sys.argv[4]) if len(sys.argv)>4 else 300; mx=int(sys.argv[5]) if len(sys.argv)>5 else 8
fs=glob.glob(f'/home/user/wgs/customer/PASS2/txt/{cik}_*{a}*.txt')
for f in sorted(fs):
    t=re.sub(r'\s+',' ',open(f).read()); print('###',f.split('/')[-1],len(t))
    last=-10**9;n=0
    for m in re.finditer(pat,t):
        if m.start()-last<w: continue
        last=m.start(); n+=1
        print('--',re.sub(r'\s+',' ',t[max(0,m.start()-w//2):m.end()+w]))
        if n>=mx: break
