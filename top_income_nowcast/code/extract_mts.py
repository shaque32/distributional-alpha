"""Extract Table 4 Individual Income Taxes (This Month, Gross Receipts) Withheld / Other
from original MTS PDFs. Run with: python3 -I code/extract_mts.py
Method: pdfplumber word coordinates. The 'This Month Gross Receipts' column right edge is taken from
the first numeric token on the 'Total--Individual Income Taxes' row; Withheld/Other values are the numeric
tokens on their own label rows whose right edge matches (footnote markers printed on separate lines or as
superscripts do not shift x1). Cross-check: Withheld + PECF + Other == Total gross (after stripping a glued footnote digit).
Never touches any file for a month later than September 2018."""
import re, json, hashlib, os, sys, glob
import pdfplumber

ROOT = "/home/user/distributional-alpha/top_income_nowcast"
RAW = f"{ROOT}/sources/raw/mts"
NUM = re.compile(r"^\(?-?[\d,]+\)?$|^\(\*\*\)$|^\.\.\.\.\.\.$")

def toint(s):
    s = s.replace(",", "")
    return int(s)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def find_page(pdf):
    for i, pg in enumerate(pdf.pages[:15]):
        t = pg.extract_text() or ""
        if re.search(r"T\s*able\s*4\.\s*Receipts of the U\.?\s*S\.?\s*Government", t, re.I) and re.search(r"Withheld", t):
            return i, t
    return None, None

def row_numbers(words, label_word, tol=3.5):
    top = label_word["top"]
    return [w for w in words if abs(w["top"] - top) <= tol and re.fullmatch(r"[\d,]+|\(\*\*\)", w["text"]) and w["x0"] > label_word["x1"]]

def extract(fn, raw=RAW):
    path = f"{raw}/{fn}"
    out = {"file": fn, "sha256": sha(path)}
    with pdfplumber.open(path) as pdf:
        meta = pdf.metadata
        out["pdf_creation_date"] = meta.get("CreationDate")
        out["n_pdf_pages"] = len(pdf.pages)
        idx, text = find_page(pdf)
        if idx is None:
            out["error"] = "Table 4 page not found"; return out
        out["page"] = idx + 1
        pg0 = pdf.pages[idx]
        out["table_title"] = text.split("\n")[0]
        # drop superscript footnote-marker characters (smaller than body text) so they cannot glue onto numbers
        from collections import Counter
        sizes = Counter(round(c["size"], 1) for c in pg0.chars if c["text"].strip())
        body = sizes.most_common(1)[0][0]
        out["body_font_size"] = body
        dropped = [c["text"] for c in pg0.chars if c["size"] < 0.8 * body and c["text"].strip() and 90 < c["top"] < 260]
        out["small_chars_dropped_in_header_zone"] = "".join(dropped)[:60]
        pg = pg0.filter(lambda o: o.get("object_type") != "char" or o["size"] >= 0.8 * body)
        words = pg.extract_words()
        # label words (labels may carry dot leaders in one token, e.g. 'Withheld.....')
        lab = [w for w in words if w["x0"] < 100]
        withheld = next((w for w in lab if w["text"].startswith("Withheld")), None)
        wi_top = withheld["top"]
        other = next((w for w in lab if w["text"].startswith("Other") and w["top"] > wi_top), None)
        pecf = next((w for w in lab if w["text"].startswith("Presidential") and w["top"] > wi_top), None)
        total = next((w for w in lab if w["text"].startswith("Total") and w["top"] > other["top"]), None)
        out["total_label_text"] = " ".join(w["text"] for w in words if abs(w["top"] - total["top"]) < 3 and w["x0"] < 235 and not set(w["text"]) <= set("."))
        def nums(lw, tol=3.5):
            r = [w for w in words if abs(w["top"] - lw["top"]) <= tol and re.fullmatch(r"[\d,]+|\(\*\*\)", w["text"]) and w["x0"] > 150]
            return sorted(r, key=lambda w: w["x0"])
        wn = nums(withheld)
        edge = wn[0]["x1"]
        out["col_edge_x1"] = round(edge, 1)
        tn = nums(total)
        out["total_gross_raw"] = tn[0]["text"]
        res = {}
        for name, lw in (("withheld", withheld), ("pecf", pecf), ("other", other)):
            c = [w for w in nums(lw) if abs(w["x1"] - edge) <= 8]
            res[name] = c[0]["text"] if c else None
            out[name + "_n_candidates"] = len(c)
        # current-fiscal-year-to-date gross (second numeric column on the row; used only for vintage-consistency checks)
        def fytd(lw):
            n_ = nums(lw)
            return n_[1]["text"] if len(n_) > 1 else None
        out["withheld_fytd_raw"], out["other_fytd_raw"] = fytd(withheld), fytd(other)
        def v(s):
            if s is None: return None
            if s == "(**)": return 0
            return toint(s)
        W, P, O, T = v(res["withheld"]), v(res["pecf"]), v(res["other"]), toint(tn[0]["text"])
        out["withheld_musd"], out["other_musd"], out["pecf_musd"] = W, O, P
        tot_ok = None
        if None not in (W, P, O):
            s_ = W + P + O
            if abs(s_ - T) <= 2: tot_ok = "sum_ok" if s_ == T else f"sum_ok_rounding({s_-T:+d})"
            else:
                ts = str(T).replace(",", "")
                alt = [int(ts[k:]) for k in (1, 2) if len(ts) > k]
                tot_ok = "sum_ok_after_total_marker_strip" if any(abs(s_ - a_) <= 2 for a_ in alt) else f"MISMATCH sum={s_} total={T}"
        out["sum_check"] = tot_ok
        out["total_gross_musd_as_printed"] = T
        out["withheld_raw"], out["pecf_raw"], out["other_raw"] = res["withheld"], res["pecf"], res["other"]
        # footnotes: text below the last table row, left of legend column
        offw = [w for w in words if re.match(r"Off-?[Bb]udget", w["text"]) and w["top"] > total["top"]]
        rows_bottom = max(w["bottom"] for w in offw) if offw else None
        fn_words = [w for w in words if rows_bottom and w["top"] > rows_bottom + 2]
        out["footnote_region_text"] = pg.crop((0, rows_bottom + 2, pg.width * 0.6, pg.height)).extract_text() if rows_bottom else None
        out["page_text_full"] = text
    return out

