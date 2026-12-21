import json,sys
S=json.load(open("/mnt/project-files/patient-buyer/data/auditor_sample_snippets.json"))
keys=sys.argv[3].split(",");w=int(sys.argv[4]);n=int(sys.argv[5])
for s in S[int(sys.argv[1]):int(sys.argv[2])]:
    r=s["csv"];print(f"\n=== row {s['row']} {r['name']} | {r['type']} filed {r['filed']} rec {r['record']} exp {r['expiry']}")
    for k in keys:
        for pos,x in s[k][:n]: print(f"  [{k}@{pos*100//s['len']}%] {x[:w]}")
