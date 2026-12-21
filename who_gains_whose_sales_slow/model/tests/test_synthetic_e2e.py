import pandas as pd

import common as C
import make_synthetic as MS
import predict as P
import score as S


def test_synthetic_pipeline_recovers_negative_DxH(tmp_path):
    fr = MS.synth_frame(n_issuers=70, seed=11)
    lab = MS.synth_labels(fr, beta=-40.0, sigma=5.0, seed=3)
    refits = C.refit_dates()
    lo = P.TrainingLabels(lab, horizon=refits[-1])
    b, d, c = P.run(fr, lo, refits)
    dd = P.write_outputs(b, d, c, str(tmp_path))
    assert (dd["DxH_coef_orig"] < 0).all()
    assert dd["DxH_coef_orig"].iloc[-1] == __import__("pytest").approx(-40, rel=0.25)
    preds = S.load_predictions(str(tmp_path))
    r = S.attach_labels(preds, lab)
    res, _ = S.score(r, pd.read_csv(tmp_path / "refits.csv"), draws=2000)
    assert res["primary"] > 0 and res["MAE_C"] < res["MAE_B"]
    assert res["dxh_negative_refits"] == len(refits)