if __name__ == "__main__":
    files = sorted(os.path.basename(p) for p in glob.glob(f"{RAW}/mts*.pdf"))
    rows = []
    for fn in files:
        m = re.fullmatch(r"mts(\d\d)(\d\d)\.pdf", fn)
        yr = int(m.group(2)); yr += 1900 if yr > 50 else 2000
        if yr > 2018 or (yr == 2018 and int(m.group(1)) > 9):
            print("SEAL skip", fn); continue
        try:
            r = extract(fn)
        except Exception as e:
            r = {"file": fn, "error": repr(e)}
        r["year"], r["month"] = yr, int(m.group(1))
        rows.append(r)
        print(fn, r.get("page"), r.get("withheld_raw"), r.get("other_raw"), r.get("sum_check"), r.get("error", ""))
    json.dump(rows, open(f"{ROOT}/data/_extract_raw.json", "w"), indent=1)
    # prior-month files (May, August) for the vintage-consistency check
    prior = []
    for fn in sorted(os.path.basename(p) for p in glob.glob(f"{ROOT}/sources/raw/mts_prior_month/mts*.pdf")):
        m = re.fullmatch(r"mts(\d\d)(\d\d)\.pdf", fn); yr = int(m.group(2)); yr += 1900 if yr > 50 else 2000
        if yr > 2018: continue
        try: r = extract(fn, raw=f"{ROOT}/sources/raw/mts_prior_month")
        except Exception as e: r = {"file": fn, "error": repr(e)}
        r["year"], r["month"] = yr, int(m.group(1)); prior.append(r)
        print("prior", fn, r.get("withheld_musd"), r.get("other_musd"), r.get("sum_check"), r.get("error", ""))
    json.dump(prior, open(f"{ROOT}/data/_extract_prior_month.json", "w"), indent=1)
