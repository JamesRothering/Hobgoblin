# Conversation: PaperChecker on the Tomita papers

A transcript of the conversation between James Rothering and Claude, 9 December 2026, from the first prompt to the results discussion. The opening prompt and scope instructions are also in [initial-prompt.md](initial-prompt.md). Tool calls and intermediate work are left out; messages are as sent.

---

## James

> PaperChecker: Can you create an application that has Claude in it? How does that work? Do the users have to have Claude subscription to use it? … *(full text in [initial-prompt.md](initial-prompt.md))*

## Claude

**Can an app have Claude in it?** Yes. There are two ways to do it, and they differ mainly in who pays.

- **Your own app calling the Claude API (Application Programming Interface).** Your backend sends the paper to Claude using your API key, and you're billed per token. Your users never need a Claude subscription. They pay you however you decide. This is the right route for a product: it handles batch jobs, you control the model choice and prompts, and you can run code checks alongside Claude.
- **An artifact inside Claude that calls Claude.** This is quick to prototype, but each user needs their own Claude account and the usage counts against it. It's fine for a demo, not for a product.

Either way, the design point that matters most matches your formal-methods bent. **Claude's judgment should be backed by checks it can actually run, wherever a claim allows it.** A worked example in a paper is really a program trace, so the right check is to re-run it and compare, not to have a model eyeball it. I did that on a small scale for your two papers, below.

**First pass on the two Tomita papers (a proof of concept, not the full report)**

**Do they contradict each other?** Mostly no. The 1987 journal paper is a revised and expanded version of the 1985 conference paper. It adds the multi-part-of-speech example, the unknown-word example, empirical results, augmentation and on-line parsing. But there are four places where it quietly changes the claims:

| # | Paper 1 (1985) | Paper 2 (1987) | Classification |
|---|---|---|---|
| 1 | Handles "arbitrary **non-cyclic**" CFGs (context-free grammars). Section 6.1 says it **never terminates** on cyclic grammars. | Handles "arbitrary context-free grammars". "Non-cyclic" is dropped. | **Contradiction (overclaim)**. Paper 2 contradicts Paper 1's stated limitation. |
| 2 | A whole section argues Earley's forest representation is defective and unusable for natural language. | That section is gone, and Paper 2 credits Earley's algorithm with already using sharing and packing. | Retraction by omission |
| 3 | "No existing system has explicitly adopted both techniques at the same time." | Claim dropped | Softened |
| 4 | "More efficient than any existing algorithm" | Limited to 5–10× faster than Earley, measured | Narrowed (a clarification) |

**Are the worked-example steps correct?** I checked these:

- **The parsing table is correct.** I rebuilt the SLR(1) (Simple LR, lookahead 1) table from the grammar in code. It matches the paper's table once states are renumbered, including exactly two conflicts, both on `*prep`.
- **The ambiguity counts are correct.** The PP-attachment example sentence ("I saw a man on the bed in the apartment with a telescope") has 14 parses, and "I saw a man in the park with a telescope" has 5. I confirmed both by brute-force counting.
- **The Earley-defect numbers in Paper 1 are correct.** For "xxx" the representation encodes 4 trees, of which 2 are correct. For "xxxx" it encodes 36 trees: 5 correct and 31 wrong.
- **The two new traces in Paper 2 are correct.** In "That information is important is doubtful" and "I \* a \*", every action, every goto and every error that kills a path follows from the table.

**Errors I found:**

1. **The final parse forest listing doesn't follow from its own trace.** It's in both papers (Fig. 19 in Paper 1, p. 38 in Paper 2):
   - Node 22 is listed as `[NP (13 20)]`. The trace performs `re5` on PP 23 in state 9, which produces `NP(5 23)` over the same span, and that must be packed into 22. So it should read `[NP (13 20) (5 23)]`.
   - Node 25 is listed as `[S … (15 22) …]`. That would mean S → S NP, and no rule allows it. The trace's last steps show `S(15 20)`.
   - As printed, the listing has only 2 packed nodes and encodes fewer than 5 trees. That contradicts Fig. 3.2 ("three packed nodes"), and Fig. 3.2's drawing does show the packed NP.
