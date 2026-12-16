# Hobgoblin

> **Pre-alpha: you need to ask me before you can use it.** This repository is only the client. The checks run on the Hobgoblin service, and the client does nothing until I give you access to it.
>
> **Anyone may apply, as a pre-alpha tester.** In return for access, you're expected to tell me how the reports did: what was wrong, what was missed, what was unclear. Open an issue for each check, or reply to your access request. That feedback is how Hobgoblin improves.
>
> 1. **Ask.** Fill in the [access request form](https://github.com/JamesRothering/Hobgoblin/issues/new?template=access-request.yml) (or run `hobgoblin request`). It asks who you are and which paper you want to check.
> 2. **Wait for my email.** If I accept, I'll send you a service address and a token of your own. Your token is never posted publicly.
> 3. **Set up and check.** Run `hobgoblin config --server ADDRESS --token TOKEN`, then `hobgoblin check paper.pdf`.
>
> [**GETTING-STARTED.md**](GETTING-STARTED.md) walks through every step, from the request to a finished report on a real paper. Issues are public: don't post a token, an API key or an unpublished paper in one.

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

- [x] **Use your own model and API key.** Choose the model that runs your checks and pay for it with your own Anthropic API key: `hobgoblin config --model-key ...`, or the Settings page in `hobgoblin ui`.
- [ ] **Use a model in your own AWS account** (Amazon Bedrock), without handing over AWS keys.
- [ ] **A standing public service**, so you don't have to ask for one.

Want one of these sooner, or something else? [Open an issue](https://github.com/JamesRothering/Hobgoblin/issues/new).

## Install

Python 3.9 or later. No other dependencies.

```bash
git clone https://github.com/JamesRothering/Hobgoblin && cd Hobgoblin
pip install .
hobgoblin request                                       # ask for access, if you haven't
hobgoblin config --server https://... --token hg_...    # what I sent you
hobgoblin whoami                                        # checks that they work
```

Your settings are saved in `~/.config/hobgoblin/config.json`, readable only by you. You can also enter them on the Settings page of `hobgoblin ui`. Environment variables (`HOBGOBLIN_SERVER`, `HOBGOBLIN_TOKEN`, `HOBGOBLIN_MODEL`, `HOBGOBLIN_MODEL_KEY`) override the file.

**Your own model (optional).** `hobgoblin config --model-key sk-ant-...` makes your checks run on your own Anthropic API key, and you pay for the model. The key goes to the service with each check, is used for that check only, and is never stored there. Use `--model` to pick the model, and `--no-model-key` to go back to the service's.

## Use

```bash
hobgoblin check paper.pdf                       # both checks
hobgoblin check paper.pdf --consistency         # one check only
hobgoblin check paper.pdf --threshold 1e-12 --data table1.csv supplement.xlsx
hobgoblin ui                                    # the same, from a web page on your own machine, with Settings
hobgoblin example tomita                        # repeat one of our worked examples and compare (see examples/)
```

The report is saved as `hobgoblin-<paper>/report.html`. Open it in a browser or print it to PDF. The same results are saved as `result.json`. A check can take a while. Use `--no-wait` to submit a paper and `hobgoblin fetch <job>` to collect the report later.

Your paper, any data files and the report go to the Hobgoblin service. They are used to analyse Hobgoblin's results, fix bugs and improve it, whoever's model runs the check. Don't check anything you aren't free to share.
