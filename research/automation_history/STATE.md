# STATE: automation_history

Updated 2026-12-15, end of Wave 2. WebFetch calls used: 25 of 25.

## Done
- EPISODES.md: five episodes where "household distress means lower rates than priced" lost or misled (1994, 2004
  to 2006 partly, 2013 taper, 2016 to 2018, 2021 to 2023), each with what was priced, what happened and the
  distributional backdrop, quoted from Fed, New York Fed, BLS and Treasury sources. Failed practitioners:
  Hoisington (own letter plus SEC filing), Rokos (news report), the FOMC's own projections.
- AUTOMATION.md: automation and labour share are claim level 1 to 2; no free real-time flow isolates automation.
- Cards: H-automation_history-01 (source of stress sets the sign; BLS-only, 1976 to 2023), -02 (maturity
  gradient: policy path against term premium), -03 (labour-share flow, expected null). All use a Treasury proxy
  target; none is above level 3.
- ANSWERS.md: one question, from fiscal_inflation. ASKS_OUT.md: four questions. SOURCES.md: 24 sources with quotes.

## Open questions
- Distributional backdrop for 1994 and 2004 to 2006 is undocumented; priced paths for 2004 to 2006 and 2015 to
  2018 were not obtained; winning episodes were not documented, so no base rate exists yet.
- All proxy returns are hand arithmetic from par yields and must be recomputed by code.
- Recollected counter-examples (2008, 2011: high headline inflation, rates then far below forwards) cut against
  the sign rule in card 01 and in the fiscal_inflation and rates_front_end regime rules.
- Series start dates (2-year constant maturity, BLS earnings) and the depth of BLS archived releases are unverified.
- Quotes are WebFetch fragments; two contain fraction or dash characters that may not match raw text.

## Next step
Amendment pass: rates_front_end to decide whether card 01 merges with H-rates_front_end-04 as one family and
whether card 02 becomes the standing duration check. Then code should compute proxy excess returns for every
month since 1976 from H.15, so that winning and losing episodes are counted on the same basis.
