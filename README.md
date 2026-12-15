# Hobgoblin

> **Alpha.** Hobgoblin works, but it is early and will change. There is no public service yet. If you'd like to try it, [open an issue](https://github.com/JamesRothering/Hobgoblin/issues/new) and say so. I'll start a service for you and send you its address and a token. Don't post your token or any unpublished paper in an issue: issues are public.

Hobgoblin checks a scholarly paper (PDF) and gives you a report.

- **Check consistency.** Do the paper's worked examples, tables, figures, claims and citations agree with each other and with their sources?
- **Check integrity.** Are the paper's data what they claim to be?

It sends your paper to the Hobgoblin service, which runs the checks and returns the report.

Hobgoblin gives no verdict on a paper. It reports the evidence, and the judgements that different standards give on it. You choose the standards.

## The name

The name comes from the famous line "A foolish consistency is the hobgoblin of little minds."[^1] Hobgoblin checks for consistency, but you decide what consistency means: you set the standards for each run, and they can be foolish or wise.

[^1]: Ralph Waldo Emerson, "Self-Reliance," in *Essays: First Series* (Boston: James Munroe and Company, 1841). The full sentence reads: "A foolish consistency is the hobgoblin of little minds, adored by little statesmen and philosophers and divines."

## To do

- [ ] **Run the service in your own AWS account.** Start your own copy of the Hobgoblin service in your AWS account, so your papers stay under your control.
- [ ] **Use your own model and tokens.** Choose the model that runs the checks and pay for it on your own account (an API key, or a model in your cloud account).
- [ ] **A standing public service**, so you don't have to ask for one.

Want one of these sooner, or something else? [Open an issue](https://github.com/JamesRothering/Hobgoblin/issues/new).

## Install

Python 3.9 or later. No other dependencies.

```bash
git clone https://github.com/JamesRothering/Hobgoblin && cd Hobgoblin
pip install .
export HOBGOBLIN_SERVER=https://...    # the service address you were given (see Alpha, above)
export HOBGOBLIN_TOKEN=...             # only if you were given a token
```

## Use

```bash
hobgoblin check paper.pdf                       # both checks
hobgoblin check paper.pdf --consistency         # one check only
hobgoblin check paper.pdf --threshold 1e-12 --data table1.csv supplement.xlsx
hobgoblin ui                                    # the same, from a web page on your own machine
```

The report is saved as `hobgoblin-<paper>/report.html`. Open it in a browser or print it to PDF. The same results are saved as `result.json`. A check can take a while. Use `--no-wait` to submit a paper and `hobgoblin fetch <job>` to collect the report later.

Your paper and any data files are uploaded to the service, which deletes them after a few days.
