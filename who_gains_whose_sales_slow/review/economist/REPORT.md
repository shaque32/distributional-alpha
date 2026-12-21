# REPORT: Skeptical economist (pre-score design review)

## Produced (all in /home/user/wgs/review/economist)
* ECONOMIST.md: the review (1,997 words by `wc -w`). Six facts about the design, a table of nine items with
  class and protocol reference, exact text for a new protocol section 8, a verdict, verified references.
* code/design.py: outcome-blind diagnostics. Rerun from /home/user/wgs with
  `python3 -I review/economist/code/design.py > review/economist/design_out.txt`.
* design_out.txt: its output (12 sections). Every number in ECONOMIST.md is in this file.
* code/verify_refs.py, refs/crossref_checked.csv, refs/crossref_raw.jsonl: bibliographic checks.
* refs/mlr_1994_12_art4full.pdf and two page images: Rogers and Gray (1994).
* SOURCES_AND_RIGHTS.md, refs/terms/.

## What was read
PROTOCOL.md, macro/REPORT.md, macro/RELEASE_CHRONOLOGY.md, macro/episodes.csv, macro/vintage_D.csv,
customer/GROUP_A and GROUP_B REPORT.md, counts.md and assignments.csv, ce_weights.csv, darden_2015_audit.md,
feasibility.md, acct/COUNTS.md, acct/origins.csv (input columns only), raw/ce Table 55, raw/spm text, one BLS
release (footnotes), one DISH DBS 10-K (Item 1), and the sibling briefs. acct/labels.csv was never opened.
design.py asserts that no outcome column is loaded.

## Counts
* Joined frame (pre-pass-2 assignments): 879 origins, 78 issuers, 10 categories. Evaluation (T from
  2014-01-01): 708 origins, 70 issuers. Dropped from 8,861 eligible origins: 7,103 with no listed 10-K, 866
  latest 10-K rejected, 5 stale, 8 D not eligible. PROTOCOL 7.5 reports 887 with an accepted assignment, which
  equals 879 + 8.
* Releases serving evaluation dates: 35, with 31 distinct D values and 17 reference quarters.
* Items: 5 blocking (sign and interpretation, inflation and gasoline, necessity, what D measures, related
  issuers), 2 disclosures, 2 notes.
* References: 12 Crossref lookups, 12 matched; 6 cited. One BLS PDF fetched and read from page images.

## What failed or is approximate
* Training membership per refit is approximated (T + 180 or 230 days before the refit date) because label
  filing dates were not read. The referee, who may read label_filed, should confirm the extrapolation table.
* My join is an independent reimplementation of PROTOCOL sections 1, 2 and 7. It is not the quant developer's
  join.py, which did not exist yet. Counts should be re-derived on the final frame.
* Crossref gives only the first page for Moulton (1990), so the page range is not stated.
* Crossref's licence for metadata and any statement on AI processing were not found on the two pages read.
* Nothing was committed. /home/user/wgs is not under version control.

## Open issues for the director
1. Add section 8 (text in ECONOMIST.md) before any scoring. The diagnostics 8.2a-e need code in the quant
   developer's predict.py and score.py.
2. Decide 8.4: exclude DISH DBS Corp, or keep it and report a sensitivity.
3. Pass 2 will change sample numbers. Rerun design.py with the merged assignments file as its one
   argument and update the sample numbers quoted in ECONOMIST.md section 1 if they move.
4. Correct the SPM citation date in PROTOCOL section 2 (the cached document is dated 2011-01-08).
