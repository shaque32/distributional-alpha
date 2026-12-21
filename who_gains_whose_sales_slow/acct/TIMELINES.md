# Forecast timelines (audit)

Each filing below was re-read from its EDGAR index page (Filing Date, Period of Report) and from its original XBRL instance (independent of FSDS; Q4 values for 10-Ks are annual minus the nine-month YTD of the original Q3 10-Q instance). Selection: random with seed 20261221 among eligible origins whose label is scored (timelines 1 and 2; timeline 2 restricted to origins that use at least one filing repaired from XBRL) and among exclusions caused by an unresolved hole (exclusion). The outcome Y is not shown; the label filing's own quarterly revenue is verified as an input to Y.

## Timeline 1: cik 1434729 HSN, INC., origin filing 0001434729-17-000009

* Origin filing (q): period 2017-03-31, filed 2017-05-03 -> forecast time T = 2017-05-04 (end of day, ET); fiscal position 1; predicted end of q+1 2017-06-30 (T must not exceed it).
* Inputs (all filed on or before T): q-1 2017-02-24, q-2 2016-11-07, q-4 2016-05-04, q-5 2016-02-24.
* Label filing (q+2): 0001434729-17-000020, filed 2017-11-08 (after T, within 270 days, on or before 2018-12-31).
* Features computed from these inputs: g0 = 100[R(q)/R(q-4) - 1], g1 = 100[R(q-1)/R(q-5) - 1], size, m, dm (see origins.csv).

| role | adsh | form | period end (panel) | filed (panel) | R (panel) | R (EDGAR instance) | O (panel) | O (EDGAR instance) | period/filed match EDGAR page | URL |
|---|---|---|---|---|---|---|---|---|---|---|
| origin q | 0001434729-17-000009 | 10-Q | 2017-03-31 | 2017-05-03 | 785,435,000 | 785,435,000 | 38,579,000 | 38,579,000 | yes | https://www.sec.gov/Archives/edgar/data/1434729/000143472917000009/0001434729-17-000009-index.htm |
| q-1 | 0001434729-17-000004 | 10-K | 2016-12-31 | 2017-02-24 | 1,073,389,000 | 1,073,389,000 | 72,889,000 | 72,889,000 | yes | https://www.sec.gov/Archives/edgar/data/1434729/000143472917000004/0001434729-17-000004-index.htm |
| q-2 | 0001434729-16-000046 | 10-Q | 2016-09-30 | 2016-11-07 | 823,023,000 | 823,023,000 | 36,875,000 | 36,875,000 | yes | https://www.sec.gov/Archives/edgar/data/1434729/000143472916000046/0001434729-16-000046-index.htm |
| q-4 | 0001434729-16-000030 | 10-Q | 2016-03-31 | 2016-05-04 | 816,765,000 | 816,765,000 | 49,829,000 | 49,829,000 | yes | https://www.sec.gov/Archives/edgar/data/1434729/000143472916000030/0001434729-16-000030-index.htm |
| q-5 | 0001434729-16-000024 | 10-K | 2015-12-31 | 2016-02-24 | 1,098,178,000 | 1,098,178,000 | 98,488,000 | 98,488,000 | yes | https://www.sec.gov/Archives/edgar/data/1434729/000143472916000024/0001434729-16-000024-index.htm |
| label q+2 | 0001434729-17-000020 | 10-Q | 2017-09-30 | 2017-11-08 | 782,562,000 | 782,562,000 | 32,944,000 | 32,944,000 | yes | https://www.sec.gov/Archives/edgar/data/1434729/000143472917000020/0001434729-17-000020-index.htm |

Repaired filings (source=repair) in this timeline: none

## Timeline 2: cik 1409171 Titan Machinery Inc., origin filing 0001409171-16-000135

* Origin filing (q): period 2016-07-31, filed 2016-09-01 -> forecast time T = 2016-09-02 (end of day, ET); fiscal position 2; predicted end of q+1 2016-10-31 (T must not exceed it).
* Inputs (all filed on or before T): q-1 2016-06-02, q-2 2016-04-13, q-4 2015-09-09, q-5 2015-06-09.
* Label filing (q+2): 0001409171-17-000023, filed 2017-04-07 (after T, within 270 days, on or before 2018-12-31).
* Features computed from these inputs: g0 = 100[R(q)/R(q-4) - 1], g1 = 100[R(q-1)/R(q-5) - 1], size, m, dm (see origins.csv).

| role | adsh | form | period end (panel) | filed (panel) | R (panel) | R (EDGAR instance) | O (panel) | O (EDGAR instance) | period/filed match EDGAR page | URL |
|---|---|---|---|---|---|---|---|---|---|---|
| origin q | 0001409171-16-000135 | 10-Q | 2016-07-31 | 2016-09-01 | 278,333,000 | 278,333,000 | 1,422,000 | 1,422,000 | yes | https://www.sec.gov/Archives/edgar/data/1409171/000140917116000135/0001409171-16-000135-index.htm |
| q-1 | 0001409171-16-000113 | 10-Q | 2016-04-30 | 2016-06-02 | 284,860,000 | 284,860,000 | -1,201,000 | -1,201,000 | yes | https://www.sec.gov/Archives/edgar/data/1409171/000140917116000113/0001409171-16-000113-index.htm |
| q-2 | 0001409171-16-000104 | 10-K | 2016-01-31 | 2016-04-13 | 335,474,000 | 335,474,000 | -45,257,000 | -45,257,000 | yes | https://www.sec.gov/Archives/edgar/data/1409171/000140917116000104/0001409171-16-000104-index.htm |
| q-4 | 0001409171-15-000079 | 10-Q | 2015-07-31 | 2015-09-09 | 334,190,000 | 334,190,000 | 6,788,000 | 6,788,000 | yes | https://www.sec.gov/Archives/edgar/data/1409171/000140917115000079/0001409171-15-000079-index.htm |
| q-5 | 0001409171-15-000069 | 10-Q | 2015-04-30 | 2015-06-09 | 353,196,000 | 353,196,000 | 1,724,000 | 1,724,000 | yes | https://www.sec.gov/Archives/edgar/data/1409171/000140917115000069/0001409171-15-000069-index.htm |
| label q+2 | 0001409171-17-000023 | 10-K | 2017-01-31 | 2017-04-07 | 317,621,000 | 317,621,000 | -7,601,000 | -7,601,000 | yes | https://www.sec.gov/Archives/edgar/data/1409171/000140917117000023/0001409171-17-000023-index.htm |

Repaired filings (source=repair) in this timeline: 0001409171-16-000135

## Exclusion: cik 1069258 KRATOS DEFENSE & SECURITY SOLUTIONS, INC., origin filing 0001104659-12-032628

* Origin: period 2012-03-25, filed 2012-05-03, T = 2012-05-04.
* input_status = missing_qm4; all reasons: missing_qm4;missing_qm5;length_unknown_g0;length_unknown_g1; hole-affected lags: qm4;qm5;.
* The q-4 filing (period end about 350-380 days before 2012-03-25) is not in the panel. The EDGAR full-index lists an original 10-Q/10-K by this issuer in that interval that is absent from FSDS and has no XBRL instance (see repaired_filings.csv), so the origin is excluded rather than substituted with another quarter.

| unresolved filing | form | filed | status | URL |
|---|---|---|---|---|
| 0001104659-11-026467 | 10-Q | 2011-05-06 | no_xbrl_instance | https://www.sec.gov/Archives/edgar/data/1069258/000110465911026467/0001104659-11-026467-index.htm |
