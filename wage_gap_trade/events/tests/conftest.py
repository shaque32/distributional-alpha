import io
import os
import sys
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

# ---------------- synthetic fixtures (NOT real filings; values chosen to mirror the Ensign arithmetic) -------------
SYN_CIK = 9999999
MASTER_HDR = """Description:           Master Index of EDGAR Dissemination Feed
Last Data Received:    September 30, 2021
Comments:              webmaster@sec.gov
Anonymous FTP:         ftp://ftp.sec.gov/edgar/
Cloud HTTP:            https://www.sec.gov/Archives/

 
 
 
CIK|Company Name|Form Type|Date Filed|Filename
--------------------------------------------------------------------------------
"""


def master(rows):
    return (MASTER_HDR + "".join(f"{c}|{n}|{f}|{d}|{fn}\n" for c, n, f, d, fn in rows)).encode("latin-1")


SUB_COLS = ["adsh", "cik", "name", "sic", "countryba", "stprba", "countryinc", "stprinc", "form", "period",
            "fye", "fy", "fp", "filed", "accepted", "prevrpt"]
NUM_COLS = ["adsh", "tag", "version", "coreg", "ddate", "qtrs", "uom", "segments", "value"]


def fsds_zip(subs, nums):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("sub.txt", "\t".join(SUB_COLS) + "\n" + "".join("\t".join(str(r.get(c, "")) for c in SUB_COLS) + "\n" for r in subs))
        z.writestr("num.txt", "\t".join(NUM_COLS) + "\n" + "".join("\t".join(str(r.get(c, "")) for c in NUM_COLS) + "\n" for r in nums))
    return b.getvalue()


def sub(adsh, period, filed, accepted, form="10-Q", fp="Q2", fye="1231", cik=SYN_CIK, countryinc="US", sic=8051):
    return dict(adsh=adsh, cik=cik, name="SYNTHETIC NURSING CO", sic=sic, countryba="US", stprba="CA",
                countryinc=countryinc, stprinc="DE", form=form, period=period, fye=fye, fy=period[:4], fp=fp,
                filed=filed, accepted=accepted, prevrpt="1")


def num(adsh, tag, ddate, qtrs, value, coreg="", segments="", uom="USD"):
    return dict(adsh=adsh, tag=tag, version="us-gaap/2021", coreg=coreg, ddate=ddate, qtrs=qtrs, uom=uom,
                segments=segments, value=value)


HDR_TAG = """<SEC-HEADER>0009999999-21-000126.hdr.sgml : 20210728
<ACCEPTANCE-DATETIME>20210728161120
<ACCESSION-NUMBER>0009999999-21-000126
<TYPE>8-K
<PUBLIC-DOCUMENT-COUNT>7
<PERIOD>20210728
<ITEMS>2.02
<ITEMS>9.01
<FILING-DATE>20210728
<FILER>
<COMPANY-DATA>
<CONFORMED-NAME>SYNTHETIC NURSING CO
<CIK>0009999999
<ASSIGNED-SIC>8051
<STATE-OF-INCORPORATION>DE
<FISCAL-YEAR-END>1231
</COMPANY-DATA>
<BUSINESS-ADDRESS>
<CITY>SAN JUAN CAPISTRANO
<STATE>CA
</BUSINESS-ADDRESS>
</FILER>
</SEC-HEADER>
"""

HDR_TEXT_2003 = """<SEC-HEADER>0009999999-03-000010.hdr.sgml : 20030715
<ACCEPTANCE-DATETIME>20030715172233
ACCESSION NUMBER:		0009999999-03-000010
CONFORMED SUBMISSION TYPE:	8-K
PUBLIC DOCUMENT COUNT:		2
CONFORMED PERIOD OF REPORT:	20030715
ITEM INFORMATION:		Results of Operations and Financial Condition
ITEM INFORMATION:		Financial statements and exhibits
FILED AS OF DATE:		20030716

FILER:

	COMPANY DATA:	
		COMPANY CONFORMED NAME:			SYNTHETIC RETAIL CO
		CENTRAL INDEX KEY:			0009999998
		STANDARD INDUSTRIAL CLASSIFICATION:	RETAIL-VARIETY STORES [5331]
		STATE OF INCORPORATION:			MN
		FISCAL YEAR END:			0201

	BUSINESS ADDRESS:	
		STREET 1:		1 SYNTHETIC MALL
		CITY:			MINNEAPOLIS
		STATE:			MN
</SEC-HEADER>
"""

INDEX_HTM = """<html><body><div class="formGrouping"><div class="infoHead">Filing Date</div><div class="info">2021-08-18</div>
<div class="infoHead">Accepted</div><div class="info">2021-08-18 06:49:00</div>
<div class="infoHead">Period of Report</div><div class="info">2021-08-18</div>
<div class="infoHead">Items</div><div class="info">Item 2.02: Results of Operations and Financial Condition<br>Item 9.01: Financial Statements and Exhibits</div></div>
<table><tr><td>2</td><td>PRESS RELEASE</td><td><a href="x.htm">x.htm</a></td><td>EX-99</td></tr></table>
<p class="identInfo">SIC: <a href="#">5331</a> Retail-Variety Stores<br>State of Incorp.: <strong>MN</strong></p>
</body></html>"""
