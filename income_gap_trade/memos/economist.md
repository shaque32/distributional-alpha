# Household economist memo: does the income gap in expected delinquency change what comp-sales news means?

Status: design record, written before any outcome is seen. Exploratory research, not trading advice. No data were consulted; no web lookups. Literature references are **from memory, unverified** and marked [M]. The only numbers below are textbook normal-approximation power arithmetic.

Notation: post-entry return r = b·S + c·ΔU + d·S×ΔU + g1·ΔD + **g2·S×ΔD** + controls. Because entry is after the first jump, r measures only the part of the cash-flow news the market had not yet priced. g2 > 0 means "comp news is more persistent than priced when the gap widens".

## 1. Three mechanisms, three sign patterns

Write next-quarter comp surprise as ρ(ΔD)·S + δ·ΔD. The interaction g2 is about ρ; the main effect g1 is about δ.

**(a) Liquidity squeeze.** Constrained low-income households have a high marginal propensity to consume, so a rise in L foreshadows spending cuts. This is mainly a *level* shift (δ < 0) for issuers dependent on those households, so it loads on g1 × exposure, not cleanly on g2. Within the long-only sample (S > 0 entries) it shows up as good news fading: g2 < 0 for low-income-dependent issuers, about 0 for premium, weakly negative for mid-tier.

**(b) Trading down.** Stressed middle-income households shift baskets to value sellers. For a value seller, a positive S during widening is share gain that lasts as long as the stress does: g2 > 0. For mid-tier issuers, who are the donors, positive S is less durable and negative S more durable: g2 < 0. Premium: about 0, slightly negative if aspirational shoppers leave.

**(c) Mix/price.** The same headline comp can be ticket-led (inflation, traffic falling) or traffic-led. When the gap widens, ticket-led comps are fragile (elasticity bites, price increases get lapped): g2 < 0. Traffic-led comps are real customer acquisition: g2 > 0.

| Issuer type | (a) squeeze | (b) trading down | (c) ticket-led / traffic-led |
|---|---|---|---|
| Value/discount | − (if low-income core) | + | − / + |
| Mid-tier | weak − | − | − / weak + |
| Premium | 0 | 0 to weak − | 0 / 0 |

The sign flips within the value row across mechanisms, and within column (b) across issuer types. "Value" is two things: sellers whose core customer is low-income (a dominates) and broad value sellers who receive traded-down demand (b dominates). A pooled g2 averages opposing signs toward zero. Only the mid-tier row is sign-consistent (negative), and under long-only a negative sign mostly says "stay in cash".

## 2. L rising is not H falling

Both widen D by the same amount; they are different events.

- **L rising**: binding liquidity constraints (depleted buffers, credit limits, rent and food share). High-MPC households, so real spending follows. This is the variation mechanisms (a) and (b) need.
- **H falling**: H sits near its floor, so moves are small in absolute terms and plausibly driven by asset prices and wealth effects. It says "the top is comfortable", which is news for premium issuers, not low-end stress. It is also correlated with recent equity returns, a conventional drift predictor and risk-appetite proxy, so an H-driven ΔD may only re-label market momentum.

Implication: interactions driven by ΔL support (a)/(b); interactions driven by −ΔH point to premium strength or confounding. With ΔU controlled, ΔD identifies redistribution, but U is roughly a weighted average including the omitted middle group, so ΔL and ΔH are not separately pinned by (ΔU, ΔD). Pre-specify a secondary model replacing ΔD with ΔL and −ΔH as separate terms.

## 3. The strongest case that ΔD adds nothing (or the reverse)

