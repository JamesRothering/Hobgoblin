# hobgoblin: PaperChecker
# Put your copies of the two Tomita papers here, or pass P1=... P2=... on the command line.
P1 ?= papers/Tomita-First-0149.pdf
P2 ?= papers/Tomita-second-J87-1004.pdf
CASE ?= cases/tomita-glr
OUT ?= build/tomita-glr
PY ?= python3

.PHONY: setup check check-online test logs report-ai report-md all clean

setup:
	$(PY) -m pip install -r requirements.txt
	$(PY) -m playwright install chromium

# No-AI pipeline: all deterministic checks, findings.json, report.html, report.pdf
check:
	$(PY) -m noai.run $(CASE) --p1 $(P1) --p2 $(P2) --out $(OUT) --pdf || true

# Same, plus citation re-check against Crossref (needs network)
check-online:
	$(PY) -m noai.run $(CASE) --p1 $(P1) --p2 $(P2) --out $(OUT) --online --pdf || true

# Unit-level self-test: table rebuild, parse counts, Earley-defect counts (no PDFs needed)
test:
	$(PY) -m noai.selftest

# Frame-by-frame logs of the reference parser for every example sentence
logs:
	$(PY) -m noai.trace $(CASE) $(OUT)/logs

# The Claude-written report (HTML + PDF), with figure crops cut from your PDFs
report-ai: check
	mkdir -p build/report-ai
	cp $(CASE)/report-ai/index.html build/report-ai/index.html
	rm -rf build/report-ai/img && cp -r $(OUT)/img build/report-ai/img
	$(PY) -m noai.html2pdf build/report-ai/index.html build/report-ai/PaperChecker-report-Tomita.pdf

# Markdown copy of the report: REPORT.md, coloured badges, crops and annotated figures (needs Node.js)
report-md: check
	$(PY) tools/report_to_md.py $(CASE)/report-ai $(OUT)/img

all: test check report-ai report-md

clean:
	rm -rf build
