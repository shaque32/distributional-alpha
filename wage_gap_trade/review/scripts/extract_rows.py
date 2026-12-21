"""Independent reviewer extraction: all-occupations (00-0000) rows from BLS OES nat4d workbooks.
Usage: python3 -I extract_rows.py <raw_dir> <out_csv> <vintage> [<vintage> ...]   (vintage like 08, 11, 20)
Reads the zip members directly (no use of archivist scripts/outputs)."""
import sys, zipfile, io, csv, re

def norm(h):
    return re.sub(r'[^a-z0-9_]', '', str(h).strip().lower())

def rows_from_xls(data):
    import xlrd
    wb = xlrd.open_workbook(file_contents=data)
    sh = wb.sheet_by_index(0)
    for r in range(sh.nrows):
        yield r + 1, [sh.cell_value(r, c) for c in range(sh.ncols)]

def rows_from_xlsx(data):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
        yield i, list(row)

def main():
    raw, out = sys.argv[1], sys.argv[2]
    vints = sys.argv[3:]
    w = csv.writer(open(out, 'w', newline=''))
    w.writerow(['vintage', 'zip', 'member', 'sheet_row', 'naics', 'naics_title', 'occ_code', 'occ_title',
                'group', 'i_group', 'own_code', 'tot_emp', 'h_pct10', 'h_median', 'annual_flag', 'ncols_header'])
    for v in vints:
        zname = f'{raw}/oesm{v}in4.zip'
        z = zipfile.ZipFile(zname)
        members = [m for m in z.namelist() if re.search(r'nat4d', m, re.I) and 'owner' not in m.lower()
                   and m.lower().endswith(('.xls', '.xlsx'))]
        members.sort()
        for m in members:
            data = z.read(m)
            it = rows_from_xlsx(data) if m.lower().endswith('.xlsx') else rows_from_xls(data)
            hdr = None
            for rn, row in it:
                if hdr is None:
                    hdr = [norm(x) for x in row]
                    idx = {h: i for i, h in enumerate(hdr)}
                    sys.stderr.write(f'{v} {m} header={hdr}\n')
                    continue
                def g(*names):
                    for n in names:
                        if n in idx:
                            return row[idx[n]]
                    return ''
                occ = str(g('occ_code')).strip()
                if occ != '00-0000':
                    continue
                naics = g('naics')
                if isinstance(naics, float):
                    naics = str(int(naics))
                w.writerow([f'M20{v}', zname.split('/')[-1], m, rn, str(naics).strip(), str(g('naics_title')).strip(), occ,
                            str(g('occ_title')).strip(), g('group', 'occ_group', 'o_group'), g('i_group'), g('own_code'),
                            g('tot_emp'), g('h_pct10'), g('h_median'), g('annual'), len(hdr)])
main()
