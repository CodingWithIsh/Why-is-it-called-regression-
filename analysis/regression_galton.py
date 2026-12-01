"""Why is it called regression? Every number in the post comes from this script.

Run:  python analysis/regression_galton.py data/GaltonFamilies.csv
Writes analysis/numbers.json.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

CM = 2.54  # inches to centimetres


def fit_line(x, y):
    """Least squares by hand: slope = cov(x, y) / var(x), line through the means."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    xbar, ybar = x.mean(), y.mean()
    sxx = ((x - xbar) ** 2).sum()
    sxy = ((x - xbar) * (y - ybar)).sum()
    slope = sxy / sxx
    intercept = ybar - slope * xbar
    resid = y - (intercept + slope * x)
    sse = (resid**2).sum()
    sst = ((y - ybar) ** 2).sum()
    s = np.sqrt(sse / (n - 2))  # residual standard error
    se_slope = s / np.sqrt(sxx)
    r = sxy / np.sqrt(sxx * sst)
    return dict(n=n, xbar=xbar, ybar=ybar, sxx=sxx, slope=slope, intercept=intercept,
                r=r, r2=1 - sse / sst, s=s, se_slope=se_slope, resid=resid,
                sd_x=x.std(ddof=1), sd_y=y.std(ddof=1))


def cluster_se_slope(x, resid, groups, xbar, sxx):
    """Slope standard error allowing children in the same family to be alike (CR1)."""
    d = pd.DataFrame({"g": groups, "u": (np.asarray(x) - xbar) * resid})
    score = d.groupby("g")["u"].sum().to_numpy()
    g, n = len(score), len(x)
    k = 2
    adj = g / (g - 1) * (n - 1) / (n - k)
    return np.sqrt(adj * (score**2).sum()) / sxx


def predict(f, x0, level=0.95):
    t = stats.t.ppf(0.5 + level / 2, f["n"] - 2)
    yhat = f["intercept"] + f["slope"] * x0
    se_pred = f["s"] * np.sqrt(1 + 1 / f["n"] + (x0 - f["xbar"]) ** 2 / f["sxx"])
    se_mean = f["s"] * np.sqrt(1 / f["n"] + (x0 - f["xbar"]) ** 2 / f["sxx"])
    return dict(x0=x0, yhat=yhat, pi=(yhat - t * se_pred, yhat + t * se_pred),
                ci_mean=(yhat - t * se_mean, yhat + t * se_mean))


