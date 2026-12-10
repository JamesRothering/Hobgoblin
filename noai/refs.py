"""Citation checks: printed fields against a bibliographic record, optionally re-fetched
from Crossref (network). No AI."""
import json
import urllib.request

FIELD_VERDICT = {'year': 'N'}  # a wrong year is a note; anything else is a minor error


def crossref(doi, timeout=15):
    url = 'https://api.crossref.org/works/' + urllib.request.quote(doi, safe='')
    req = urllib.request.Request(url, headers={'User-Agent': 'hobgoblin-paperchecker (mailto:none)'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        m = json.load(r)['message']
    issued = m.get('issued', {}).get('date-parts', [[None]])[0][0]
    return {k: str(v) for k, v in {'volume': m.get('volume'), 'issue': m.get('issue'),
                                   'pages': (m.get('page') or '').replace('–', '-'), 'year': issued}.items() if v}


def check(entries, online=False):
    rows, findings = [], []
    for e in entries:
        rec, note = dict(e['record']), f'record from {e["source"]}'
        if online and e.get('doi'):
            try:
                live = crossref(e['doi'])
                diff = {k: (rec.get(k), v) for k, v in live.items() if k in rec and rec[k] != v}
                note = f'Crossref re-checked{"; differs from stored record: " + str(diff) if diff else ", agrees with stored record"}'
                rec.update(live)
            except Exception as ex:  # network blocked, DOI missing, etc.
                note += f'; Crossref lookup failed ({type(ex).__name__})'
        bad = {k: (v, rec[k]) for k, v in e['printed'].items() if k in rec and rec[k] != v}
        v = 'C' if not bad else max((FIELD_VERDICT.get(k, 'M') for k in bad), key='NM'.index)
        rows.append(dict(key=e['key'], title=e['title'], papers=e['papers'], verdict=v, source=e['source'], note=note,
                         result='; '.join(f'{k}: printed {a}, record {b}' for k, (a, b) in bad.items()) or 'Printed fields match the record.'))
        if bad:
            findings.append(dict(id=f'{v}-ref-{e["key"]}', verdict=v, scope='Presentation', papers=e['papers'],
                                 where='reference list', title=f'Citation details wrong: {e["title"]}',
                                 detail=rows[-1]['result'] + f' ({note}).',
                                 fix='; '.join(f'{k} {b}' for k, (a, b) in bad.items()), source='machine', crop=None))
    return findings, rows
