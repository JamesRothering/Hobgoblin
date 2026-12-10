# Both Tomita papers are substantially correct, but neither is totally correct

*PaperChecker verification report, Phase 1 (internal consistency, worked examples, figures against text, cross-paper comparison, cited references). Prepared 9 December 2026. Markdown copy of `index.html`; images are rebuilt from your own PDFs by `make report-md`.*

The algorithm, its parsing table, and almost every one of the 50 printed trace frames check out against an independent re-run. What fails is reporting: the final parse forest printed in both papers does not match the trace it summarises, several figures carry wrong labels, and the 1987 paper overstates its grammar coverage and draws two empirical conclusions its own figures do not show. Every error is fixable by erratum; none overturns the algorithm.

| | Roll-up | Findings |
|---|---|---|
| **Paper 1 (1985), IJCAI-85** | ![Level 3](badges/L3.svg) | [F01](#f01) [F06](#f06) [F07](#f07) [F08](#f08) [F09](#f09) [F10](#f10) [F14](#f14) [F15](#f15) [F12](#f12) [F13](#f13) [F20](#f20) |
| **Paper 2 (1987), Computational Linguistics** | ![Level 3](badges/L3.svg) | [F04](#f04) [F01](#f01) [F03](#f03) [F02](#f02) [F05](#f05) [F07](#f07) [F08](#f08) [F09](#f09) [F10](#f10) [F11](#f11) [F14](#f14) [F16](#f16) [F17](#f17) [F19](#f19) [F12](#f12) [F13](#f13) [F18](#f18) [F21](#f21) |

## Verdict scale

| Verdict | Standard it must meet | Example from these papers |
|---|---|---|
| ![Correct](badges/C.svg) | Re-derived independently (by code, by counting, or from the cited source) and matches exactly. | The parsing table; 14 parses for the stack-list sentence; every frame of the unknown-word trace. |
| ![Correct, with note](badges/N.svg) | Correct in substance. The wording or framing is loose, but no reader acting on it would reach a wrong result. | “the rest of the sentence ‘the telescope’” when the remaining words are “a telescope” (F12). |
| ![Minor error](badges/M.svg) | Wrong as printed, but the intended content can be recovered from context, and no conclusion depends on it. Typos, mislabels, citation details. | A stack drawn with state 11 where the table requires 12 (F07). |
| ![Overstated](badges/O.svg) | The claim is broader than the paper’s own argument or data supports. It would be correct if narrowed. | “all possible parses can be represented in almost O(log n) space”, when the paper’s data grow faster (F05). |
| ![Does not follow](badges/D.svg) | The step or conclusion does not follow from what precedes it, or from the evidence offered. A reader who relies on it gets a wrong result. | The final forest listing, which does not match the trace it summarises (F01). |
| ![Contradicted](badges/X.svg) | The paper’s own figures, its companion paper, or the cited source directly state the opposite. | “speed is not affected by sentence length, as discussed in section 5”, while Fig. 5.1 shows time rising with length (F04). |
| ![Unverifiable](badges/U.svg) | Cannot be checked from the paper and the sources reachable in this phase. This is not an accusation. | Timings on a Symbolics 3600 (F21). |

**Scope.** *Core*: the stated contribution (correctness, grammar coverage, complexity). *Supporting*: worked examples, experiments, comparisons. *Presentation*: labels, captions, wording, references.

**Roll-up.** A paper's level is the worst level any of its findings triggers. Only Level 1 means "totally correct".

| Level | Rule |
|---|---|
| ![Level 1](badges/L1.svg) | Only “Correct” and “Correct, with note”. |
| ![Level 2](badges/L2.svg) | Adds “Minor error” items, any number. No overstated, unsupported or contradicted claims. |
| ![Level 3](badges/L3.svg) ◀ both papers | Any “Overstated” item, or any “Does not follow” or “Contradicted” in supporting or presentation scope. The core result stands once these are corrected. |
| ![Level 4](badges/L4.svg) | A core claim does not follow or is contradicted, but could be repaired without changing the main result. |
| ![Level 5](badges/L5.svg) | The core contribution itself fails. |

## Findings register

| ID | Verdict | Scope | Paper | Where | Finding | Fix |
|---|---|---|---|---|---|---|
| [F01](#f01) | ![Does not follow](badges/D.svg) | Supporting | P1, P2 | P1 Fig. 19; P2 p. 38 | The final parse forest listing contradicts the trace it summarises | Print 22 [NP (13 20) (5 23)] and 25 [S (1 24) (15 20) (7 23)] |
| [F02](#f02) | ![Overstated](badges/O.svg) | Core | P2 | P2 abstract; §1 | P2 claims the algorithm handles “arbitrary context-free grammars”; P1 says it cannot handle cyclic ones | Restore P1’s qualifier: “arbitrary non-cyclic context-free grammars” |
| [F03](#f03) | ![Does not follow](badges/D.svg) | Supporting | P2 | P2 §5, Fig. 5.5 (p. 43) | Fig. 5.5 is captioned and cited as parsing time, but it plots stack size | Supply the timing plot, or recaption the figure as stack size and withdraw the timing conclusion |
| [F04](#f04) | ![Contradicted](badges/X.svg) | Supporting | P2 | P2 §8 (p. 45) against Fig. 5.1 | §8 says speed is not much affected by sentence length “as discussed in section 5”; Fig. 5.1 shows it is | Drop “as discussed in section 5”, or give the data for the Symbolics parser |
| [F05](#f05) | ![Overstated](badges/O.svg) | Supporting | P2 | P2 §5, Fig. 5.4 (p. 42) | “All possible parses can be represented in almost O(log n) space” is contradicted by the shape of the paper’s own data | “grows roughly as (log n)², i.e. polynomially in sentence length” |
| [F06](#f06) | ![Overstated](badges/O.svg) | Supporting | P1 | P1 abstract; §6.1; §7 | “More efficient than any existing general parsing algorithm” goes beyond the evidence | Limit the claim to the measured comparison with Earley’s algorithm, as P2 does |
| [F07](#f07) | ![Minor error](badges/M.svg) | Presentation | P1, P2 | P1 Fig. 3; P2 Fig. 2.3 | Two stacks in the stack-list figure show a state the table cannot produce | Rows 13–14 should read “0 NP 2 *v 7 NP 12 *p 6” |
| [F08](#f08) | ![Minor error](badges/M.svg) | Presentation | P1, P2 | P1 Fig. 5; P2 Fig. 2.5 | The graph-structured stack figure has a wrong state label, a wrong edge label, and two connections the table forbids | Relabel vertex “6” as 12; relabel the “*v” edge as NP and its target as 12; redraw the two edges that enter vertex 11 |
| [F09](#f09) | ![Minor error](badges/M.svg) | Presentation | P1, P2 | P1 Fig. 18; P2 p. 38 (frame 29) | The accept frame labels the final state “8”; it must be 1 | Relabel to 1 |
| [F10](#f10) | ![Minor error](badges/M.svg) | Presentation | P1, P2 | P1 Figs. 6–7; P2 Figs. 3.1–3.2; P2 §4 | The forest figures are drawn for “…in the apt…” but the text says “…in the park…” | Relabel the leaves “park”, and make P2 §4’s introduction say “park” |
| [F11](#f11) | ![Minor error](badges/M.svg) | Presentation | P2 | P2 p. 40 (frame T09) | A frame shows node 10 on the stack but leaves it out of the forest listing | Add “10 [S (5 8)]” to that frame’s listing |
| [F12](#f12) | ![Correct, with note](badges/N.svg) | Presentation | P1, P2 | P1 §3.1; P2 §2.1–2.2 | “parse the rest of the sentence ‘the telescope’ 14 times”: the rest is “a telescope” | “a telescope” |
| [F13](#f13) | ![Correct, with note](badges/N.svg) | Presentation | P1, P2 | P1 §4.2; P2 §3.2 | “N-way” counts trees in one sentence and subnodes in the next | Say which: “a node packing 5 trees (3 subnodes)” |
| [F14](#f14) | ![Minor error](badges/M.svg) | Presentation | P1, P2 | P1 ref. [9]; P2 reference list | Earley 1970 cited as CACM 6(8):94–102 | Communications of the ACM 13(2):94–102, February 1970 |
| [F15](#f15) | ![Minor error](badges/M.svg) | Presentation | P1 | P1 ref. [13] | Pratt’s LINGOL paper cited with pages 327–381 | pp. 422–427 |
| [F16](#f16) | ![Minor error](badges/M.svg) | Presentation | P2 | P2 §6.3 | “Tomita and Carbonell (1986)” is cited but missing from the reference list | Add Tomita, M. and Carbonell, J.G. 1986, “Another Stride Towards Knowledge-Based Machine Translation”, COLING-86, pp. 633–638 |
| [F17](#f17) | ![Minor error](badges/M.svg) | Presentation | P2 | P2 §3.2; §8 | In-text “Tomita 1986” is ambiguous; the list has 1986a and 1986b | §3.2 → 1986a; §8 → 1986b |
| [F18](#f18) | ![Correct, with note](badges/N.svg) | Presentation | P2 | P2 reference list | Carbonell & Tomita “1986” appeared in 1987 | 1987, in Nirenburg (ed.), pp. 68–89 |
| [F19](#f19) | ![Minor error](badges/M.svg) | Presentation | P2 | P2 reference list | LFG chapter listed as “Bresnan, J. and Kaplan, R.” | Kaplan, R.M. and Bresnan, J. (1982) |
| [F20](#f20) | ![Unverifiable](badges/U.svg) | Supporting | P1 | P1 §1 | “…as Earley admitted in his thesis” that general algorithms’ constant factors are too large for compilers | Give the page reference |
| [F21](#f21) | ![Unverifiable](badges/U.svg) | Supporting | P2 | P2 §8 | Performance of the Symbolics parser (1–3 s CPU, 800 rules) and the commercial parser | Report the data |

## Findings in detail

### F01

![Does not follow](badges/D.svg) **The final parse forest listing contradicts the trace it summarises**  
*Supporting · P1, P2 · P1 Fig. 19; P2 p. 38*

<img src="img-annotated/F01.png" alt="F01 figure" width="760">

<sub><b>1</b> missing packed alternative (5 23). <b>2</b> “(15 22)” must be “(15 20)”. Crop: P2 p. 38; P1 Fig. 19 is identical.</sub>

**What the paper says.** The forest returned for the example sentence is listed with <code>22 [NP (13 20)]</code> and <code>25 [S (1 24) (15 22) (7 23)]</code>.

**What the check found.** Running the algorithm on the paper’s own table: after PP 23 is built, <code>re5</code> creates NP(5 23) on the same stack edge (vertex 7 to state 12) as node 22, so it is packed into 22. P2’s own frame 27 shows exactly that, with no new node. The last step runs <code>re2</code> from state 5 along two paths, giving S(15 20) and S(7 23); frame 30 shows both packing into 25. Read literally, “(15 22)” applies S → S PP to an NP, which no rule allows.

**Why it matters.** As printed, the listing encodes 2 trees instead of the sentence’s 5, and has 2 packed nodes where P2 §3.2 says there are three, “one with three subnodes and two with two subnodes”. Fig. 3.2 draws the missing packed NP. A reader who implements from the listing gets a wrong forest.

**Suggested erratum.** Print 22 [NP (13 20) (5 23)] and 25 [S (1 24) (15 20) (7 23)]

**Confidence.** High. Confirmed by the reference run and by the paper’s own frames 27 and 30.

### F02

![Overstated](badges/O.svg) **P2 claims the algorithm handles “arbitrary context-free grammars”; P1 says it cannot handle cyclic ones**  
*Core · P2 · P2 abstract; §1*

**What the paper says.** P2 abstract: “it can handle arbitrary context-free grammars, including ambiguous grammars”. §1 repeats this. P2 states no restriction anywhere.

**What the check found.** P1 abstract says “arbitrary non-cyclic context-free grammars”. P1 §6.1 says the algorithm “is not able to handle infinitely ambiguous grammars and cyclic grammars… If a grammar is cyclic, our algorithm never terminates” (Figs. 21–22). Nothing in P2 changes the algorithm in a way that would remove this limit.

**Why it matters.** The capability statement in P2’s abstract is false for a class of grammars that P1 itself demonstrates. It is the one direct contradiction between the papers.

**Suggested erratum.** Restore P1’s qualifier: “arbitrary non-cyclic context-free grammars”

**Confidence.** High.

### F03

![Does not follow](badges/D.svg) **Fig. 5.5 is captioned and cited as parsing time, but it plots stack size**  
*Supporting · P2 · P2 §5, Fig. 5.5 (p. 43)*

<img src="img-annotated/F03.png" alt="F03 figure" width="760">

<sub><b>1</b> The y-axis reads “Size of GS Stack (the number of vertices)”. <b>2</b> The caption reads “Parsing time and ambiguity.”</sub>

**What the paper says.** “Figure 5.5 shows the relationship between the parsing time and the ambiguity of a sentence… It is concluded that our algorithm can parse… a very ambiguous sentence with a million possible parses in a reasonable time.”

**What the check found.** The plotted quantity is the number of graph-structured stack vertices, not time. No timing data for ambiguous sentences appears anywhere in the paper.

**Why it matters.** The “million parses in reasonable time” conclusion rests on a figure that does not measure time. Stack size is a plausible proxy, but the paper does not argue that it is one.

**Suggested erratum.** Supply the timing plot, or recaption the figure as stack size and withdraw the timing conclusion

**Confidence.** High.

### F04

![Contradicted](badges/X.svg) **§8 says speed is not much affected by sentence length “as discussed in section 5”; Fig. 5.1 shows it is**  
*Supporting · P2 · P2 §8 (p. 45) against Fig. 5.1*

<img src="img-annotated/F04.png" alt="F04 figure" width="760">

<sub>Fig. 5.1 (left): parsing time rises from under 1 s at 5 words to 6–9 s at 25–30 words.</sub>

**What the paper says.** “This speed does not seem to be affected very much by the length of sentence or the size of grammar, as discussed in section 5.”

**What the check found.** Section 5’s Fig. 5.1 shows time increasing with length. Section 5 shows grammar size only as an Earley/Tomita ratio (Fig. 5.3), never as absolute time. The §8 sentence describes the later Symbolics, character-based parser, but it cites §5 as support, and §5 says the opposite.

**Why it matters.** An internal cross-reference that supports the opposite claim.

**Suggested erratum.** Drop “as discussed in section 5”, or give the data for the Symbolics parser

**Confidence.** High.

### F05

![Overstated](badges/O.svg) **“All possible parses can be represented in almost O(log n) space” is contradicted by the shape of the paper’s own data**  
*Supporting · P2 · P2 §5, Fig. 5.4 (p. 42)*

<img src="img-annotated/F05.png" alt="F05 figure" width="760">

<sub>Dashed chord from the first to the last point. On a log axis, O(log n) would put the points on a straight line; they bow below the chord, so growth is faster than logarithmic.</sub>

**What the paper says.** For sentences “noun verb det noun (prep det noun)<sup>n−1</sup>”, “all possible parses can be represented in almost O(log n) space, where n is the number of possible parses”. Footnote 5: “In practice; not in theory.”

**What the check found.** The plotted points (x on a log scale) curve upward: successive gaps grow from about 30 to about 85 nodes. Re-running the same schema through the reference implementation (0 to 12 PPs, 1 to 742,900 parses) gives forest sizes of 8, 16, 26, 38, 52, 68, 86, 106, 128, 152, 178, 206, 236 nodes. The second difference is a constant 2, so size is quadratic in the number of PPs, which is itself proportional to log n. Size therefore grows as Θ((log n)²). Absolute counts differ from Fig. 5.4 because the grammar differs; the shape agrees.

**Why it matters.** The footnote excuses theory, but the practical data contradict the claim too. The correct statement, polynomial in length, is still a strong result.

**Suggested erratum.** “grows roughly as (log n)², i.e. polynomially in sentence length”

**Confidence.** High.

### F06

![Overstated](badges/O.svg) **“More efficient than any existing general parsing algorithm” goes beyond the evidence**  
*Supporting · P1 · P1 abstract; §6.1; §7*

**What the paper says.** Abstract: “seems more efficient than any existing algorithms including the Cocke-Younger-Kasami algorithm and Earley’s algorithm”. §6.1: “It is therefore safe to conclude that our algorithm is more efficient than any existing general parsing algorithms…”

**What the check found.** The support is a qualitative argument (precomputed item sets), plus a measured comparison against Earley’s algorithm alone, reported in the thesis and later in P2 §5. CYK (Cocke–Younger–Kasami), chart parsers, Graham–Harrison–Ruzzo and Bouckaert et al. are discussed but not measured.

**Why it matters.** “Safe to conclude” is stronger than an argument plus one benchmark can carry. P2 narrows the claim appropriately.

**Suggested erratum.** Limit the claim to the measured comparison with Earley’s algorithm, as P2 does

**Confidence.** High.

### F07

![Minor error](badges/M.svg) **Two stacks in the stack-list figure show a state the table cannot produce**  
*Presentation · P1, P2 · P1 Fig. 3; P2 Fig. 2.3*

<img src="img-annotated/F07.png" alt="F07 figure" width="760">

<sub><b>1, 2</b> “NP 11” follows state 7. The table gives goto(7, NP) = 12. Fig. 2.4 merges these two stacks at 12, correctly.</sub>

**What the paper says.** The stack list after shifting <i>with</i>. Its last two rows read <code>0 NP 2 *v 7 NP 11 *p 6</code>.

**What the check found.** The reference simulation reproduces all 14 stacks. Two of them are <code>0 NP 2 *v 7 NP 12 *p 6</code> (“a man on the bed in the apartment”, two ways). State 11 is reachable only by NP from state 6. The other 12 rows match.

**Why it matters.** Contradicts the paper’s own table and Fig. 2.4. Harmless to the argument, but a careful reader will stall on it.

**Suggested erratum.** Rows 13–14 should read “0 NP 2 *v 7 NP 12 *p 6”

**Confidence.** High.

### F08

![Minor error](badges/M.svg) **The graph-structured stack figure has a wrong state label, a wrong edge label, and two connections the table forbids**  
*Presentation · P1, P2 · P1 Fig. 5; P2 Fig. 2.5*

<img src="img-annotated/F08.png" alt="F08 figure" width="760">

<sub><b>1</b> The vertex reached by two NP edges from 7 is labelled 6; it must be 12. <b>2</b> An edge labelled *v leads to an unlabelled vertex feeding *p(<i>in</i>); by the table it is NP into state 12. <b>3</b> The bottom S–1 path and the lower NP edge appear to attach to vertex 11; by the table they belong at *p(<i>on</i>) and at vertex 6 respectively.</sub>

**What the paper says.** A snapshot of the graph-structured stack after shifting <i>with</i>, cited as showing “one 5-way local ambiguity and two 2-way local ambiguities”.

**What the check found.** The ambiguity counts are right (5 S edges into state 1; 2 S edges into the middle state 1; 2 NP edges from 7). The labels and connections marked do not match the reference stack.

**Why it matters.** Readers use this figure to learn the data structure, so wrong labels teach the wrong structure.

**Suggested erratum.** Relabel vertex “6” as 12; relabel the “*v” edge as NP and its target as 12; redraw the two edges that enter vertex 11

**Confidence.** High for 1 and 2. Medium for 3, because lines cross in the scan.

### F09

![Minor error](badges/M.svg) **The accept frame labels the final state “8”; it must be 1**  
*Presentation · P1, P2 · P1 Fig. 18; P2 p. 38 (frame 29)*

<img src="img-annotated/F09.png" alt="F09 figure" width="760">

<sub><b>1</b> The state after S node 25 reads “8” with [acc]. goto(0, S) = 1, and only state 1 accepts on $.</sub>

**What the paper says.** After <code>re1</code>, node 25 = S(1 24) is pushed and the next action is accept.

**What the check found.** The reference run gives state 1. The final frame (30) correctly shows <code>0 —25— 1 [acc]</code>.

**Why it matters.** A copy-over from the previous frame. Cosmetic.

**Suggested erratum.** Relabel to 1

**Confidence.** Medium-high (scan).

### F10

![Minor error](badges/M.svg) **The forest figures are drawn for “…in the apt…” but the text says “…in the park…”**  
*Presentation · P1, P2 · P1 Figs. 6–7; P2 Figs. 3.1–3.2; P2 §4*

<img src="img-annotated/F10.png" alt="F10 figure" width="760">

<sub><b>1, 2</b> Leaf labels read “the apt” in both forest figures.</sub>

**What the paper says.** “the parse forest for the sentence I saw a man in the park with a telescope should be represented as in Figure 3.1.” P2 §4 introduces the first example as “I saw a man in the apartment with a telescope”; §4.1 then traces “…in the park…”.

**What the check found.** The structure of both figures is correct for the sentence: 5 S roots unpacked, and 3 packed nodes with 3, 2 and 2 subnodes. Only the word differs.

**Why it matters.** Inconsistent example sentence across text and figures.

**Suggested erratum.** Relabel the leaves “park”, and make P2 §4’s introduction say “park”

**Confidence.** High.

### F11

![Minor error](badges/M.svg) **A frame shows node 10 on the stack but leaves it out of the forest listing**  
*Presentation · P2 · P2 p. 40 (frame T09)*

<img src="img-annotated/F11.png" alt="F11 figure" width="760">

<sub><b>1</b> Node 10 is on the stack. <b>2</b> The listing stops at 9; node 10 first appears one frame later.</sub>

**What the paper says.** “After executing ‘reduce 1’ in both ways, we have…”

**What the check found.** Both reductions create nodes: S(4 8) = 9 and S(5 8) = 10. The stack is right; the listing is one entry short.

**Why it matters.** Cosmetic.

**Suggested erratum.** Add “10 [S (5 8)]” to that frame’s listing

**Confidence.** High.

### F12

![Correct, with note](badges/N.svg) **“parse the rest of the sentence ‘the telescope’ 14 times”: the rest is “a telescope”**  
*Presentation · P1, P2 · P1 §3.1; P2 §2.1–2.2*

**What the paper says.** The 14 processes “will parse the rest of the sentence ‘the telescope’ 14 times in exactly the same way.”

**What the check found.** The sentence ends “…with a telescope”.

**Why it matters.** Wording only.

**Suggested erratum.** “a telescope”

**Confidence.** High.

### F13

![Correct, with note](badges/N.svg) **“N-way” counts trees in one sentence and subnodes in the next**  
*Presentation · P1, P2 · P1 §4.2; P2 §3.2*

**What the paper says.** Fig. 2.5 shows “one 5-way local ambiguity”. Fig. 3.2 has “one with three subnodes and two with two subnodes”.

**What the check found.** The 5-way ambiguity is 5 S symbol vertices in an unpacked stack. With packing, as the algorithm actually works, it is one packed node with 3 subnodes. Both statements are true, but they count different things side by side.

**Why it matters.** Readers may expect a 5-subnode packed node.

**Suggested erratum.** Say which: “a node packing 5 trees (3 subnodes)”

**Confidence.** High.

### F14

![Minor error](badges/M.svg) **Earley 1970 cited as CACM 6(8):94–102**  
*Presentation · P1, P2 · P1 ref. [9]; P2 reference list*

**What the paper says.** “Communication[s] of ACM 6(8):94–102, February, 1970”.

**What the check found.** The ACM record and the article’s running header give Volume 13, Number 2, February 1970.

**Why it matters.** Points readers to the wrong volume.

**Suggested erratum.** Communications of the ACM 13(2):94–102, February 1970

**Confidence.** High.

### F15

![Minor error](badges/M.svg) **Pratt’s LINGOL paper cited with pages 327–381**  
*Presentation · P1 · P1 ref. [13]*

**What the paper says.** “In Proc. of 4th IJCAI, pages pp.327-381. August, 1975.”

**What the check found.** The IJCAI 1975 proceedings list “LINGOL – A Progress Report” at pp. 422–427.

**Why it matters.** Wrong locator.

**Suggested erratum.** pp. 422–427

**Confidence.** High.

### F16

![Minor error](badges/M.svg) **“Tomita and Carbonell (1986)” is cited but missing from the reference list**  
*Presentation · P2 · P2 §6.3*

**What the paper says.** Semantic grammars generated from domain semantics plus a syntactic grammar are “discussed further in Tomita and Carbonell (1986)”.

**What the check found.** The list holds only Carbonell &amp; Tomita 1986, a different work. The COLING-86 paper by Tomita &amp; Carbonell matches the attributed content: syntactic and semantic knowledge bases precompiled into one.

**Why it matters.** An unresolvable citation as printed.

**Suggested erratum.** Add Tomita, M. and Carbonell, J.G. 1986, “Another Stride Towards Knowledge-Based Machine Translation”, COLING-86, pp. 633–638

**Confidence.** High that it is missing. Likely identity of the intended work.

### F17

![Minor error](badges/M.svg) **In-text “Tomita 1986” is ambiguous; the list has 1986a and 1986b**  
*Presentation · P2 · P2 §3.2; §8*

**What the paper says.** “the author (Tomita 1986) suggested…”, and “…speech input (Tomita 1986)”.

**What the check found.** The context fixes which is meant: disambiguation by asking, and word-lattice parsing.

**Why it matters.** Minor.

**Suggested erratum.** §3.2 → 1986a; §8 → 1986b

**Confidence.** High.

### F18

![Correct, with note](badges/N.svg) **Carbonell & Tomita “1986” appeared in 1987**  
*Presentation · P2 · P2 reference list*

**What the paper says.** “Carbonell, J.G. and Tomita, M. 1986 Knowledge-Based Machine Translation, the CMU Approach.”

**What the check found.** The book’s table of contents lists the chapter at p. 68, in a 1987 Cambridge University Press volume of revised TMI-1985 papers. “1986” may reflect an in-press date.

**Why it matters.** Locator only.

**Suggested erratum.** 1987, in Nirenburg (ed.), pp. 68–89

**Confidence.** High.

### F19

![Minor error](badges/M.svg) **LFG chapter listed as “Bresnan, J. and Kaplan, R.”**  
*Presentation · P2 · P2 reference list*

**What the paper says.** “Bresnan, J. and Kaplan, R. 1982 Lexical-Functional Grammar…”

**What the check found.** The chapter is by Ronald M. Kaplan and Joan Bresnan, in Bresnan (ed.), pp. 173–281.

**Why it matters.** Author order.

**Suggested erratum.** Kaplan, R.M. and Bresnan, J. (1982)

**Confidence.** High.

### F20

![Unverifiable](badges/U.svg) **“…as Earley admitted in his thesis” that general algorithms’ constant factors are too large for compilers**  
*Supporting · P1 · P1 §1*

**What the paper says.** General algorithms are not used in compilers “because their constant factors are too large… as Earley admitted in his thesis [8].”

**What the check found.** The thesis was not accessible. The 1970 CACM paper says restricted algorithms “tend to be much more efficient”, which is related but not the same statement.

**Why it matters.** Unverified attribution.

**Suggested erratum.** Give the page reference

**Confidence.** n/a

### F21

![Unverifiable](badges/U.svg) **Performance of the Symbolics parser (1–3 s CPU, 800 rules) and the commercial parser**  
*Supporting · P2 · P2 §8*

**What the paper says.** “The parser takes about 1–3 seconds CPU time per sentence on a Symbolics 3600 with about 800 grammar rules; its response time… less than a second.”

**What the check found.** No data or method is given.

**Why it matters.** Cannot be checked.

**Suggested erratum.** Report the data

**Confidence.** n/a


## Worked example 1: "I saw a man in the park with a telescope"

| # | Printed frame | What the paper says, and what the check found | Verdict |
|---|---|---|---|
| 1 | <img src="img/P01.png" width="420"> | <i>Paper: “the stack contains only one vertex labeled 0… the next action ‘shift 4’ is determined.”</i><br>Row 0, column *n = sh4. | ![Correct](badges/C.svg) |
| 2 | <img src="img/P02.png" width="420"> | <i>Paper: a leaf node [*n ‘I’] is created and a pointer pushed; “reduce 3” is next.</i><br>Leaf 0 is pushed into state 4. Row 4 on *v gives re3. | ![Correct](badges/C.svg) |
| 3 | <img src="img/P03.png" width="420"> | <i>Paper: pops vertex 4 and pointer 0, creates NP node 1, pushes it; “shift 7”.</i><br>NP(0) = node 1. goto(0, NP) = 2. Row 2 on *v gives sh7. | ![Correct](badges/C.svg) |
| 4 | <img src="img/P04.png" width="420"> | <i>Paper: “After executing ‘shift 7’…”</i><br>Leaf 2 [*v ‘saw’] into state 7. Row 7 on *det gives sh3. | ![Correct](badges/C.svg) |
| 5 | <img src="img/P05.png" width="420"> | <i>Paper: “After executing ‘shift 3’…”</i><br>Leaf 3 [*det ‘a’] into state 3. Row 3 on *n gives sh10. | ![Correct](badges/C.svg) |
| 6 | <img src="img/P06.png" width="420"> | <i>Paper: “After executing ‘shift 10’…”; next is “reduce 4”.</i><br>Leaf 4 [*n ‘man’] into state 10. Row 10 on *prep gives re4. | ![Correct](badges/C.svg) |
| 7 | <img src="img/P07.png" width="420"> | <i>Paper: pops 3 and 4, creates NP node 5; “we encounter a multiple entry, ‘reduce 7’ and ‘shift 6’”.</i><br>NP(3 4) = 5. goto(7, NP) = 12. Row 12 on *prep gives re7 and sh6, the conflict. | ![Correct](badges/C.svg) |
| 8 | <img src="img/P08.png" width="420"> | <i>Paper: after re7, vertex 12 stays “active”; two active vertices, 12 and 8; “reduce 1” goes with 8.</i><br>VP(2 5) = 6. goto(2, VP) = 8. Vertex 12 keeps its pending sh6. Row 8 on *prep gives re1. | ![Correct](badges/C.svg) |
| 9 | <img src="img/P09.png" width="420"> | <i>Paper: “reduce 1” on vertex 8; then “shift 6”.</i><br>S(1 6) = 7. goto(0, S) = 1. Row 1 on *prep gives sh6. | ![Correct](badges/C.svg) |
| 10 | <img src="img/P10.png" width="420"> | <i>Paper: “two ‘shift 6’s… creates only one new leaf node… combines vertices”.</i><br>One leaf, 8 [*prep ‘in’], and a single state-6 vertex with two predecessors (12 and 1). Row 6 on *det gives sh3. | ![Correct](badges/C.svg) |
| 11 | <img src="img/P11.png" width="420"> | <i>Paper: the next 20 frames are given without commentary (“After about 20 steps”). 20 frames are printed.</i><br>Leaf 9 [*det ‘the’] into state 3, then sh10. | ![Correct](badges/C.svg) |
| 12 | <img src="img/P12.png" width="420"> | Leaf 10 [*n ‘park’] into state 10. The lookahead is *prep, so re4. | ![Correct](badges/C.svg) |
| 13 | <img src="img/P13.png" width="420"> | NP(9 10) = 11. goto(6, NP) = 11. Row 11 on *prep gives re6 and sh6. | ![Correct](badges/C.svg) |
| 14 | <img src="img/P14.png" width="420"> | One node, PP(8 11) = 12, sits on two paths (sub-tree sharing). Via 12 it goes to state 9 [re5]; via 1 to state 5 [re2]. | ![Correct](badges/C.svg) |
| 15 | <img src="img/P15.png" width="420"> | NP(5 12) = 13, from vertex 7 into state 12 [sh6, re7]. | ![Correct](badges/C.svg) |
| 16 | <img src="img/P16.png" width="420"> | VP(2 13) = 14 into state 8 [re1]. | ![Correct](badges/C.svg) |
| 17 | <img src="img/P17.png" width="420"> | S(1 14) = 15 into state 1 [sh6]. | ![Correct](badges/C.svg) |
| 18 | <img src="img/P18.png" width="420"> | S(7 12) has the same end vertices as node 15, so it is packed into 15 with no new node. Vertex 5 is retired. This is local ambiguity packing, shown correctly. | ![Correct](badges/C.svg) |
| 19 | <img src="img/P19.png" width="420"> | One leaf, 16 [*prep ‘with’], and one state-6 vertex with three predecessors (11, 12 and 1). | ![Correct](badges/C.svg) |
| 20 | <img src="img/P20.png" width="420"> | Leaf 17 [*det ‘a’] into state 3 [sh10]. | ![Correct](badges/C.svg) |
| 21 | <img src="img/P21.png" width="420"> | Leaf 18 [*n ‘telescope’] into state 10. The lookahead is $, so re4. The listing abbreviates the word as ‘scope’. | ![Correct](badges/C.svg) |
| 22 | <img src="img/P22.png" width="420"> | NP(17 18) = 19. goto(6, NP) = 11 [re6]. | ![Correct](badges/C.svg) |
| 23 | <img src="img/P23.png" width="420"> | One node, PP(16 19) = 20, on three paths. Via 11 and 12 it reaches one state-9 vertex [re5]; via 1, state 5 [re2]. | ![Correct](badges/C.svg) |
| 24 | <img src="img/P24.png" width="420"> | The first re5 path gives NP(11 20) = 21, from the state-6 vertex after <i>in</i> into the existing state-11 vertex. re6 then runs on the new edge only. The second re5 path is still pending. | ![Correct](badges/C.svg) |
| 25 | <img src="img/P25.png" width="420"> | The second re5 path gives NP(13 20) = 22, from 7 into state 12 [re7]. | ![Correct](badges/C.svg) |
| 26 | <img src="img/P26.png" width="420"> | PP(8 21) = 23 on two paths: via 12 to state 9 [re5]; via 1 to state 5, which now has two incoming edges [re2]. | ![Correct](badges/C.svg) |
| 27 | <img src="img/P27.png" width="420"> | re5 on PP 23 gives NP(5 23) on the same edge (7 to 12) as node 22, so it is packed into 22. The frame correctly shows no new node. The final listing drops this alternative (F01). | ![Correct](badges/C.svg) |
| 28 | <img src="img/P28.png" width="420"> | VP(2 22) = 24 into state 8 [re1]. | ![Correct](badges/C.svg) |
| 29 | <img src="img/P29.png" width="420"> | S(1 24) = 25, with goto(0, S) = 1 [acc]. The state label prints as “8”, copied from frame 28. State 8 has no accept on $. | ![Minor error](badges/M.svg)<br>[F09](#f09) |
| 30 | <img src="img/P30.png" width="420"> | re2 runs from state 5 along two paths, S(15 20) and S(7 23). Both pack into 25, giving <code>0 —25— 1 [acc]</code>. The frame is correct; the listing below is not. | ![Correct](badges/C.svg) |
| Listing | <img src="img/PFOREST2.png" width="420"> | <i>Paper: “The final parse forest is…” (26 nodes).</i><br>24 of 26 entries match the reference. Node 22 is missing (5 23), and node 25 shows (15 22) where it should show (15 20). As printed, it encodes 2 of the 5 parses. | ![Does not follow](badges/D.svg)<br>[F01](#f01) |

## Worked example 2: "That information is important is doubtful"

| # | Printed frame | What the paper says, and what the check found | Verdict |
|---|---|---|---|
| 1 | <img src="img/T01.png" width="420"> | <i>Paper: “that, which can be categorized as *that, *det or *n… all of these categories are legal… ‘shift 3’, ‘shift 4’, and ‘shift 5’.”</i><br>Row 0: *that gives sh3, *n sh4, *det sh5. | ![Correct](badges/C.svg) |
| 2 | <img src="img/T02.png" width="420"> | <i>Paper: three leaf nodes; that-as-noun is discarded at the next word.</i><br>Leaves 0, 1 and 2. On *n (<i>information</i>): state 3 gives sh4, state 4 gives error, state 5 gives sh9. | ![Correct](badges/C.svg) |
| 3 | <img src="img/T03.png" width="420"> | <i>Paper: “only one leaf node has been created… both shift actions regarded the word as… noun”.</i><br>Leaf 3 is shared. State 4 on *be gives re3; state 9 on *be gives re2. | ![Correct](badges/C.svg) |
| 4 | <img src="img/T04.png" width="420"> | <i>Paper: “reduce 3 is arbitrarily chosen”.</i><br>NP(3) = 4 from vertex 3. goto(3, NP) = 2 [sh6]. | ![Correct](badges/C.svg) |
| 5 | <img src="img/T05.png" width="420"> | <i>Paper: “After executing ‘reduce 2’…”</i><br>NP(2 3) = 5 from vertex 0. goto(0, NP) = 2, merged with the existing state-2 vertex, which now has two predecessors. | ![Correct](badges/C.svg) |
| 6 | <img src="img/T06.png" width="420"> | Leaf 6 [*be ‘is’] into state 6 [sh10]. | ![Correct](badges/C.svg) |
| 7 | <img src="img/T07.png" width="420"> | Leaf 7 [*adj ‘important’] into state 10. Row 10 on *be gives re5. | ![Correct](badges/C.svg) |
| 8 | <img src="img/T08.png" width="420"> | VP(6 7) = 8. goto(2, VP) = 7 [re1]. | ![Correct](badges/C.svg) |
| 9 | <img src="img/T09.png" width="420"> | <i>Paper: “there are two ways to execute ‘reduce 1’”.</i><br>S(4 8) = 9 from vertex 3 into state 8 [re4]. S(5 8) = 10 from vertex 0 into state 1, where *be gives error. The stack is right; the listing omits node 10. | ![Minor error](badges/M.svg)<br>[F11](#f11) |
| 10 | <img src="img/T10.png" width="420"> | <i>Paper: “An error action is finally found for the possibility, that as a determiner.”</i><br>NP(0 9) = 11 into state 2 [sh6]. The determiner reading dies, as stated. | ![Correct](badges/C.svg) |
| 11 | <img src="img/T11.png" width="420"> | <i>Paper: accepts, returns 15; “The forest consists of only one tree”.</i><br>Leaves 12 and 13, then VP(12 13) = 14 and S(11 14) = 15 [acc]. Exactly one tree is reachable from 15. | ![Correct](badges/C.svg) |

## Worked example 3: "I * a *" (unknown words)

| # | Printed frame | What the paper says, and what the check found | Verdict |
|---|---|---|---|
| 1 | <img src="img/U01.png" width="420"> | <i>Paper: “At the very beginning…” shift 4.</i><br>Row 0 on *n gives sh4. | ![Correct](badges/C.svg) |
| 2 | <img src="img/U02.png" width="420"> | <i>Paper: “On row 4… only one kind of action, ‘reduce 3’.”</i><br>Row 4 has re3 on *v and *prep, and nothing on *det or *n. Of the unknown word’s four categories, only re3 applies. | ![Correct](badges/C.svg) |
| 3 | <img src="img/U03.png" width="420"> | <i>Paper: “On row 2… two kinds of actions, ‘shift 6’ and ‘shift 7’… a preposition or a verb.”</i><br>Row 2: *v gives sh7, *prep gives sh6. | ![Correct](badges/C.svg) |
| 4 | <img src="img/U04.png" width="420"> | Leaves 2 [*prep ‘*’] and 3 [*v ‘*’], in states 6 and 7. Both give sh3 on *det. | ![Correct](badges/C.svg) |
| 5 | <img src="img/U05.png" width="420"> | <i>Paper: “After executing ‘shift 3’ twice…”</i><br>One leaf, 4 [*det ‘a’], and one state-3 vertex with two predecessors [sh10]. | ![Correct](badges/C.svg) |
| 6 | <img src="img/U06.png" width="420"> | <i>Paper: “only one entry on row 3… we can uniquely determine… a noun.”</i><br>Row 3 has only *n, giving sh10. Leaf 5 [*n ‘*’] [re4]. | ![Correct](badges/C.svg) |
| 7 | <img src="img/U07.png" width="420"> | NP(4 5) = 6 is shared: goto(6, NP) = 11 [re6] and goto(7, NP) = 12 [re7]. | ![Correct](badges/C.svg) |
| 8 | <img src="img/U08.png" width="420"> | <i>Paper: “After executing both ‘reduce 6’ and ‘reduce 7’…”</i><br>PP(2 6) = 7 into state 9 [re5]. VP(3 6) = 8 into state 8 [re1]. | ![Correct](badges/C.svg) |
| 9 | <img src="img/U09.png" width="420"> | <i>Paper: “The possibility of the first unknown word being a preposition has now disappeared… returns ‘10’.”</i><br>NP(1 7) = 9 into state 2, where $ gives error. S(1 8) = 10 into state 1 [acc]. One parse. | ![Correct](badges/C.svg) |

## Figures and tables

| # | Printed frame | What the paper says, and what the check found | Verdict |
|---|---|---|---|
| 2.2 | <img src="img/TABLE22.png" width="420"> | <i>Paper: “LR parsing table with multiple entries” for the grammar of Fig. 2.1 (P1 Fig. 2).</i><br>The SLR(1) table generated by code is identical up to state numbering. Multiple entries occur exactly at states 11 and 12 under *prep, as the text says. | ![Correct](badges/C.svg) |
| 2.3 | <img src="img/FIG23.png" width="420"> | <i>Paper: “Stack list: after shifting with”. The sentence is 14-way ambiguous, so 14 stacks.</i><br>The reference simulation gives 14 stacks; 12 match exactly. Rows 13–14 print state 11 after “7 NP” where the table gives 12. | ![Minor error](badges/M.svg)<br>[F07](#f07) |
| 2.4 | <img src="img/FIG24.png" width="420"> | <i>Paper: “A tree-structured stack”.</i><br>14 bottoms and a single top state 6. Every root-to-leaf path is one of the 14 reference stacks. The paper never states the exact merging rule for internal vertices; the drawing is consistent with merging on common suffixes. | ![Correct](badges/C.svg) |
| 2.5 | <img src="img/FIG25.png" width="420"> | <i>Paper: “A graph-structured stack”, with one 5-way and two 2-way local ambiguities.</i><br>The ambiguity counts are correct for an unpacked stack. One state label, one edge label and two connections disagree with the table. | ![Minor error](badges/M.svg)<br>[F08](#f08) |
| 3.1–3.2 | <img src="img/FIG31.png" width="420"> | <i>Paper: unpacked and packed shared forests for the example sentence.</i><br>5 S roots, and 3 packed nodes with 3, 2 and 2 subnodes, all match the reference. The leaves read “apt”, not “park”. | ![Minor error](badges/M.svg)<br>[F10](#f10) |
| 5.1–5.2 | <img src="img/FIG51_52.png" width="420"> | <i>Paper: parsing time grows with length; Tomita is “about 5 to 10 times faster” than Earley.</i><br>Time rises with length, which contradicts §8 (F04). Most ratios plotted fall between about 5.5 and 12, with outliers at 15 and 25 for 1–2-word sentences, so “5 to 10” is a fair summary with a slightly high upper tail. | ![Correct, with note](badges/N.svg)<br>[F04](#f04) |
| 5.3–5.4 | <img src="img/FIG53_54.png" width="420"> | <i>Paper: the ratio rises with grammar size; forest size is “almost O(log n)”.</i><br>Fig. 5.3 is correct and shows four grammar sizes, which matches P1’s “four sample English grammars”. Fig. 5.4 curves upward on a log axis, so growth is faster than O(log n). | ![Overstated](badges/O.svg)<br>[F05](#f05) |
| 5.5 | <img src="img/FIG55.png" width="420"> | <i>Paper: “Parsing time and ambiguity”.</i><br>The y-axis is stack size (vertices), not time. | ![Does not follow](badges/D.svg)<br>[F03](#f03) |

## Claims inventory

### Paper 1 (1985)

| Where | Claim | Verdict | Basis |
|---|---|---|---|
| Abstract; §1 | Handles arbitrary non-cyclic CFGs (context-free grammars), including ambiguous ones | ![Correct](badges/C.svg) | Consistent with the algorithm, and with §6.1’s own limits |
| Abstract; §6.1 | More efficient than any existing algorithm, including CYK and Earley | ![Overstated](badges/O.svg) | F06 |
| §2, Figs. 1–2 | Table has two multiple entries, at states 11 and 12 under *prep | ![Correct](badges/C.svg) | Regenerated table |
| §3.1 | The sentence produces 14 stacks; some look identical but differ internally | ![Correct](badges/C.svg) | Simulation: stacks 6, 7 and 12 are identical sequences |
| §3.3 | With a graph-structured stack, no part of the input is parsed twice the same way | ![Correct](badges/C.svg) | Argument sound; the reference run never repeats a reduction on the same path |
| §4.2, Fig. 5 | One 5-way and two 2-way local ambiguities | ![Correct, with note](badges/N.svg) | F13 (counting basis); figure labels F08 |
| §5, Figs. 8–19 | Trace of the example sentence | ![Correct](badges/C.svg) | Frames correct except F09; final listing F01 |
| §6 | Valiant: O(n<sup>2.81</sup>) by reduction to Boolean matrix multiplication | ![Correct](badges/C.svg) | Valiant 1975; Fischer &amp; Meyer 1971 |
| §6 | Graham et al. showed CYK “almost” identical to Earley | ![Correct](badges/C.svg) | Graham, Harrison &amp; Ruzzo 1980 abstract |
| §6.1 | Cannot handle cyclic or infinitely ambiguous grammars; never terminates on them | ![Correct](badges/C.svg) | Follows from the reduce loop on S → S |
| §6.1, note 4 | Infinitely ambiguous and cyclic grammars are equivalent | ![Correct, with note](badges/N.svg) | True for reduced grammars (no useless symbols). The paper does not say so. |
| §6.2 | O(n<sup>5</sup>) forest space for the Fig. 20 grammar | ![Unverifiable](badges/U.svg) | Asserted without derivation; see Phase 2 leads |
| §6.3, Figs. 23–28 | Earley’s representation over-represents: 4 trees encoded for “xxx” (2 correct) | ![Correct](badges/C.svg) | Counted: 4 encoded, 2 correct |
| §6.3 | For “xxxx”: 36 trees encoded, 31 wrong, 5 correct | ![Correct](badges/C.svg) | Counted: 36 and 5 |
| §6.3, Fig. 29 | The two wrong trees for “xxx” | ![Correct](badges/C.svg) | Their yields have 4 and 2 leaves, which is impossible for a 3-word input, as the defect predicts |
| §7 | 5–10× faster than Earley (thesis) | ![Correct, with note](badges/N.svg) | Supported by P2 Fig. 5.2, with a slightly high upper tail |
| §1 | Earley admitted constant factors are too large for compilers | ![Unverifiable](badges/U.svg) | F20 |

### Paper 2 (1987)

| Where | Claim | Verdict | Basis |
|---|---|---|---|
| Abstract; §1 | Handles arbitrary CFGs | ![Overstated](badges/O.svg) | F02 (contradicts P1) |
| Abstract; §5 | 5–10× faster than Earley | ![Correct, with note](badges/N.svg) | Fig. 5.2: mostly 5.5–12 |
| §2 | Meaning of the conflict: reduce if the PP does not modify the NP, shift if it does | ![Correct](badges/C.svg) | Matches the table and grammar |
| §2.1 | The sixth stack is “I saw a man on the bed” as S plus “the apartment” as NP; stacks 6 and 7 are identical because that S forms two ways | ![Correct](badges/C.svg) | Simulation |
| §2.3 | The graph-structured stack is like a chart; the algorithm can be read as LR-guided chart parsing | ![Correct](badges/C.svg) | Interpretive, and consistent |
| §3 | Ambiguity may grow exponentially (Church &amp; Patil) | ![Correct](badges/C.svg) | Catalan growth, Church &amp; Patil 1982 |
| §3 | Earley (1970) already adopted sharing and packing, implicitly or explicitly | ![Correct, with note](badges/N.svg) | Earley 1970 says the parser stores parse trees in n<sup>3</sup> space, implying sharing. Packing is not named. Compare P1 §6.3. |
| §3.2 | Fig. 3.2 has three packed nodes (3, 2, 2 subnodes) | ![Correct](badges/C.svg) | Reference forest |
| §4.2–4.3 | Multi-part-of-speech and unknown words need no special mechanism | ![Correct](badges/C.svg) | Both traces verified |
| §5 | 220 rules, 40 sentences; ratio rises with grammar size | ![Correct](badges/C.svg) | Fig. 5.3 shows four grammar sizes |
| §5 | Forest size “almost O(log n)” in the number of parses | ![Overstated](badges/O.svg) | F05 |
| §5 | A million-parse sentence parses in reasonable time | ![Does not follow](badges/D.svg) | F03 |
| §6.2 | Unpacking will rarely be needed for PP attachment and conjunction | ![Correct, with note](badges/N.svg) | Labelled by the author as an expectation; no data given |
| §6.3, Figs. 6.1–6.2 | Compiled Lisp implements the LFG-like rule | ![Correct](badges/C.svg) | Each of the 7 equations maps to one operation; *OR* becomes APPEND of two branches |
| §7, Fig. 7.1 | On-line parsing, and “unparsing” by storing stack and forest pointers | ![Correct](badges/C.svg) | Consistent with the left-to-right design |
| §8 | Speed largely unaffected by length or grammar size, “as discussed in section 5” | ![Contradicted](badges/X.svg) | F04 |
| §8 | 1–3 s CPU on a Symbolics 3600 with about 800 rules | ![Unverifiable](badges/U.svg) | F21 |

## Paper 2 extends Paper 1; it contradicts it once

| Topic | Paper 1 (1985) | Paper 2 (1987) | Relationship |
|---|---|---|---|
| **Grammar class** | “arbitrary non-cyclic context-free grammars”; never terminates on cyclic ones | “arbitrary context-free grammars” | <b>Contradiction</b> (F02) |
| **Efficiency claim** | More efficient than any existing algorithm | 5–10× faster than Earley, measured | Narrowed. P2 is the defensible version. |
| **Earley’s forest** | Defective; cannot be used for natural-language all-path parsing (whole §6.3) | Section removed; Earley (1970) credited with having adopted sharing and packing | Withdrawn without explanation. Not a strict contradiction, since a representation can share and still be defective, but a reader of both is left without the author’s current view. |
| **Novelty of the representation** | No existing system adopted both techniques at once | Claim dropped | Withdrawn without explanation |
| **Ambiguity growth** | “grows exponentially” | “may grow exponentially” (Church &amp; Patil) | Clarified, with a source |
| **Experiments** | 4 grammars, about 50 sentences (thesis) | 220 rules, 40 sentences; 4 grammar sizes in Fig. 5.3 | Consistent; P2 reports a subset |
| **Worked example and figures** | Figs. 1–19 | Figs. 2.1–3.2 and §4.1, reprinted | Identical. Errors F01, F07, F08, F09 and F10 carried over uncorrected. |
| **New in P2** | — | Multi-part-of-speech and unknown-word traces; augmentation; LFG compiler; on-line parsing; empirical section | Extension. Traces verified; empirical claims F03–F05. |
| **Polynomial time** | Asserted | Asserted | Consistent; neither proves it (Phase 2) |

## Cited references

"Not checked" means the entry was not compared with a public record in this pass, not that it is wrong. Sources are listed in [REFERENCES.md](../../../REFERENCES.md).

### Paper 1 reference list

| Ref | Cited for | Record | Attribution | Verdict |
|---|---|---|---|---|
| [1] Aho &amp; Ullman 1972 | Parsing algorithm classes; “item” | Not checked | Not checked | ![Not checked](badges/K.svg) |
| [2] Aho &amp; Johnson 1974 | LR parsing | <i>Computing Surveys</i> 6(2):99–124 confirmed | LR parsing exposition, as cited | ![Correct](badges/C.svg) |
| [3] Aho &amp; Ullman 1977 | LR table construction, ch. 6 | Not checked | Not checked | ![Not checked](badges/K.svg) |
| [4] Bouckaert, Pirotte &amp; Snelling 1975 | Earley extended with LL/LR-style tests | <i>Inf. Sci.</i> 8(1):1–26 confirmed. Title varies between indexes (“…grammars” or “…parsers”), unresolved. | Consistent with the authors’ 1973 summary of LR(k)/LL(t) look-ahead tests | ![Correct](badges/C.svg) |
| [5] Cocke &amp; Schwartz 1970 | Nodal span | Not checked | Not checked | ![Not checked](badges/K.svg) |
| [6] DeRemer 1969 | LR table construction | Not checked | Not checked | ![Not checked](badges/K.svg) |
| [7] DeRemer 1971 | SLR | Not checked | Not checked | ![Not checked](badges/K.svg) |
| [8] Earley 1968 (thesis) | Constant factors; O(n<sup>3</sup>) forest | Exists (cited in Graham et al. 1980) | Constant-factor admission not verified (F20). n<sup>3</sup> forest consistent with Earley 1970. | ![Unverifiable](badges/U.svg) |
| [9] Earley 1970 | O(n<sup>3</sup>) general algorithm | Volume and issue wrong (F14) | Correct | ![Minor error](badges/M.svg) |
| [10] Fischer &amp; Meyer 1971 | Boolean matrix multiplication and transitive closure | SWAT 1971, pp. 129–131 confirmed | Correct | ![Correct](badges/C.svg) |
| [11] Graham &amp; Harrison 1976 | General CF parsing | <i>Advances in Computers</i> 14, pp. 77–185 confirmed | Correct | ![Correct](badges/C.svg) |
| [12] Graham, Harrison &amp; Ruzzo 1980 | CYK “almost” identical to Earley | TOPLAS 2(3):415–462 confirmed | Matches the abstract’s wording | ![Correct](badges/C.svg) |
| [13] Pratt 1975 | LINGOL resembles Earley | Pages wrong (F15) | Not checked | ![Minor error](badges/M.svg) |
| [14] Sheil 1976 | Well-formed substring tables | Not checked | Not checked | ![Not checked](badges/K.svg) |
| [15] Tomita 1984 (COLING) | Primitive version | Not checked | Not checked | ![Not checked](badges/K.svg) |
| [16] Tomita 1984 (TR) | Graph-structured stack | Not checked | Not checked | ![Not checked](badges/K.svg) |
| [17] Tomita 1985 (thesis) | Extensions | May 1985 confirmed (CMU record) | The record’s abstract matches (Earley defect, shared packed forest) | ![Correct](badges/C.svg) |
| [18] Valiant 1975 | O(n<sup>2.81</sup>) | <i>JCSS</i> 10(2):308–315 confirmed | Correct | ![Correct](badges/C.svg) |
| [19] Younger 1967 | CYK | Title, journal and year confirmed | Correct | ![Correct](badges/C.svg) |

### Paper 2 reference list

| Ref | Cited for | Record | Attribution | Verdict |
|---|---|---|---|---|
| Aho &amp; Johnson 1974 | LR parsing | Confirmed | As cited | ![Correct](badges/C.svg) |
| Aho &amp; Ullman 1972, 1977 | LR theory; ch. 6 | Not checked | Not checked | ![Not checked](badges/K.svg) |
| Bresnan &amp; Kaplan 1982 | LFG | Author order wrong (F19); pp. 173–281 confirmed | Correct | ![Minor error](badges/M.svg) |
| Carbonell &amp; Tomita 1986 | CMU machine translation project | Year is 1987 (F18) | Correct | ![Correct, with note](badges/N.svg) |
| Church &amp; Patil 1982 | Exponential ambiguity | MIT/LCS/TM-216, April 1982 confirmed | Catalan-number ambiguity, as cited | ![Correct](badges/C.svg) |
| DeRemer 1969, 1971 | LR tables | Not checked | Not checked | ![Not checked](badges/K.svg) |
| Earley 1970 | Algorithm; sharing and packing | Volume and issue wrong (F14) | Sharing implied (n<sup>3</sup> tree storage); packing not named | ![Minor error](badges/M.svg) |
| Hayes et al. 1986 | Speech parsing project | COLING-86 confirmed | Correct | ![Correct](badges/C.svg) |
| Kay 1984 | Functional grammar | COLING-84, pp. 75–78 confirmed | Correct | ![Correct](badges/C.svg) |
| Pereira 1985 | Structure sharing for dags | ACL-85, pp. 137–144 confirmed | Structure-sharing representation for unification grammars, as cited | ![Correct](badges/C.svg) |
| Shieber 1983 | Multiply defined LR entries in natural language | ACL-83, pp. 113–118 confirmed | Shift-reduce disambiguation of conflicts, consistent | ![Correct](badges/C.svg) |
| Shieber 1984 | PATR-II | COLING-84, pp. 362–366 confirmed | Correct | ![Correct](badges/C.svg) |
| Shieber 1985 | Functional grammar formalisms | Not checked | Not checked | ![Not checked](badges/K.svg) |
| Tennant et al. 1983 | NLMenu on-line parsing | ACL-83, pp. 151–158 confirmed | Menu-based NL interface, as cited | ![Correct](badges/C.svg) |
| Tomita 1984, 1985 | Earlier work | Not checked | Not checked | ![Not checked](badges/K.svg) |
| Tomita 1986a, 1986b | Disambiguation; speech | Not checked | In-text citations ambiguous (F17) | ![Minor error](badges/M.svg) |
| Winograd 1983; Woods 1970 | Active chart; ATN | Not checked | Not checked | ![Not checked](badges/K.svg) |
| (missing) Tomita &amp; Carbonell 1986 | Semantic grammar generation | Not in list (F16) | COLING-86, pp. 633–638 matches the content | ![Minor error](badges/M.svg) |

## Phase 2 leads (not yet verified)

- P1 §6.1 says the algorithm handles ε-grammars. Later GLR work (Nozohoor-Farshi; Scott & Johnstone's right-nulled GLR) reports that the original formulation mishandles some grammars with ε-rules and hidden left recursion.
- Both papers assert polynomial time without proof. Complexity analyses of Tomita's algorithm (Johnson; Kipps 1988) bear on P1's O(n⁵) remark for its Fig. 20.
- Later shared packed forest constructions on Earley recognisers (e.g., Scott 2008) bear on how general P1 §6.3's critique is.

