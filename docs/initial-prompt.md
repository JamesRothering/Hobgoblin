# Initial prompt

The prompt that started PaperChecker, sent to Claude on 9 December 2026 with two PDFs attached:

- `Tomita-First-0149.pdf`: Tomita (1985), IJCAI-85
- `Tomita-second-J87-1004.pdf`: Tomita (1987), *Computational Linguistics* 13(1–2)

(Links to both papers are in [../REFERENCES.md](../REFERENCES.md).)

---

> PaperChecker: Can you create an application that has Claude in it? How does that work? Do the users have to have Claude subscription to use it? I'm thinking of creating an application that ingests a scholarly paper, and checks it for 1. contradictions internally, 2. contradictions with other research, 3. Extracts diagrams, tables of data, etc. and compares them with the textual claims in the paper, to ensure that the claims in the paper are exactly what the diagram illustrates. If it's photographic, then the elements claimed to exist must be discernible, etc. Do you have questions? I've attached two sample papers to attempt to perform this validation upon. Do they contradict each other, or does the second one merely clarify or expand the first paper? When there is a worked example, is each step correct? Can you produce a report in which every step of an explanation of a diagram is printed, the diagram is printed next to it, with arrows if need be, checked and judged "correct" or "does not follow". Do you have questions? The report should give a roll-up verdict for the whole paper, so that if it's not "totally correct" , it's apparent from the macro verdict. What more do you need to know to start?

## Follow-up instructions that set the scope

> I want the second way, where the user uses his own Claude. So it seems that there are indeed errors in the paper, but they can be amended, right? // 1. Go with the full report. Focus on making the errors and omissions very clear to a reader at the detail level. 2. Be as thorough as possible. I want to offer this to paper writers, and they are going to pay for a thorough check. 3. Let's take a pass at whatever you think is an accurate verdict scale, and expresses the standards for the spectrum of judgements. 4. Defer on this for now, this can go into a later stage, where there is a review of the literature cited first, then secondly a survey of relevant literature , followed by a review of it for contradictions. In the first phase, If a paper makes a reference to an external paper, it needs to be checked that it says what it claims, etc. 5. Sounds good. What is a native pdf, didn't you just suggest a pdf?
