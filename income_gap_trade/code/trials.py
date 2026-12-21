"""Trial-ledger threshold rule (spec 13). Directive rule: 1 version -> 2.00; 2-5 -> 2.33; 6-10 -> 2.58;
more than 10 is not permitted (no eleventh version). Incomplete history => 2.58 (no assumed pass)."""
import csv, os

def t_threshold(count, history_complete=False):
    if count > 10:
        raise ValueError("more than ten versions: no eleventh version is permitted")
    if not history_complete:
        return 2.58
    return 2.00 if count == 1 else (2.33 if count <= 5 else 2.58)

def load_trials(path=None):
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "trials.csv")
    with open(path, newline="") as f:
        return list(csv.DictReader(f))
