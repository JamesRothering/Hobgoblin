# hobgoblin: PaperChecker

Checks scholarly papers for internal contradictions, worked examples that do not follow, figures that disagree with their text, and citations that are wrong or misattributed. It produces a referee-style report with a verdict for every item and a roll-up verdict for the whole paper.

The first case is the pair of Tomita papers on generalized LR parsing (1985, 1987). See [REFERENCES.md](REFERENCES.md) for links and [cases/tomita-glr/README.md](cases/tomita-glr/README.md) for the results. Both papers come out at **Level 3, "substantially correct, errata required"**. The single worked example's final parse forest is printed wrong in both (it encodes 2 of the sentence's 5 parses), and the 1987 paper overstates its grammar coverage and draws two empirical conclusions its own figures do not show.

There are two ways to run it.

| | With Claude (Claude Code) | Without AI (`noai/`) |
|---|---|---|
| Reads a new paper | Yes: Claude transcribes the figures, frames and claims into data files | No: a person enters the transcriptions |
| Checks | Everything in the right-hand column, plus judgment on overstated or unsupported claims and the written report | Deterministic: table rebuild, reference parser, frame-by-frame edge and action checks, listing comparison, parse counts, curve fit, caption vs axis, quote finding, citation fields (+ Crossref) |
| Cost | Runs on your own Claude account | Free |
| Output | Report like `cases/tomita-glr/report-ai/` | `build/<case>/report.html`, `report.pdf`, `findings.json` |

## Setup

Requirements: Python 3.10+, poppler-utils (`pdftoppm`, `pdftotext`), and for PDF output Playwright with Chromium.

```bash
git clone https://github.com/JamesRothering/hobgoblin && cd hobgoblin
make setup                 # pip install -r requirements.txt; playwright install chromium
mkdir papers               # put the two PDFs here (links in REFERENCES.md)
make test                  # self-test: needs no PDFs
make check                 # no-AI pipeline on the Tomita case -> build/tomita-glr/
make report-ai             # the Claude-written report, rebuilt with crops from your PDFs -> build/report-ai/
make report-md             # Markdown copy of the report, with badges and annotated figures
make logs                  # frame-by-frame logs of the reference parser
```

`make check` exits non-zero when a paper is below Level 1 (the Makefile ignores that). To use it in CI, call `python -m noai.run` directly. `make check-online` also re-checks citations against Crossref. That code path has not been exercised from the sandbox it was written in, because the network there blocked Crossref.

## Running it with Claude, on your own subscription

1. Install Claude Code and sign in with your Claude account.
2. Run `claude` in this directory. The skill in `.claude/skills/paperchecker/SKILL.md` loads automatically.
3. Ask: *"Check papers/MyPaper.pdf with PaperChecker."* Claude follows the skill: it builds a case under `cases/`, transcribes the paper's worked examples, figures and citations into data files, runs the no-AI pipeline over them, adds the judgment calls, and writes the report.

Because every transcription is saved as data, you can audit what Claude read, and the no-AI pipeline re-checks it without Claude.

To enter the data yourself instead, see [docs/DATA-FORMAT.md](docs/DATA-FORMAT.md).

## Verdict scale

| Verdict | Standard |
|---|---|
| Correct | Re-derived independently and matches exactly |
| Correct, with note | Correct in substance; loose wording |
| Minor error | Wrong as printed, intent recoverable, no conclusion depends on it |
| Overstated | Broader than the paper's own argument or data supports |
| Does not follow | Does not follow from what precedes it or from the evidence offered |
| Contradicted | The paper's own figures, a companion paper or the cited source say the opposite |
| Unverifiable | Cannot be checked from the paper and reachable sources |

Roll-up: 1 totally correct, 2 minor errata, 3 errata required, 4 significant problems, 5 not sound. A paper's level is the worst level any of its findings triggers. Level 5 is never assigned automatically.

## Layout

```
noai/                    deterministic pipeline (no AI)
  glr.py                 reference GLR parser: graph-structured stack, sharing, packing
  grammar.py             SLR(1) table builder, table comparison, parse counting
  checks.py              frame, listing, figure, count and curve checks
  quotes.py, refs.py     quote finding in the PDF text layer; citation fields (+ Crossref)
  crops.py, report.py, html2pdf.py, run.py, trace.py, selftest.py
cases/tomita-glr/
  case.json              papers, grammars, printed tables, example sentences
  data/                  transcriptions: frames, figures, claims, references, crop boxes
  report-ai/index.html   the report Claude wrote (images are rebuilt from your PDFs)
.claude/skills/paperchecker/SKILL.md   the procedure Claude Code follows
docs/initial-prompt.md, docs/conversation.md
REFERENCES.md
```

The papers and the figure crops cut from them are not committed. `make check` regenerates the crops from your own copies, and warns when your PDF is not byte-identical to the one the crop boxes were measured on.
