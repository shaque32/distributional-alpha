# INCOME_TRACE (QUARANTINED: contains share values for two trace years only; keep from modelers)

Income data researcher, 2026-12-21. Extraction only; Y = incl minus excl is computed here for the two trace years purely to document the subtraction. No value is used elsewhere.

## 1. Two-year trace from a dated source (2013 and 2014 in the 2015 preliminary release)

Dated source: `sources/raw/saez/saez-UStopincomes-2015.pdf` (sha256 4a4d24fac66da9c61da60d4144c722aa135862d86b60266bd0a61aa6eca08b31). Printed: 'Striking it Richer ... (Updated with 2015 preliminary estimates) ... June 30, 2016'. Footnote 1 on p.1 names http://elsa.berkeley.edu/~saez/TabFig2015prel.xls. In-text it reports the top 1% share (incl. CG series, Figure 2) as 21.4% (2014) and 22.0% (2015), and 22.8% to 20.0% for 2012 to 2013 (in the discussion of the 2013 drop).

Workbook: `sources/raw/saez/TabFig2015prel.xls` (sha256 4ac6b3460d927108b94bcf5cf16473709c1724e60afca4f4dc2a2c6447bbff2c; OLE Last Saved and server Last-Modified 2016-10-26; Explanations r41 'In June 2016, we projected 2015 estimates').

| year | incl CG: Table A3, col D (P99-100), cell | excl CG: Table A1, col D (P99-100), cell | Y = incl - excl (pp) |
|---|---|---|---|
| 2013 | 20.006 (A3!D106) | 17.425 (A1!D106) | 2.581 |
| 2014 | 21.429 (A3!D107) | 17.985 (A1!D107) | 3.444 |