2. **Figure and text disagree in Paper 2.** The text describing Figs. 3.1/3.2 says "in the park", but both figures are labelled "the apt". Section 4 introduces the example as "in the apartment", then §4.1 traces "in the park".
3. **Unsupported generalisation (Paper 2, §5).** It says parses fit in "almost O(log n) space", where n is the number of parses. Forest size grows polynomially in sentence length, which is polynomial in log(parses), not O(log). The footnote "in practice; not in theory" admits the gap.
4. **A conclusion that doesn't follow (Paper 2, §8).** It says speed is unaffected by grammar size "as discussed in section 5". Section 5 only shows the Earley/Tomita *ratio* against grammar size, never Tomita's absolute time.
5. **A citation that looks wrong.** Both papers cite Earley 1970 as CACM (Communications of the ACM) **6**(8). I believe it is **13**(2). I haven't verified this yet.

**Leads for check #2 (contradictions with other research).** I haven't verified these with sources yet, but the real run would.

- Paper 1 says the algorithm handles ε-grammars (grammars with empty rules). Later literature found that Tomita's original algorithm fails on hidden left recursion. Nozohoor-Farshi and the RNGLR work (Right-Nulled Generalized LR, Scott & Johnstone) address this.
- Johnson's GLR (Generalized LR) complexity result, roughly n^(longest rule length + 1), would *support* Paper 1's O(n⁵) claim for its Fig. 20.

**Tentative roll-up verdicts:**
- **Paper 1:** *Substantially correct, with an error in the worked example's output.*
- **Paper 2:** The same, plus one overclaim that contradicts Paper 1, one figure/text mismatch and two unsupported claims.

Neither paper gets "totally correct".

**What I need from you to start**

1. **What comes first?** I'd suggest the full report on these two papers, built as the spec and test case for the app, and then the app design. The other order is to design the architecture first.
2. **How fine is a "step"?** Paper 2's trace has about 30 stack snapshots. Checking every one means re-running the algorithm in code and comparing each printed figure against it frame by frame. That's thorough but the most work. The alternative is checking key frames plus the final output.
3. **What verdict scale do you want?** I'd propose: correct / minor (a typo or labelling slip that doesn't change meaning) / does not follow / contradicted / unverifiable. Roll-up rule: any "does not follow" or "contradicted" in a core claim caps the paper's verdict. Do you want to set the severity rules yourself?
4. **What counts as "other research"?** Options are only the papers each one cites, the later literature that cites it, or both. The second needs a literature source; OpenAlex and Semantic Scholar both have free APIs.
5. **What output format?** I'd suggest a web page with cropped figure images next to each step and arrows overlaid, which can be exported to PDF. Do you need a native PDF?

---

## James

> I want the second way, where the user uses his own Claude. So it seems that there are indeed errors in the paper, but they can be amended, right? // 1. Go with the full report. Focus on making the errors and omissions very clear to a reader at the detail level. 2. Be as thorough as possible. I want to offer this to paper writers, and they are going to pay for a thorough check. 3. Let's take a pass at whatever you think is an accurate verdict scale, and expresses the standards for the spectrum of judgements. 4. Defer on this for now, this can go into a later stage, where there is a review of the literature cited first, then secondly a survey of relevant literature , followed by a review of it for contradictions. In the first phase, If a paper makes a reference to an external paper, it needs to be checked that it says what it claims, etc. 5. Sounds good. What is a native pdf, didn't you just suggest a pdf?

## Claude

Quick answers, then I'll start on the full report.

**Can the errors be fixed?** Yes. Nothing I've found so far breaks the algorithm itself: the table, the traces and the complexity arguments hold. The errors are in how results are reported. There's a final forest listing that disagrees with the paper's own trace, figure labels that disagree with the text, one claim that overreaches its evidence, and a capability that's overstated. Each of these could be fixed with an erratum or a revision. The report will say which fix each one needs.

