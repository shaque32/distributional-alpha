# Dormant re-open path (close-out, SPEC_CLOSEOUT s8)

The Distributional Alpha programme is closed on free data. This file describes the only way it re-opens. It is dormant: nothing here runs until the owner triggers it. The lab has not created or drafted the trigger file.

## Trigger

The lab re-opens only when the owner writes `governance/reopen.yaml`. That is a protected path, so only the owner can write it. A chat message, a director record, a coordinator decision or a reviewer's suggestion is not a trigger.

Fields the owner's file must contain:

| Field | Content |
|---|---|
| `lifted_limit` | Exactly one of: (a) `contact_for_host`, naming the host (for example sec.gov); (b) `data_product_bought`, naming the product and attaching the licence terms the owner read; (c) `theme_named`, naming one theme. |
| `host` / `product` / `theme` | The named item for the chosen limit. |
| `licence_terms_read` | For (b): the owner's statement that they read the terms on storage, automated and AI processing, derived publication, own-account trading and retention. |
| `search_count_accepted` | For (c): the owner accepts the cumulative search count as it stands (cards, card tests, desk-rejected themes, pre-screens). |
| `unchanged` | A restatement that the gate, the sealed holdout and the slot count are unchanged. |
| `date` and `owner` | When and by whom it was written. |

The trigger file must not contain any contact address; a contact is supplied at run time through the environment, never written into the repository. Every other hard limit in SPEC_CLOSEOUT section 1 stays in force after a re-open: no trades, no brokerage connection, no purchase the owner has not made, no sign-ups or vendor contact by the lab, no excluded sources, the sealed holdout, and no new trial outside the reserved slots.

## Mandatory pre-screen

Before any review panel, spec, card or spend: one session of at most two hours, routine models, no outcome data. It writes `prescreen/<theme>.yaml` with every field below. Any failed or missing field kills the theme; the kill is logged and counted on the "pre-screens" line.

1. The unit, and the level at which the inequality variable varies.
2. Effective units after the mandated controls, from the predictor alone (1 divided by the sum of squared shares of residual exposure variation; an event design counts independent signal values, not events).
3. The Satterthwaite df and both bars: the normal floor at 3.84 standard errors, and the t-based bar at that df.
4. The plausible effect with its external anchor: a verified publication with data ending before 2024, haircut for returns (cut 58 percent, then halve), or a smallest effect of interest derived by written arithmetic. Author judgement is not an anchor. No anchor means fail.
5. A noise figure from a cleared or published source, or a stated range.
6. Power or MDE against the bar. For any single series, years needed = 14.8 / SR squared.
7. The forward wait against the 36-month horizon. Identification may not rest on fewer than 12 time periods.
8. Licence and host status for every source, including whether an approved contact exists for each host.
9. A named listed instrument that a USD 100k to 1M retail account can trade, with a cost estimate. A design with no traded outcome is a mechanism test and never takes a slot.
10. Why it is inequality content and not a generic factor, and why it does not match a published post-2022 finding.

## After a pass

A pass is the only thing that allows a persona review and a new spec. A new spec:

- keeps every rule in SPEC_CLOSEOUT section 3 (budget, power bar, z above 3.0 under the most conservative registered standard error, 0.70 under fat tails and predictor bootstrap, verdict within 36 months, one verdict date and one futility-only look);
- adds a null-size table to the power gate (rejection rate at zero effect for each clause);
- prints each clause's MDE with the binding clause named;
- has its seeded cards pre-screened by the synthesizer before it is issued.

A day-0 reaction to public news is pricing; a level-4 claim needs post-event drift. Bought files are cut by date while streaming; nothing dated 2024-01-01 to the registration time is stored.

## Inheritance

A re-open continues this programme. It is not a fresh start. It inherits:

- the ledger at 5 trials;
- the search counts in `closeout/facts/search_count.json` (cards, card tests, desk-rejected themes, pre-screens);
- the sealed holdout (2024-01-01 to a witnessed registration time);
- the two reserved slots (4 and 5), which may be assigned only before any outcome is seen.

Closed permanently, with no re-run or re-parameterisation: C1, C2, C1x_h15, C2x_residual_core, R3-state-01, R3-state-02, R3-metro-01, R3-national-01, R3-state-03, R4-L, R4-M. R4-F was never built.
