# Hobgoblin

> **Alpha: you need to ask me before you can use it.** This repository is only the client. The checks run on the Hobgoblin service, and there is no public service yet. The client does nothing until I open one for you.
>
> 1. [Open an issue](https://github.com/JamesRothering/Hobgoblin/issues/new) titled "Access request", and say briefly what you'd like to check.
> 2. I'll open a service for you and send you its address and a token privately.
> 3. Then follow [Install](#install) and [Use](#use).
>
> Don't post a token or an unpublished paper in an issue: issues are public. Hobgoblin is early and will change.

Hobgoblin checks a scholarly paper (PDF) and gives you a report.

- **Check consistency.** Do the paper's worked examples, tables, figures, claims and citations agree with each other and with their sources?
- **Check integrity.** Are the paper's data what they claim to be?

It sends your paper to the Hobgoblin service, which runs the checks and returns the report.

Hobgoblin gives no verdict on a paper. It reports the evidence, and the judgements that different standards give on it. You choose the standards.

## The name

The name comes from the famous line "A foolish consistency is the hobgoblin of little minds."[^1] Hobgoblin checks for consistency, but you decide what consistency means: you set the standards for each run, and they can be foolish or wise.

Emerson says a foolish consistency is adored by little statesmen and philosophers and divines. He left out academics. Some minds are too small to make the list.

[^1]: Ralph Waldo Emerson, "Self-Reliance," in *Essays: First Series* (Boston: James Munroe and Company, 1841). The full sentence reads: "A foolish consistency is the hobgoblin of little minds, adored by little statesmen and philosophers and divines."

## To do

- [ ] **Use your own model and tokens.** Choose the model that runs your checks and pay for it yourself, with your own API key or a model in your own AWS account. You'll set this up on a settings page in `hobgoblin ui`.
- [ ] **A standing public service**, so you don't have to ask for one.

Want one of these sooner, or something else? [Open an issue](https://github.com/JamesRothering/Hobgoblin/issues/new).

## Install

You need a service address and token from me first (see **Alpha**, above).

Python 3.9 or later. No other dependencies.

```bash
git clone https://github.com/JamesRothering/Hobgoblin && cd Hobgoblin
pip install .
export HOBGOBLIN_SERVER=https://...    # the address I sent you
export HOBGOBLIN_TOKEN=...             # the token I sent you
```

## Use

```bash
hobgoblin check paper.pdf                       # both checks
hobgoblin check paper.pdf --consistency         # one check only
hobgoblin check paper.pdf --threshold 1e-12 --data table1.csv supplement.xlsx
hobgoblin ui                                    # the same, from a web page on your own machine
```

The report is saved as `hobgoblin-<paper>/report.html`. Open it in a browser or print it to PDF. The same results are saved as `result.json`. A check can take a while. Use `--no-wait` to submit a paper and `hobgoblin fetch <job>` to collect the report later.

Your paper, any data files and the report go to the Hobgoblin service. They are used to analyse Hobgoblin's results, fix bugs and improve it, whoever's model runs the check. Don't check anything you aren't free to share.
