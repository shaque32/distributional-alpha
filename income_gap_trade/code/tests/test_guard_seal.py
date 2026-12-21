import json
import datetime as dt
import pandas as pd
import pytest
import params
import guard
from guard import (AuthorizationError, SealedError, Seal, LabelStore, load_returns, spec_sha256)
from stats import clustered_t, block_bootstrap
from model import walk_forward
import ledger

D = dt.date


def small_seal():
    ev = pd.DataFrame(dict(event_id=["dev1", "dev2", "purge", "seal1", "seal2"],
                           t_date=[D(2020, 1, 10), D(2020, 5, 1), D(2020, 12, 20), D(2021, 1, 5), D(2021, 3, 1)],
                           exit_date=[D(2020, 2, 10), D(2020, 6, 1), D(2021, 1, 20), D(2021, 2, 5), D(2021, 4, 1)]))
    rels = [D(2020, m, 5) for m in range(1, 13)] + [D(2021, m, 5) for m in range(1, 6)]   # 17 months -> seal ceil(5.1)=6 months
    return Seal.build(ev, rels)


def returns_df():
    return pd.DataFrame(dict(event_id=["dev1", "dev2", "purge", "seal1", "seal2"], entry_open=10.0, exit_close=11.0))


def write_auth(path, **over):
    a = dict(spec_sha256=spec_sha256(), study_id="income-gap-dev-1", approver="shaque32")
    a.update(over)
    path.write_text(json.dumps(a))
    return str(path)


def test_no_authorization_file_exists_in_code_tree():
    import os
    for root, _, files in os.walk(guard.HERE):
        for f in files:
            assert "auth" not in f.lower() or f.endswith(".py"), f"unexpected authorization-like file {f}"


def test_guard_raises_no_file(tmp_path):
    r = tmp_path / "r.csv"; returns_df().to_csv(r, index=False)
    with pytest.raises(AuthorizationError):
        load_returns(str(r), str(tmp_path / "missing.json"), small_seal())
    with pytest.raises(AuthorizationError):
        load_returns(str(r), "", small_seal())
    with pytest.raises(AuthorizationError):
        load_returns(str(r), str(tmp_path), small_seal())  # a directory is not a file


@pytest.mark.parametrize("over", [dict(spec_sha256="0" * 64), dict(spec_sha256=""), dict(approver="someone_else"),
                                  dict(approver="Shaque32"), dict(study_id="income-gap-dev-2"), dict(study_id=None)])
def test_guard_raises_wrong_contents(tmp_path, over):
    r = tmp_path / "r.csv"; returns_df().to_csv(r, index=False)
    a = write_auth(tmp_path / "auth.json", **over)
    with pytest.raises(AuthorizationError):
        load_returns(str(r), a, small_seal())


def test_guard_raises_missing_key_or_garbage(tmp_path):
    r = tmp_path / "r.csv"; returns_df().to_csv(r, index=False)
    p = tmp_path / "a.json"
    p.write_text(json.dumps(dict(study_id="income-gap-dev-1", approver="shaque32")))
    with pytest.raises(AuthorizationError):
        load_returns(str(r), str(p), small_seal())
    p.write_text("not json")
    with pytest.raises(AuthorizationError):
        load_returns(str(r), str(p), small_seal())
    p.write_text("[1,2]")
    with pytest.raises(AuthorizationError):
        load_returns(str(r), str(p), small_seal())


def test_guard_hash_tracks_spec_file(tmp_path):
    spec = tmp_path / "SPEC.md"; spec.write_text("abc")
    r = tmp_path / "r.csv"; returns_df().to_csv(r, index=False)
    a = write_auth(tmp_path / "auth.json")                      # hash of the real SPEC.md
    with pytest.raises(AuthorizationError):
        load_returns(str(r), a, small_seal(), spec_path=str(spec))


def test_labelstore_cannot_be_constructed_directly():
    with pytest.raises(AuthorizationError):
        LabelStore(returns_df(), small_seal(), "x")


