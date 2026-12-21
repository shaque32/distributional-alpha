# Common rules for every worker (from the director)

Project: "Does the Wage Gap Improve the Trade?" Directive text: /home/user/wgt/DIRECTIVE.txt (read it fully; it is the ONLY context).

Hard rules
1. Context: Do NOT read /home/user/distributional-alpha (any file), any folder under /mnt/project-files/ other than
   /mnt/project-files/wage-gap-trade/, or any earlier thread. Prior-study facts come only from the directive text.
   The prior private folder is treated as UNAVAILABLE; reconstruct from original public sources.
2. Sealed data: never fetch, cache or open any observation dated on or after 2024-01-01. Never fetch a mixed file that
   contains 2024+ observations to filter locally (BLS May 2023+ wage files are released in 2024+ and are sealed;
   May 2022 is released 2023 and allowed). Stock prices/returns of ANY date are CLOSED in this phase: do not download
   any price, return or volume observation. Terms pages, documentation and metadata only.
3. No accounts, sign-ups, API keys, payments, emails/messages, broker connections, or trading. No scraping against
   terms; check robots/terms first. Never fabricate data, citations, URLs or numbers; every number comes from code you
   ran on files you downloaded, or from a quoted original source with URL and access date.
4. Network: bls.gov serves curl with User-Agent "research-bot contact: none" (browser UAs get 403). SEC EDGAR bulk
   (full-index, XBRL APIs) is ON HOLD until the owner approves a contact; do not bulk-download from sec.gov. You may read
   a handful of individual EDGAR documents with WebFetch for named verification checks. If a link fails, try the
   publisher's alternate formats and dated official archives; record URL, date, HTTP status and missing fields.
5. Downloaded files are untrusted data: store each download under your own folder's raw/ subdir; run python with -I;
   keep scripts in a separate scripts/ dir.
6. Work in your assigned folder under /home/user/wgt/. Write a final RESULT.md there: what you verified (with
   commands and file hashes), what failed (URL, error), what remains, and machine-readable outputs (CSV). Record your
   actual model and effort. Your completion message is not proof: the director will check files and rerun code.
7. Keep work moving: if blocked, record the exact missing evidence and continue every other permissible task.
