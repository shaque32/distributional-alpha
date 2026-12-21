"""Independent reviewer recomputation of D and G and the 'recommended' cell count.
Usage: python3 -I compute_g.py <rows_dir> <break_classification.csv> <out_dir>
Inputs: rows_XX.csv produced by extract_rows.py from the raw BLS zips; the archivist's break classification
(used only as the link-status input, as the task allows)."""
import sys, csv, math, re, collections, glob
rows_dir, brk, out = sys.argv[1:4]
D = {}      # (vintage_year, code) -> dict
for f in sorted(glob.glob(rows_dir + '/rows_*.csv')):
    for r in csv.DictReader(open(f)):
        y = int(r['vintage'][1:])
        code = r['naics']
        try:
            p10 = float(r['h_pct10']); p50 = float(r['h_median'])
        except ValueError:
            p10 = p50 = None
        key = (y, code)
        assert key not in D, key
        D[key] = dict(r, p10=p10, p50=p50, D=(math.log(p50 / p10) if p10 and p50 else None))
true4 = lambda c: bool(re.fullmatch(r'\d{4}00', c)) and c[3] != '0'
# report non-true-4-digit rows per vintage
nt = collections.defaultdict(list)
cnt = collections.Counter()
for (y, c), v in D.items():
    cnt[y] += 1
    if not true4(c): nt[y].append(c)
for y in sorted(cnt):
    print(y, 'rows', cnt[y], 'true4', cnt[y] - len(nt[y]), 'non-true4', sorted(nt[y]), 'missing wage', sum(1 for (yy, c), v in D.items() if yy == y and v['D'] is None))
# link status
link = {}
for r in csv.DictReader(open(brk)):
    link[(int(r['from_vintage'][1:]), int(r['to_vintage'][1:]), r['from_code'])] = (r['status'], r['to_code'], r['evidence_tier'])
def chain(y, code):
    """Return list of (year, code) for y-3..y following same-scope links backward, or None with reason."""
    # links are keyed by from_code, so walk backward: find from_code whose to_code == current code
    seq = [(y, code)]
    cur = code
    for yy in (y - 1, y - 2, y - 3):
        cands = [(k, v) for k, v in link.items() if k[0] == yy and k[1] == yy + 1 and v[1] == cur]
        if not cands:
            # maybe link row exists for same code but not 'same'
            st = link.get((yy, yy + 1, cur))
            return None, f'link {yy}->{yy+1} for {cur}: {st[0] if st else "no row"}'
        ok = [(k, v) for k, v in cands if v[0] == 'same' and v[2] == 'A']
        if len(ok) != 1 or len(cands) != 1:
            return None, f'link {yy}->{yy+1} into {cur}: {[v[0] for k, v in cands]}'
        cur = ok[0][0][2]
        if (yy, cur) not in D or D[(yy, cur)]['D'] is None:
            return None, f'no row {yy} {cur}'
        if not true4(cur):
            return None, f'not true 4-digit {yy} {cur}'
        seq.append((yy, cur))
    return seq, ''
cells = []
excl = collections.Counter()
for y in range(2011, 2021):
    for (yy, c), v in sorted(D.items()):
        if yy != y: continue
        if not true4(c):
            excl[(y, 'not true 4-digit')] += 1; continue
        if v['D'] is None:
            excl[(y, 'no wage')] += 1; continue
        seq, why = chain(y, c)
        if seq is None:
            excl[(y, re.sub(r'\d{6}', 'X', why))] += 1; continue
        ds = [D[k]['D'] for k in seq]
        G = ds[0] - sum(ds[1:]) / 3
        cells.append((y, c, v['naics_title'], v['p10'], v['p50'], ds[0], G, '|'.join(f'{a}:{b}' for a, b in seq)))
w = csv.writer(open(out + '/review_cells.csv', 'w', newline=''))
w.writerow(['vintage', 'naics', 'title', 'p10', 'p50', 'D', 'G', 'chain'])
for c in cells: w.writerow([f'M{c[0]}', c[1], c[2], c[3], c[4], f'{c[5]:.6f}', f'{c[6]:.6f}', c[7]])
per = collections.Counter(c[0] for c in cells)
print('cells with G:', len(cells)); print('per vintage:', [per[y] for y in range(2011, 2021)])
print('distinct industries:', len({c[1] for c in cells}))
for k in sorted(excl): print('excl', k, excl[k])
# named checks
def show(y, c):
    v = D[(y, c)]; print(f'M{y} {c} {v["naics_title"]} row {v["sheet_row"]} member {v["member"]}: P10 {v["p10"]} P50 {v["p50"]} D {v["D"]:.6f}')
for y in (2016, 2017, 2018, 2019): show(y, '722500')
d = {y: D[(y, '722500')]['D'] for y in range(2015, 2020)}
print('restaurants G(M2018) =', round(d[2018] - (d[2015] + d[2016] + d[2017]) / 3, 6), ' G(M2019) =', round(d[2019] - (d[2016] + d[2017] + d[2018]) / 3, 6))
for y in (2017, 2018, 2019, 2020): show(y, '452000')
t = {y: D[(y, '452000')]['D'] for y in range(2017, 2021)}
print('Target 452000 G(M2020) =', f'{t[2020] - (t[2017] + t[2018] + t[2019]) / 3:.6f}')
for y in range(2011, 2023):
    print(y, [c for c in ('452000', '452100', '452200', '452300', '452900', '455000', '455100', '455200') if (y, c) in D])
