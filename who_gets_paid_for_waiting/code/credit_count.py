#!/usr/bin/env python3
"""Ceiling count and fee break-even for the county tax certificate lead.
Fees are statutory (FL ch.197, AZ title 42). County totals are NOT verified from a source
opened in this study. No prices or outcomes. Run: python3 -I credit_count.py"""

counties = {"FL (late May / June 1)": 67, "AZ (February)": 15, "IA (third Monday in June)": 99}
total = sum(counties.values())
years = lambda r: max(0.5, 1000 / r)
print(f"raw county auctions/yr (ceiling): {total}; years to 1000 = {years(total):.1f}")
print(f"clustered by state deadline: {len(counties)}/yr; years = {years(len(counties)):.0f}")
rest = total - max(counties.values())
print(f"drop largest cluster: {rest} auctions, {len(counties)-1}/yr; years = {years(rest):.1f} / {years(len(counties)-1):.0f}")
print("auctions with a verified cash-short SELLER: 0")

for label, fee, face in [("FL redemption fee, $250 certificate", 6.25, 250),
                         ("AZ purchase processing fee (max), $250 lien", 10.00, 250)]:
    print(f"{label}: 1.5x fee = ${1.5*fee:.2f} = {1.5*fee/face:.2%} of face")
for a in (250, 3500):
    print(f"net return needed to earn $100/yr on ${a} deployed: {100/a:.1%} (before annual fixed costs and losses)")
print("brokered CD: $1 per $1,000 secondary trade; 1.5x = %.2f%% per side" % (1.5 * 1 / 1000 * 100))
