import sys, math, numpy as np, pandas as pd
from scipy import stats
qm = pd.read_csv(sys.argv[1], index_col=0)
d = qm.d
# variant: leading 2-quarter M2012 group merged forward into M2013 (no preceding group exists)
grp = [list(d.index[0:6]), list(d.index[6:10]), list(d.index[10:14]), list(d.index[14:19])]
gm = np.array([d.loc[g].mean() for g in grp]); k = len(gm)
se = gm.std(ddof=1)/math.sqrt(k); tc = stats.t.ppf(.975, k-1)
print([f"{x:.6g}" for x in gm], f"mean {gm.mean():.6g} se {se:.6g} ci [{gm.mean()-tc*se:.6g}, {gm.mean()+tc*se:.6g}] primary-centred [{d.mean()-tc*se:.6g}, {d.mean()+tc*se:.6g}]")
