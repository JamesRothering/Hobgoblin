# Getting started: two worked examples

This page follows two real checks from start to finish, one for each thing Hobgoblin checks:

| Example | Checks | The paper | Our report |
|---|---|---|---|
| **Tomita** (steps 1-6) | Consistency | Masaru Tomita, *An Efficient Augmented-Context-Free Parsing Algorithm*, Computational Linguistics, 1987: the paper that introduced GLR parsing | [PDF](examples/tomita/reference/report.pdf) |
| **PLOS One** (step 7) | Integrity | Seyed Houtan Shahidi, *Assessing lactate stability at the minimum lactate steady state velocity in male trained middle-distance runners*, PLOS One, 2026, whose data Blacklight found to match a seeded random-number generator | [PDF](examples/plos-rng/reference/report.pdf) |

The papers, their data, where they come from, their licences and our full reference results are all in [`examples/`](examples/). You can repeat either check in one command, and compare your result with ours (step 8).

Every command, output and number below comes from actual runs on 16 December 2026. The runs used a copy of the service on my own machine, so the address and the token shown in steps 2 and 3 are examples.

Hobgoblin is **pre-alpha**. The reports can be wrong, and how they look will change. Anyone may apply to use it as a pre-alpha tester, and testers are expected to say how each report did.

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

You also confirm that Hobgoblin is pre-alpha, that you'll give feedback on each report as a tester, that your paper, data and report are kept and used to improve Hobgoblin, and that you have the right to upload the paper.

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

Or let Hobgoblin fetch both, checked against their fingerprints: `hobgoblin example tomita --fetch`.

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

The full report from this run: [PDF](examples/tomita/reference/report.pdf) (shown on GitHub), [HTML](examples/tomita/reference/report.html) (download and open it) and [JSON](examples/tomita/reference/result.json).

## 7. The second example: data that came from a random-number generator

The integrity check asks a different question: were the paper's "measured" values actually produced by a random-number generator?

**Why this paper.** On 10 December 2026, Blacklight reported that it had scanned the source data of more than a million papers and found 500 whose data are the output of common random-number generators started from common seeds. It estimates that more than 1% of empirical papers present random numbers as data ([Blacklight, "Hundreds of papers report randomly generated numbers as data"](https://blacklight.science/posts/papers-report-rng-data/)). Of the two cases the post works through, this one is the shorter paper (13 pages) and the more striking repeat. [`examples/README.md`](examples/README.md) explains the choice and gives the sources and licences.

**The files.** The paper and its data are in [`examples/plos-rng/`](examples/plos-rng/). Both are CC BY 4.0. The data are the spreadsheet the author deposited on Zenodo:
- [`Shahidi-2026-PLOS-One-e0344573.pdf`](examples/plos-rng/Shahidi-2026-PLOS-One-e0344573.pdf), the paper;
- [`MLSS-Full-Data.xlsx`](examples/plos-rng/MLSS-Full-Data.xlsx), its deposited data, passed with `--data` so that the integrity check has full-precision values to work on.

```console
$ hobgoblin check Shahidi-2026-PLOS-One-e0344573.pdf --threshold 1e-12 --data MLSS-Full-Data.xlsx
Submitted. Job kmRYS_6Tc_7ZBQYDKkIekC--
  00:35:10 queued
  00:35:20 running
  00:50:41 done
Findings: 41
Report: hobgoblin-Shahidi-2026-PLOS-One-e0344573/report.html
```

The check took 15 minutes. **It found every data column.** Each of the spreadsheet's 21 columns, from V̇O₂ in the 3000 m trial to lactate at minute 30, equals NumPy's normal generator after `np.random.seed(42)`, one 15-value block after another, each shifted and scaled to the mean and spread the paper prints. That's Blacklight's own result in full: its post describes the first column. Every match is exact to within 10⁻¹² or better, most to about 10⁻¹⁵. The chance of each arising by coincidence is between about 10⁻²⁶ and 10⁻³⁸, far below the 1e-12 threshold, so each gets verdict **G, generated data presented as measured**.

One finding shows how such a match is read:

![A generator match in full](docs/getting-started/plos-report-finding.png)

For resting lactate, 14 of the 15 values are the generator's output to 14 decimal places. For the 15th, the generator gives a negative lactate, which is physically impossible. The file has the same 13 digits, positive.

The consistency check found 20 problems in the paper itself, 2 of them in its core claims. Every report opens with a summary, most serious findings first:

![The top of the PLOS One report](docs/getting-started/plos-report-top.png)

| Verdicts | Findings |
|---|---|
| G, generated data presented as measured | 21: every data column |
| X, contradicted | 6, among them the headline conclusion, which the paper's own Results and data contradict |
| D, does not follow | 3 |
| M, minor error | 8 |
| U, unverifiable | 3 |

A match shows that the numbers came from a generator. It doesn't show why: they could be a placeholder that was never replaced, a simulation that wasn't described, or something else. Hobgoblin makes no claim about intent, and neither does Blacklight. As of 16 December 2026, the article shows no correction or retraction.

The full report: [PDF](examples/plos-rng/reference/report.pdf) (shown on GitHub), [HTML](examples/plos-rng/reference/report.html) and [JSON](examples/plos-rng/reference/result.json).


## 8. Repeat the examples yourself

Each example is one command. It downloads the files from their publishers, checks that they're byte for byte the ones we checked, runs the check with our settings, and compares your verdicts with ours:

```console
$ hobgoblin example tomita
Example tomita: files in hobgoblin-example-tomita/
  fetching Tomita-second-J87-1004.pdf
  Tomita-second-J87-1004.pdf  sha256 2f083cbd1499... ok
  fetching Tomita-first-0149.pdf
  Tomita-first-0149.pdf  sha256 52254185e61a... ok
Checking with the example's settings: checks consistency, integrity, threshold 1e-12
Submitted. Job 5aR3sxJsrtNq8RTo2a_h8A4T
  04:33:22 running
  04:40:23 done
Findings: 18
Report: hobgoblin-example-tomita/report/report.html

Verdicts        ours (reference)   yours
  -                    1                0
  D                    2                2
  M                   10               10
  N                    2                2
  O                    2                2
  U                    1                1
  X                    1                1
  total               19               18
Findings are worded afresh each run, so compare the reports side by side. A later version may find more; that is the point of repeating the example.
Our reference report: https://github.com/JamesRothering/Hobgoblin/tree/main/examples/tomita/reference
```

That's a real repeat, run on 16 December 2026. Every consistency verdict matched the reference. The one difference is the row marked `-`: the integrity screen again found no generator match, but this run didn't write that up as a finding, while the reference run did. `hobgoblin example plos-rng` works the same way for the second example.

```console
$ hobgoblin example            # lists the examples
```

Your findings will be worded differently, because each run writes them afresh. Open your report next to ours and compare them. If a later version of Hobgoblin finds something we missed, or drops something we found, that's worth knowing: [open an issue](https://github.com/JamesRothering/Hobgoblin/issues/new).

## What happens to your paper

Your paper, data files and report go to the Hobgoblin service. They are kept and used to analyse Hobgoblin's results, fix bugs and improve it, whoever's model runs the check. Don't check anything you aren't free to share.
