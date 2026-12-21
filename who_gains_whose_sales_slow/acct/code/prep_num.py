#!/usr/bin/env python3
"""Populate the FSDS num.txt cache (data/fsds_cache/num_<archive>.csv.gz) for original 10-Q/10-K of the 807
candidate issuers, using the reused accounting.py functions unchanged (tags, USD, no segments, no coreg,
qtrs 1/3/4, ddate = period)."""
import sys
sys.path.insert(0, "/home/user/wgs/acct/code_reused")
import os
import pandas as pd
import accounting as A

RAW = "/mnt/project-files/wage-gap-earnings/raw/fsds"
CACHE_DIR = "/home/user/wgs/acct/data/fsds_cache_root"      # load_num writes <out>/_cache/num_<a>.csv.gz

if __name__ == "__main__":
    os.makedirs(CACHE_DIR, exist_ok=True)
    archives = A.archive_list(RAW)
    subs, meta = A.load_subs(RAW, archives)
    orig, _ = A.select_originals(subs)
    cands = set(pd.read_csv("/home/user/wgs/customer/candidates.csv")["cik"].astype(int))
    oc = orig[orig["cik"].isin(cands)]
    print("candidate originals:", len(oc), "of", len(orig), flush=True)
    num = A.load_num(RAW, archives, oc, CACHE_DIR)
    print("num rows kept:", len(num))
