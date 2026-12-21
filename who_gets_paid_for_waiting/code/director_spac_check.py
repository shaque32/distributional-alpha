"""Hand-check aid: seeded sample of 15 proxies from 2011-2018, plus a screen for offers that make redemption depend on voting or on
holding at the record date (a later buyer could not qualify). Usage: python3 -I director_spac_check.py <cache dir>"""
import os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import csv, director_count as C
rows = [r for r in csv.DictReader(open(os.path.join(C.DATA, "director_spac_events.csv"))) if r["public_share_rights"] == "1" and "2011" <= r["file_date"][:4] <= "2018" and r["accession"] not in C.NOT_SPAC]
NEED = re.compile(r"(must (?:affirmatively |also )?(?:vote|have voted)[^.]{0,140}(?:either )?(?:for or against)[^.]{0,200}|affirmatively vot\w+[^.]{0,160}(?:conver|redeem|redemption)[^.]{0,80}|(?:holders? of|held|hold)[^.]{0,60}(?:on|as of) the record date[^.]{0,80}(?:in order to|to be eligible to|may) (?:convert|redeem)[^.]{0,60})", re.I)
flag = []
for r in rows:
    t = open(os.path.join(sys.argv[1], r["accession"] + ".txt")).read(); m = NEED.search(t)
    if m: flag.append((r["file_date"], r["name"], m.group(0)[:230]))
REQ = re.compile(r"for.{0,3} or .{0,2}against", re.I)
with open(os.path.join(C.DATA, "director_spac_vote_required.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["file_date", "name"]); w.writerows([f[0], f[1]] for f in flag if REQ.search(f[2]))
print(len(flag), "of", len(rows), "proxies flagged"); [print(" ", *f, sep=" | ") for f in flag]
print("SAMPLE")
for r in random.Random(20261221).sample(rows, 15):
    t = open(os.path.join(sys.argv[1], r["accession"] + ".txt")).read()
    m = re.search(r"[^.]{0,120}(?:redeem|convert)[^.]{0,120}(?:pro rata|trust account)[^.]{0,160}", t, re.I)
    print("-", r["file_date"], r["name"], r["deadline_text"], "|", m.group(0)[:300] if m else "NO MATCH")
