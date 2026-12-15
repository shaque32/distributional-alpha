# STATE: fiscal_inflation

Updated: 2026-12-15, Wave 2.

Done
- Read the brief, SPEC sections 1 to 3, 5, 6, 11, schema, FACTS.yaml, market-data gap, asks.
- 25 of 25 WebFetch calls used (3 failed). Sources and quote fragments in SOURCES.md; findings for director
  questions (a) to (d) in NOTES.md.
- Four cards: H-fiscal_inflation-01 (means-tested transfer cash flow, front end, slack rule; level 3),
  -02 (quintile-weighted necessities price squeeze, front end, both signs; level 3, long history),
  -03 (deficit incidence, breakevens and long end; level 3, near untestable), -04 (customs cash flow, core
  goods CPI; level 2, two episodes, control only). No card for top-decile wealth effects: no usable spending
  flow by income exists (reason in NOTES.md).
- ANSWERS.md answers rates_front_end, consumer_credit and equities_kshape. ASKS_OUT.md has six questions.

Main findings
- Transfers to low-income households ARE measurable as a dated flow: Daily Treasury Statement programme lines
  (daily, from 2005-10-03). Split unit is programme eligibility, not household income.
- The current deficit is not a low-income transfer deficit (CBO projects losses at the bottom, gains at the
  top); tariffs are a price-level shock plus fiscal tightening.
- Core CPI (2.9) and core PCE (3.3) classify today's regime differently under threshold rules, and core PCE
  is not usable data.

Open questions
- Can code reach the Treasury API; are archived statement PDFs complete (native vintages)?
- Start dates of H.15 inflation-indexed yields and the fitted curves (unverified).
- Student-loan collections restart date and unemployment-supplement dates lack a primary source.
- Official evidence on tariff incidence by income.
- Nothing was validated by code: no YAML or schema check was run by this agent, and no quote was checked
  against raw text.

Next step
- Wave 2b: freeze one regime rule shared with rates_front_end; revise cards after data_licensing answers;
  drop card 04 to a control if incidence stays unverified.
