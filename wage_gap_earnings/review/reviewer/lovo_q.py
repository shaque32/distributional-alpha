import sys, pandas as pd
qm = pd.read_csv(sys.argv[1], index_col=0)
for v in sorted(qm.modal_vintage.unique()):
    s = qm[qm.modal_vintage != v]; print(v, len(s), f"{s.d.mean():.6g}")
