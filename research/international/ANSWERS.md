# ANSWERS: international (Wave 2)

One question was addressed to this domain (research/rates_front_end/ASKS_OUT.md). The ASKS_OUT files of
consumer_credit, equities_kshape, data_licensing, housing, fiscal_inflation and automation_history contain no
question for international.

## Q1 (from rates_front_end)

Question: The r-star channel (inequality lowers the neutral rate through high-income saving) is untestable on US
front-end data alone, with one or two secular episodes. Is there a cross-country panel with real-time-safe
income-concentration flows and short-rate forecast errors that could test it cross-sectionally?

Answer: No. I found no such panel, and I do not think one can be built from free official data. Three reasons.

1. The neutral rate is mostly a common global variable, so countries are not independent observations of it. The
   Bank of England paper by Rachel and Smith states "The co-movement in rates across both advanced and emerging
   economies suggests a common driver" and puts inequality among the forces behind a shift in the GLOBAL saving
   schedule ("the global saving schedule has shifted out in recent decades due to demographic forces, higher
   inequality"). If the effect works through a world capital market, a country with rising top income shares does
   not get a lower neutral rate than its neighbours. A cross-country regression would then find nothing even if
   the channel is true. The effective sample for the secular claim stays near one episode.
2. No real-time-safe income-concentration FLOW was found for any country group. The only quarterly official
   distributional series I found outside the US is the ECB Distributional Wealth Accounts. It is wealth (a STOCK),
   experimental, starts in 2009, is "published five months after the end of each period", is built by linking the
   household survey to sector accounts, and is revised with the sector accounts. It has the same weaknesses the
   spec lists for the US DFA. Annual income-distribution databases (OECD Income Distribution Database, World
   Inequality Database) were not fetched; my recollection, unverified, is that they are annual with lags of two
   years or more and are revised. OECD terms could not be read (see SOURCES.md, items 13 and 18).
3. Free short-rate forecast errors exist for very few currency areas. Market-implied paths (overnight index swaps,
   short-rate futures) are paid for every currency. Free substitutes are a central bank's own published rate path
   (the SEP in the US; my recollection, not fetched, is that Sveriges Riksbank, Norges Bank and the Reserve Bank
   of New Zealand publish policy-rate paths) and the OECD Economic Outlook projections (terms not verified). The
   euro-area countries, where the distributional data are best, share one short rate and so add no variation in
   forecast errors at all.

What this means for the Wave 1 cards: keep the r-star channel as level 1 or 2 context, as H-rates_front_end-03
already does. Do not cite cross-country evidence as a test of it. I wrote no card for this channel, on purpose.

What international data can do instead: test the transmission-strength channel on real outcomes inside the euro
area, where the policy shock and the front end are common (H-international-01 and H-international-03), and give a
weak, descriptive check on policy-path errors across currency areas (H-international-02). None of these is a US
alpha claim.

Sources: https://www.bankofengland.co.uk/working-paper/2015/secular-drivers-of-the-global-real-interest-rate ;
https://www.ecb.europa.eu//press/pr/date/2024/html/ecb.pr240108~ae6f7ef287.en.html ; quotes in
research/international/SOURCES.md, items 23 and 24. Points marked recollection have no source.
