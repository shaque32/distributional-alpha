# Round 4 exposure construction (SPEC_R4 s5.2, s5.6, s5.7)

Built by `src/round4/exposure/` (Wave R1 and the exposure part of Wave R2). Every number lives in `summary.json`
and the CSV files, which code writes; this file only describes the steps. No outcome series (QWI employment,
returns, revenue) was loaded to build anything here; the incidence gradient was written before any outcome load.

Reproduce (raw files go to gitignored `data/raw/`, hashes in `MANIFEST.json`):

    python -m src.round4.exposure.fetch <url> <subdir>      # one file per call; bls.gov uses $LAB_CONTACT
    python -m src.round4.exposure.felten                    # PDF appendix -> felten_lm_aioe_occ.csv
    python -m src.round4.exposure.build                     # require_gate(G0, round4) then all tables
    python -m src.round4.exposure.c11                       # round4/facts/c11_first_print.json
    python -m src.round4.exposure.manifest

## Sources and attribution

- Felten, Raj and Seamans (2023), "How will Language Modelers like ChatGPT Affect Occupations and Industries?",
  arXiv 2303.01157v2 (18 March 2023), CC BY 4.0. Occupation appendix table extracted by code; scores unchanged.
- O*NET 27.0 Database (August 2022) Work Activities and Work Context. This page includes information from the
  O*NET 27.0 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Used under
  the CC BY 4.0 license (https://creativecommons.org/licenses/by/4.0/). O*NET® is a trademark of USDOL/ETA. The
  distributional-alpha lab has modified all or some of this information (element averages, standardisation, task
  composites, industry aggregation). USDOL/ETA has not approved, endorsed, or tested these modifications.
- BLS OEWS May 2022 national industry-specific (oesm22in4) and national cross-industry (oesm22nat) estimates, and
  the BLS SOC 2010 to 2018 crosswalk. Source: Bureau of Labor Statistics (public domain).
- Census LEHD QWI industry label file, schema V4.14.1 (codes used for the concordance; label text not committed,
  Census redistribution unverified). No QWI data value was downloaded.

## Steps, each ecological step named

1. Occupation score (unit: SOC 2010 occupation). `felten_lm_aioe_occ.csv`: 774 rows parsed with poppler
   `pdftotext -layout`; checks: PDF sha256, 774 rows, ranks 1..774, distinct codes, scores non-increasing; spot
   checks printed against the PDF text. Codes are treated as SOC 2010 (the paper does not say; one code, 19-1020,
   is a 2010 broad code absent from the official crosswalk and is dropped).
2. SOC 2010 to 2018 (`soc2010_2018_split_weights.csv`, `lm_aioe_soc2018.csv`). The BLS crosswalk gives no weights.
   Registered rule: each 2010 code splits equally over its k 2018 targets (w = 1/k, summing to 1 per 2010 code); a
   2018 code's score is the w-weighted mean of its scored 2010 sources. Relation counts (1:1, split, merge,
   split+merge) are in `summary.json`.
3. OEWS occupation codes (`oews_occ_to_soc2018_map.csv`). OEWS May 2022 publishes some combined codes that are not
   SOC 2018 detailed codes (e.g. 31-1120, 25-9045). Rule: such a code maps, with equal weights, to the crosswalk
   2018 codes in the same SOC broad group (first six characters) that OEWS does not publish separately. "All
   Other" residual codes have no Felten score and stay unmatched (no imputation); they lower coverage.
4. Industry exposure (unit: industry; `industry_exposure_naics4.csv`, `_naics3.csv`, `_sector.csv`). Employment-
   weighted mean of occupation scores over the detailed occupations an industry employs, weights = OEWS May 2022
   national industry-by-occupation employment (frozen). Suppressed cells (`**`) are excluded, never filled.
   Coverage = matched employment / industry total employment (00-0000 row). The 3-digit and sector tables use OEWS's
   own 3-digit and sector files. **Ecological step: an industry average of occupation scores is an industry
   characteristic. It is never a worker, firm or household signal.** It also inherits a second ecological step from
   Felten et al.: the occupation score is itself an average over abilities, not a measure of any worker.
5. Variance kept (5.2c). Share of the employment-weighted occupation-level variance of the score (over
   industry-by-occupation cells) that is between industries: between / total, same frozen weights. Below 0.25 a card
   is coarse. Reported for NAICS 4-digit, 3-digit and sector in `summary.json`.
6. Incidence gradient (5.2d, `incidence_gradient_wage_decile.csv`). National cross-industry OEWS May 2022 detailed
   occupations, ranked by median annual wage (hourly-only occupations annualised at 2080 hours; top-coded `#`
   medians ranked at the top), cut into employment-weighted deciles (each about 10 percent of employment); mean
   score per decile with national employment weights. Unit: occupation groups by wage, not workers. Written before
   any outcome was loaded. No age split: OEWS has no age dimension.
7. Controls (5.7). Routine-task intensity from O*NET 27.0 following the Acemoglu and Autor (2011, Handbook of
   Labor Economics vol. 4B, ch. 12) O*NET task measures:
   - non-routine cognitive analytical: 4.A.2.a.4, 4.A.2.b.2, 4.A.4.a.1 (Work Activities, importance IM);
   - non-routine cognitive interpersonal: 4.A.4.a.4, 4.A.4.b.4, 4.A.4.b.5 (IM);
   - routine cognitive: 4.C.3.b.7, 4.C.3.b.4, 4.C.3.b.8 reversed (Work Context, CX);
   - routine manual: 4.C.3.d.3 (CX), 4.A.3.a.3 (IM), 4.C.2.d.1.i (CX).
   Rows flagged Recommend Suppress = Y dropped; O*NET-SOC codes averaged to 6-digit SOC 2018; mapped to OEWS codes
   as in step 3; each element z-scored with OEWS May 2022 national employment weights; task measure = sum of its
   element z-scores, re-standardised; RTI = RC + RM - NRCA - NRCI, standardised. The element lists follow AA 2011;
   the single RTI composite is the lab's choice (AA 2011 report the measures separately). Aggregated to NAICS
   4-digit with the same weights as exposure. Industry median wage = OEWS all-occupation median annual wage of the
   industry. Sector effect: weighted R-squared of exposure on sector dummies. Correlations in `summary.json`
   (`controls_naics4`).
8. Substitution versus augmentation (5.2d). Not feasible from cleared sources. The Felten paper states that
   "exposure" is "agnostic as to the effects of AI on the occupation, which could involve substitution or
   augmentation" and gives no split; O*NET carries no substitution or augmentation label. Eloundou et al. (which
   some use for such splits) is excluded by licence. The RTI control is not a substitution measure and must not be
   relabelled as one; a card must justify in writing why it proceeds without the split.
9. Concordance to QWI (`concordance_oews2022_naics4_to_qwi.csv`). OEWS May 2022 industry codes and titles follow
   2022 NAICS (checked by code: one-to-one 4-digit titles compared with the QWI label file), and QWI uses 2022 NAICS
   for all years. Rules: `dddd00` -> QWI 4-digit dddd; `ddd000` (OEWS 3-digit unit inside its 4-digit file) -> QWI
   3-digit ddd; `ddd0A#` -> the 4-digit codes listed in the OEWS title; `9991..9993` OES government designations ->
   unmatched (ownership-based, not NAICS). QWI 4-digit codes with no OEWS unit (crop and animal production, forestry
   and fishing, 1153, private households, public administration) are listed in `summary.json`. Postal Service maps to 4911; QWI coverage of
   federal employment was not checked here.
10. C11 (`round4/facts/c11_first_print.json`): QWI first-print archive, directory listings only.
