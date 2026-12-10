"""Check that quoted phrases really occur in a paper's text layer (pdftotext), allowing for
OCR noise with a fuzzy match over a sliding window of words."""
import re
import subprocess
from difflib import SequenceMatcher


def pdf_text(path):
    return subprocess.run(['pdftotext', path, '-'], capture_output=True, text=True, check=True).stdout


def _norm(s):
    s = s.lower().replace('-\n', '').replace('·', '-')
    return re.sub(r'[^a-z0-9]+', ' ', s).split()


def find(quote, text, threshold=0.85):
    """Returns (best ratio, matched excerpt)."""
    q, t = _norm(quote), _norm(text)
    if not q:
        return 1.0, ''
    qs, n = ' '.join(q), len(q)
    best, at = 0.0, 0
    first = {w for w in q[:3]}
    for i in range(0, max(1, len(t) - n + 1)):
        if t[i] not in first and i % 4:
            continue
        for w in (n - 1, n, n + 1):
            cand = ' '.join(t[i:i + w])
            r = SequenceMatcher(None, qs, cand).ratio()
            if r > best:
                best, at = r, (i, w)
    excerpt = ' '.join(t[at[0]:at[0] + at[1]]) if best else ''
    return best, excerpt
