"""Assemble data/mts_receipts.csv from extraction outputs + manually transcribed bound-volume values (1985-1997; each verified by viewing the page image).
Run: python3 -I code/build_csv.py   (after extract_mts.py, extract_footnotes.py, release_calc.py, wayback_earliest.py, vintage_check.py)"""
import json, csv, hashlib, re, datetime as dt
ROOT="/home/user/distributional-alpha/top_income_nowcast"
BASE="https://fiscal.treasury.gov/system/files/files/reports-statements/mts/"
ex={(r["year"],r["month"]):r for r in json.load(open(f"{ROOT}/data/_extract_raw.json"))}
fn=json.load(open(f"{ROOT}/data/_footnotes.json"))
rc=json.load(open(f"{ROOT}/data/_release_calc.json"))
wb=json.load(open(f"{ROOT}/data/_wayback_earliest.json"))
vc=json.load(open(f"{ROOT}/data/_vintage_check.json"))
def sha(p):
    h=hashlib.sha256(); h.update(open(p,"rb").read()); return h.hexdigest()

# ---- bound-volume transcriptions (visually verified from page images; W + PECF + O reconciles to printed Total gross within rounding) ----
V="vol-%s.pdf"
vol={ # (y,m): (W, O, PECF, TotalGross, volume stem, pdf page, printed marker note, footnote text as printed)
(1985,6):(23448,13579,3,37030,"17-mts-oct84-sep85",266,"","1 Includes amounts received for windfall profit tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1985,9):(22569,13613,1,36183,"17-mts-oct84-sep85",374,"","1 Includes amounts received for windfall profit tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1986,6):(24868,13411,4,38283,"18-mts-oct85-sep86",262,"","1 Balanced Budget and Emergency Deficit Control Act of 1985 (P.L. 99-177): former off-budget entities now on-budget; FFB activities shown under using agencies; two social security trust funds moved off-budget. 2 Includes amounts received for Windfall Profits Tax pursuant to P.L. 96-223. (Neither attached to Withheld/Other.)"),
(1986,9):(24707,14199,1,38907,"18-mts-oct85-sep86",358,"","1 Balanced Budget and Emergency Deficit Control Act of 1985 (P.L. 99-177) presentation note (as June 1986). 2 Windfall Profits Tax pursuant to P.L. 96-223. (Neither attached to Withheld/Other.)"),
(1987,6):(25525,16574,4,42103,"19-mts-oct86-sep87",262,"","1 Includes amounts received for Windfall Profits Tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1987,9):(24569,17127,0,41696,"19-mts-oct86-sep87",358,"PECF printed (**)","1 Includes amounts received for Windfall Profits Tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1988,6):(30995,16667,3,47665,"20-mts-oct87-sep88",262,"","1 Includes a reduction of $225 million of estimated earned income credit payments in excess of tax liability (attached to individual income tax refunds, not gross Withheld/Other). 2 Windfall Profits Tax pursuant to P.L. 96-223."),
(1988,9):(27209,16793,1,44003,"20-mts-oct87-sep88",358,"","1 Includes amounts received for windfall profits tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1989,6):(33338,18509,4,51851,"21-mts-oct88-sep89",262,"footnote marker 1 printed on Withheld value","1 Includes a reclassification of approximately $2 billion between Individual income taxes \"Withheld\" and Miscellaneous assets reported by the Internal Revenue Service for May. 2 Includes amounts for windfall profits tax pursuant to P.L. 96-223."),
(1989,9):(28120,18943,1,47064,"21-mts-oct88-sep89",358,"footnote marker 1 printed on Withheld value","1 Includes $1,017 million deappropriation transfer from the Federal Unemployment Trust Fund [as printed; marker sits on Withheld value]. 2 Includes a reclassification of $686 million from corporation income tax refunds and $6 million from individual income taxes refunds to miscellaneous excise tax refunds. 3 Windfall profits tax P.L. 96-223. 4 Includes a reclassification of $812 million for customs user fees from a governmental to a proprietary receipt."),
(1990,6):(31469,19573,5,51047,"22-mts-oct89-sep91",262,"","1 Include amounts for windfall profits tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1990,9):(30806,17420,1,48227,"22-mts-oct89-sep91",358,"footnote marker 1 printed on Withheld and Other","1 In accordance with the provisions of the Social Security Act as amended, \"Individual Income Taxes Withheld\" has been increased and \"Federal Contributions Act Taxes\" correspondingly decreased by $1,251 million to correct estimates for the quarter ending September 30, 1989. \"Individual Income Taxes Other\" has been increased and \"Self Employment Contributions Act Taxes\" correspondingly decreased by $443 million to correct estimates for calendar year 1988 and prior. 2 Includes an adjustment of $227 million from Individual Income Taxes to Excise Taxes. 3 Windfall profits tax P.L. 96-223."),
(1991,6):(27449,18681,6,46135,"22-mts-oct89-sep91",646,"","1 Includes amounts for windfall profits tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1991,9):(30758,19145,0,49903,"22-mts-oct89-sep91",744,"PECF printed (**)","1 Includes amounts for windfall profits tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1992,6):(33570,21104,-4,54671,"23-mts-oct91-sep93",266,"PECF printed -4; footnote 1 marker not visible on the Withheld/Other values in the scan","1 In accordance with the provisions of the Social Security Act as amended, \"Individual Income Taxes Withheld\" have been increased and \"Federal Insurance Contributions Act Taxes\" correspondingly decreased by $347 million to correct estimates for the quarter ending June 30, 1991. \"Individual Income Taxes, Other\" have been decreased and \"Self-Employment Contributions Act Taxes\" correspondingly increased by $1,235 million to correct estimates for calendar year 1989 and prior. 2 Includes amounts for windfall profit tax pursuant to P.L. 96-223."),
(1992,9):(33184,24161,1,57346,"23-mts-oct91-sep93",362,"","[footnote 2, as read from scan] In accordance with the provisions of the Social Security Act as amended, \"Individual Income Taxes Withheld\" have been increased and \"Federal Insurance Contributions Act Taxes\" correspondingly decreased by $1,534 million to correct estimates for the quarter ending September 30, 1991, and by $13 million to correct estimates for calendar year 1991 and prior. \"Individual Income Taxes, Other\" have been increased and \"Self-Employment Contributions Act Taxes\" correspondingly decreased by $7 million to correct estimates for calendar year 1989 and prior. [footnote 1: refunds decreased by $486 million for health insurance supplement to earned income credit; footnote 3: windfall profits tax]"),
(1993,6):(36198,21774,4,57975,"23-mts-oct91-sep93",650,"","1 Includes amounts for windfall profits tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1993,9):(31991,25579,0,57571,"23-mts-oct91-sep93",746,"footnote marker 1 printed on Withheld, PECF and Other; PECF printed (**)","1 In accordance with the provisions of the Social Security Act as amended, \"Individual Income Taxes Withheld\" have been decreased and \"Federal Insurance Contributions Act Taxes\" correspondingly increased by $179 million to correct estimates for the quarter ending September 30, 1992, and by $2 million to correct estimates for calendar year 1992 and prior. \"Individual Income Taxes, Other\" have been decreased and \"Self-Employment Contributions Act Taxes\" correspondingly increased by $571 million to correct estimates for calendar year 1990 and prior. 2 Includes a decrease of $548 million to reflect adjustments made by the Internal Revenue Service to the earned income credit (attached to FYTD Withheld). 3 Windfall profits tax P.L. 96-223."),
(1994,6):(37724,21985,9,59719,"24-mts-oct93-sep95",262,"","1 Includes amounts for the windfall profits tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1994,9):(35201,24811,1,60014,"24-mts-oct93-sep95",358,"","1 Windfall profits tax P.L. 96-223. 2 Receipts and outlays increased by $173 million to reflect governmental receipts previously reported as proprietary receipts by the Department of Energy (neither attached to Withheld/Other)."),
(1995,6):(40901,23053,8,63962,"24-mts-oct93-sep95",646,"footnote marker 1 printed on Withheld and Other","1 In accordance with the Social Security Act as amended, \"Individual Income Taxes Withheld\" have been increased and \"Federal Insurance Contribution Act Taxes\" correspondingly decreased by $1,910 million to correct estimates for the quarter ending June 30, 1994. \"Individual Income Taxes Other\" have been decreased and \"Self-Employment Contributions Act Taxes\" correspondingly increased by $195 million to correct estimates for calendar year 1992 and prior. 2 Windfall profits tax P.L. 96-223."),
(1995,9):(36295,27164,1,63460,"24-mts-oct93-sep95",742,"","1 Includes amounts for windfall profits tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1996,6):(35941,26926,10,62877,"25-mts-oct95-sep96-hc",255,"","1 Includes amounts for windfall profits tax pursuant to P.L. 96-223 (not attached to Withheld/Other)."),
(1996,9):(39537,30629,1,70166,"25-mts-oct95-sep96-hc",360,"footnote marker 1 printed on Withheld and Other","1 In accordance with the Social Security Act as amended: \"Individual Income Taxes Withheld\" have been decreased and \"Federal Insurance Contribution Act Taxes\" correspondingly increased by $936 million to correct estimates for the quarter ending September 30, 1995. \"Individual Income Taxes Withheld\" have also been increased and \"Federal Insurance Contribution Act Taxes\" correspondingly decreased by $27 million to correct estimates for the calendar year 1995 and prior. \"Individual Income Taxes Other\" have been decreased and \"Self-Employment Contribution Act Taxes\" correspondingly increased by $134 million to correct estimates for the calendar year 1993 and prior. 2 Windfall profits tax P.L. 96-223."),
(1997,6):(44802,31395,9,76206,"26-mts-oct96-sep97-ks",262,"footnote marker 1 printed on Withheld and Other","1 In accordance with the Social Security Act as amended: \"Individual income taxes, Withheld\" have been increased and \"Federal Insurance Contribution Act taxes\" correspondingly decreased by $545 million to correct estimates for the quarter ended June 30, 1996. \"Individual income taxes, Other\" have been increased and \"Self-Employment Contribution Act taxes\" correspondingly decreased by $1 million to correct estimates for the calendar year 1994 and prior. 2 Windfall profits tax P.L. 96-223."),
(1997,9):(44442,36230,1,80673,"26-mts-oct96-sep97-ks",359,"footnote marker 1 printed on Withheld and Other","1 In accordance with the Social Security Act as amended: \"Individual Income Taxes Withheld\" have been increased and \"Federal Insurance Contributions Act Taxes\" correspondingly decreased by $787 million to correct estimates for the quarter ending September 30, 1996. \"Individual Income Taxes Withheld\" have also been increased and \"Federal Insurance Contributions Act Taxes\" correspondingly decreased by $37 million to correct estimates for the calendar year 1996 and prior. \"Individual Income Taxes Other\" have been decreased and \"Self-Employment Contribution Act Taxes\" correspondingly increased by $516 million to correct estimates for calendar year 1994 and prior. 2 Windfall profits tax P.L. 96-223."),
}

# ---- FY1980-FY1984 (Table III layout; FY1980-81 printed in $ THOUSANDS -> converted to $ millions by rounding to nearest million) ----
EARLY_NOTE_PG3="Issue page-3 footnotes (windfall profit tax, mid-session review etc.) not mapped to Withheld/Other; no footnote marker printed on the Withheld/Other values."
earlyk={ # (y,m):(W,O,PECF,Total gross, unit divisor, stem, pdf page, table ref, marker note)
(1980,6):(19791185,9380302,3934,29175421,1000,"12-mts-oct79-sep80",252,"Table III--Budget Receipts and Outlays--Continued (in thousands)",""),
(1980,9):(18731454,8632440,235,27364129,1000,"12-mts-oct79-sep80",348,"Table III--Budget Receipts and Outlays--Continued (in thousands)","footnote marker 4 printed on Withheld and Other"),
(1981,6):(23000415,11682194,4592,34687201,1000,"13-mts-oct80-sep81",251,"Table III--Budget Receipts and Outlays--Continued (in thousands)",""),
(1981,9):(21290762,10154931,300,31445993,1000,"13-mts-oct80-sep81",344,"Table III--Budget Receipts and Outlays--Continued (in thousands)",""),
(1982,6):(21912,11774,4,33691,1,"14-mts-oct81-sep82-hc",252,"Table III--Receipts and Outlays (in millions)",""),
(1982,9):(21814,11429,0,33243,1,"14-mts-oct81-sep82-hc",356,"Table III--Receipts and Outlays (in millions)","PECF printed (**)"),
(1983,6):(23641,11131,3,34775,1,"15-mts-oct82-sep83-hc-ks",250,"Table III--Receipts and Outlays (in millions)",""),
(1983,9):(21060,11595,1,32656,1,"15-mts-oct82-sep83-hc-ks",343,"Table III--Receipts and Outlays (in millions)",""),
(1984,6):(23347,11196,3,34546,1,"16-mts-oct83-sep84",258,"Table III--Receipts and Outlays--Continued (in millions)",""),
(1984,9):(21852,11716,1,33568,1,"16-mts-oct83-sep84",354,"Table III--Receipts and Outlays (in millions)",""),
}
FOOT4_1980="[footnote 4 text as read from OCR of issue page 3; number-to-text mapping inferred from marker 4 and content] In accordance with the provisions of the Social Security Act, as amended, \"Individual Income Taxes Withheld\" have been decreased and \"Federal Insurance Contribution Act Taxes\" correspondingly increased by $314,318 thousand to correct estimates for the quarter ending December 31, 1979. \"Individual Income Taxes-Other\" have been decreased and \"Self-Employment Contributions Act Taxes\" correspondingly increased by $12,799 thousand to correct estimates for calendar year 1978 and prior."
for k,(Wk,Ok,Pk,Tk,*_) in earlyk.items():
    assert abs(Wk+Ok+Pk-Tk)<=2,(k,Wk+Ok+Pk,Tk)
# sanity: transcription reconciles
for k,(W,O,P,T,*_) in vol.items():
    assert abs(W+O+P-T)<=2,(k,W+O+P,T)
# strip typographic oddities
def clean(t): return re.sub(r"\s+"," ",t or "").strip()

# ---- release-date evidence (verified items found in this run) ----
VER={
 (2012,6):("2012-07-12","verified_exact_day","Reuters via Fox Business 'June U.S. Budget Deficit at $60B' published 2012-07-12 2:17pm EDT ('Treasury Department said on Thursday'); Bond Buyer 'U.S. Government Ran $59.7 Billion Deficit in June' published 2012-07-12 2:00pm EDT."),
 (2012,9):("2012-10-12","verified_public_by","Treasury joint statement of Geithner/Zients on FY2012 budget results dated 2012-10-12 cites the September 2012 MTS (home.treasury.gov tg1734); NPR 2012-10-12 'Deficit tops $1 trillion for fourth year'. Exact first-release hour not isolated (rule date 2012-10-11; PDF metadata 2012-10-10)."),
 (2013,6):("2013-07-11","verified_exact_day","Motley Fool 'Treasury Reports Rare Surplus in June of $116.5 Billion' 2013-07-11 4:36PM EST ('report released today'); Reuters via NBC News: 'the U.S. Treasury said on Thursday' (Thursday = 2013-07-11)."),
 (2013,9):("2013-10-30","verified_exact_day","Treasury joint statement of Lew/Burwell on FY2013 budget results dated 2013-10-30 cites the September 2013 MTS (home.treasury.gov jl2197); Motley Fool 'U.S. Deficit Down 37% for Fiscal 2013' 2013-10-30 5:19PM EST ('report released today'). Release was delayed by the Oct 1-16 2013 shutdown (8th-workday rule date would be 2013-10-10). CAUTION: hosted PDF has Title 'MTS 10 31 2013 542 pm all corrections' and CreationDate 2013-10-31 22:18 UTC, i.e., produced after the 2013-10-30 release; hosted file may be a corrected re-issue of the first-released PDF."),
 (2014,6):("2014-07-11","verified_exact_day","AP (Josh Boak) via CSMonitor 2014-07-11 3:06pm ET: 'The Treasury Department said Friday that its June surplus totaled $71 billion'; Motley Fool 2014-07-11 3:32PM EST 'report released today'."),
 (2014,9):("2014-10-15","verified_public_by","Treasury joint statement of Lew/Donovan on FY2014 budget results dated 2014-10-15 cites the September 2014 MTS (home.treasury.gov jl2664). Exact first-release day not isolated: rule date 2014-10-10, PDF CreationDate 2014-10-09 20:40 UTC."),
 (2009,9):("2009-10-16","verified_public_by","Treasury press release TG-322 dated 2009-10-16 'Joint Statement ... on Budget Results for Fiscal Year 2009' cites 'the September 2009 Monthly Treasury Statement'; CRFB review of the Final MTS dated 2009-10-20. CAUTION: hosted PDF CreationDate 2009-11-12 (later re-post; first-released PDF not recovered)."),
 (2010,9):("2010-10-15","verified_public_by","Treasury press release TG-911 dated 2010-10-15 'Joint Statement ... on Budget Results for Fiscal Year 2010' cites 'the September 2010 Monthly Treasury Statement'. CAUTION: hosted PDF CreationDate 2010-10-29 (later re-post; first-released PDF not recovered)."),
}
def wb_note(y,m):
    t=wb.get(f"{y}-{m:02d}",[])
    t=[x for x in t if x["timestamp"][:4]==str(y)]
    return (f" Internet Archive capture of {t[0]['pattern']} dated {t[0]['timestamp'][:8]} (same calendar year; public-by evidence)." if t else "")

# ---- estimated-tax calendar ----
def due(y,m):
    d=dt.date(y,m,15); orig=d
    hol={dt.date(y,6,19)} if y>=2021 else set()
    while d.weekday()>=5 or d in hol: d+=dt.timedelta(1)
    return orig,d
DIS={ (2001,9):"Sept. 11 relief (IR-2001-81, 2001-09-13): affected taxpayers (NYC five boroughs, Arlington Co. VA, relief workers etc.) facing the 2001-09-17 estimated payment could postpone it to 2002-01-15.",
      (2005,9):"Hurricane Katrina relief (IR-2005-102/103, 2005-09-14): Sept. 15 estimated-tax due date abated/postponed to 2006-01-03 for affected areas and relief workers.",
      (2008,6):"2008 Midwest storms/floods (IR-2008-78, 2008-06-16): taxpayers in parts of 10 states got more time for the quarterly estimated payment due 2008-06-16; many deadlines later postponed to 2008-08-29 (IR-2008-89, 2008-07-14).",
      (2017,9):"Hurricanes Harvey/Irma/Maria relief (IR-2017-160, 2017-09-26): Sept. 15, 2017 estimated-tax payment deadline postponed to 2018-01-31 for affected areas.",
      (2018,9):"Hurricane Florence relief (IR-2018-187, 2018-09-15): estimated payments due 2018-09-17 postponed to 2019-01-31 for affected NC areas (FEMA individual-assistance counties; later additions possible)." }
OVR={ # hand-read where machine parse of garbled/multi-clause footnotes was incomplete (amounts $ million, signs = direction printed for the line)
 (1999,9):["Withheld -4,010 (quarter ending September 30, 1998)","Withheld +42 (calendar year 1998 and prior)","Other -132 (calendar year 1996 and prior; read from interleaved text)"],
 (2001,9):["Withheld -650 (quarter ending September 30, 2000; FOASI/FDI/FHI split of FICA offsets 473/84/94)","Withheld +95 (calendar year 2000 and prior)","Other -235 (calendar year 1998 and prior); footnotes 2 and 3 printed on the page carry additional larger multi-quarter adjustments (marker mapping not verified here)"],
 (2013,9):["Withheld +2,381 (quarter ending September, 2012)","Other +9 (calendar year 2010 and prior)"],
}
HDR=["year","month","withheld_gross_musd","other_gross_musd","table_ref","page","url","local_file","sha256","release_date","release_date_status","release_evidence","footnotes","notes"]
rows=[]
def sentences_realloc(t):
    """parse 'Individual income taxes, X have (also) been increased/decreased ... by $N million ... to correct estimates for ...' (as printed)"""
    out=[]
    t=clean(t)
    for m in re.finditer(r"[‘“\"']*Individual\s+[Ii]ncome\s+[Tt]axes,?\s*(Withheld|withheld|Other|other)[’”\"',]*\s*(?:has|have)\s*(also\s*)?(?:been\s*)?(increased|decreased)[^$]{0,160}?by\s+\$\s*([\d,\.]+)\s*(million)?[^.]{0,140}?(quarter[^.]{0,40}|calendar year[^.]{0,30})",t):
        out.append(f"{m.group(1).capitalize()} {'+' if m.group(3)=='increased' else '-'}{m.group(4)}{' million' if m.group(5) else ''} ({m.group(6).strip().rstrip(',')})")
    return out
for y in range(1980,2019):
    for m in (6,9):
        k=f"{y}-{m:02d}"; rec=rc.get(k,{})
        o,d=due(y,m); q="Q2" if m==6 else "Q3"
        cal=f"Individual estimated-tax {q} statutory due date {o.isoformat()} ({o.strftime('%a')})"+("" if d==o else f" -> next business day {d.isoformat()} ({d.strftime('%a')})")+"; same-month in all years."
        if (y,m) in earlyk:
            Wk,Ok,Pk,Tk,div,stem,pg,tr,mk=earlyk[(y,m)]
            W=int(round(Wk/div)); O=int(round(Ok/div))
            local=f"sources/raw/mts_vol/vol-{stem}.pdf"; url=BASE+f"vol-{stem}.pdf"; tref=tr+" (bound-volume scan of the monthly issue; printed issue page 2)"
            page=f"2 (volume PDF page {pg})"
            foot=clean(FOOT4_1980) if (y,m)==(1980,9) else ""
            unit=(f"UNITS: statement printed in $ THOUSANDS (Withheld {Wk:,}K, Other {Ok:,}K, PECF {Pk:,}K, Total gross {Tk:,}K); converted to $ millions by rounding; " if div==1000 else "")
            src_note=f"Layout predates Table 4 (Table III on issue page 2). {unit}Transcribed by eye from page image; W+PECF+O reconciles to printed Total-Individual gross; prior-year FYTD column of the following year's issue equals this issue's FYTD Withheld (continuity check). {EARLY_NOTE_PG3 if not foot else ''}{(mk+'. ') if mk else ''}Volume PDF created 2020 (hosting date irrelevant to release). "
            status="unresolved"; rdate=""
            ev="No release rule or date printed in the FY1980-FY1984 issues (searched OCR text of the bound volumes); first printed rule is in the Oct 1984 issue. Not extrapolated backwards. No contemporaneous release evidence retrieved; treat as NOT verified public before Dec 31 of the same year."
        elif (y,m) in vol:
            W,O,P,T,stem,pg,mk,ft=vol[(y,m)]
            local=f"sources/raw/mts_vol/vol-{stem}.pdf"; url=BASE+f"vol-{stem}.pdf"
            tref="Table 4. Receipts of the U.S. Government (bound-volume scan of the monthly issue)"
            page=f"6 (volume PDF page {pg})"; foot=clean(ft)
            src_note=f"Transcribed by eye from page image of bound-volume scan (OCR text layer not used for values); W+PECF({P})+O = {W+O+P:,} vs printed Total-Individual gross {T:,} (rounding). Volume PDF created 2020 (hosting date irrelevant to release). {mk+'. ' if mk else ''}"
            n_=rec["rule_n"]
            status="inferred"; rdate=rec["rule_date"]
            ev=(f"No contemporaneous dated confirmation found. Rule printed in the issue's own Introduction/notice: 'normally released on the {n_}th workday of the month following the reporting month' -> {rec['rule_date']}")
            if (y,m)==(1985,9): ev+="; the Sept 1985 issue also carries a Special Notice that from the Oct 1985 issue the date changes from the 17th to the 15th workday (scheduled Oct 1985 release 1985-11-22, which matches the 15th-workday calculation used here)"
            ev=ev+"."+wb_note(y,m)
        else:
            r=ex[(y,m)]; f=r["file"]
            W,O=r["withheld_musd"],r["other_musd"]
            local=f"sources/raw/mts/{f}"; url=BASE+f+"#page=6"
            tref=r["table_title"].replace("Table4.","Table 4.").replace("T able","Table")
            page=str(r["page"]); foot=clean(fn.get(f)); 
            src_note=f"Original monthly statement PDF as hosted by Fiscal Service (hosting/creation date not release date). Extraction: pdfplumber coordinates, small-font footnote-marker digits excluded; W+PECF+O vs printed Total-Individual gross: {r['sum_check']}. "
            v_=vc.get(k)
            if v_: src_note+=f"Vintage check vs original {v_['prior_file']} (FYTD difference): Withheld gap {v_['W_gap']:+d}, Other gap {v_['O_gap']:+d} ($m). "
            pc=rec.get("pdf_creation_et","")[:16].replace("T"," ")
            if (y,m) in VER:
                rdate,status,ev=VER[(y,m)]; ev=ev+f" Rule date {rec['rule_date']} ({rec['rule_n']}th workday); PDF CreationDate (ET) {pc}."+wb_note(y,m)
            else:
                status="inferred"; rdate=rec["rule_date"]; dd=rec.get("pdf_minus_rule_days")
                ev=(f"No dated third-party confirmation retrieved. Statement Introduction: 'normally released on the {rec['rule_n']}th workday of the month following the reporting month' -> {rec['rule_date']}; hosted PDF CreationDate (ET) {pc} = rule date {dd:+d} day(s)."+wb_note(y,m))
                if abs(dd)>=3: ev+=" PDF metadata differs from rule date by >=3 days: actual release day uncertain (still well before Dec 31)."
        rl=sentences_realloc(foot) if foot else []
        if (y,m) in OVR: rl=OVR[(y,m)]
        notes=src_note+cal
        if rl: notes+=" Reallocation per footnote (as printed): "+"; ".join(rl)+"."
        if (y,m) in DIS: notes+=" DISRUPTION: "+DIS[(y,m)]
        if (y,m)==(2014,9): notes+=" Footnote prints '$2.316 million' (sic; consistent with $2,316 million) and '$5.700 million'."
        if (y,m)==(2015,6) or (y,m)==(2015,9): notes+=" Footnote as printed names 'Individual Income Taxes, Other' in its first sentence where earlier/later years name 'Withheld' (apparent typo in original)."
        rows.append([y,m,W,O,tref,page,url,local,sha(f"{ROOT}/{local}"),rdate,status,ev,foot,notes])
with open(f"{ROOT}/data/mts_receipts.csv","w",newline="") as fh:
    w=csv.writer(fh); w.writerow(HDR); w.writerows(rows)
print(len(rows),"rows")
