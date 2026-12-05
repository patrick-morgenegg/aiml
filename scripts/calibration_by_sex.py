"""Calibration of model v1 on the test split, by sex (report 6.2).

Reads the cleaned dataset, scores every test attempt with the frozen v1 model card
(app/model/model_v1.json) through app/js/model.js, and prints precision, recall and
decile calibration per sex. Sex is used only here, never as a model input (spec 05).

    python scripts/calibration_by_sex.py [data/processed/deadlift3_attempts.parquet]

Needs Node (same as the app tests). The test split was already evaluated once (D-18);
this script only reads the frozen model's predictions and chooses nothing.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/processed/deadlift3_attempts.parquet"
MODEL = ROOT / "app/model/model_v1.json"
INPUTS = ["dl1_weight_kg", "dl1_success", "dl2_weight_kg", "dl2_success", "prev_best_deadlift_kg",
          "best_squat_kg", "best_bench_kg", "bodyweight_kg", "prev_meets_count", "equipment", "age_class_group"]

NODE = """
const fs = require("fs");
const M = require(process.argv[2]);
const model = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const out = [];
for (const line of fs.readFileSync(process.argv[4], "utf8").split("\\n")) {
  if (!line) continue;
  const r = JSON.parse(line);
  const ctx = { ...r, dl1_success: !!r.dl1_success, dl2_success: !!r.dl2_success };
  out.push(M.predict(model, ctx, r.dl3_weight_kg));
}
fs.writeFileSync(process.argv[5], JSON.stringify(out));
"""


def main() -> None:
    df = pd.read_parquet(DATA)
    test = df[df["split"] == "test"]
    model = json.loads(MODEL.read_text())
    threshold = model["threshold"]
    with tempfile.TemporaryDirectory() as tmp:
        rows, preds, script = Path(tmp, "rows.jsonl"), Path(tmp, "preds.json"), Path(tmp, "score.js")
        test[INPUTS + ["dl3_weight_kg"]].to_json(rows, orient="records", lines=True)
        script.write_text(NODE)
        subprocess.run(["node", str(script), str(ROOT / "app/js/model.js"), str(MODEL), str(rows), str(preds)], check=True)
        p = np.array(json.loads(preds.read_text()))
    y = test["dl3_failed"].to_numpy()
    sex = test["sex"].to_numpy()

    def report(mask: np.ndarray, label: str) -> None:
        yy, pp = y[mask], p[mask]
        warn = pp >= threshold
        tp = int(((yy == 1) & warn).sum())
        print(f"{label}: n={mask.sum():,}  precision={tp / warn.sum():.4f}  recall={tp / (yy == 1).sum():.4f}  "
              f"mean predicted={pp.mean():.4f}  observed={yy.mean():.4f}  brier={np.mean((pp - yy) ** 2):.4f}")
        edges = np.quantile(pp, np.linspace(0, 1, 11))
        dec = np.clip(np.searchsorted(edges, pp, side="right") - 1, 0, 9)
        gaps = [(pp[dec == k].mean(), yy[dec == k].mean(), int((dec == k).sum())) for k in range(10)]
        ece = sum(abs(a - b) * n for a, b, n in gaps) / mask.sum()
        print(f"  decile calibration: mean gap {ece * 100:.1f} pp, max gap {max(abs(a - b) for a, b, _ in gaps) * 100:.1f} pp")

    report(np.ones(len(y), bool), "all")
    for value in ["M", "F"]:
        report(sex == value, f"sex={value}")


if __name__ == "__main__":
    main()
