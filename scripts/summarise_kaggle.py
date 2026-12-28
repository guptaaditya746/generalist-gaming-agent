"""Turn the outputs of the private Kaggle notebooks into the small files in results/kaggle/.

Usage: python scripts/summarise_kaggle.py FOLDER
FOLDER holds one downloaded folder per notebook (gga-dense-fingerprint/ and so on). These files stay private.
Only counts and medians are written: no game pictures, no recordings, no code.
"""
import argparse
import csv
import json
import pathlib
import re

import numpy as np

OUT = pathlib.Path(__file__).resolve().parents[1] / "results" / "kaggle"
RADIUS = 70   # pixels; fixed in the notebooks
METHODS = ["sparse, our keys", "sparse, shuffled keys", "sparse, first press only", "dense, our keys", "dense, shuffled keys"]
RUNS = {"E08": "gga-movement-fingerprint", "E08b": "gga-dense-fingerprint", "repeat": "gga-fingerprint-holdout"}


def fingerprint(folder):
    runs = {}
    for name, notebook in RUNS.items():
        rows = json.loads((folder / notebook / "experiment.json").read_text())["rows"]
        errors = np.array([row["errors"] for row in rows if row["errors"]])
        methods, hit = METHODS[:errors.shape[1]], errors < RADIUS
        run = {"notebook": notebook, "windows": len(rows), "labelled": len(errors),
               "first_window_error_px": errors[0].tolist(),
               "patterns_used": len({tuple(row["pattern"]) for row in rows}),
               "methods": {m: {"hits": int(hit[:, i].sum()), "median_error_px": round(float(np.median(errors[:, i])), 1),
                               "hits_by_radius": {str(r): int((errors[:, i] < r).sum()) for r in (40, 70, 100, 150, 200)}}
                           for i, m in enumerate(methods)}}
        if len(methods) == 5:  # same windows, so compare window by window
            run["dense_against"] = {METHODS[i]: {"only_dense_hit": int((hit[:, 3] & ~hit[:, i]).sum()),
                                                 "only_other_hit": int((~hit[:, 3] & hit[:, i]).sum())} for i in (0, 2, 4)}
        runs[name] = run
    return {"what": "distance between the guess and a colour-based label of the ship, one practice game",
            "radius_px": RADIUS, "runs": runs}


def log_text(folder, notebook):
    rows = json.loads((folder / notebook / f"{notebook}.log").read_text())
    return "".join(row["data"] for row in rows if row["stream_name"] == "stdout")


def smoke_tests(folder):
    out = {}
    for notebook, check in (("gga-transition-experiments", r"GGA_CHECK (\d+) (\d+)"),
                            ("gga-evidence-ledger", r"LEDGER_CHECK (\d+) (\d+)"), ("gga-predictive-coach", None)):
        text = log_text(folder, notebook)
        found = re.search(check, text) if check else None
        coach = re.findall(r"'calls': (\d+).*?'seconds': ([\d.]+)", text)[-1]
        out[notebook] = {"model_ready_after_s": int(re.search(r"ready at notebook (\d+)s", text)[1]),
                         "actions_accepted": int(found[1]) if found else None, "actions_sent": int(found[2]) if found else None,
                         "coach_calls": int(coach[0]), "coach_seconds": round(float(coach[1]), 1)}
    out["gga-transition-experiments"]["hints"] = int(re.search(r"'hints': (\d+)", log_text(folder, "gga-transition-experiments"))[1])
    out["gga-evidence-ledger"]["proposals"] = log_text(folder, "gga-evidence-ledger").count("EVIDENCE_PROPOSAL")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=pathlib.Path)
    folder = parser.parse_args().folder
    audit = json.loads((folder / "gga-recurrence-audit" / "experiment.json").read_text())
    with open(folder / "_generalist-gaming-agent" / "submissions.csv") as file:
        sent = list(csv.DictReader(file))
    reference = {"what": "public notebook 'GGA Agent 0.429' by ozertuu, submitted unchanged. NOT the work of this repo's owner",
                 "source": "Kaggle submission list, 28 December 2026", "submissions": len(sent),
                 "public_score": float(sent[0]["publicScore"]), "private_score": None}
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in (("fingerprint", fingerprint(folder)), ("stall_audit", audit), ("smoke_tests", smoke_tests(folder)),
                       ("reference_baseline", reference)):
        (OUT / f"{name}.json").write_text(json.dumps(data, indent=1) + "\n")


if __name__ == "__main__":
    main()
