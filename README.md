# Why is it called regression?

Code for the first post in **Statistics**, my series for university students and anyone learning statistics: [yusufstats.substack.com](https://yusufstats.substack.com).

Using Francis Galton's 1886 family height data, this fits a least squares line by hand, shows where the name "regression" comes from, and simulates regression to the mean.

![Tall parents have tall children, but not quite as tall](charts/chart1_galton_scatter.png)

## Results

Child's height against parents' average height, with daughters' heights multiplied by 1.08 as Galton did.

| | Value |
|---|---|
| Children / families | 934 / 205 |
| Slope | **0.71** (95% CI 0.63 to 0.79; 0.61 to 0.81 allowing for families) |
| Intercept | 19.9 inches |
| Correlation *r* / R² | 0.50 / 0.25 |
| Residual standard error | 2.2 inches |
| Prediction for parents averaging 72 inches | 71.2 inches (95% prediction interval 66.8 to 75.6) |
| Slope in standard units, either direction | 0.50, which equals *r* |
| Slope the other way (parents on child) | 0.35, not 1 / 0.71 = 1.40 |
| Parents 2+ inches above average: parents, then their children | +3.3, then +2.4 inches |
| Children 2+ inches above average: children, then their parents | +3.4, then +1.3 inches |
| Standard deviation of fathers' and sons' heights | 2.65 and 2.62 inches |
| Sons on fathers only (no adjustment) | slope 0.45, *r* 0.39 |
| Simulated mock then final, bottom 10%, no teaching | 38.4, then 45.9 |
| Simulated mock then final, top 10% | 81.4, then 74.7 |

Every number is in [`analysis/numbers.json`](analysis/numbers.json), written by the analysis script.

## Run it

From the repository root:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
curl -L -o data/GaltonFamilies.csv https://vincentarelbundock.github.io/Rdatasets/csv/HistData/GaltonFamilies.csv
python analysis/regression_galton.py data/GaltonFamilies.csv
python analysis/charts_galton.py data/GaltonFamilies.csv
```

The first script prints the results and writes `analysis/numbers.json`. The second draws the three charts into `charts/`. Tested with Python 3.14 and the versions in `requirements.txt`.

## Files

| File | What it does |
|---|---|
| `analysis/regression_galton.py` | Least squares by hand, checked against `scipy.stats.linregress`; predictions and intervals; standard units; the reverse regression; group averages; the mock exam simulation |
| `analysis/charts_galton.py` | The three charts in the post |
| `analysis/numbers.json` | Every number in the post |
| `charts/` | The chart images |
| `data/README.md` | Where the data comes from, and its checksum |

## Method notes

- **Least squares by hand:** slope = Σ(x − x̄)(y − ȳ) / Σ(x − x̄)², intercept = ȳ − slope × x̄. SciPy gives identical results.
- **Galton's adjustment:** daughters' heights × 1.08. In this data sons average 69.2 inches and daughters 64.1, a ratio of 1.08. `midparentHeight` is (father + 1.08 × mother) / 2, as supplied.
- **Uncertainty:** the first slope interval treats all 934 children as independent. The second groups the uncertainty by family (a cluster-robust standard error, CR1), because brothers and sisters share more than their parents' heights.
- **Simulation:** 10,000 students with ability ~ Normal(60, 10). Each exam is ability + Normal(0, 7), with no teaching effect. Seed 1886.

## Limits

These are Victorian families, not a random sample of anyone today. Most heights were written down to the nearest inch or half inch, and the 1.08 adjustment is a simplification. The simulation is a model of luck, not real exam data.

## Licence

Code: MIT (see `LICENSE`). The data is not included; see `data/README.md` for its source.

This is an explainer using public data, not financial or medical advice.
