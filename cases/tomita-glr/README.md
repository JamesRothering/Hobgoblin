# Case: Tomita (1985, 1987), generalized LR parsing

- **P1**: Tomita, *An Efficient Context-Free Parsing Algorithm for Natural Languages*, IJCAI-85, pp. 756–763. https://ijcai.org/proceedings/1985/149
- **P2**: Tomita, *An Efficient Augmented-Context-Free Parsing Algorithm*, Computational Linguistics 13(1–2), pp. 31–46, 1987. https://aclanthology.org/J87-1004/

## Verdict

Both papers are at **Level 3: substantially correct, errata required.** The algorithm, the parsing tables, and 48 of the 50 printed trace frames are correct. What fails is the reporting.

| ID | Verdict | Paper | Finding |
|---|---|---|---|
| F01 | Does not follow | P1, P2 | The final parse forest listing contradicts the trace: node 22 lacks `(5 23)`, node 25 has `(15 22)` for `(15 20)`. As printed it encodes 2 of the 5 parses. |
| F02 | Overstated (core) | P2 | Claims "arbitrary" context-free grammars; P1 says non-cyclic only, and that the algorithm never terminates on cyclic grammars |
| F03 | Does not follow | P2 | Fig. 5.5 is captioned "parsing time" but plots stack size |
| F04 | Contradicted | P2 | §8 says speed is not affected by length "as discussed in section 5"; Fig. 5.1 shows it is |
| F05 | Overstated | P2 | "almost O(log n)" forest size; the data grow as about (log n)² |
| F06 | Overstated | P1 | "more efficient than any existing general parsing algorithm" |
| F07–F11 | Minor | both | Stack-list rows with an impossible state; graph-stack labels; accept-frame label; "apt" vs "park"; a frame listing missing node 10 |
| F12–F13, F18 | Note | both | "the telescope" for "a telescope"; "N-way" counted two ways; a citation year |
| F14–F17, F19 | Minor | both | Citation errors: Earley vol. 13(2) not 6(8); Pratt pp. 422–427; a missing reference; ambiguous "Tomita 1986"; Kaplan & Bresnan author order |
| F20–F21 | Unverifiable | P1, P2 | Earley's thesis remark; Symbolics timings |

The full report is `report-ai/index.html` (`make report-ai` builds it with images and a PDF). The no-AI pipeline (`make check`) independently reaches the same roll-up and the same machine-checkable findings.

## The three rules the papers leave implicit

These are what made the paper hard to implement from its text alone. `noai/glr.py` makes them explicit:

1. **Sub-tree sharing.** One forest node per (label, children). A reduction that pops back along several stack paths to different left vertices reuses that one node.
2. **New-edge reductions.** When a new edge is added to a vertex whose actions have already run, its reductions are re-run along the new edge only.
3. **Packing.** A derivation whose label, left vertex and right vertex all match an existing edge is added to that edge's node as another alternative.

The formal specification is in Tomita's book (1986), *Efficient Parsing for Natural Language*, ch. "Formal Specification of the Algorithm", pp. 47–69.

## Data files

| File | Contents |
|---|---|
| `case.json` | Grammars, the tables as printed, lexicons, the example sentences with the parse counts the papers claim |
| `data/frames.json` | Every printed trace frame: edges drawn, pending actions, node listings (P2 numbering, errors included) |
| `data/figures.json` | Stack list (Fig. 2.3), doubtful graph-stack edges (Fig. 2.5), Fig. 5.4 points, Fig. 5.5 caption and axis, words drawn in Figs. 3.1–3.2 |
| `data/claims.json` | Human-judgment findings, each with the exact phrases it rests on (the pipeline confirms they occur in the PDF text) |
| `data/references.json` | Citations as printed, against public records |
| `data/crops.json` | Crop boxes at 300 dpi for every frame and figure |
