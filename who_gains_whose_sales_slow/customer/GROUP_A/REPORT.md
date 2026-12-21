# REPORT: Customer researcher GROUP_A

Produced (all in /home/user/wgs/customer/GROUP_A): screen.csv (400 rows), assignments.csv (484 rows), counts.md, demo.md, darden_2015_audit.md, feasibility.md, ce_weights.csv (28 dictionary rows), SOURCES_AND_RIGHTS.md, progress.txt, evidence/, code/ (reproducible scripts), intermediate json/logs.

Counts: 400 candidates -> 96 proceed -> 71 issuers with at least one accepted 10-K. 484 filings evaluated: 349 accepted, 135 rejected. Details by category and reason in counts.md.

Darden FY2015: accepted (bound 0.718 after correcting a to 0.996 for six Canadian restaurants and treating all of "Other Business" as non-direct); FY2016 and FY2017 accepted; FY2010-14 rejected as alcohol_weighting_unresolved.

Feasibility: H reproduced for Food away from home (-0.018) and Electricity (0.098); 28/28 rows match the xlsx; BLS release USDL-11-1395 dated 2011-09-27, table source line "September, 2011"; exclusion example Dine Brands (company restaurant sales 0.494 of revenue).

Failed or open: see handback list. Notable: revenue_parse_failed for five filings (e.g., DRH 2015, Ark FY2011, Granite City 2013, Crumbs); proxies for a (restaurant counts, total revenue geography) flagged; DISH consumer share qualitative; many grocers, utilities, airlines rejected as indeterminate or below 70 percent; the Darden FY2015-17 rows in assignments.csv were patched after the build (not reflected in assign_rest.json); the blank-check Del Taco and One Group were rejected at screen; nothing committed to a repository (the folder is not under version control, and the brief did not request commits). SEC_UA was never printed or written.
