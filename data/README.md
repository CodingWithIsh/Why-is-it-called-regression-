# Data

`GaltonFamilies.csv` is not committed. Download it into this folder:

```bash
curl -L -o data/GaltonFamilies.csv https://vincentarelbundock.github.io/Rdatasets/csv/HistData/GaltonFamilies.csv
shasum -a 256 data/GaltonFamilies.csv
```

The checksum of the copy used for the post (downloaded 1 December 2026, 34,722 bytes) is:

```
b1fc91e4d4b9604661967dcc62ff1055eaa3020c4d5c42d1f9d588f74b9b3317
```

## What it is

Francis Galton's data on the heights of parents and their adult children, one row per child: 934 children in 205 families. It comes from the `GaltonFamilies` table in the R package HistData, served by [Rdatasets](https://vincentarelbundock.github.io/Rdatasets/doc/HistData/GaltonFamilies.html). The package documentation says the data were transcribed from Galton's notebook, which lists 963 children; 29 with non-numeric heights are left out.

| Column | Meaning |
|---|---|
| `family` | Family ID |
| `father`, `mother` | Parents' heights (inches) |
| `midparentHeight` | (father + 1.08 × mother) / 2 |
| `children` | Number of adult children in the family |
| `childNum` | The child's number within the family |
| `gender` | `male` or `female` |
| `childHeight` | The adult child's height (inches) |

## References

- Galton, F. (1886). Regression towards mediocrity in hereditary stature. *Journal of the Anthropological Institute*, 15, 246-263.
- Hanley, J. A. (2004). "Transmuting" women into men: Galton's family data on human stature. *The American Statistician*, 58, 237-243.
