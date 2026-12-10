"""Write a frame-by-frame log of the reference parser for every example sentence of a case.

usage: python -m noai.trace CASE_DIR OUT_DIR
Each entry is one action, followed by the whole graph-structured stack after it:
  [left_state@pos] --node:label--> [right_state@pos], then the top vertices and their pending actions.
"""
import json
import os
import sys

from .checks import Case


def main(case_dir, out):
    load = lambda f: json.load(open(os.path.join(case_dir, f)))
    C = Case(load('case.json'), load('data/frames.json'), load('data/figures.json'))
    os.makedirs(out, exist_ok=True)
    for key, s in C.case['sentences'].items():
        p, root = C.run(key)
        lines = [f'# "{s["text"]}"  ({s["grammar"]})']
        for k, snap in enumerate(p.log, 1):
            lines.append(f'--- step {k}: {snap["msg"]}   (next word: {snap["next"]})')
            lines += [f'   [{ls}@{lp}] --{nid}:{lab}--> [{rs}@{rp}]' for lp, ls, nid, lab, rp, rs in snap['edges']]
            lines.append('   tops: ' + ', '.join(f'{st}@{pos}{acts}' for st, pos, acts in snap['tops']))
        lines += ['', '=== forest ==='] + [repr(n) for n in p.nodes] + [f'root = {root.id if root else None}']
        with open(os.path.join(out, f'{key}.log'), 'w') as f:
            f.write('\n'.join(lines) + '\n')
        print(f'{out}/{key}.log')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
