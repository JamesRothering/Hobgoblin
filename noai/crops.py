"""Render the needed PDF pages and cut the figure crops listed in a case's crops.json."""
import hashlib
import json
import os
import subprocess
import tempfile

from PIL import Image


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def make_crops(spec_path, pdfs, outdir, expected_sha=None):
    spec = json.load(open(spec_path))
    dpi = spec['dpi']
    os.makedirs(outdir, exist_ok=True)
    warnings = []
    for key, path in pdfs.items():
        if expected_sha and expected_sha.get(key) and sha256(path) != expected_sha[key]:
            warnings.append(f'{key}: {path} is not the exact PDF the crop boxes were measured on; crops may be misaligned')
    pages = {}
    with tempfile.TemporaryDirectory() as tmp:
        for k, c in spec['crops'].items():
            pk = (c['paper'], c['page'])
            if pk not in pages:
                base = os.path.join(tmp, f'{c["paper"]}-{c["page"]}')
                subprocess.run(['pdftoppm', '-r', str(dpi), '-png', '-gray', '-f', str(c['page']), '-l', str(c['page']),
                                '-singlefile', pdfs[c['paper']], base], check=True)
                pages[pk] = Image.open(base + '.png').convert('L')
            im = pages[pk].crop(tuple(c['box']))
            if im.width > c['maxw']:
                im = im.resize((c['maxw'], round(im.height * c['maxw'] / im.width)), Image.LANCZOS)
            im.quantize(16).save(os.path.join(outdir, f'{k}.png'), optimize=True)
    return warnings
