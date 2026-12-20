# Critique 03: Labor economist (automation and AI exposure)

## Verdict
Round 3 ran a clean, well-powered test, but of a different mechanism from the one Round 4 wants to pursue. R3-state-01 measured a sector-mix gap (leisure and hospitality against total private jobs) as a cyclical leading indicator of LAUS unemployment. Its null says little about AI: exposure on every standard measure sits in white-collar, better-paid occupations, nearly the opposite of leisure and hospitality, and displacement shows first in young workers' hiring, not 3-month all-age unemployment. The proposed AI direction is the right next question. The prompt has to fix four things: the exposure measures validate potential, not adoption; their licences are partly unverified; the robots analog needs paid data and is the wrong shape; and the outcomes that carry the mechanism are young workers' employment and hires within exposed cells, not stock returns or unemployment rates.

## What Round 3 got right
- The AI card (R3-state-03) was rejected before the gate instead of being forced through on about ten post-shock months (G1-2).
- The card adversary showed the Canaries effect (ages 22 to 25) is diluted 10 to 100 times in all-age state unemployment: the key lesson for Round 4's outcome choice.

## Top flaws or risks

**1. The report bundles "low-wage" and "junior" as one mechanism.** The executive summary lists "low-wage and junior workers lose out first" as one video idea, and "What this means" reads the null as evidence on "low-wage workers go first." These are distinct claims: leisure and hospitality is low-wage and has low AI exposure, while the Canaries effect sits in exposed occupations. Round 3 tested neither the junior claim nor any AI claim. Fix:
> "The Round 3 null (R3-state-01) is about a low-wage sector-mix gap as a cyclical predictor of all-age state unemployment. It is not evidence for or against AI displacement, and no Round 4 card may cite it as such. Every AI card must state which group it predicts is affected (by age, occupation exposure and wage level) and why the Round 3 null does not already cover it."

**2. Unemployment rates are the wrong outcome for displacement.** Exposed young workers who are not hired stay in school, take other jobs, or never enter the labour force, none of which shows up quickly in unemployment. Fix:
> "AI and automation cards use quantity-of-entry outcomes: employment and hires of workers aged 22 to 24 (or 19 to 24) relative to workers aged 35 to 54 in the same industry and geography (a within-cell age contrast), or employment shares by occupation. Unemployment-rate outcomes are allowed only as a secondary, reported check."

**3. Exposure scores measure technical potential, not adoption or substitution.** Felten-Raj-Seamans AIOE (Strategic Management Journal 2021), Eloundou et al. ("GPTs are GPTs", 2023) and Webb's patent-overlap scores all rate whether AI *could* do an occupation's tasks. None distinguishes substitution from complementarity. Each rises with education and wage, so a high-exposure sort is also a sort on skill premium, tech-sector cyclicality and interest-rate sensitivity. The card adversary noted high-exposure states were also hit by the 2022-23 tech and rate layoffs. Fix:
> "Any exposure-sorted design must include, in its registered core baseline or as a matched control, the cell's pre-period wage level or a routine-task-intensity measure (Autor-Dorn style, built from O*NET), plus an industry or sector effect. It must report the correlation between the exposure measure and the controls. Use at least two exposure measures built before 30 November 2022, registered together with one designated primary. Disagreement in sign between them counts as a fail."

**4. The licences on the exposure data are not cleared.** I verified the following:
- O*NET database files are CC BY 4.0 (onetcenter.org/license_db.html), with attribution and version number required.
- AIOE is hosted at github.com/AIOE-Data/AIOE. A World Bank reproducibility package that redistributes it carries BSD-3 for the package, but I found no licence for the data itself (unverified).
- The Eloundou et al. scores are in the openai/GPTs-are-GPTs GitHub repository. Licence unverified; I could not read the repo from this session.
- Webb scores: unverified hosting and terms.
- The Anthropic Economic Index on Hugging Face states "Data released under CC-BY, code released under MIT", but its metadata header says MIT. It is a 2025-onward usage measure, inside the holdout window.

Fix:
> "Wave R4-data clears each exposure source (licence text quoted, storage and AI-processing allowed, version and date frozen) before any card uses it. O*NET (CC BY 4.0) is cleared in principle. A source with no stated licence is not used. Post-November-2022 usage measures (for example the Anthropic Economic Index) may be used only as a secondary exposure measure in forward tests, never in development-sample designs."