def test_seal_statuses():
    s = small_seal()
    assert s.sealed_months[0] == "2020-12" and s.boundary == D(2020, 12, 1)
    assert s.status("dev1") == "dev" and s.status("dev2") == "dev"
    assert s.status("purge") == "sealed"       # t_date 2020-12-20 >= boundary
    assert s.status("seal1") == "sealed" and s.status("seal2") == "sealed"
    ev = pd.DataFrame(dict(event_id=["p"], t_date=[D(2020, 11, 20)], exit_date=[D(2020, 12, 18)]))
    rels = small_seal().sealed_months
    s2 = Seal.build(ev, [D(2020, m, 5) for m in range(1, 13)] + [D(2021, m, 5) for m in range(1, 6)])
    assert s2.status("p") == "purged"          # window overlaps the boundary


def test_valid_synthetic_auth_still_refuses_sealed_rows(tmp_path):
    r = tmp_path / "r.csv"; returns_df().to_csv(r, index=False)
    a = write_auth(tmp_path / "auth.json")
    store = load_returns(str(r), a, small_seal())
    assert store.origin == "authorized_file"
    got = store.get(["dev1", "dev2"])
    assert len(got) == 2
    for bad in (["seal1"], ["dev1", "seal2"], ["purge"]):
        with pytest.raises(SealedError):
            store.get(bad)
        with pytest.raises(SealedError):
            store.y(bad)
    with pytest.raises(KeyError):
        store.get(["nope"])


def test_sealed_rows_refused_by_every_label_touching_function(world_planted):
    prep, store, out = world_planted
    seal = prep["seal"]
    sealed_rows = prep["rows"][prep["rows"].seal_status != "dev"]
    assert len(sealed_rows) > 0
    with pytest.raises(SealedError):
        store.get(sealed_rows.event_id.iloc[:3])
    with pytest.raises(SealedError):
        walk_forward(prep["rows"], prep["sets"], store)          # includes sealed rows
    sig = out["signals"].copy()
    bad = sealed_rows.iloc[:2].copy()
    extra = sig.iloc[:2].copy(); extra["event_id"] = bad.event_id.values; extra["buy_B"] = True
    with pytest.raises(SealedError):
        ledger.simulate(extra, store, prep["cal"], ledger.LedgerParams(), "x", "buy_B", "pred_net_B")
    df = pd.DataFrame(dict(event_id=bad.event_id.values, value=[0.1, 0.2], cluster=["a", "b"]))
    with pytest.raises(SealedError):
        clustered_t(df, seal)
    with pytest.raises(SealedError):
        block_bootstrap(df, seal)


def test_no_label_for_sealed_rows_was_used_in_pipeline(world_planted):
    prep, store, out = world_planted
    dev_ids = set(prep["dev"].event_id)
    assert set(out["signals"].event_id) == dev_ids
    assert set(out["ledgers"]["C"].trades.event_id) <= dev_ids
    assert out["wf"].have_forecast.sum() > 0


def test_trials_ledger():
    import trials, csv
    rows = trials.load_trials()
    names = " ".join(r["specification"] for r in rows)
    assert "B:" in names and "C:" in names and "Diagnostic" in names and "single-retailer" in names
    assert any(r["status"] == "retired" and r["counted"] == "1" for r in rows)
    assert trials.t_threshold(4) == 2.58 and trials.t_threshold(1, True) == 2.00 and trials.t_threshold(2, True) == 2.33
    assert trials.t_threshold(4, True) == 2.33 and trials.t_threshold(9, True) == 2.58
    import pytest
    with pytest.raises(ValueError):
        trials.t_threshold(11, True)
    assert rows[-1]["t_threshold_applied"] == "2.58"


def test_spec_hash_file_matches_spec():
    import os
    h = open(os.path.join(os.path.dirname(guard.HERE), "out", "spec_hash.txt")).read().strip()
    assert h == spec_sha256()
    assert "income-gap-dev-1" in open(guard.SPEC_PATH).read()
