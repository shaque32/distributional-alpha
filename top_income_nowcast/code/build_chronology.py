"""Build data/release_chronology.csv from downloaded raw files + recorded evidence.
Run: python -I code/build_chronology.py <study_root>
public_date rule: date known public for the exact bytes held = UTC date of server Last-Modified (corroborated by OLE 'Last Saved'),
or month-end of the printed month for papers. Earlier inferred release dates are recorded in date_evidence only."""
import sys, os, csv, hashlib, re, email.utils
root=sys.argv[1]
S='sources/raw/saez/'; P='sources/raw/papers/'
def sha(p): return hashlib.sha256(open(os.path.join(root,p),'rb').read()).hexdigest()
def lm(p):
    for l in open(os.path.join(root,p+'.headers'),encoding='latin-1'):
        if l.lower().startswith('last-modified'):
            return email.utils.parsedate_to_datetime(l.split(':',1)[1].strip()).strftime('%Y-%m-%d')
cov={}
for r in csv.DictReader(open(os.path.join(root,'sealed/topshares_vintages.csv'))):
    if r['top1_incl_cg'] and r['top1_excl_cg']:
        c=cov.setdefault(r['vintage_id'],[]); c.append(int(r['year']))
TF_DEF=("Tax unit=family (tax unit incl. non-filers imputed at 20% of avg filer income in denominator); US; income=gross market income on tax returns excl. government transfers, "
 "before individual income and employee payroll taxes. EXCL series (Table A1 col P99-100): units ranked by income excl. realized capital gains; share of total income excl. CG (Table A0 col 4). "
 "INCL series (Table A3 col P99-100): units ranked by income incl. full realized capital gains; share of total income incl. CG (Table A0 col 6). Groups can differ in membership. "
 "Table A2 (ranked excl. CG, share of incl.-CG income) is NOT used. Years to 2001 from public-use micro-data; 2002+ from tabulated IRS statistics. ")
rows=[]
def tf(vid,fn,title,evidence,note,pdf=None):
    y=cov[vid]
    rows.append([vid,title,lm(S+fn),'inferred',evidence+f" HOSTING: server Last-Modified {lm(S+fn)} (hosting date, recorded separately; not a publication date).",
      'https://eml.berkeley.edu/~saez/'+fn,S+fn,sha(S+fn),min(y),max(y),'yes','Table A3, column P99-100 (D), rows per year (cell refs in sealed/topshares_vintages.csv)',
      'Table A1, column P99-100 (D), rows per year',TF_DEF+note])
tf('TabFig2004prel','TabFig2004prel.xls','Piketty-Saez US top income tables, 2004 preliminary workbook (TabFig2004prel.xls)',
 "In-workbook Explanations r45: 'In April of year 2006, we used the preliminary IRS statistics to extend ... up to year 2004, update the previous estimates for year 2003'. OLE Last Saved 2006-07-16; OLE Last Printed 2005-04-12. Third-party: CBPP page 'Revised October 13, 2006' (URL date 7-10-06) cites file name TabFig2004prel.xls. No dated listing of the xls itself; inferred first release no earlier than ~April 2006 per in-document text; an earlier 2003 estimate is implied (unresolved).",
 "Last year (2004) from preliminary IRS statistics; 2003 first appears here among surviving vintages. Years new vs OUP04 paper: 2003-2004.")
tf('TabFig2004','TabFig2004.xls','Piketty-Saez US top income tables, 2004 final-statistics workbook (TabFig2004.xls)',
 "In-workbook r45: 'In September 2006, we used the final tabulated IRS statistics to obtain better estimates for year 2004' (r1 header 'Revised 9/8/2004' is stale). OLE Last Saved 2006-09-12. CBPP (Revised 2006-10-13) says authors revised 2004 estimates in September 2006. Date inferred (author statement; no contemporaneous dated listing of file).",
 "Revises 2004 only relative to TabFig2004prel (top1 pair).")
tf('TabFig2005prel','TabFig2005prel.xls','Piketty-Saez US top income tables, 2005 preliminary workbook (TabFig2005prel.xls)',
 "In-workbook r1 'Revised 3/12/2007'; r45 'In March 2007, we used the preliminary tabulated IRS statistics to obtain estimates for year 2005'. OLE Last Saved 2007-04-27 (Last Printed 2007-03-29). CBPP page (URL 3-29-07, marked 'Revised October 24, 2007') cites file name TabFig2005prel.xls. Inferred first release ~2007-03-12 (author's date line), bytes held known public 2007-04-27.",
 "New year: 2005 (preliminary).")