**5. The crosswalk from occupation to unit is where the noise lives.** Occupation scores must be mapped to states, metros or industries through employment weights. BLS OEWS occupation-by-industry and occupation-by-area tables are free (US federal work; terms unverified). Industry averages compress the spread, since most industries mix exposure levels. Fix:
> "Before any power gate, report the share of occupation-level exposure variance kept after the crosswalk (fixed pre-2022 OEWS weights). If less than 25 percent of the variance is kept, the card states that its sort is coarse and that its plausible effect must be scaled down by that share."

## On the proposed AI / cross-sectional direction

**Agree** that AI varies across many units, that the test must be forward, that the published exposed-firm result (Eisfeldt, Schubert and Zhang, "Generative AI and Firm Values", NBER w31222) is not a discovery, and that an industry sort is not a firm signal.

**Disagree on ranking.** The coordinator ranks stock returns as the strongest channel. For mechanism it is weakest: post-ChatGPT returns priced a margin story, not a distributional one. An inequality edge needs a link from labour displacement to a demand or credit outcome. The lab should first show, on free data, that the labour channel exists in a form that can be measured forward. Otherwise a stock sort tests an AI-beneficiary factor, not inequality mispricing.

**Change the analog.** Acemoglu-Restrepo robot exposure needs IFR robot stocks, which I believe are sold commercially (unverified price, but not free). Using them breaks the no-paid-data rule. The shape is also wrong: robots hit manufacturing production workers over decades and are identified from a few commuting-zone long differences, not a monthly panel. Better pre-2024 uses:
- **Placebo dates on the actual AI exposure measures.** Run the registered design with fake shock dates (for example 2014-11, 2016-11, 2018-11) on 2005-2019 data. This measures pre-trends and the false-positive rate of "exposure × post." Exposed white-collar cells grew faster through the 2010s, so a naive design will "find" effects.
- **Routine-task intensity (Autor-Dorn, from O*NET) as the automation analog** for power calibration. It is free and occupation-based, it goes through the same crosswalk, and it fits the same within-cell age design.
- Count all of this as design calibration. It is never evidence about AI.

**Outcomes that carry the mechanism, ranked:**
1. Census QWI: age (19-21, 22-24, ...) × industry × state, county or metro, quarterly from the 1990s; noise-infused, suppression flags, about three quarters' lag (QWI 101). Best fit for a within-cell age design; slow forward.
2. CPS basic monthly public-use files from Census (age × occupation, national): fastest forward, small cells. Not IPUMS, which needs a login.
3. OEWS occupation × metro, annual. Measures exposure directly but has no age split.

Metro and industry outcomes come before stocks.

## Must-have clauses for the Round 4 prompt
- "Round 4's AI work runs in two stages. Stage L (labour, claim level 3): exposure-sorted young-worker entry outcomes, forward. Stage M (market): an industry or portfolio sort is registered now and evaluated only if Stage L passes forward. Both are registered before the registration date and both count as trials."
- "Exposure measures are frozen at versions published before 30 November 2022 (O*NET-based AIOE; Eloundou et al. if its licence clears). Crosswalk weights are frozen at OEWS May 2022 or earlier. Record the sha256 of every frozen file."
- "Primary outcome: log employment (or hires) of workers aged 22-24 minus aged 35-54, within industry × geography cells (QWI), regressed on cell exposure, with cell and time effects."
- "Placebo-date gate: before freezing, run the design at three or more pre-2020 fake shock dates on development data. If any placebo rejects at the registered threshold, the design is revised (disclosed as a version) or dropped."
- "Power is simulated with the real exposure vector, including its geographic clustering. Unit-independent placeholders, as used in R3-state-03, are not allowed. Report how many forward quarters are needed to reach the required power, allowing for QWI's publication lag. If the answer is over 8 quarters, say so as the result."
- "The 2024-2026 holdout is model-contaminated for AI outcomes (models know the Canaries findings). It may be used once, as a secondary check, labelled contaminated. Only post-registration data count as clean."
- "No robot (IFR) or firm workforce data unless the owner lifts the paid-data limit in writing."
