# Card adversary review: R2-fiscal_inflation-02 (Opus half of the panel)

Reviewer: card_adversary_opus, Round 2 Wave R3, 2026-12-16.
Read: round2/cards/R2-fiscal_inflation-02.yaml, reviews/round2/R2-fiscal_inflation-02.citations.md, SPEC.md sections 1 to 3, revised_prompt_v4.md sections 4 and 5, round2/closed_hypotheses.yaml. The other Round 2 cards were read only for overlap. No data file, power result, research note, other review or director prose was opened. Numbers are quoted from the card or its citation review.

**Verdict: reject**

**Single strongest reason.** This hypothesis cannot be tested with this design, and the card says so.
- The sample has about 200 monthly origins from 2007, overlapping at 3 months.
- Outside the caseload cycle, the predictor's real variation comes from a handful of legislated events. By my recollection (not verified here), these are the 2009 benefit increase and the 2020 to 2023 emergency allotments. Both coincide with large moves in unemployment.
- The card quotes a minimum detectable effect from the Round 1 diagnosis of about 0.27 at 3 months for a longer 2001-2023 design. Its own plausible effect is 0.01.
- Seed 5's condition, a pass that does not lean on 2020 to 2021, "cannot be met" in the author's words.

Running it would spend a trial and an exploratory slot to confirm a data gap the card has already documented. The gap itself, the lack of a long monthly means-tested transfer series, should be logged instead.

**Re-parameterisation of a closed test (v4 section 4): No.** The predictor is programme cash from the Daily Treasury Statement. It is neither a wage-decile gap nor an income-weighted CPI. The target is the change in core CPI over 3 months, not a Treasury return. No closed estimate is cited.

**Is plausible_oos_r2 honest? Yes.** The card claims 0.01 and says it "may be zero". The citation review finds the quoted micro and macro evidence present. The figure is not derived from any source, and the card labels it a judgement. Nothing above 0.05 is claimed.

## Attacks
1. **Is the target a genuine forecasting error?** Stage A only, claim level 3. The consensus note is correct. Design flaw: the target, pi12(m+3) - pi12(m), contains the known base-year 3-month change, and that change is not in the core baseline. (The same flaw appears in R2-fiscal_inflation-01 and -04.)
2. **Spanning.** SNAP benefits are indexed to food prices, and caseloads follow unemployment. The core baseline includes both food-at-home inflation and the change in unemployment, and the card expects the spanning gate may fire. What remains after residualisation is the legislated events.
3. **Stock vs flow.** It is a flow, correctly labelled.
4. **Construct validity.**
   - SNAP benefits can be spent only on food at home, which is outside core CPI. The direct demand effect therefore falls outside the target. The mechanism depends entirely on fungibility.
   - Reviewer recollection, to be verified by the builder before any load: under electronic benefit transfer, federal SNAP funds are drawn from the Treasury when benefits are redeemed at retailers, not when they are issued. If that is right, the DTS line records spending, not receipt. That would remove the claimed lead ("weeks before any spending").
   - TANF lines are state block-grant drawdowns, which the card concedes are "only loosely tied to cash reaching households".
   - Only two programmes are covered, so the measure understates the transfer flow.
5. **Effective sample and testability.** About 200 overlapping monthly origins, two subperiods, and a leave-one-cycle-out clause that deletes 2019-07 to 2022-02. On the card's own figures, it is untestable as a confirmatory claim and barely informative as an exploratory one. The equivalence bound would be wide.
6. **Regime dependence.**
   - The sign flips under automatic stabilisers, which is the dominant source of variation outside legislated events. The card handles this with a baseline control rather than an interaction, which is correct given v4 5.3.
   - In a sample this short, the control and the signal cannot be separated.
7. **Look-ahead, vintage and timing table.**
   - The DTS is published the next business day and is not revised, so there is a genuine speed advantage on paper (but see item 4 on redemptions).
   - The line-name mapping across layouts was verified only for 2005-10-03. The citation review notes that the listed layout changes do not concern these lines.
   - The deflator month (CPI for month d-2) does not match the cash months. This is minor.
8. **Licensing and feasibility.** Fiscal Data is public and cleared, but not loaded. It is feasible, but the per-layout schema contracts are real work, and the card has no other cleared source with longer history.
9. **Competing explanations.**
   - Announcement effects: the legislation is public before the cash moves.
   - Caseload cyclicality.
   - Food-price indexation.
   - The 2020 to 2021 episode, which every model knows.
10. **Re-parameterisation.** No. See the ruling above.
11. **plausible_oos_r2.** Honest. See the ruling above.

## Overlaps
- It shares its outcome concept (core CPI change) with the Stage A targets of R2-rates-01 and -02, but the target definition differs. No keep decision is needed because this card is rejected.
- Record the data gap (a monthly means-tested transfer series reaching back to the 1960s or 1970s) in the Gate 1 record as the reason seed 5 is untestable with free public data.
