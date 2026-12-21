# Customer researcher, second pass: report

Scope: `customer/PASS2`. Inputs: `GROUP_A/assignments.csv`, `GROUP_B/assignments.csv`, cached 10-Ks in `raw/edgar/10k/`.
No SEC requests were made (every filing was already cached); the SEC_UA value was never used or written. Nothing dated 2019-03-29 or later was opened. Text copies of the filings are in `txt/` (built by `code/mk_txt.py`); all numbers in decisions come from `code/spec_*.py` via `code/build.py`, which recomputes the bound and refuses any accept below 0.70.

## Outputs
- `pass2_decisions.csv`: 973 rows. First-pass columns, plus `prior_decision`, `prior_reason`, `changed`, `reread`, `pass2_note`.
- `pass2_audit.csv`: the 30-row audit.
- `progress.txt`: checkpoints.

## Rows re-read
443 rows re-read by hand against the original filing: 441 in scope plus 2 extra Group A rows (including Bloomin' FY2013) that were re-read with their issuer. Group A 121, Group B 322.
Not re-read: 497 first-pass accepts, 33 genuine below-bound rejects (`bound_lt_70` 19, `bound_below_0.70` 14) and screen-stage structural rejects.
Every re-read row has a verbatim quote of 300 characters or fewer plus URL (checked as substrings of the normalised text); 0 accepts have bound below 0.70.

## Decisions changed to accept: 249 (A 63, B 186; 63 issuers)
By category: Apparel and services 137; Food at home 43; Household furnishings and equipment 25; Food away from home 22; Fees and admissions 8; Audio and visual 6; Pets, toys, hobbies 4; Vehicle purchases 2; Other entertainment 2.

Group A: Publix FY2013-17; Kroger FY2011-16 (b by residual); Weis; Safeway FY2013/14; Whole Foods; Sprouts; Fresh Market; iFresh FY2017; Darden FY2010-14; OSI FY2011; Bloomin' FY2012-17; Fogo; Wendy's FY2010/11; Ark FY2011; DRH FY2014; Crumbs; Group 1 FY2011/12.

Group B: Pier 1, AEO, Foot Locker (7 of 8), Children's Place, Gap, A&F FY2010/11, Kohl's FY2012/13, Williams-Sonoma FY2010-12, Ross (7), Burlington (FY2013 and Burlington Stores), Gordmans FY2011-14, Francesca's (7), Zale FY2012/13, Nordstrom (5), Body Central, Bluefly, Coldwater Creek (2), Cache (2), Stage, Jos. A. Bank (3), Mattress Firm (5), Chico's (7), NY&Co FY2016, PacSun (4), Guitar Center (2), Express (6), Talbots, Ann (3), DSW (4), Neiman Marcus FY2013-15, Zumiez (7), Wayfair (4), J.Crew (5), BBBY (7), Saks FY2012, Blue Nile FY2010, Bakers, Netflix FY2010-15, UATC FY2011, Town Sports (7), Tailored Brands (6 of 7), PetSmart (4), DXL (7), Nutrisystem FY2014-17, Ascena FY2012-14.

## Re-read rows that stayed reject: 194
- `category_share_not_documented` 64: Stater, Harris Teeter, Tops, Arden, Natural Grocers, Fairway, Kroger FY2010, Macy's, Belk, Kohl's FY2014-17, Hibbett, Burlington Coat FY2011/12, Gordmans FY2015, Monro, Hot Topic, Books-A-Million, Life Time, LCA Vision, Michaels FY2011/12.
- `us_share_unverified` 49: Williams-Sonoma FY2013-17, RH, J.Crew FY2015/16 (foreign store share above 5%), Genesco, Regis, Destination Maternity, Build-A-Bear, Aeropostale, Zulily, Neiman FY2016, Lands' End FY2014, Ascena FY2010/11/16, Perfumania FY2011.
- `bound_below_0.70` 46: AMC, UATC FY2012, Digital Cinema, Perfumania FY2012-16, Michaels FY2013-17, Foot Locker FY2014, A&F FY2012-16, Tailored FY2011, Netflix FY2016/17, Ingles, Safeway FY2010-12, Group 1 FY2013-17.
- `direct_share_not_documented` 29: AutoZone, DirecTV, Leap, Vonage (some), Lands' End FY2015-17, Zipcar, Chegg.
- `no_continuing_consumer_sales_liquidation` 6: Trinity Place / Syms.

## Audit of accepted rows (seed 20261221)
Method: from each group's first-pass `assignments.csv`, take rows with decision accept, sort by (cik, adsh), and draw `random.Random(20261221).sample(list, 15)`. Group A pool 349, Group B pool 148. Details in `pass2_audit.csv`.

Result: 8 of 30 rows have a wrong a, b or c value, and 1 more has a rounding difference (Lithia FY2015, 0.824 vs 0.822). Only one error could change the decision.
- Flanigan's FY2017 (decision-uncertain). The filing splits restaurant food 64.2%, restaurant bar 19.6% and package goods 16.2%. First pass used b=1.0 (FY2012 and FY2015 used 0.825/0.843, which only excludes package). All six Flanigan's filings are affected. If bar sales are treated as alcohol, food-only b is about 0.64 and the bound about 0.62, so they should be rejected. If bar sales count as food, b is about 0.84 and they stay accepted. Needs a ruling from the protocol owner.
- Value errors with no decision effect: Buffalo Wild Wings FY2016 (a: 14 Canadian company restaurants, a about 0.98); Cheesecake FY2016 (c: external bakery 2.4%); Benihana FY2012 (b: beverages about 14%, flag alcohol_undisclosed wrong); Kirkland's FY2016 (b: category table exists, holiday 14%, fragrance 9%, so b=1.0 is wrong, though b is at least 0.72 even excluding all non-home lines); Nutrisystem FY2011 (c: direct 95%, QVC 4%); Citi Trends FY2013 (b: home decor 3%); Duluth FY2017 (b: hard goods 5.8%).
- Pattern: `b_descriptive_single_category` gives b=1.0 even where the filing quantifies the mix (3 of 15 Group B rows). The Group B rows would still pass, but the 497 untouched first-pass accepts probably carry similar optimistic b, a and c values. Tilly's and Boot Barn have no category table in the filing; not independently quantified.

## Caveats
- The flip rate is high (249 of 443). Most flips come from three cause types: a proxy for US share, a residual b, and treating unquantified franchise or wholesale mentions as small. These are flagged in `flags` (`a_store_count_proxy`, `b_residual`, `c_franchise_unquantified_small`, `a_lower_bound_assumption`).
- Thin margins (bound 0.70-0.73): Netflix FY2015 (0.712), UATC FY2011 (0.702), Tailored FY2012/13 (about 0.71), Foot Locker (0.70-0.73), Kroger FY2012/13, Bloomin' FY2014, Group 1 FY2011/12.
- Qualitative lower-bound assumptions: Coldwater Creek a=0.90 and Netflix FY2010 a=0.95 (both flagged). Chegg was rejected on c.
- Some quotes are short but verbatim (for example BBBY store rows, Perfumania wholesale row); the note column explains the reasoning.
- No commit or push was made: `/home/user/wgs` is not a git repository.