**What I meant by "native PDF":** a PDF can be made two ways. One is a page laid out *as* pages from the start, the way LaTeX or InDesign output is: fixed page breaks, running headers, figures placed on specific pages. The other is a web page saved to PDF through the browser's Print → Save as PDF. The second is still a real PDF, but page breaks fall wherever the browser puts them. I'll build the report as a web page that prints cleanly to PDF. A typeset version is a later polish step, if paying customers want one.

**On the user-pays model:** that's the artifact approach. People open the app inside Claude and it runs on their own Claude plan. I'll keep that in mind for the app design that comes after this report.

Starting now. I'll re-run the algorithm in code, check every trace frame in both papers against the printed figures, inventory every claim, and verify the cited references (phase 1).

*(Claude then built the reference parser, checked all 50 printed frames, the figures, the claims and the citations, and published the report.)*

## Claude

The full report is published. Both papers rate **Level 3 of 5: "substantially correct, errata required."** Neither is totally correct, and nothing found breaks the algorithm itself.

**What holds up.** I wrote my own version of the algorithm and ran it on the papers' parsing tables. The table matches the one rebuilt from the grammar, and every ambiguity count is right. Of the 50 printed trace frames, 48 match exactly. The "Earley defect" numbers (36 trees encoded, 5 correct) check out. Both traces that are new in Paper 2 are correct.

**The errors that matter:**
- **The final parse forest is printed wrong in both papers (F01).** Node 22 is missing a merged alternative, and node 25 has `(15 22)` where it should have `(15 20)`. As printed, the listing encodes 2 of the sentence's 5 parses. The paper's own trace frames show the correct result.
- **Paper 2 overstates what the algorithm handles (F02).** It claims "arbitrary" context-free grammars. Paper 1 limits this to non-cyclic grammars and says the algorithm never terminates on cyclic ones. This is the one direct contradiction between the papers.
- **Paper 2's evidence doesn't support three of its claims:**
  - Fig. 5.5 is captioned "parsing time" but plots stack size, so the "million parses in reasonable time" conclusion has no timing data behind it (F03).
  - §8 says speed isn't affected by sentence length "as discussed in section 5," but Fig. 5.1 shows time rising with length (F04).
  - The "almost O(log n)" forest-size claim doesn't fit its own figure. Re-running the same sentences gives roughly (log n)² growth (F05).
- **Minor errors (F07–F19):** wrong labels in four figures, figures that say "apt" where the text says "park," and citation slips. For example, Earley's paper is Vol. 13 (2), 94–102, not 6(8). Pratt's LINGOL paper is at pages 422–427, not 327–381. Paper 2 also cites a Tomita & Carbonell 1986 paper that isn't in its reference list. It is probably "Another Stride Towards Knowledge-Based Machine Translation," COLING 1986: 633–638.

**Paper 2 versus Paper 1:** Paper 2 is an extension, not a rebuttal. Apart from F02, it drops Paper 1's critique of Earley's representation without saying why. It also reprints Paper 1's figures with their errors uncorrected.

**About the verdict scale:** it has seven verdicts, from Correct to Contradicted, and each comes with the standard of evidence it needs. Each finding also has a scope: core, supporting or presentation. A five-level roll-up rule turns these into the paper's macro verdict, so a paper only gets "totally correct" if nothing in it is worse than a wording note.

**Limits:**
- Some marks rest on blurry scans: the third mark on the stack figure (F08) and the final-state label (F09). The report gives a confidence level for each.
- I checked 23 of the 41 references against public records. The rest are marked "not checked."
- I didn't have a separate reviewer re-check this work. The checks are my own code plus re-reading the sources.
- Phase 2 leads are listed in the report but not verified. They include later reports that Tomita's original algorithm mishandles some grammars with empty rules.

The report works as a web page and prints to PDF from your browser. I can also send the reference implementation and the frame-by-frame logs if paying authors will want to reproduce the checks.

---

## James

> So, I asked for this tool because many moons ago I struggled with this paper and couldn' get past your F01 contradiction. It was a puzzle to me how a highly respected paper and author, and an expert in parsing could have put forth a revolutionary approach to parsing, wherein the very simple, lone worked example as you put it "did not follow". I struggled and finally gave up attempting to implement it. What level would I have needed to be at to fix the errors and build a working parser using this paper?

## Claude

