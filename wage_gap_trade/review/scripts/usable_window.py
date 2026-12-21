"""Independent usable-window calculation for the recommended history.
Usage: python3 -I usable_window.py <nr_dir> <release_archive.htm> <sessions_csv>
Release dates: parsed from the BLS archive index (link file names) and confirmed inside each stored release page.
Sessions: (1) the event researcher's NYSE file, (2) my own rule-based NYSE calendar, compared."""
import sys, re, csv, html, datetime as dt
nr, arch, sess = sys.argv[1:4]
t = open(arch, errors='replace').read()
rel = {}
for m in re.finditer(r'href="[^"]*/ocwage_(\d{2})(\d{2})(\d{4})\.htm"[^>]*>\s*Occupational Employment and Wages, May (\d{4})', t):
    mm, dd, yy, v = m.groups()
    rel[int(v)] = dt.date(int(yy), int(mm), int(dd))
MONTHS = 'January February March April May June July August September October November December'.split()
for v in sorted(rel):
    d = rel[v]
    fn = f'{nr}/ocwage_{d:%m%d%Y}.htm'
    try:
        x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', open(fn, errors='replace').read())))
    except FileNotFoundError:
        print(v, d, 'release page not stored'); continue
    m = re.search(r'For release (\d{1,2}:\d{2}) ?([ap])\.m\. \(?(E[SD]T)\)?,? (\w+), (\w+) (\d{1,2}), (\d{4})', x, re.I)
    ok = m and dt.date(int(m.group(7)), MONTHS.index(m.group(5)) + 1, int(m.group(6))) == d
    print(f'M{v} release {d} {d:%a} page says: {m.group(0) if m else None} match={bool(ok)}')
# sessions file
S = [dt.date.fromisoformat(r['date']) for r in csv.DictReader(open(sess))]
Sset = set(S)
# own calendar
def nth(y, m, wd, n):
    d = dt.date(y, m, 1); d += dt.timedelta((wd - d.weekday()) % 7); return d + dt.timedelta(7 * (n - 1))
def last(y, m, wd):
    d = dt.date(y, m + 1, 1) - dt.timedelta(1) if m < 12 else dt.date(y, 12, 31)
    return d - dt.timedelta((d.weekday() - wd) % 7)
def easter(y):
    a = y % 19; b = y // 100; c = y % 100; d = b // 4; e = b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i = c // 4; k = c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451; mo = (h + l - 7 * m + 114) // 31; da = (h + l - 7 * m + 114) % 31 + 1
    return dt.date(y, mo, da)
def obs(d, newyear=False):
    if d.weekday() == 5: return None if newyear else d - dt.timedelta(1)   # NYSE: Sat New Year not observed
    if d.weekday() == 6: return d + dt.timedelta(1)
    return d
def hol(y):
    h = {obs(dt.date(y, 1, 1), True), nth(y, 1, 0, 3), nth(y, 2, 0, 3), easter(y) - dt.timedelta(2), last(y, 5, 0),
         obs(dt.date(y, 7, 4)), nth(y, 9, 0, 1), nth(y, 11, 3, 4), obs(dt.date(y, 12, 25))}
    if y >= 2022: h.add(obs(dt.date(y, 6, 19)))
    h |= {dt.date(2012, 10, 29), dt.date(2012, 10, 30), dt.date(2018, 12, 5)}
    h.discard(None); return h
def own(a, b):
    out = []; d = a
    H = set().union(*[hol(y) for y in range(a.year, b.year + 1)])
    while d <= b:
        if d.weekday() < 5 and d not in H: out.append(d)
        d += dt.timedelta(1)
    return out
def window(a, b, label):
    f = [d for d in S if a <= d <= b]; o = own(a, b)
    print(f'{label}: {a}..{b} calendar years={(b - a).days / 365.25:.4f} (incl. end day {((b - a).days + 1) / 365.25:.4f}) sessions file={len(f)} own calendar={len(o)} differ={sorted(set(f) ^ set(o))}')
    return f
first = rel[2011]; end = rel[2021] - dt.timedelta(1)
print('first G release', first, 'in sessions', first in Sset, '| M2021 release', rel[2021], '| last usable day', end, 'in sessions', end in Sset)
window(first, end, 'recommended usable window')
# per vintage validity windows
for v in range(2011, 2021):
    a = rel[v]; b = rel[v + 1] - dt.timedelta(1)
    f = [d for d in S if a <= d <= b]
    print(f'G(M{v}) valid {a}..{b} first session {f[0]} last {f[-1]} n={len(f)}')
window(rel[2008], first - dt.timedelta(1), 'warm-up M2008 release to day before first G')
window(rel[2021], dt.date(2023, 12, 29), 'after last G to seal')