tf('TabFig2005','TabFig2005.xls','Piketty-Saez US top income tables, 2005 final-statistics workbook (TabFig2005.xls)',
 "In-workbook r1 'Revised 8/9/2007'; r45 'In August 2007, we used the final tabulated IRS statistics to revise estimates for year 2005'. OLE Last Saved 2007-09-12 (= server date). CBPP 'Revised October 24, 2007' says 2005 estimates were updated. Inferred first release ~2007-08-09; known public 2007-09-12.",
 "Revises 2005 only vs TabFig2005prel.")
tf('TabFig2006prel','TabFig2006prel.xls','Piketty-Saez US top income tables, 2006 preliminary workbook (TabFig2006prel.xls)',
 "Dated companion note saez-UStopincomes-2006prel.pdf printed 'March 15, 2008' cites http://elsa.berkeley.edu/~saez/TabFig2006prel.xls (PDF dates the note, not the xls bytes). In-workbook r1 'Revised 6/15/2008'; r49 'In March 2008, we used the preliminary tabulated IRS statistics to provide preliminary estimates for year 2006'; r46 June 2008 CPI-U-RS change. OLE Last Saved 2008-06-17. Inferred first release ~2008-03-15; bytes held known public 2008-06-17 (post-dates the note: possible content difference, unresolved).",
 "New year: 2006 (preliminary). Bytes held are a June 2008 resave (deflator change affects income levels, not shares by design).")
tf('TabFig2006','TabFig2006.xls','Piketty-Saez US top income tables, 2006 final-statistics workbook (TabFig2006.xls)',
 "In-workbook r1 'Revised 7/3/2008'; r47 'In July 2008, we used the final statistics for year 2006 made available by the IRS'. OLE Last Saved 2008-07-04 UTC (= server). Inferred (author statement only).",
 "Revises 2006 vs TabFig2006prel.")
tf('TabFig2007','TabFig2007.xls','Piketty-Saez US top income tables, 2007 workbook (TabFig2007.xls)',
 "Companion note saez-UStopincomes-2007.pdf printed 'August 5, 2009' cites http://elsa.berkeley.edu/~saez/TabFig2007.xls. In-workbook r1 'Revised 8/3/2009'; r47 'In August 2009, we used the final statistics for year 2007'. OLE Last Saved 2009-08-03 (= server). Dates concordant but all author-produced; inferred.",
 "New year: 2007 (final tabulations).")
tf('TabFig2008','TabFig2008.xls','Piketty-Saez US top income tables, 2008 workbook (TabFig2008.xls)',
 "Companion note saez-UStopincomes-2008.pdf printed 'July 17, 2010' cites TabFig2008.xls. In-workbook r1 'Revised 7/17/2010'; r40 'In July 2010 ... year 2008'. OLE Last Saved 2010-07-17 (= server). Concordant author-produced dates; inferred.",
 "New year: 2008.")
tf('TabFig2010','TabFig2010.xls','Piketty-Saez US top income tables, 2009-2010 workbook (TabFig2010.xls)',
 "Companion note saez-UStopincomes-2010.pdf printed 'March 2, 2012' ('Updated with 2009 and 2010 estimates') cites TabFig2010.xls. In-workbook r1 'Revised 3/2/2012'; r40-41 2009 and 2010 estimated March 2012, 2010 from preliminary IRS statistics. OLE Last Saved 2012-03-03 UTC (= server). Inferred. No separate 2009 release exists among surviving files (2009 and 2010 first appear together: batch).",
 "New years: 2009 and 2010 together (2010 preliminary). No TabFig2009.xls found.")
tf('TabFig2011prel','TabFig2011prel.xls','Piketty-Saez US top income tables, 2011 preliminary workbook (TabFig2011prel.xls)',
 "Companion note saez-UStopincomes-2011.pdf printed 'January 23, 2013' cites TabFig2011prel.xls. In-workbook r1 'Revised 1/2013'; r41 'In January 2013, we projected 2011 estimates ... and updated 2010 estimates using final tabulated estimates'. OLE Last Saved 2012-12-31 but server Last-Modified 2013-01-31 (re-upload; hosting date used as known-public). Inferred first release ~2013-01-23.",
 "New year: 2011 (projection). Rows for 2012-2013 exist but are blank placeholders (not counted as covered).")
