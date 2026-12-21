ROLE: Customer researcher, second pass (requested model Sonnet, high effort). Folder:
/home/user/wgs/customer/PASS2 (cache /home/user/wgs/raw/edgar/10k/ may be reused and extended).

Read PROTOCOL.md sections 2 and 7. First-pass outputs (read-only): customer/GROUP_A/{assignments,screen}.csv,
customer/GROUP_B/{assignments,screen}.csv and each group's REPORT.md. The first pass over-rejected filings for
EXTRACTION reasons (any foreign-store mention without a disclosed revenue share, unparsed mix tables, unmatched
wholesale/franchise mentions, US share unverified, alcohol weighting unresolved, revenue parse failed). Examples:
Pier 1, Bed Bath & Beyond, Children's Place, Williams-Sonoma, Zale, Kohl's, Nordstrom, Hibbett years, Macy's,
Ross, Belk, Burlington, Gordmans, Michaels, Genesco, Darden FY2010-14, DRH, Ark, Granite City.

Task: re-read, by hand from the original 10-K (segment note, geographic note, sales-mix table, Item 1, Item 2
properties), every assignments row with decision == reject whose reason is extraction-type (indeterminate,
us_share_unverified, alcohol_weighting_unresolved, revenue_parse_failed, or similar), and every filing of
'proceed' issuers that was never decided. Apply the frozen rule exactly (>= 70% lower bound; combine shares with
max(0, a+b-1) / max(0, a+b+c-2); store counts may proxy US share only when revenue by country is not disclosed,
flagged a_store_count_proxy; foreign stores' revenue unknown and store share > 5% -> indeterminate). A decision may
change only with verbatim quoted evidence (<= 300 chars) from that filing or earlier ones, with URL. Never look
at later revenue or any outcome. Do NOT revisit genuine below-bound rejections or screen-stage structural
rejections. Also re-check 15 randomly chosen ACCEPTED rows from each group (seed 20261221) against the original
documents and report errors.
Output customer/PASS2/pass2_decisions.csv with the same columns as assignments.csv plus prior_decision,
prior_reason, changed (bool). Checkpoint as you go (progress.txt). Write PASS2/REPORT.md: rows re-read, changed
to accept by category, stayed reject with reasons, audit of accepted rows (errors found). Stay <= 3 SEC req/s.
