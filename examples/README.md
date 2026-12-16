# Worked examples

Two papers that anyone can check again, to see what Hobgoblin finds and whether a later version finds more. [GETTING-STARTED.md](../GETTING-STARTED.md) walks through both.

```console
$ hobgoblin example tomita      # or: hobgoblin example plos-rng
```

This command downloads each file from its publisher and checks that it's byte for byte the file we checked: the SHA-256 fingerprints are listed below and in `hobgoblin/examples.json`. It then runs the check with the same settings we used, and compares your verdicts with our reference run. Findings are worded afresh on every run, so compare the reports side by side. A later version of Hobgoblin may find more, and that's what repeating an example is for.

| Example | What it tests | Our reference report |
|---|---|---|
| [`tomita`](tomita/) | **Consistency.** A paper full of worked examples, tables, traces and figures, checked against its own companion paper | [PDF](tomita/reference/report.pdf) · [HTML](tomita/reference/report.html) · [JSON](tomita/reference/result.json) |
| [`plos-rng`](plos-rng/) | **Integrity.** A paper whose deposited data match a seeded random-number generator | [PDF](plos-rng/reference/report.pdf) · [HTML](plos-rng/reference/report.html) · [JSON](plos-rng/reference/result.json) |

GitHub shows the PDFs in the browser. To view an HTML report, download it and open it.

## tomita

**The paper checked.** Masaru Tomita, "An Efficient Augmented-Context-Free Parsing Algorithm", *Computational Linguistics* 13(1–2): 31–46, 1987. https://aclanthology.org/J87-1004/
- File: [`Tomita-second-J87-1004.pdf`](tomita/Tomita-second-J87-1004.pdf), SHA-256 `2f083cbd1499b30fb9ec495e8e832e7f723d5fafaef22965a646bfc23da5ca82`
- Licence: from the ACL Anthology, whose materials before 2016 are licensed under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/). © ACL. Included here unchanged.

**Its companion, supplied as a data file.** Masaru Tomita, "An Efficient Context-Free Parsing Algorithm for Natural Languages", *IJCAI-85*, pp. 756–763. https://ijcai.org/proceedings/1985/149
- File: `Tomita-first-0149.pdf`, SHA-256 `52254185e61a09399681542222b5f7f80b73212bd34e25c2dbe54448061249fa`
- Licence: © IJCAI, with no open licence stated, so it is **not** included here. `hobgoblin example tomita` downloads it from ijcai.org and checks its fingerprint.

**Why this paper.** It introduced GLR parsing, and it's built from worked examples: grammars, a parsing table, step-by-step traces and parse forests. Every one of them can be recomputed, and the companion paper states some of the same things differently.

## plos-rng

**Where it comes from.** On 10 December 2026, Blacklight reported that it had scanned the source data of more than a million papers and found 500 whose "measured" values are the output of common random-number generators started from common seeds. It estimates that more than 1% of empirical papers present random numbers as data. It makes no claim about anyone's intent.
Blacklight, "Hundreds of papers report randomly generated numbers as data", 10 December 2026. https://blacklight.science/posts/papers-report-rng-data/

The post works through two cases. We use the first, because it is the shorter paper and the more striking repeat.
- **This paper.** All 21 data columns of the deposited spreadsheet are consecutive 15-value blocks of a single seed-42 normal stream, one block after another, each with its own shift and scale.
- **The post's other example.** Hoijman et al., *Nature* 590: 618–623 (2021), with 78 angles matching MATLAB's default generator. Hobgoblin doesn't yet cover MATLAB's generator.

**The paper checked.** Seyed Houtan Shahidi, "Assessing lactate stability at the minimum lactate steady state velocity in male trained middle-distance runners", *PLOS One* 21(3): e0344573, 2026. 13 pages. https://doi.org/10.1371/journal.pone.0344573
- File: [`Shahidi-2026-PLOS-One-e0344573.pdf`](plos-rng/Shahidi-2026-PLOS-One-e0344573.pdf), SHA-256 `e599d11308201cd1a341c3546f3545264deb2f4b9766cafcaa39d79ae351d35b`
- Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), the PLOS One licence. Included here unchanged.

**Its data.** "MLSS-Full Data.xlsx", deposited on Zenodo, record 17702665. https://zenodo.org/records/17702665
- File: [`MLSS-Full-Data.xlsx`](plos-rng/MLSS-Full-Data.xlsx) (renamed without the space), SHA-256 `5563e24001141846fafda7b7ae9c8d0ba00911da99d804a9f1c3cf6c24017281`
- Licence: CC BY 4.0. Included here unchanged.

**Check it yourself without Hobgoblin.** In Python with NumPy:

```python
import numpy as np, openpyxl
ws = openpyxl.load_workbook("MLSS-Full-Data.xlsx", data_only=True)["Sheet1"]
printed = [c.value for c in ws["B"]][1:16]          # column B, "VO2_3000 (L/min)"
np.random.seed(42)
generated = 3.58 + 0.25 * np.random.randn(15)
print(max(abs(p - g) for p, g in zip(printed, generated)))   # about 5e-15: the same numbers
```

As of 16 December 2026, the article page shows no correction, expression of concern or retraction.

A match says the numbers came from a generator. It doesn't say why. They may be a placeholder that was never replaced, a simulation that wasn't described, or something else. Hobgoblin reports the evidence; it makes no claim about intent.
