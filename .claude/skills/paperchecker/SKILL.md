---
name: paperchecker
description: Verify a scholarly paper (PDF) for internal contradictions, worked examples that do not follow, figures that disagree with the text, and citations that are wrong or misattributed; produce a referee-style report with a roll-up verdict. Use when asked to check, audit, referee or verify a paper.
---

# PaperChecker

Produce a report that a paying author can act on: every finding located, shown next to the
printed figure where there is one, judged on the fixed scale below, with an erratum.

## Principle

A model's judgment is the last resort, not the first. Wherever a claim can be re-derived
(a worked example, a table, a count, a plotted trend, a citation field), re-derive it in code and
compare. Encode what you read from the paper as data in `cases/<case>/data/` so that the
no-AI pipeline (`python -m noai.run`) re-checks it deterministically, and so a human can audit
your transcription.

## Procedure

1. **Inventory.** Ask for the PDF(s) if they are not given. Run `pdftotext` and list every section, figure,
   table, worked example, numeric claim and citation. Make a task list.
2. **Create the case.** Copy `cases/tomita-glr` as a template to `cases/<new-case>/`. Fill
   `case.json`: papers (citation, URL, sha256), grammars or models, and examples with their claimed results.
3. **Transcribe what is printed, errors included**, into `data/`:
   - `frames.json`: each printed step of a worked example (state, edges, pending actions, new objects).
   - `figures.json`: tables, plotted points (read off the axes), captions, axis labels, labels drawn in figures.
   - `crops.json`: pixel boxes at 300 dpi for every figure and frame you cite (use `tools/grid.py` to read coordinates).
   - `references.json`: each citation as printed plus the record from a public source (with URL and DOI).
   - `claims.json`: findings that need judgment (overstated, contradicted, unverifiable), each with the exact
     phrases it rests on. The pipeline confirms each phrase is in the text.
   Read figures from 300 dpi page renders (`pdftoppm -r 300`), never from extracted text alone.
4. **Write the domain checker** if the case needs one. `noai/glr.py` and `noai/grammar.py` cover LR/GLR
   parsing papers; for another field, add a module (simulation, statistics re-computation, unit checks) and
   call it from `noai/checks.py`.
5. **Run** `python -m noai.run cases/<case> --p1 a.pdf --p2 b.pdf --pdf`. Every machine finding must be
   explained. Treat a mismatch first as a possible transcription error: re-open the crop and check.
6. **Literature (Phase 1 only):** verify each cited work's record and that it says what the paper attributes to it.
   Mark anything not checked as "Not checked", never as correct. Leave surveys of uncited literature to Phase 2
   and list them only as leads.
7. **Write the report** using `cases/tomita-glr/report-ai/index.html` as the template: finding first, roll-up
   ladder, findings register, one card per finding (figure with red-pen overlays, what the paper says, what the
   check found, why it matters, erratum, confidence), step tables for every worked example, figures, claims
   inventory, cross-paper table, references. Publish or save it, and print a PDF with `noai/html2pdf.py`.
8. **Check before delivering.** Re-verify every finding against the source and the code output, and render the
   report and look at it.

## Verdict scale (one per item)

| Code | Verdict | Standard it must meet |
|---|---|---|
| C | Correct | Re-derived independently (code, counting, or the cited source) and matches exactly. |
| N | Correct, with note | Correct in substance; loose wording that would not lead a reader to a wrong result. |
| M | Minor error | Wrong as printed, intent recoverable, no conclusion depends on it (typos, labels, citation fields). |
| O | Overstated | Broader than the paper's own argument or data supports; correct if narrowed. |
| D | Does not follow | Does not follow from what precedes it or from the evidence offered; a reader relying on it gets a wrong result. |
| X | Contradicted | The paper's own figures, a companion paper, or the cited source state the opposite. |
| U | Unverifiable | Cannot be checked from the paper and reachable sources. Not an accusation. |

Scope: **Core** (the stated contribution: correctness, coverage, complexity), **Supporting** (worked
examples, experiments, comparisons), **Presentation** (labels, captions, wording, references).

## Roll-up (worst level any finding triggers)

1. Totally correct: only C and N.
2. Correct with minor errata: M present; nothing O, D or X.
3. Substantially correct, errata required: any O, or D or X in Supporting or Presentation.
4. Significant problems: D or X in Core, repairable without changing the main result.
5. Not sound: the core contribution fails. A human decision, never automatic.

## Style of findings

State the defect, then the evidence, then the fix. Quote the paper exactly and briefly. Give a confidence
level where a scan is blurry. Do not soften: say "does not follow" when it does not.