1. **The comp already embeds the customer.** An issuer's transactions and ticket are a census of its own customers' actual spending last quarter. A survey of a few hundred households about a perceived probability cannot beat it for that issuer's customers. Guidance, given on the same day, embeds management's read of its consumer.
2. **Perception, not cash flow.** Stated probabilities are known to overstate realized delinquency and to move with news and sentiment.
3. **Noise.** D is a difference of two subgroup means of a right-skewed variable, each from a few hundred respondents (panel around 1,300 in total [M]); ΔD differences it again. Panel overlap dampens month-to-month noise, but cohort rotation and a few respondents reporting very high probabilities can move a subgroup mean.
4. **Slow signal, fast noise.** The income distribution of financial stress moves over quarters to years; monthly changes are mostly noise around it. The level of D, not ΔD, may be the informative object.
5. **Effective sample.** ΔD is one number per month shared by all events, and retailers report in clustered months. The effective sample is the number of distinct release months, a few per year, on a history that starts in 2024. Month-clustered errors are mandatory; a handful of clusters cannot support typed interactions.
6. **Reverse sign.** The "stressed low-income consumer" story is heavily covered. If investors over-apply it, value sellers' good news is discounted too much and mid-tier bad news is punished too much, giving drift opposite to (a).

## 4. Why mispricing could survive day one, and the horizon

Candidate frictions: limited attention to subgroup series that are not in the release headline (Hirshleifer and Teoh 2003 [M]; DellaVigna and Pollet 2009 [M]); gradual diffusion of information across specialised investors, with retail analysts not being macro-survey readers (Hong and Stein 1999 [M]); analysts anchoring on the issuer's guidance and revising slowly; and general under-reaction to earnings persistence (Bernard and Thomas 1989 [M], who also found a notable share of drift arriving around the next announcement [M]).

Every mechanism in section 1 is a claim about the *persistence of comps*, and persistence is revealed when the next comp is published. A 20-trading-day window ends roughly two months before that. It can only capture the diffusion channel (analyst revisions, peer reports), which is the weakest and most easily arbitraged part.

**Horizon chosen from mechanism: exit at the close of the first full trading session after the issuer's next quarterly comp release (about 60–65 trading days).** This is not tuned and should not be varied. Costs: fewer independent windows, overlap with two or three later survey releases (ΔD is stale by exit), more macro noise per trade. If the team keeps the 20-day exit already in the setup, the record should say it tests diffusion only, and a null there does not reject the persistence mechanisms.

## 5. Direction policy (written before outcomes)

**Recommendation: an unrestricted two-sided test.** Specifically one joint test, with month-clustered errors, that the type-specific S×ΔD coefficients (value, mid-tier, premium; types fixed in advance under section 6) are all zero.

Why not a signed restriction: theory does not fix the sign for value sellers, the cell with the most economic interest; the one sign-consistent cell (mid-tier, negative) yields little for a long-only rule; and a wrong signed restriction cannot be repaired after the fact without becoming a tuned result. A single pooled coefficient is rejected too, since opposing signs cancel.

Cost in power: against a correctly signed one-sided test at 5% and 80% power, a two-sided single-coefficient test needs about 27% more independent observations ((1.96+0.84)²/(1.645+0.84)² ≈ 1.27); a three-coefficient joint test costs more. With the effective sample in section 3.5, neither version is adequately powered. The honest expected outcome is "inconclusive", and a rejection should be read as a hypothesis for later data, not a rule.

## 6. Proving customer income mix

Acceptable evidence, all dated **before** the event it classifies:
- 10-K business or risk-factor text describing the core customer's income (e.g., discount chains describing a low- or fixed-income core customer [M]).
- Investor-day or earnings-call statements giving income cohorts of customers or of share gains (e.g., statements about gains from households above $100k [M]).
- Disclosed share of sales tendered with government benefits; credit-quality distribution of an issuer's own card portfolio in filings.

Rules: quote the passage with document and date; freeze classification per issuer-period using only prior documents; classify blind to returns; put issuers with no qualifying disclosure in "unclassified" and exclude them from typed tests.

Avoid: share-price behaviour or stress betas (circular); store maps or census overlays (ecological inference, possibly paid data); reputation or price-point impressions; later disclosures applied backwards; management's same-call explanation of the quarter (it is part of S); reclassifying after results; treating promotional claims ("we serve everyone") as measurement.
