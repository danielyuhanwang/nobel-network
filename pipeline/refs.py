"""Shared loader: verified references with relationship codes, paragraph evidence and author facts."""
import json, re, sys, pathlib, importlib.util, unicodedata
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R/'pipeline')); import textutil as U, sentences as SN
def imp(f):
    s = importlib.util.spec_from_file_location(f, R/'pipeline'/f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
KIND = {'I': 'influence', 'H': 'homage', 'D': 'discussion', 'C': 'critique', 'M': 'mention'}
def load():
    M, B = imp('04_match.py'), imp('08_authors.py'); A, L = B.main(); docs, out, miss = M.run(); assert not miss, miss
    keys = {(o['year'], o['slug'], o['kind']): [] for o in out}
    for o in out: keys[o['year'], o['slug'], o['kind']].append(o)
    used = set(); bad = []
    for l in (R/'data/relationships.txt').read_text().splitlines():
        m = re.match(r'(\d{4}) (\S+) ([LS]): (.*)', l)
        if not m: continue
        k = (int(m[1]), m[2], {'L': 'lecture', 'S': 'speech'}[m[3]]); used.add(k)
        for part in m[4].split(';'):
            c, _, names = part.strip().partition(' ')
            for n in names.split(','):
                n = n.strip()
                if n == '*':
                    for o in keys[k]: o.setdefault('rel', KIND[c])
                    continue
                hit = [o for o in keys[k] if n in o['author']]
                if len(hit) > 1: hit = [o for o in hit if re.search(r'(^|\s)'+re.escape(n)+r'(\s|$)', o['author'])] or hit
                if len(hit) != 1: bad.append((k, n, [o['author'] for o in hit])); continue
                hit[0]['rel'] = KIND[c]
    assert not bad, bad
    lq = {l['qid']: l for l in L}; dd = {(d['year'], d['slug'], d['kind']): d for d in U.load()}
    for o in out:
        o.setdefault('rel', 'mention'); k = (o['year'], o['slug'], o['kind']); P = dict(docs[k])
        o['paras'] = sorted({h[0] for h in o['hits']}); o['url'] = dd[k]['url']; i, a, m = o['hits'][0]; p = P[i]
        b = a+len(m)
        while a and re.match(r'\w', p[a-1]): a -= 1
        while b < len(p) and re.match(r'\w', p[b]): b += 1
        o['surface'] = p[a:b]; s, e = SN.bounds(p, a, b); o['frag'], o['exact'] = SN.fragment(p[s:e], o['url'], p[a:b])
        o['quote'] = SN.clip(p, s, e, a, b) if SN.quotable(o['url']) else None
        au = A[o['author']]; o['a'] = au; au['laureate'] = lq[au['qid']]['year'] if au['qid'] in lq else None
        o['self'] = au['laureate'] == o['year'] and lq[au['qid']]['slug'] == o['slug']
    return A, L, docs, out, dd
if __name__ == '__main__':
    import collections
    A, L, docs, out, dd = load(); assert not any(o['self'] for o in out)
    c = collections.defaultdict(lambda: collections.defaultdict(list))
    for o in out: c[o['author']][o['year'], o['slug']].append(o['kind'][0]+o['rel'][0])
    r = sorted(c.items(), key=lambda x: (-len(x[1]), -sum(any(v[0] == 'l' for v in y) for y in x[1].values())))
    print(len(out), 'refs', len(c), 'authors', len({(o['year'], o['slug']) for o in out}), 'laureates; pairs', sum(len(v) for v in c.values()))
    for n, v in r:
        if len(v) >= 3: print(len(v), n, A[n]['laureate'] or '-', A[n]['role'][0], ' '.join(f"{y}{s[:7]}:{'+'.join(k)}" for (y, s), k in sorted(v.items())))
    print(collections.Counter(len(v) for v in c.values())); print(collections.Counter(o['rel'] for o in out))
