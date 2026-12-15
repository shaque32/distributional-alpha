# STATE: regime facts pilot (Wave 0), 2026-12-15

## Done
All 8 facts recorded in `/tmp/pilot_research/regime_facts.yaml`, each with a verbatim quote, URL and dates. 20 of 25 WebFetch calls used (one rejected by the proxy for URL length). Primary sources only.

- Fed funds target 4 to 4-1/4 percent, raised 25 bp on 2026-12-09 (statement and open market table agree).
- December 2026 SEP median: 4.1 / 4.6 / 4.1 / 3.6 for 2026 to 2029, longer run 3.4.
- CPI November 2026: 3.7 headline, 2.9 core. PCE October 2026: 3.8 headline, 3.3 core.
- Breakevens 2026-12-14: 5y 2.07, 10y 2.08.
- FY2026 deficit 1,992,473,224,352.42 (MTS Table 1, through 2026-09-30).
- Kim-Wright 10y term premium 0.9048 (2026-12-04).
- Market path: H.15 Treasury yields only, labelled as a proxy.

## Open questions
1. No true market-implied policy path (futures or OIS) from a free primary source. Is the bill and 2-year yield proxy enough?
2. NY Fed ACM term premium not obtained; the page has no numbers in text. Kim-Wright is stale relative to the 2026-12-09 hike.
3. Open market table dates the change December 10; statement is December 9. Probably effective date, not confirmed in page text.
4. Fiscal deficit: units assumed dollars; a possibly revised total (1,992,568,965,685.35) appeared in the October MTS but its label was not confirmed. No CBO corroboration.
5. Core PCE and term premium rest on a single read through the summarizing fetch model.
6. Core CPI (2.9) sits below core PCE (3.3); as published, but worth a second look.
7. Most pages were stored copies (1 hour to 7 weeks old).

## Next step
Re-fetch PCE after the 2026-12-23 BEA release; download the ACM data file and the MTS PDF directly to confirm items 2 and 4; decide on question 1.
