# Brief: licence clerk (close-out, spec s4 item 5)

Role: licence clerk. Model: Sonnet. Repo /home/user/distributional-alpha, branch claude/project-thread-4jwspm. Read SPEC_CLOSEOUT.md sections 1, 2 (E6, E7) and 4 item 5.

Task: for each file in data/licences/*.md (not README.md first; then README.md last), append a section "## Close-out evidence relabel (2026-12-17)" containing:
- robots.txt lines read for the exact path: quote them only if the existing record already quotes them; otherwise write "not recorded; not re-read in the close-out (no network in this session)".
- response to a generic request: as recorded, or "not recorded".
- key or sign-up needed: as recorded, or "unverified".
- evidence label for any "barred" or "cleared" statement: "verified" only where the record quotes the robots line or terms text for the exact path; otherwise "treated as barred, unverified" or "cleared on the quoted terms; <flag> unverified".
Specific rulings:
- bea_pce_bridge.md: change the wording to "treated as barred; location and robots status unverified" (E7). Do not delete the old text; add the relabel below it.
- ken_french.md: ruling becomes "used under a disclosed deviation (automated download and AI processing flags were unverified when used); no further pulls or reads until the owner rules". Keep all hashes.
- README.md: update the summary table rows for these two sources to match, and add a "Licence deviations" list: Ken French (automated download, AI processing unverified; what was published: aggregate statistics only), Census QWI (redistribution flag; read census_qwi.md to state it exactly), NAICS crosswalk page (terms unread; read crosswalks.md to state it exactly).
Also write closeout/facts/licence_deviations.json: a list of {source, flags_unverified_when_used, what_was_read, what_was_published, current_ruling} for every source used while any flag was unverified, derived by reading the records (and round4 code under src/round4 for what was read). Quote raw terms text where you rely on it.

Limits: no network, no fetch. Do not probe any host. Never edit approvals/, governance/, templates/, src/conductor/, src/gates/, .claude/, .github/. Never write an email address. Do not commit; the director commits. Final answer under 300 words: files changed, the ruling per source, anything ambiguous.
