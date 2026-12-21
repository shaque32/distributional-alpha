"""L1 record search: EDGAR full text, 2001-01-01..2018-12-31 only."""
import sys; sys.path.insert(0,"/mnt/project-files/patient-buyer/code")
from auditor_efts import *
for q in ['"sufficient funds to exercise" "liquidate" "expiration"','"sell out" "expiring options" "insufficient"','"close out" "expiring options" "buying power"','"expiring options" "liquidate" "customer" "exercise"','"expiration day" "liquidate" "option positions" "brokerage" "insufficient equity to exercise"','"do-not-exercise" "insufficient funds" broker','"mini options" "delist"','"exercise by exception" "threshold"']:
    r,t=search(q,"2001-01-01","2018-12-31",maxn=40); print("\n##",q,t)
    for fd,form,fid,n in sorted(r)[:12]: print("  ",fd,form,n[:50],fid[:60])
