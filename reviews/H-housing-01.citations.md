# Citation review: H-housing-01

- Card: H-housing-01, version 1
- Date: 2026-12-15
- Reviewer: citation verifier (Wave 3 checker), model claude-opus-5-5
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible; this
  environment cannot capture raw pages. Each cited page was re-fetched independently through WebFetch, whose
  reader model returns summaries and short quotations under a length limit. "yes" below means the reader reported
  the exact string present; it is not a byte-level match against a stored page.

| # | Evidence item (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | Nearly all active mortgages fixed-rate, most below market | fhfa.gov/research/papers/wp2403 | yes | supports | yes | n/a | Batzer, Coste, Doerner and Seiler (FHFA WP 24-03, 2024); sentence continues "most have interest rates far below prevailing market rates". |
| 2 | Size of the gap, May 2024 | federalreserve.gov jefferson20240520a | yes | supports | yes | n/a | Vice Chair Jefferson, 2024-05-20; exact sentence in the Figure 6 paragraph. |
| 3 | Fixed rates dampen transmission, by less than thought | same | yes | supports | yes | n/a | Sentence continues that recent research finds the dampening smaller than previously believed. |
| 4 | IMF: high FRM share weakens transmission to consumption | imf.org WEO April 2024 ch2 | yes | supports | yes | n/a | Phrase present in WEO chapter 2; difference significant only after five quarters. |
| 5 | Policy effect depends on refinancing-savings pool | nber.org/papers/w25152 | close | supports | yes | n/a | Eichenbaum, Rebelo, Wong; same words, ligature characters differ; subject is the efficacy of monetary policy. |
| 6 | Path dependence of rate effects; basis for proxy P | nber.org/papers/w25157 | no | cannot_tell | yes | n/a | Two fetches: the page carries only title, authors and citations (Berger, Milbradt, Tourre, Vavra), no abstract; the quote could not be located. |
| 7 | Inframarginal borrowers carry over half of pass-through | federalreserve.gov FEDS inframarginal borrowers | yes | supports | yes | n/a | Ringo (2024); abstract also says pass-through is effective despite fixed rates and effects build over time. |
| 8 | Ownership rises with income | federalreserve.gov SHED 2025 housing | yes | supports | yes | yes | 33 percent ownership below $50,000 income (86 percent at $100,000 or more). |
| 9 | Mortgage rates rose sharply before Oct 2026 meeting | federalreserve.gov fomcminutes20261028 | yes | supports | yes | n/a | Exact phrase in the staff review of the financial situation, October 27-28, 2026 minutes. The December rate rise is from FACTS.yaml, not this source. |
| 10 | NMDB outstanding statistics start 2013 Q1; dictionary contents | fhfa.gov NMDB aggregate statistics | close | partially | yes | n/a | Heading present (with a zero-width space) under Outstanding Residential Mortgage Statistics; the page links a data dictionary but does not show that it lists an average rate or rate-band shares. |

Observed items: 10. Found: 7 yes, 2 close, 1 no. Supports: 8, partially: 1, cannot_tell: 1. Excluded (FRED/ALFRED): 0. WebFetch calls: 11 (one repeat on item 6, one repeat on item 8 after a reader error).

Note for the director: item 6 is cited as "the basis for the long-history proxy P", a registered predictor. The
card's central attenuation claim does not rest on it, so the verdict is weak; a strict reading of the fail rule
(a claim rests on an item whose quote was not found) would make the P construction unsupported until the paper's
text is checked from another copy.

citations: weak
