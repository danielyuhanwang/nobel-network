"""Join the curated table to the text: every reference must be found, with paragraph numbers as evidence."""
import json, re, pathlib, importlib.util, unicodedata
ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('c', ROOT/'pipeline/textutil.py'); U = importlib.util.module_from_spec(spec); spec.loader.exec_module(U)
def table():
    for line in (ROOT/'data/references_raw.txt').read_text().splitlines():
        m = re.match(r'(\d{4}) (\S+) ([LS]): (.*)', line)
        if not m: continue
        for item in m[4].split(';'):
            name, _, rx = item.strip().partition('=')
            if rx == 'NOMATCH': continue
            yield int(m[1]), m[2], {'L': 'lecture', 'S': 'speech'}[m[3]], name, rx or r'\b'+re.escape(name.split()[-1])
def run():
    docs = {(d['year'], d['slug'], d['kind']): U.clean(d) for d in U.load()}
    out, miss = [], []
    for y, s, k, name, rx in table():
        hits = [(i, m.start(), m[0]) for i, p in docs[y, s, k] for m in re.finditer(rx, p)]
        (out if hits else miss).append(dict(year=y, slug=s, kind=k, author=name, rx=rx, hits=hits))
    return docs, out, miss
if __name__ == '__main__':
    docs, out, miss = run()
    (ROOT/'corpus/matched.json').write_text(json.dumps(out, ensure_ascii=False))
    print(len(out), 'found;', len({o['author'] for o in out}), 'authors; NOT FOUND:')
    print('; '.join(f"{m['year']}{m['kind'][0]} {m['author']}" for m in miss))