Definitions on each side (all from the workbook's own sheet notes and the OUP 2004 appendix text, A2 section): both: tax unit = family, US, gross market income on tax returns excl. government transfers, before individual income tax and employee payroll tax. Excl series (A1): ranked by income excl. realized capital gains; denominator = total income excl. CG (Table A0 col 4). Incl series (A3): ranked by income incl. full realized capital gains; denominator = total income incl. CG (A0 col 6). The two top-1% groups therefore differ in membership AND in denominator; Y is neither a wealth share nor the share of capital gains going to the rich. Table A2 (ranked excl., share of incl. income) is a third variant and is not used.

PDF vs workbook consistency (rounded to one decimal, code `code/` checks): 2012, 2013, 2014, 2015 values quoted in the June 30, 2016 note all agree with this workbook's A3 series. This corroborates the content but does NOT date the xls (note: the xls bytes are ~4 months newer than the note).

## 2. Revisions (2013 and 2014 across pre-seal vintages)

| vintage (known-public date; status) | 2013 incl / excl / Y | 2014 incl / excl / Y |
|---|---|---|
| TabFig2013prel (2015-01-25; inferred) | 20.081 / 17.542 / 2.539 (cells A3!D106, A1!D106) | not covered |
| TabFig2014prel (2015-07-04; inferred) | 20.081 / 17.542 / 2.539 | 21.24 / 17.846 / 3.394 (D107) |
| TabFig2015prel (2016-10-26; inferred) | 20.006 / 17.425 / 2.581 | 21.429 / 17.985 / 3.444 |
| TabFig2016 (2018-01-19; inferred) | 20.006 / 17.425 / 2.581 (unchanged) | 21.52 / 17.802 / 3.718 |
| TabFig2017prel (2018-06-28; inferred) | unchanged | unchanged vs TabFig2016 |

Revision recorded: 2013 was first estimated in TabFig2013prel (Jan 2015) and revised in TabFig2015prel (Y +0.042); 2014 first estimated in TabFig2014prel and revised twice (Y +0.050 in TabFig2015prel, +0.274 in TabFig2016). Per the study rule, the first verified pair is the target and later pairs are revision differences recorded separately; no revision travels backward.

Per-year first appearance (target years): 2013 pair first in TabFig2013prel; 2014 pair first in TabFig2014prel.


## 5. Earliest surviving vintage containing BOTH series, by year (batches)

QJE 2003 omitted as a duplicate of NBER 8467. Dates are 'known public' dates from data/release_chronology.csv (status: papers verified at month precision, workbooks inferred).

| first vintage | known-public date | status | years first covered |
|---|---|---|---|
| PS_NBER8467_2001-09 | 2001-09-30 | verified | 1913-1998 (86 years) |
| PS_OUP04_2004-11 | 2004-11-30 | verified | 1999-2002 (4 years) |
| TabFig2004prel | 2006-07-16 | inferred | 2003-2004 (2 years) |
| TabFig2005prel | 2007-04-27 | inferred | 2005 (1 years) |
| TabFig2006prel | 2008-06-17 | inferred | 2006 (1 years) |
| TabFig2007 | 2009-08-03 | inferred | 2007 (1 years) |
| TabFig2008 | 2010-07-17 | inferred | 2008 (1 years) |
| TabFig2010 | 2012-03-03 | inferred | 2009-2010 (2 years) |
| TabFig2011prel | 2013-01-31 | inferred | 2011 (1 years) |
| TabFig2012prel | 2013-09-03 | inferred | 2012 (1 years) |
| TabFig2013prel | 2015-01-25 | inferred | 2013 (1 years) |
| TabFig2014prel | 2015-07-04 | inferred | 2014 (1 years) |
| TabFig2015prel | 2016-10-26 | inferred | 2015 (1 years) |
| TabFig2016 | 2018-01-19 | inferred | 2016 (1 years) |
| TabFig2017prel | 2018-06-28 | inferred | 2017 (1 years) |

Flags: (i) 2009 and 2010 first appear together (TabFig2010, one batch); (ii) 1913-1998 come as one 2001 batch, 1999-2002 as the Nov 2004 batch, 2003-2004 as one TabFig2004prel batch; (iii) historical rows 1913-2002 are training rows only, never separate first releases; (iv) the incl-CG definition (denominator) differs between the 2001/2003/2004 papers (only capital gains going to the top 10% in the denominator, per the TabFig A3 note) and TabFig vintages (all capital gains in the denominator); the papers' excl series equals TabFig's (to 2 decimals) through 1994 but 1995-2001 differ, so pairs from the paper batches are not definition-consistent with TabFig pairs and are historical training rows with a break, not comparable first releases; (v) every TabFig vintage includes full-history rows; prel-vs-final revisions of the last year are visible for 2004, 2005, 2006 (only the last year changes in those pairs).

## 3. How dates were established (and limits)

Public-date convention in data/release_chronology.csv: papers: month printed on the document (month-end used, status verified at month precision). Workbooks: UTC date of the server Last-Modified of the exact bytes held (corroborated by embedded OLE 'Last Saved' time; these are hosting dates, recorded separately in date_evidence), status inferred. Earlier inferred first-release dates come from (a) the workbook's own Explanations sheet ('In <month year>, we ...'), (b) dated Saez notes that cite the workbook URL, (c) CBPP pages that cite TabFig2004prel/2005prel by file name. None is a contemporaneous third-party dated listing of the spreadsheet, so no TabFig vintage is 'verified'. Where the held bytes post-date the dated note (TabFig2006prel, 2011prel, 2014prel, 2015prel), the earlier inferred release is a possibility, not a verified fact; the known-public date is the later one (conservative for any lead-time claim).

## 4. Unresolved earlier-release questions

1. 2003 estimates: TabFig2004prel Explanations (r45) says estimates for 2003 were 'updated' in April 2006, so an earlier 2003 estimate was public (OLE Last Printed 2005-04-12 suggests spring 2005). No surviving file; the Nov 2004 paper ends in 2002. 'series updated to 2000/2002' (NBER record title, RePEc) points to further older data files. Probes of TabFig2000/2001/2002/2003 names returned 404; Wayback is blocked, so unresolved.
2. 2004: first posted ~April 2006 per in-document text; bytes held saved 2006-07-16. Earliest 2004 pair unverified.
3. 2005 prel: author date line 2007-03-12 / CBPP URL date 2007-03-29, bytes 2007-04-27. 2006 prel: note 2008-03-15, bytes 2008-06-17. 2014 prel: note 2015-06-25, bytes 2015-07-04. 2015 prel: note 2016-06-30, bytes 2016-10-26. 2011 prel: note 2013-01-23, bytes (server) 2013-01-31. For each, the exact content at the earlier date cannot be recovered; if the June 2016 TabFig2015prel differs from the October 2016 resave, first-release 2015 pair may differ.
4. 2016: no companion note and no 'TabFig2016prel'; Explanations say January 2018. Was there a mid-2017 preliminary release? Unknown.
5. 2009: no stand-alone release; 2009 and 2010 first appear together (TabFig2010, March 2012). Whether a 2009 estimate was posted earlier (TabFig2009?) is unresolved (404).
6. TabFig2012prel promised a 'January 2014' quasi-final revision; none found (TabFig2013prel appeared Jan 2015).
7. TabFig2017.xls and saez-UStopincomes-2017.pdf (server date 2019-03-02): withheld, borderline to the seal; 2017 first release is covered by TabFig2017prel (2018-06-28, inferred).
8. Atkinson-Piketty 2007 OUP book chapter and the published QJE data appendix files were not accessed (book not retrievable; QJE appendix not found). NBER w8467 and w11955 pages on nber.org were 403.
9. Whether any contemporaneous archived copy (Wayback) dates the spreadsheets: not testable (archive.org blocked by egress policy).
10. JEL09 workbook cites 'website of Emmanuel Saez, November 2008, Table A1' (excl CG only) and includes 2007; no Nov 2008 vintage with a 2007 estimate survives and the TabFig2007 note is dated Aug 2009. Possible earlier 2007 estimate; unresolved.
