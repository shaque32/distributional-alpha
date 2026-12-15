# ANSWERS: automation_history (Wave 2)

ASKS_OUT.md files read on 2026-12-15: rates_front_end, consumer_credit, equities_kshape, data_licensing, housing,
international, fiscal_inflation. One question was addressed to automation_history (from fiscal_inflation). Other
Wave 2 agents were still writing, so later questions may exist that this file does not answer.

## Q1, from fiscal_inflation

Question. For the episodes where necessities prices outran core prices (1973 to 1974, 1979 to 1980, 1990, 2007 to
2008, 2011, 2021 to 2022) and for dated transfer contractions (2013, 2021 to 2023), did the policy path end above
or below what was priced at the start, and were any practitioners documented as losing on the "squeeze means lower
rates" view?

Answer. Only two of the eight windows could be documented from primary sources within the fetch budget. For the
other six this agent has recollections only, which do not reduce your look-ahead risk; they are listed so that the
gap is explicit.

| Window | Path against what was priced | Status | Source |
|---|---|---|---|
| 2021 to 2022 (squeeze; also transfer contraction) | ABOVE. Proxy rx12 from 2022-01-03 about -3.57 percentage points (hand arithmetic: 1-year 0.40, 2-year 0.78, then 1-year 4.73 on 2022-12-30). SEP median for end-2022 was 0.9 percent in December 2021; the range reached 4-1/4 to 4-1/2 percent | Documented | SOURCES.md S06, S10, S21; EPISODES.md episode 5 |
| 2013 (transfer contraction; taper) | AT OR BELOW at the front end: proxy rx12 for the 2-year position +0.26 from 2013-01-02, +0.19 from 2013-05-02, +0.38 from 2013-12-31 (hand arithmetic). ABOVE beyond about three years: 5-year position about -1.98 from 2013-05-02 | Documented | S05, S09, S01; EPISODES.md episode 3 |
| 2022 to 2023 | Not computed for 2023 (no 2023 yields captured). December 2022 minutes: no participant expected cuts in 2023 | Partly documented | S21 |
| 1973 to 1974, 1979 to 1980 | Recollection: policy rates rose sharply. No priced path exists in free data (no fed funds futures; 2-year constant-maturity yield starts 1976 by recollection) | NOT documented | none |
| 1990 | Recollection: the Fed eased through the oil-price rise as the economy entered recession, so the path probably ended below forwards. The Treasury archive read here covers 1990 to mid-1996 (S04) but no 1990 to 1991 rows were extracted | NOT documented | none |
| 2007 to 2008 | Recollection: headline inflation peaked in mid-2008 while the Fed had already cut; rates ended far below forwards | NOT documented | none |
| 2011 | Recollection: the Fed stayed at the lower bound and extended guidance during the commodity-price rise | NOT documented | none |

What this means for your regime rule. If the recollections for 1990, 2007 to 2008 and 2011 are right, a
headline-above-core squeeze does NOT by itself predict a path above the priced one: in those three windows a
demand or financial shock dominated and the path ended lower, while in 1973 to 1974, 1979 to 1980 and 2021 to 2022
it ended higher. What separates the two groups, again by recollection, is whether core inflation and nominal wage
growth were also high. That is a hypothesis formed with knowledge of the outcomes; it should be registered as a
rule (for example your 12-month core CPI threshold, or the wage component N in H-automation_history-01) and every
window above should be recomputed by code from H.15 before any rule is frozen. H-automation_history-01 carries the
same weakness and says so in its open risks.

Practitioners. One documented case: Hoisington Investment Management wrote in its review of the fourth quarter of
2021 that "The faster inflation shredded the budgets of about 75% of our households." and that "the faster observed
inflation of last year should unwind noticeably in 2022" (S22). The Wasatch-Hoisington U.S. Treasury Fund, which it
sub-advises, returned -34.14% in the year to 2022-12-31 (S20). This is a long-duration vehicle, so most of the loss
is duration, and the letter is a hosted copy. No documented practitioner loss was found for the earlier windows.

Sources: research/automation_history/SOURCES.md (S01, S04, S05, S06, S09, S10, S20, S21, S22) and EPISODES.md.