tf('TabFig2012prel','TabFig2012prel.xls','Piketty-Saez US top income tables, 2012 preliminary workbook (TabFig2012prel.xls)',
 "Companion note saez-UStopincomes-2012.pdf printed 'September 3, 2013' cites TabFig2012prel.xls. In-workbook r41 'In September 2013, we projected 2012 estimates ... updated 2011 estimates using final tabulated estimates' (r1 'Revised 8/2013'). OLE Last Saved 2013-09-03 (= server). Inferred. r43 promised a January 2014 revision (no such file found).",
 "New year: 2012 (projection); 2013 row is a blank placeholder.")
tf('TabFig2013prel','TabFig2013prel.xls','Piketty-Saez US top income tables, 2013 preliminary workbook (TabFig2013prel.xls)',
 "Companion note saez-UStopincomes-2013.pdf printed 'January 25, 2015' cites TabFig2013prel.xls. In-workbook r41 'In January 2015, we projected 2013 estimates using early tabulations'. OLE Last Saved 2015-01-25 (= server). Inferred. Note the 2013 estimate was not published before 2015 (batch gap after 2012prel).",
 "New year: 2013 (projection from early IRS tabulations). Revises 2012 vs 2012prel.")
tf('TabFig2014prel','TabFig2014prel.xls','Piketty-Saez US top income tables, 2014 preliminary workbook (TabFig2014prel.xls)',
 "Companion note saez-UStopincomes-2014.pdf printed 'June 25, 2015' (PDF file saved 2015-07-04) cites TabFig2014prel.xls. In-workbook r41 'In June 2015, we projected 2014 estimates'. OLE Last Saved 2015-07-04 (= server). Inferred first release ~2015-06-25; known public (bytes) 2015-07-04.",
 "New year: 2014 (projection).")
tf('TabFig2015prel','TabFig2015prel.xls','Piketty-Saez US top income tables, 2015 preliminary workbook (TabFig2015prel.xls)',
 "Dated release saez-UStopincomes-2015.pdf printed 'June 30, 2016' ('Updated with 2015 preliminary estimates') cites http://elsa.berkeley.edu/~saez/TabFig2015prel.xls; the note's rounded top-1% figures for 2013-2015 agree with this workbook's incl-CG series. In-workbook r41 'In June 2016, we projected 2015 estimates'. BUT OLE Last Saved and server Last-Modified are 2016-10-26, ~4 months after the note: bytes held may differ from the June 2016 file. Known public 2016-10-26; inferred first release ~2016-06-30.",
 "New year: 2015 (projection). Revises 2013 and 2014 vs 2014prel (see logs/INCOME_TRACE.md).")
tf('TabFig2016','TabFig2016.xls','Piketty-Saez US top income tables, 2016 workbook (TabFig2016.xls)',
 "In-workbook r41 'In January 2018, we presented 2016 estimates using early tabulations ... and revised 2015 estimates with final data'. OLE Last Saved 2018-01-19 (= server). No companion PDF found (saez-UStopincomes-2016.pdf 404) and no dated listing; inferred.",
 "New year: 2016 (early tabulations); revises 2015 with final data. No 'TabFig2016prel' file found.")
tf('TabFig2017prel','TabFig2017prel.xls','Piketty-Saez US top income tables, 2017 preliminary workbook (TabFig2017prel.xls)',
 "In-workbook r41 'In July 2018, we present 2017 preliminary estimates ... and revised 2015 and 2016 estimates with final data'. OLE Last Saved 2018-06-28 (= server). Companion saez-UStopincomes-2017.pdf has server date 2019-03-02 (seal-adjacent) and was NOT opened. Inferred.",
 "New year: 2017 (preliminary); revises 2015 and 2016.")
def paper(vid,fn,title,date,evid,url,tbl_i,tbl_e,note):
    y=cov[vid]
    rows.append([vid,title,date,'verified',evid,url,P+fn,sha(P+fn),min(y),max(y),'yes',tbl_i,tbl_e,note])
paper('PS_NBER8467_2001-09','w8467.pdf','Piketty & Saez, Income Inequality in the United States, 1913-1998, NBER Working Paper 8467 (appendix Tables A1, A3)','2001-09-30',
 "Title page printed 'September 2001'; RePEc/EconPapers record Date: 2001-09 (month precision; month-end used). Copy held is the Saez-hosted PDF (server Last-Modified 2002-06-18 = hosting date; PDF ModDate 2001-09-07). nber.org returned 403 to automated fetch.",
 'https://eml.berkeley.edu/~saez/w8467.pdf','Printed Table A3 (PDF p.91-92) col (3) P99-100','Printed Table A1 (PDF p.87-88) col (3) P99-100',
 "Printed 2-decimal tables, 1913-1998. Variant 1 (excl; ranked excl) and variant 3 (incl; ranked incl) per appendix text. The incl-CG series here is NOT comparable with TabFig A3: later TabFig A3 notes state their denominator includes ALL capital gains whereas Piketty-Saez (2001) included only capital gains going to the top 10%; incl values differ from TabFig vintages in most years (excl matches TabFig through 1994, checked in code). Tax unit/geography as TabFig. These numbers are repeated unchanged in QJE 2003: not a separate release.")
