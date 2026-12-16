# Example: a consistency check of a paper built on worked examples

**What Hobgoblin found.** 19 findings in Masaru Tomita's 1987 paper, the one that introduced GLR parsing. The most serious:
- The paper claims to handle *arbitrary* context-free grammars. The author's own 1985 paper says the algorithm never terminates on cyclic ones (**overstated**, core claim).
- The final parse forest of the main worked example encodes only 2 of its 5 parses (**does not follow**).
- Sec. 8 says speed barely depends on sentence length. The paper's own Fig. 5.1 shows otherwise (**contradicted**).

The rest are figures and traces that disagree with the parsing table, an example sentence that changes between "apartment" and "park", and citation errors. The integrity screen found no generator match.

**Read the report:** [report.pdf](reference/report.pdf) (shown on GitHub) · [report.html](reference/report.html) · [result.json](reference/result.json).

**Repeat it:** `hobgoblin example tomita`.

## The files

| File | What it is | Licence |
|---|---|---|
| [`Tomita-second-J87-1004.pdf`](Tomita-second-J87-1004.pdf) | Masaru Tomita, "An Efficient Augmented-Context-Free Parsing Algorithm", *Computational Linguistics* 13(1–2): 31–46, 1987. https://aclanthology.org/J87-1004/. SHA-256 `2f083cbd1499b30fb9ec495e8e832e7f723d5fafaef22965a646bfc23da5ca82` | CC BY-NC-SA 3.0 (ACL Anthology), © ACL |
| `Tomita-first-0149.pdf` (not included) | Masaru Tomita, "An Efficient Context-Free Parsing Algorithm for Natural Languages", *IJCAI-85*, pp. 756–763. https://ijcai.org/proceedings/1985/0149.pdf. SHA-256 `52254185e61a09399681542222b5f7f80b73212bd34e25c2dbe54448061249fa` | © IJCAI, no open licence, so `hobgoblin example tomita` downloads it |
