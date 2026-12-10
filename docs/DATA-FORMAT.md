# Creating the data files for the no-AI pipeline

The no-AI pipeline never reads a paper's figures itself. A person (or Claude, using the skill) reads the paper once and writes down what is printed, as data. The pipeline then checks that data mechanically, as many times as you like. Use `cases/tomita-glr/` as the worked template.

Transcribe what is **printed**, errors included. If a frame shows state 8 where the table says 1, enter 8. Correcting it while transcribing hides the error the pipeline is there to find.

## Workflow

1. **Make the case folder.** `cp -r cases/tomita-glr cases/my-paper`, then empty the data files.
2. **Render pages at 300 dpi** so you can read small labels and measure crop boxes:
   ```bash
   pdftoppm -r 300 -png -f 7 -l 7 -singlefile papers/my-paper.pdf /tmp/p7
   python tools/grid.py /tmp/p7.png /tmp/p7-grid.png 100 0.5
   ```
   Open `p7-grid.png`. The red numbers are x pixels and the blue numbers are y pixels at 300 dpi. Use them for crop boxes.
3. **Fill the files below**, in this order: `case.json`, `frames.json`, `figures.json`, `crops.json`, `references.json`, `claims.json`.
4. **Run** `python -m noai.run cases/my-paper --p1 a.pdf --p2 b.pdf`. When a check fails, first re-open the crop and check your transcription. Only then record it as a finding.

## The files

### `case.json`: what the paper defines

| Key | What to enter |
|---|---|
| `papers.p1`, `papers.p2` | Citation, URL, and `sha256sum` of the exact PDF (crop boxes depend on it) |
| `grammars.G1.rules` | Each numbered rule as `"3": ["NP", ["*n"]]`, numbered as the paper numbers them |
| `grammars.G1.printed_table` | The parsing table exactly as printed: `action[state][category]` is a list like `["re7", "sh6"]`; `goto[state][nonterminal]` is a state number |
| `grammars.G1.lexicon` | Each word's possible categories, e.g. `"that": ["*that", "*n", "*det"]` |
| `sentences` | Each example sentence, its grammar, the number of parses the paper claims, and where it appears |

The pipeline rebuilds the table from the rules and compares it with `printed_table`, so a wrongly printed table entry is caught here.

### `data/frames.json`: one entry per printed trace frame

```json
{"id": "P29", "next": 10, "edges": [[0, 25, 8]], "tops": {"8": ["acc"]}}
```

| Field | Meaning | How to read it off the figure |
|---|---|---|
| `id` | The crop name for this frame | Your choice; it must match `crops.json` |
| `next` | Index of the next input word (0-based; the end marker is the sentence length) | The "Next Word =" label |
| `edges` | Each edge drawn **new** in this frame, as `[left state, node number, right state]` | Circle number, square number, circle number |
| `tops` | Each top vertex's printed pending actions; `[]` if it shows error or nothing | The `[re4]`, `[sh6]` tags |
| `listing_max` | The highest node number in the frame's forest listing, if it prints one | Last line of the listing |

Also enter every printed forest node once, under `nodes`: a leaf as `"8": ["*prep", 4]` (category, word position), and a nonterminal as `"15": ["S", [[1, 14], [7, 12]]]` (label, list of alternatives). Enter the final listing exactly as printed and set `root`.

### `data/figures.json`: other figures

| Section | What to enter |
|---|---|
| `stack_list` | Each printed stack as a string, e.g. `"0 NP 2 *v 7 NP 11 *p 6"` |
| `gss.edges_doubtful` | Any graph-stack edge you suspect, with its printed states and a confidence |
| `forest_size.points_read_from_figure` | Plotted points read off the axes, as `[x, y]` |
| `axis_vs_caption` | The caption text, the axis label text, and the sentence that cites the figure |
| `remaining_words`, `figure_words` | Words the text or figure quotes, to compare with the sentence |
| `table_conflicts`, `earley_defect` | Numeric claims the pipeline recomputes |

### `data/crops.json`: where each image comes from

```json
"P29": {"paper": "p2", "page": 8, "box": [1300, 1005, 2500, 1205], "maxw": 1000}
```

`box` is left, top, right, bottom in 300-dpi pixels, read from the grid image.

### `data/references.json`: citations

For each citation, enter the fields as printed and the same fields from a public record (publisher page, ACL Anthology, Crossref), plus that record's URL. Add the DOI if there is one: `--online` re-fetches it from Crossref.

### `data/claims.json`: judgment calls

Some verdicts have no mechanical test, for example "Overstated", "Contradicted by the companion paper", or "Unverifiable". Enter each one with its verdict, scope, where it appears, a fix, and the exact phrases from the paper it rests on. Set `_author` to whoever made the judgment. The pipeline does not re-judge these. It does two things:

- it checks that every quoted phrase really occurs in the paper's text, and marks the finding "QUOTE NOT FOUND" if one does not;
- it labels the finding in the report as **judgment from claims.json**, with the author, so a reader can tell it apart from a machine check.

For the Tomita case, these judgments were made by Claude during the PaperChecker run and have not yet been reviewed by a person. That is what `_author` says.

## Fields outside parsing

`frames.json` and the frame checks are specific to LR/GLR parsing papers. For another field, keep the same pattern: transcribe what is printed, write a small checker that recomputes it (a statistical test, a derivation, a simulation), and add it to `noai/checks.py`.