def main(csv_path):
    df = pd.read_csv(csv_path)
    out = {}

    # --- The data ---
    out["n_children"] = len(df)
    out["n_families"] = df["family"].nunique()
    out["n_sons"] = int((df["gender"] == "male").sum())
    out["n_daughters"] = int((df["gender"] == "female").sum())
    check = (df["father"] + 1.08 * df["mother"]) / 2
    out["midparent_formula_max_abs_diff"] = float((check - df["midparentHeight"]).abs().max())

    # Galton's adjustment: daughters' heights x 1.08 so sons and daughters share a scale
    df["child_adj"] = np.where(df["gender"] == "female", df["childHeight"] * 1.08, df["childHeight"])
    x, y = df["midparentHeight"].to_numpy(), df["child_adj"].to_numpy()

    # --- Main fit: child on midparent ---
    f = fit_line(x, y)
    tcrit = stats.t.ppf(0.975, f["n"] - 2)
    se_cl = cluster_se_slope(x, f["resid"], df["family"], f["xbar"], f["sxx"])
    lr = stats.linregress(x, y)  # library check
    out["fit"] = dict(
        n=f["n"], mean_midparent=f["xbar"], mean_child=f["ybar"],
        sd_midparent=f["sd_x"], sd_child=f["sd_y"],
        slope=f["slope"], intercept=f["intercept"], r=f["r"], r2=f["r2"],
        resid_se=f["s"], se_slope_naive=f["se_slope"],
        ci_slope_naive=(f["slope"] - tcrit * f["se_slope"], f["slope"] + tcrit * f["se_slope"]),
        se_slope_cluster=se_cl,
        ci_slope_cluster=(f["slope"] - 1.96 * se_cl, f["slope"] + 1.96 * se_cl),
        slope_check_scipy=lr.slope, intercept_check_scipy=lr.intercept,
        slope_from_r_times_sd_ratio=f["r"] * f["sd_y"] / f["sd_x"],
    )

    # Predictions: a tall couple (midparent 72 in = 6 ft) and a short one (64 in)
    out["pred_72"] = predict(f, 72.0)
    out["pred_64"] = predict(f, 64.0)

    # --- Standard units: the slope becomes r ---
    zx = (x - x.mean()) / x.std(ddof=1)
    zy = (y - y.mean()) / y.std(ddof=1)
    out["slope_standardised_child_on_parent"] = fit_line(zx, zy)["slope"]
    out["slope_standardised_parent_on_child"] = fit_line(zy, zx)["slope"]

    # --- Reverse regression: midparent on child ---
    rev = fit_line(y, x)
    out["reverse"] = dict(slope=rev["slope"], intercept=rev["intercept"],
                          naive_inverse_of_forward=1 / f["slope"])

    # --- Regression to the mean without any model: group averages ---
    mx, my = x.mean(), y.mean()
    tall_par = x >= mx + 2
    tall_kid = y >= my + 2
    out["groups"] = dict(
        tall_parents_n=int(tall_par.sum()),
        tall_parents_mean_above=float(x[tall_par].mean() - mx),
        their_children_mean_above=float(y[tall_par].mean() - my),
        tall_children_n=int(tall_kid.sum()),
        tall_children_mean_above=float(y[tall_kid].mean() - my),
        their_parents_mean_above=float(x[tall_kid].mean() - mx),
    )
    # Spread does not shrink from one generation to the next... check sd by generation
    out["sd_fathers"] = float(df.drop_duplicates("family")["father"].std(ddof=1))
    out["sd_sons"] = float(df.loc[df["gender"] == "male", "childHeight"].std(ddof=1))
    out["mean_fathers"] = float(df.drop_duplicates("family")["father"].mean())
    out["mean_sons"] = float(df.loc[df["gender"] == "male", "childHeight"].mean())

    # --- A cleaner check with no adjustment: sons on fathers ---
    sons = df[df["gender"] == "male"]
    fs = fit_line(sons["father"], sons["childHeight"])
    out["sons_on_fathers"] = dict(n=fs["n"], slope=fs["slope"], intercept=fs["intercept"],
                                  r=fs["r"], r2=fs["r2"])

    # --- Simulation: the mock exam ---
    rng = np.random.default_rng(1886)
    n_students = 10_000
    ability = rng.normal(60, 10, n_students)
    mock = ability + rng.normal(0, 7, n_students)
    final = ability + rng.normal(0, 7, n_students)  # no teaching effect at all
    lo = mock <= np.quantile(mock, 0.10)
    hi = mock >= np.quantile(mock, 0.90)
    sim_fit = fit_line(mock, final)
    out["sim"] = dict(
        n=n_students, seed=1886, ability_mean=60, ability_sd=10, noise_sd=7,
        r_mock_final=float(np.corrcoef(mock, final)[0, 1]),
        r_theory=100 / (100 + 49),
        bottom10_mock=float(mock[lo].mean()), bottom10_final=float(final[lo].mean()),
        top10_mock=float(mock[hi].mean()), top10_final=float(final[hi].mean()),
        overall_mock=float(mock.mean()), overall_final=float(final.mean()),
        slope_final_on_mock=sim_fit["slope"],
    )

    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items() if k not in {"resid"}}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        return o

    Path("analysis/numbers.json").write_text(json.dumps(clean(out), indent=2))
    print(json.dumps(clean(out), indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
