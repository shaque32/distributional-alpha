# Owner decision: holdout lock amendment

- Decision maker: Arsh (project owner), via a decision card in the project's Claude workspace.
- Time: Dec 16 2026, 11:25 PM US Eastern (2026-12-17T04:25Z).
- Question asked: "Should Round 4 start, and may the holdout lock be amended so data after the registration date counts?"
- Option chosen: "Start and amend the lock". Stated consequence: Round 4 runs as written; the lab records the approval and opens only data dated after registration.
- Scope: observations for periods that start after the Round 4 registration time T_reg (server-set created_at of the witness comment, SPEC_R4 s5.5) may be read by frozen forward scoring code. Data dated 2024-01-01 up to T_reg stays sealed and is never ingested.
- Not covered: bot commit identity, fetch allowlist cleanup, repository visibility, paid data, or any other item.
- Implementation note: governance/holdout.lock is protected (agents may not edit it). Its text (`holdout_end: present`) is unchanged; the lock's end at T_reg is enforced by Round 4 forward loaders, and the owner may update the file's wording.
- Recorded by the Round 4 director (claude-opus-5-5). This file records the owner's choice; it is not a gate approval.
