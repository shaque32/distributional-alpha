# Known-answer reference data (tests/test_known_answer_published.py)

Data for `test_published_reference_values` (spec section 7: "textbook Newey-West, Hodrick, and Clark-West cases with
published answers"). Each file is stored byte for byte as distributed upstream (R `save()` format); the test checks its
sha256 before use and decodes it with a small reader of R's serialization format written in the test (no R needed).
The published values the test reproduces are quoted, with their exact location, in comments next to each case in
`tests/test_known_answer_published.py`. Nothing here is lab data; these files are used by tests only.

Retrieved 2026-12-16 by the Wave 4 builder with `git clone --depth 1` of CRAN's read-only GitHub mirrors
(github.com is on governance/fetch_allowlist.yaml; the CRAN and JSS hosts are not).

| File | sha256 | Source | Licence |
|---|---|---|---|
| `Investment.rda` | `3baae1aaaa7bac4cac08ca1d55f103f5e22e7d3c9509bd1d76dd55106780bfe0` | R package sandwich 3.1-3, `data/Investment.rda`, https://github.com/cran/sandwich/blob/7d3468d34fdaeaab40b64759ed6a953f69c0b3fb/data/Investment.rda (CRAN MD5 `b2df7ddd1bbd460891c35dbe557eaeb2`). US investment data 1963-1982 from Greene (1993), *Econometric Analysis*, 2nd ed., Table 15.1; underlying source Economic Report of the President (1984). | Package: GPL-2 or GPL-3. Underlying figures: US Government publication (public domain). |
| `PublicSchools.rda` | `2ae40eda52847a1b365dba1824fb2237cd281add455b6f90ebf49cfca1577a91` | R package sandwich 3.1-3, `data/PublicSchools.rda`, same commit. Per capita public school expenditure and income by US state, 1979, from Greene (1993), Table 14.1; underlying source Statistical Abstract of the United States (1979). | Package: GPL-2 or GPL-3. Underlying figures: US Government publication (public domain). |
| `rz2013.rda` | `9415cbe8fb6332b7c71ce414829cf6eea4c62e60cced65345664e1b9b60f00bf` | R package forecastdom 0.1.1 (CRAN, published 2026-11-01), `data/rz2013.rda`, https://github.com/cran/forecastdom/blob/4a93368af7df9bad3c712b456071dcf4f386a4b0/data/rz2013.rda (CRAN MD5 `4ffbf4de59dd4ce4d0937717e73f56f3`). Monthly log equity premium and Goyal-Welch predictors, 1926-12 to 2010-12, as used by Rapach and Zhou (2013); the package documents its source as the replication archive https://github.com/gabbocg/rz2013 and, underneath, Amit Goyal's data page. | Package: MIT (copyright 2026 Gabriel Cabrera). Underlying Goyal-Welch data: posted publicly for research with no licence stated; the equity premium is derived from CRSP index returns. Flagged for human review under the data-ethics rule (spec section 11) although the file is used only as a test fixture. |

Published outputs used (fetched in the same clones; sha256 of the documents as retrieved):

- Newey-West and White HC0: Zeileis, A. (2004). Econometric computing with HC and HAC covariance matrix estimators.
  *Journal of Statistical Software* 11(10), doi:10.18637/jss.v011.i10, in the slightly modified version shipped as the
  sandwich package vignette, `inst/doc/sandwich.pdf` (sha256
  `bd6edc7747e13f33664ac8824bbbc9977b31e9017e5599cba53301386e50e27d`),
  https://github.com/cran/sandwich/blob/7d3468d34fdaeaab40b64759ed6a953f69c0b3fb/inst/doc/sandwich.pdf:
  Section 4.1 (page 10) for HC0, Section 4.2 (page 11) for Newey-West.
- Clark-West: forecastdom vignette "Replicating Rapach & Zhou (2013)", `inst/doc/rz2013-cw-macro.html` (sha256
  `b4e3cc3416de7ebfe4c5fb387eafb08b240b33345e88b6ea35bb9c0929fb568a`),
  https://github.com/cran/forecastdom/blob/4a93368af7df9bad3c712b456071dcf4f386a4b0/inst/doc/rz2013-cw-macro.html,
  table under "Macro predictors". This is printed output of an independent R implementation on the shipped data,
  not a value from a peer-reviewed paper.

Hodrick (1992) estimator 1B: no published numeric example on freely obtainable data was found (see the docstring of
`test_hodrick_1b_known_answers`), so no data file is stored for it.

The two cited documents are stored in `sources/` byte for byte as fetched from the pinned commit URLs on 2026-12-16
(raw.githubusercontent.com); their sha256 match the hashes cited above, and every expected constant in
tests/test_known_answer_published.py was checked by the director against the stored text (sandwich.pdf section 4.1
and 4.2 output; rz2013-cw-macro.html table under "Macro predictors").
