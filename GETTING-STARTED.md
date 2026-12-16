# Getting started: the Tomita walkthrough

This page follows one real check from start to finish. The paper is Masaru Tomita's *An Efficient Augmented-Context-Free Parsing Algorithm* (Computational Linguistics, 1987), the paper that introduced GLR parsing. Every command, output and number below comes from an actual run on 16 December 2026. The run used a copy of the service on my own machine, so the address and the token shown in steps 2 and 3 are examples.

Hobgoblin is **pre-alpha**. The reports can be wrong, and how they look will change.

## 1. Ask for access

The client in this repository does nothing on its own. The checks run on the Hobgoblin service, and you need an address and a token for it.

Fill in the [access request form](https://github.com/JamesRothering/Hobgoblin/issues/new?template=access-request.yml). Or, once the client is installed (step 3), run:

```console
$ hobgoblin request --name "Ada Example" --paper "An Efficient Augmented-Context-Free Parsing Algorithm" --doi https://aclanthology.org/J87-1004/
Fill in the form at
  https://github.com/JamesRothering/Hobgoblin/issues/new?template=access-request.yml&title=Access+request%3A+Ada+Example&name=Ada+Example&paper=...
and submit it. You'll be sent an address and a token.
```

The form opens with your name and paper filled in. It asks for:

| Field | For the walkthrough |
|---|---|
| Your name | Ada Example |
| Affiliation or role | Reviewer |
| A public page that shows who you are | an ORCID or university page |
| The paper you want to check | *An Efficient Augmented-Context-Free Parsing Algorithm*, https://aclanthology.org/J87-1004/ |
| Is the paper published? | Published |
| Checks you want | Consistency and Integrity |
| Who pays for the model? | The service's model |
| Where should I send your address and token? | empty: the email on your GitHub profile |

You also confirm that Hobgoblin is pre-alpha, that your paper, data and report are kept and used to improve Hobgoblin, and that you have the right to upload the paper.

**The issue is public.** Describe the paper there, but don't attach it: you upload it yourself in step 5. Never post a token or an API key.

## 2. Get your address and token

If I accept the request, I email you two things:

```text
Address: https://203-0-113-10.sslip.io
Token:   hg_EXAMPLEdoNotUseEXAMPLEdoNotUse0000
```

The token is yours alone. The service keeps only a fingerprint of it, so nobody can read it back, me included. Your jobs are visible only with your token. If you lose it, or think someone else has it, ask me to revoke it and send you a new one.

## 3. Install and set up

You need Python 3.9 or later. Nothing else.

```console
$ git clone https://github.com/JamesRothering/Hobgoblin && cd Hobgoblin
$ pip install .
$ hobgoblin config --server https://203-0-113-10.sslip.io --token hg_EXAMPLEdoNotUseEXAMPLEdoNotUse0000
Saved to /home/ada/.config/hobgoblin/config.json (readable only by you).
  server     https://203-0-113-10.sslip.io
  token      hg_EXA...0000
  model      the service's default
  model key  none: the service pays for the model
$ hobgoblin whoami
Connected to https://203-0-113-10.sslip.io as ada-example.
```

If you'd rather use a web page, run `hobgoblin ui` and open **Settings**:

![The Settings page](docs/getting-started/settings.png)

**Optional: your own model.** To run your checks on your own Anthropic API key and pay for the model yourself, run `hobgoblin config --model-key sk-ant-...`, or fill in the key on the Settings page. Add `--model claude-opus-5-5` to choose the model. Your key goes to the service with each check, is used for that check only, and is never stored there.

## 4. Get the paper

Download the paper, and the 1985 companion paper so that the two can be compared:

```console
$ curl -L -o Tomita-second-J87-1004.pdf https://aclanthology.org/J87-1004.pdf
$ curl -L -o Tomita-first-0149.pdf https://ijcai.org/proceedings/1985/0149.pdf
```

The first file is the paper to check. The report prints its SHA-256 fingerprint (`2f083cbd…`), so you can confirm that the paper checked is the one you meant.

A paper's data files go in with `--data`. Tomita's paper has no data files, so the walkthrough passes the companion paper there instead. Hobgoblin then checks the 1987 paper against it.

## 5. Choose a threshold and check

The integrity check looks for values that a seeded random-number generator could have produced, and that are presented as measured. You must choose how unlikely a chance match has to be before it counts. Hobgoblin never picks this for you.

```console
$ hobgoblin thresholds
0.001  Lenient. About 1 coincidental match this strong per 1,000 data series screened (each series is searched against every generator, seed and stream position). Large screens will raise occasional false alarms.
1e-06  Moderate. About 1 coincidental match per million series screened.
1e-09  Strict. About 1 per billion series screened.
1e-12  Very strict. About 1 per trillion series screened.
1e-20  Beyond doubt in any realistic screen. Only matches of many precise values qualify.
1e-40  Extreme. Only long, high-precision series qualify; even Blacklight's PLOS One case (about 1e-37 per column) would not.
```

The walkthrough uses 1e-12, "very strict":

```console
$ hobgoblin check Tomita-second-J87-1004.pdf --threshold 1e-12 --data Tomita-first-0149.pdf
Submitted. Job HSjKe3VBp53oqO_RRCmKkvCo
  00:19:03 running
  00:28:13 done
Findings: 19
Report: hobgoblin-Tomita-second-J87-1004/report.html
```

The same thing from `hobgoblin ui`:

![Checking a paper from the web page](docs/getting-started/check-page.png)

The check took 9 minutes. A check can take longer. Use `--no-wait` to submit and come back later with `hobgoblin fetch JOB`.

## 6. Read the report

The report is a web page, `hobgoblin-Tomita-second-J87-1004/report.html`. Open it in a browser, or print it to PDF. The same results are in `result.json`.

![The top of the Tomita report](docs/getting-started/report-top.png)

This run found 19 things worth reporting:

| Touches | Findings |
|---|---|
| The paper's core claims | 1: the claim to handle *arbitrary* context-free grammars is **overstated**. The author's own 1985 paper says the algorithm never terminates on cyclic grammars. |
| Its supporting material | 6: the final parse forest of the main worked example encodes 2 of its 5 parses (**does not follow**); sec. 8 says speed barely depends on sentence length, which the paper's own Fig. 5.1 **contradicts**; a figure captioned as parsing time plots stack size; "almost O(log n) space" is closer to (log n)²; some timings can't be checked; and the integrity screen, which found **no** match to a seeded random-number generator. |
| Only its presentation | 12: stack and trace frames that disagree with the parsing table, an example sentence that changes between "apartment" and "park", and six citation errors. |

Each finding gives:
- **a verdict** on that finding alone, from the scale at the end of the report. Hobgoblin gives no verdict on the paper as a whole;
- **where** it is in the paper, and whether it touches the paper's core claims, its supporting material or only its presentation;
- **the evidence**: a quote, a computation, a figure reading or a citation record, so you can check it yourself;
- **a suggested fix**;
- **who judged it**. These are AI judgements that no person has reviewed, and they say so.

![One finding in full](docs/getting-started/report-finding.png)

The report ends with its **limits**: what wasn't checked, and why. Read them. In this run, for example, the scan was read from page images, several references weren't checked against public records, and the sec. 5 and sec. 8 timings can't be reproduced from the paper.

The full report from this run is in [docs/getting-started/tomita-report.html](docs/getting-started/tomita-report.html). Download it and open it in a browser.

## What happens to your paper

Your paper, data files and report go to the Hobgoblin service. They are kept and used to analyse Hobgoblin's results, fix bugs and improve it, whoever's model runs the check. Don't check anything you aren't free to share.
