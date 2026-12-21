"""Reviewer check of break_classification 'changed'/'same' claims against the BLS QCEW revision tables.
Usage: python3 -I check_breaks.py <cew_dir> <break_csv> <rows_dir>"""
import sys, xlrd, csv, collections, glob
cew, brk, rows_dir = sys.argv[1:4]
def code(v):
    if isinstance(v, float): v = str(int(v))
    return str(v).strip()
def load(fn, sheet, c_from, c_to, c_type=0, start=2):
    sh = xlrd.open_workbook(fn).sheet_by_name(sheet)
    out = []
    for r in range(start, sh.nrows):
        t = str(sh.cell_value(r, c_type)).strip(); a = code(sh.cell_value(r, c_from)); b = code(sh.cell_value(r, c_to))
        if a or b: out.append((t, a, b))
    return out
def analyse(pairs, label):
    # union-find over 4-digit groups joined by any 6-digit pair that crosses groups
    cross = collections.defaultdict(set); touched = collections.defaultdict(set)
    for t, a, b in pairs:
        if len(a) == 6: touched[a[:4]].add(t)
        if len(b) == 6: touched[b[:4]].add(t)
        if len(a) == 6 and len(b) == 6 and a[:4] != b[:4]:
            cross[a[:4]].add(b[:4]); cross[b[:4]].add(a[:4])
    print(label, 'pairs', len(pairs), 'groups touched', len(touched), 'groups with cross-group 6-digit ties:', {k: sorted(v) for k, v in sorted(cross.items())})
    return cross, touched
p12 = load(cew + '/naics-2012-revision-table.xls', 'NAICS 2012 changes', 1, 3)
x12, t12 = analyse(p12, 'R12')
p17 = load(cew + '/naics2017.xls', 'NAICS Comparison Table ', 1, 3, start=3)
x17, t17 = analyse(p17, 'R17')
B = list(csv.DictReader(open(brk)))
for fv, x, t, pairs in (('M2011', x12, t12, p12), ('M2016', x17, t17, p17)):
    claimed = sorted(r['from_code'][:4] for r in B if r['from_vintage'] == fv and r['status'] == 'changed')
    mine = sorted(x)
    same = {r['from_code'][:4] for r in B if r['from_vintage'] == fv and r['status'] == 'same'}
    print(fv, 'archivist changed:', claimed)
    print(fv, 'my cross-group set:', mine)
    print(fv, 'cross-group codes classified same by archivist:', sorted(set(mine) & same))
    print(fv, 'archivist changed not in my cross-group set:', sorted(set(claimed) - set(mine)))
    print(fv, 'same-classified groups touched by within-group revisions:', len(same & set(t)), ' untouched:', len(same - set(t)))
# five 'same' spot checks per transition: list every table row under the group
import random
random.seed(20261221)
for fv, t, pairs in (('M2011', t12, p12), ('M2016', t17, p17)):
    same = sorted(r['from_code'][:4] for r in B if r['from_vintage'] == fv and r['status'] == 'same')
    touched_same = [s for s in same if s in t]
    pick = random.sample(touched_same, min(3, len(touched_same))) + random.sample([s for s in same if s not in t], 2)
    for g in pick:
        rows = [(tt, a, b) for tt, a, b in pairs if a[:4] == g or b[:4] == g]
        print(fv, 'same-check', g, 'table rows:', rows if rows else 'none (no listed 6-digit change)')
# employment-ratio claims from my own extraction
E = {}
for f in glob.glob(rows_dir + '/rows_*.csv'):
    for r in csv.DictReader(open(f)):
        try: E[(r['vintage'], r['naics'])] = float(r['tot_emp'])
        except ValueError: pass
for c, a, b in (('525100', 'M2012', 'M2013'), ('525900', 'M2012', 'M2013'), ('713200', 'M2013', 'M2014'), ('624100', 'M2016', 'M2017'), ('452100', 'M2015', 'M2016')):
    print(c, a, E.get((a, c)), b, E.get((b, c)), 'ratio', round(E[(b, c)] / E[(a, c)], 3) if (a, c) in E and (b, c) in E else None)
# any other large employment jumps among recommended links (not flagged)?
ys = [f'M{y}' for y in range(2008, 2021)]
for i in range(len(ys) - 1):
    for (v, c), e in sorted(E.items()):
        if v == ys[i] and (ys[i + 1], c) in E and e > 0:
            r = E[(ys[i + 1], c)] / e
            if r < 0.5 or r > 2: print('jump', ys[i], ys[i + 1], c, round(r, 2))
        if v == ys[i] and (ys[i + 1], c) in E and e > 0 and (E[(ys[i + 1], c)] / e < 0.75 or E[(ys[i + 1], c)] / e > 1.33) and ys[i] not in ('M2019',):
            print('  moderate', ys[i], ys[i + 1], c, round(E[(ys[i + 1], c)] / e, 2))
