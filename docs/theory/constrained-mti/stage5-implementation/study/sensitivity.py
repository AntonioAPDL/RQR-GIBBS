"""Post-lock paired intervals, capped costs and single-deletion diagnostics on 504."""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from scipy.special import ndtri
from loader import HERE, LAWS, NAMES, digest, load, weights
from fit import CHOICES, save


def diagnostics(cache, out):
    rules = json.loads((HERE / "locked.json").read_text())
    keys = pd.read_csv(HERE / "seeds.csv").query("stream == 504").set_index("law")
    estimates = pd.read_csv(HERE / "contrasts.csv")
    rows = []
    for h, law in enumerate(LAWS, 1):
        data = load(cache, 504, h)
        assert digest(data) == keys.loc[law, "record"]
        costs, labels = data["W"], data["J"]
        n = len(costs)
        probabilities = {name: weights(data, rules[name]) for name in CHOICES}
        probabilities.update({name: np.eye(len(NAMES))[j] for j, name in enumerate(NAMES)})
        for r in estimates.loc[estimates.law == law].itertuples():
            delta = probabilities[r.first] - probabilities[r.second]
            difference = lambda values: (delta * values).sum(axis=1)
            dw, dj = difference(costs), difference(labels)
            record = dict(law=law, first=r.first, second=r.second, N=n)
            for series, metric in [(dw, "W"), (dj, "J")]:
                m = series.mean()
                se = series.std(ddof=1) / np.sqrt(n)
                assert abs(m - getattr(r, "d" + metric)) < 1e-10
                assert abs(se - getattr(r, "se" + metric)) < 1e-10
                record["d" + metric] = m
                record["lo" + metric] = m - ndtri(.975) * se
                record["hi" + metric] = m + ndtri(.975) * se
            # Truncate EACH realized action cost before integrating randomization.
            for cap in (10, 20, 50, 150):
                record["dW_cap" + str(cap)] = difference(np.minimum(costs, cap)).mean()
            loo = (n * dw.mean() - dw) / (n - 1)
            record.update(loo_min=loo.min(), loo_max=loo.max(),
                          max_abs_diff=np.max(abs(dw)), max_width=costs.max())
            rows.append(record)
    assert len(rows) == 16
    save(rows, out / "sensitivity.csv")
    print("All paired means and Monte Carlo SEs independently reconstructed.")


if __name__ == "__main__":
    diagnostics(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else HERE)
