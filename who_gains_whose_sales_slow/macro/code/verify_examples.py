"""Check the known example and print the worked examples used in REPORT.md. Run: python3 -I macro/code/verify_examples.py"""
import csv, math, pathlib
OUT = pathlib.Path(__file__).resolve().parents[2] / "macro"
V = {v["release_date"]: v for v in csv.DictReader(open(OUT / "vintage_D.csv"))}
v = V["2016-03-03"]
assert v["latest_reference_quarter"] == "2015Q3" and v["pct_unit_profits"] == "-7.1" and v["pct_ulc"] == "1.8", v
D = 100 * (math.log(1 - 0.071) - math.log(1 + 0.018))
assert abs(float(v["D"]) - D) < 1e-6 and abs(D - (-9.15)) < 0.01
print("known example OK: 2016-03-03 2015Q3 UP -7.1 ULC 1.8 D =", v["D"])
for d in ["2017-09-07", "2015-12-02", "2016-02-04"]:
    v = V[d]
    print(d, v["latest_reference_quarter"], v["print_status"], "UP", v["pct_unit_profits"], "ULC", v["pct_ulc"],
          "D", v["D"], "| row:", v["row_text"].strip())
