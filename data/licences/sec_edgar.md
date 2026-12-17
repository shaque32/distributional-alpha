# sec_edgar: SEC EDGAR APIs and bulk files

- Retrieved: 2026-12-17 (attempted with generic User-Agent "distributional-alpha research lab" only; no contact address sent to sec.gov, none is approved)
- URLs tried: https://www.sec.gov/os/accessing-edgar-data ; https://www.sec.gov/privacy.htm ; https://www.sec.gov/files/company_tickers.json. All three returned HTTP 403.
- The 403 page, titled "SEC.gov | Request Rate Threshold Exceeded", says verbatim: "Automated access to our sites must comply with SEC.gov's Privacy and Security Policy. Please visit www.sec.gov/developer for more developer resources and Fair Access guidelines. Please visit www.sec.gov/privacy for more information on Privacy Policy." The terms pages themselves were refused and not read.
- From memory in SPEC 5.6 (not verified here): EDGAR requires a declared contact User-Agent and a request-rate cap. No contact is approved for sec.gov, so compliant access is impossible this round.

| Item | Answer |
|---|---|
| Storage, automated download, AI processing, derived publication, redistribution | unverified |
| History revised | unverified (submissions SIC is current, not historical, per SPEC; XBRL restatements exist but not read) |

## Ruling: excluded this round
Reason: terms unread (refused with 403), declared-contact requirement cannot be met (no approved contact), unverified terms mean excluded. R4-F cannot be built from EDGAR. Owner action: approve a contact for sec.gov, or supply a licensed fundamentals source.

## Close-out evidence relabel (2026-12-17)

- robots.txt lines read for the exact path: not recorded; not re-read in the close-out (no network in this session)
- Response to a generic request: HTTP 403 ("Request Rate Threshold Exceeded") on all three URLs, generic User-Agent, as recorded.
- Key or sign-up needed: unverified (a declared contact User-Agent is a memory-based expectation, not read).
- Evidence label: excluded; terms unread, so treated as barred, unverified (not a verified bar).
