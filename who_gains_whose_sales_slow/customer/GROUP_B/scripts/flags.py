import sys,csv,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import g
PATS={'CAN':r'\bCanad(?:a|ian)\b','INTL':r'international (?:segment|stores|operations|sales|revenue|business|division|franchise)|outside (?:of )?the (?:u\.s\.|united states)|(?:united kingdom|europe|mexico|japan|china)\b',
'WHL':r'wholesale (?:segment|sales|business|operations|revenue|division|customers)|(?:sales|sells) to (?:wholesale|retailers)','FRN':r'\bfranchis(?:e|ee|ees|ed|ing)\b','LIC':r'licens(?:e|ing) (?:revenue|income|fees)|licensed (?:departments|shops)|leased (?:shoe )?departments'}
def run(fs):
    for f in fs:
        if f['adsh'] not in g.U or g.U[f['adsh']][3] in ('','None'): print(f['cik'],f['adsh'],'NOFILE');continue
        t=g.T(f['adsh'])
        c={k:len(re.findall(p,t,re.I)) for k,p in PATS.items()}
        st=re.search(r'(\d[\d,]*) (?:stores|locations|clubs|theatres|theaters|salons|studios)[^.]{0,80}?\b(\d+) states',t,re.I)
        print(f['cik'],f['adsh'],f['filed'],' '.join(f'{k}{v}' for k,v in c.items()),'|',st.group(0)[:90] if st else '')
if __name__=='__main__':
    ciks=set(sys.argv[1:])
    run([f for f in g.F if f['cik'] in ciks])
