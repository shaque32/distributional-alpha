import re,csv
D=["Food at home","Food away from home","Alcoholic beverages","Other lodging","Electricity","Natural gas","Telephone services","Water and other public services","Personal services","Housekeeping supplies","Household furnishings and equipment","Apparel and services","Vehicle purchases (net outlay)","Gasoline and motor oil","Maintenance and repairs","Vehicle rental, leases, licenses, and other charges","Public transportation","Medical services","Drugs","Medical supplies","Fees and admissions","Audio and visual equipment and services","Pets, toys, hobbies, and playground equipment","Other entertainment supplies, equipment, and services","Personal care products and services","Reading","Education","Tobacco products and smoking supplies"]
NEC={"Food at home","Food away from home","Apparel and services","Electricity","Natural gas","Water and other public services","Telephone services"}
lines=open('/home/user/wgs/raw/ce/q.txt',encoding='utf-8').read().split('\n')
out=[]
for k in D:
    hits=[l for l in lines if l.strip().startswith(k) and re.search(r'\.{3,}|\s{3,}[\$\d]',l)]
    assert len(hits)==1,(k,hits)
    l=hits[0]
    nums=re.findall(r'-?\d[\d,]*\.?\d*|(?<=\s)\.\d',l[len(l.split('...')[0]):] if '...' in l else l)
    toks=l.split()
    vals=[t for t in toks if re.fullmatch(r'\$?-?[\d,]*\.?\d+',t)]
    q1,q2=float(vals[-5]),float(vals[-4])
    out.append((k,q1,q2,round((q1+q2)/100-0.213,4),1 if k in NEC else 0,l.strip()[:60]))
w=csv.writer(open('/home/user/wgs/customer/GROUP_A/ce_weights.csv','w',newline=''))
w.writerow(['category','q1_share_lowest20','q2_share_second20','H','necessity','source_row'])
for o in out: w.writerow(o)
for o in out: print(o[:5])