Honestly, the bar to fix F01 was lower than it seems. The bar to build a working parser from the paper alone was higher than it should have been. Those are two different problems, and I suspect the second one is what stopped you.

**Fixing F01 needed one move most readers won't make: deciding the printed example is wrong and your code is right.** Every trace frame before the final listing is correct, which I checked frame by frame. Suppose you'd implemented the algorithm, run the sentence, and compared your output with the listing. You'd have seen a mismatch at nodes 22 and 25. Then there's a decisive check that needs no parsing theory at all: count the trees each version encodes. The sentence has 5 parses, and the paper says so itself. The printed listing encodes 2. Yours would encode 5. That settles it.

The hard part is psychological. When a respected expert's only worked example disagrees with your code, the sensible prior is that your code is wrong. So you go hunting for your bug, and there isn't one. I didn't have that problem: I have no deference to Tomita's reputation, and I can run a check in seconds. That's an advantage of the situation, not of skill.

**Building a working parser from the paper needed more than the paper gives you.** The prose leaves out three details that you can't skip. I know because my own first implementation got the first one wrong:

1. **Sharing a node across paths.** One reduction can pop back along several stack paths to different left vertices. Example: PP(*in* the park) goes back to both the "a man" vertex and the "I saw a man" vertex. The paper's listing implies one PP node shared by both paths, but the text never says to do that. My first version created duplicate PP nodes until I added it.
2. **Reducing again after adding an edge to an existing vertex.** Sometimes a new edge lands on a vertex whose actions have already run. Example: the second NP into state 11 at frame 24. You then have to re-run that vertex's reductions, but only along the new edge. Re-run along all edges and you get duplicate work or duplicate nodes. Skip it and you lose parses. Frame 24 shows this happening but doesn't explain it.
3. **What exactly gets merged.** Two derivations are packed into one node when they have the same label and the same left and right stack vertices. The paper says this informally and never spells out how it interacts with sharing.

As far as I know, the full formal algorithm is in Tomita's 1985 book (*Efficient Parsing for Natural Language*, Kluwer), not in these two papers. Paper 2 points there. If you only had the papers, you were working from an outline.

**So, the level needed:**
- **LR fundamentals.** LR means Left-to-right scan, Rightmost derivation. You'd need to build SLR (Simple LR) tables from item sets by hand: compiler-course material. You almost certainly had this.
- **Graph data structures, and thinking in terms of invariants.** You'd need to treat the GSS (graph-structured stack) as a graph with rules about what must stay true, not as a stack with extra pointers. That's where details 2 and 3 come from.
- **Treating worked examples as test cases that can themselves be wrong.** This is the real skill, and it's exactly what PaperChecker automates.

For scale: the reference implementation is about 150 lines of Python, and it needed two corrections, one for sharing and one for ordering. It's a weekend of work once you know the three rules above, and an indefinite stall if you don't.

One caution if you ever go back to it. Later literature reportedly found that Tomita's original formulation mishandles some grammars with empty (ε) rules. The fixes include Nozohoor-Farshi's work and the RNGLR (Right-Nulled Generalized LR) algorithm of Scott & Johnstone. I haven't verified that yet; it's on the Phase 2 list. For a natural-language grammar like the paper's, it doesn't matter. For general grammars, it would.

Want the reference implementation? It runs all three worked examples and prints a log you can compare frame by frame with the figures.

---

## James

> Commit the code you used for this as a tool that can be build and run by a user, using his own subscription to Claude. The repo is in on github, under jamesrothering/hobgoblin
>
> Commit also the initial prompt I used, the deliverable document you produced as a pdf, and our conversation here about the results.
>
> commit a references page with links to the two papers. Also , create a separate piece of code that carries all this out , without the use of ai.

*(This repository is the result.)*

---

### Notes added at commit time

- The book's chapter "Formal Specification of the Algorithm" is at pp. 47–69 of *Efficient Parsing for Natural Language* (Springer listing, see [../REFERENCES.md](../REFERENCES.md)). The book is dated 1986; the conversation said 1985.
- P1's page range is 756–763 per the IJCAI proceedings; the first published report said 756–764 and has been corrected.