paper('PS_QJE_2003-02','pikettyqje.pdf','Piketty & Saez, Income Inequality in the United States, 1913-1998, QJE 118(1) (Table II)','2003-02-28',
 "Journal issue printed 'Vol. CXVIII February 2003 Issue 1' (month precision; month-end used). Saez-hosted PDF creation/Last-Modified 2003-02-25 (hosting). Same series previously public in NBER WP 8467 (Sept 2001).",
 'https://eml.berkeley.edu/~saez/pikettyqje.pdf','Printed Table II col (11) (P99-100, rank and share, capital gains included)','Printed Table II col (6) (P99-100, excl. capital gains)',
 "Printed 2-decimal table, 1913-1998. Values identical to NBER 8467 for all years (checked in code): NOT an independent first release. Incl series = rank AND share incl. CG (variant 3).")
paper('PS_OUP04_2004-11','piketty-saezOUP04US.pdf','Piketty & Saez, Income Inequality in the United States, 1913-2002 (longer version, Atkinson-Piketty eds., OUP; Nov 2004 draft) Tables A1, A3','2004-11-30',
 "Title page printed 'November 2004'; PDF creation and server Last-Modified 2004-11-12. Printed month used (month-end convention). The 2007 OUP book itself was not accessed.",
 'https://eml.berkeley.edu/~saez/piketty-saezOUP04US.pdf','Printed Table A3 (PDF p.71-72) col (3) P99-100','Printed Table A1 (PDF p.67-68) col (3) P99-100',
 "Printed 2-decimal tables, 1913-2002. Appendix text defines variant 1 (excl, ranked excl) and variant 3 (rank and share incl full CG). Values equal the 2001/2003 papers for 1913-1995 and are revised for 1996-1998 (both series); incl series still on the pre-TabFig denominator (differs from TabFig A3 in most years). New years vs QJE: 1999-2002.")
rows.append(['APS_JEL09series','Atkinson-Piketty-Saez JEL 2010 series workbook (atkinson-piketty-saezJEL09series.xls), Table A3 US','2010-01-14','inferred',
 "Server Last-Modified and OLE Last Saved 2010-01-14 (hosting). Sheet notes: 'Estimates excluding capital gains', source 'website of Emmanuel Saez, November 2008, Table A1' and totals 'August 2009, Table A0'.",
 'https://eml.berkeley.edu/~saez/atkinson-piketty-saezJEL09series.xls',S+'atkinson-piketty-saezJEL09series.xls',sha(S+'atkinson-piketty-saezJEL09series.xls'),1913,2007,'no',
 '','Sheet "Table A3 US" (excl CG only; col Top 1%)','Only the excl-CG top 1% series; no incl-CG counterpart -> not extracted.'])
for vid,fn,t,dt,ev in [
 ('TabFig2017_final','TabFig2017.xls','TabFig2017.xls (2017 final workbook): NOT opened',
  '2019-03-02','HEAD request only: server Last-Modified 2019-03-02 (hosting date), 27 days before the 2019-03-29 seal. Publication date not independently established; withheld as seal-adjacent pending director decision.'),
 ('TabFig2018prel','TabFig2018prel.xls','TabFig2018prel.xls: SEALED, not downloaded','2019-06-10','HEAD only: Last-Modified 2019-06-10 (>= seal).'),
 ('TabFig2018','TabFig2018.xls','TabFig2018.xls: SEALED, not downloaded','2020-05-15','HEAD only: Last-Modified 2020-05-15 (>= seal).')]:
    rows.append([vid,t,dt,'unverified',ev,'https://eml.berkeley.edu/~saez/'+fn,'','',  '','','unknown','','','Not opened; no content or definitions recorded.'])
os.makedirs(os.path.join(root,'data'),exist_ok=True)
with open(os.path.join(root,'data/release_chronology.csv'),'w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh); w.writerow(['vintage_id','title','public_date','date_status','date_evidence','url','local_file','sha256','years_first_covered','years_last_covered','has_both_series','table_ref_incl','table_ref_excl','definition_notes']); w.writerows(sorted(rows,key=lambda r:(r[2],r[0])))
print(len(rows),'rows')
