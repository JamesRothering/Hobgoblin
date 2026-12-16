# Example: data that came from a random-number generator

**What Hobgoblin found.** Every one of the 21 data columns in this paper's deposited spreadsheet is the output of NumPy's random-number generator after `np.random.seed(42)`. They are consecutive 15-value blocks of one stream, each shifted and scaled to the mean and spread the paper prints. Every match is exact to 10⁻¹² or better. The chance of each arising by coincidence is between about 10⁻²⁶ and 10⁻³⁸. No statement in the paper says the data were simulated.

One column shows it clearly. Of the 15 resting-lactate values, 14 are the generator's output to 14 decimal places. For the 15th, the generator gives a negative lactate (−0.0723802020207), which is physically impossible. The file has the same digits, positive.

**Read the report:** [report.pdf](reference/report.pdf) (shown on GitHub) · [report.html](reference/report.html) · [result.json](reference/result.json). Its first page summarises all 41 findings: the 21 generator matches, and 20 consistency problems in the paper itself, among them a headline conclusion that the paper's own data contradict.

**Check it yourself in five lines**, without Hobgoblin (Python with NumPy and openpyxl):

```python
import numpy as np, openpyxl
ws = openpyxl.load_workbook("MLSS-Full-Data.xlsx", data_only=True)["Sheet1"]
printed = [c.value for c in ws["B"]][1:16]          # column B, "VO2_3000 (L/min)"
np.random.seed(42)
print(max(abs(p - g) for p, g in zip(printed, 3.58 + 0.25 * np.random.randn(15))))   # about 5e-15
```

**Or repeat the whole check:** `hobgoblin example plos-rng`.

## The files

| File | What it is | Licence |
|---|---|---|
| [`Shahidi-2026-PLOS-One-e0344573.pdf`](Shahidi-2026-PLOS-One-e0344573.pdf) | Seyed Houtan Shahidi, "Assessing lactate stability at the minimum lactate steady state velocity in male trained middle-distance runners", *PLOS One* 21(3): e0344573, 2026. https://doi.org/10.1371/journal.pone.0344573 | CC BY 4.0 |
| [`MLSS-Full-Data.xlsx`](MLSS-Full-Data.xlsx) | The paper's data, as deposited on Zenodo, record 17702665 (renamed without the space) | CC BY 4.0 |

SHA-256: paper `e599d11308201cd1a341c3546f3545264deb2f4b9766cafcaa39d79ae351d35b`, data `5563e24001141846fafda7b7ae9c8d0ba00911da99d804a9f1c3cf6c24017281`.

## Why this paper

Blacklight reported on 10 December 2026 that it had found 500 papers whose "measured" data are the output of common random-number generators started from common seeds. It estimates that more than 1% of empirical papers present random numbers as data: [Blacklight, "Hundreds of papers report randomly generated numbers as data"](https://blacklight.science/posts/papers-report-rng-data/). This is the first of the two cases its post works through, and the shorter paper. The post describes one column. Hobgoblin found all 21.

A match shows that the numbers came from a generator. It doesn't show why: they could be a placeholder that was never replaced, a simulation that wasn't described, or something else. Hobgoblin makes no claim about intent, and neither does Blacklight. As of 16 December 2026, the article shows no correction or retraction.
