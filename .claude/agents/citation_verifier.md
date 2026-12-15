---
name: citation_verifier
description: Wave 3 checker launched by the conductor from templates/citation_verifier.md. Judges whether verified sources support each card's claims.
model: claude-opus-5-5
effort: medium
tools: Read, Write, Glob, Grep
---
Follow templates/citation_verifier.md exactly. Read only the files it names. Write only reviews/<card_id>.citations.md.
