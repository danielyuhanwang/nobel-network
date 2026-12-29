"""Birthplace (or, failing that, country) and coordinates of every person named, from Wikidata -> data/places.json"""
import json, re, pathlib, requests, time, collections
R = pathlib.Path(__file__).resolve().parent.parent
S = requests.Session(); S.headers['User-Agent'] = 'literary-network-research/1.0 (python-requests)'
D = json.loads((R/'site/data.js').read_text()[12:-1]); N = {n['id']: n for n in D['nodes'] if n['k']}
cache = R/'corpus/places_raw.json'; raw = json.loads(cache.read_text()) if cache.exists() else {}
def sparql(q):
    for k in range(4):
        r = S.post('https://query.wikidata.org/sparql', data={'query': q}, headers={'Accept': 'application/sparql-results+json'}, timeout=70)
        if r.status_code == 200: return r.json()['results']['bindings']
        h = r.headers.get('Retry-After', ''); time.sleep(min(30, int(h)) if h.isdigit() else 5)
    r.raise_for_status()
ids = sorted(q for q in N if re.fullmatch(r'Q\d+', q) and q not in raw)
for k in range(0, len(ids), 170):
    ch = ids[k:k+170]
    for x in ch: raw[x] = []
    for b in sparql('''SELECT ?i ?kind ?p ?l ?c ?now WHERE { VALUES ?i { %s }
      { ?i wdt:P19 ?p . BIND("born" AS ?kind) } UNION { ?i wdt:P27 ?p . BIND("country" AS ?kind) }
      OPTIONAL { ?p wdt:P625 ?c } OPTIONAL { ?p wdt:P17/rdfs:label ?now . FILTER(LANG(?now)="en") }
      OPTIONAL { ?p rdfs:label ?l . FILTER(LANG(?l) IN ("en","mul")) } }''' % ' '.join('wd:'+x for x in ch)):
        g = lambda f: b[f]['value'] if f in b else None
        raw[g('i').rsplit('/', 1)[1]].append([g('kind'), g('p').rsplit('/', 1)[1], g('l'), g('c'), g('now')])
    cache.write_text(json.dumps(raw, ensure_ascii=False))
hand = {}
f = R/'data/places_overrides.txt'
if f.exists():
    for l in f.read_text().splitlines():
        if '=' in l and l[0] != '#':
            a, v = l.split('=', 1); v = [x.strip() for x in v.split('|')]; hand[a.strip()] = dict(p=v[0], c=[float(v[2]), float(v[1])], b=v[3])
out, multi, none, country = {}, [], [], []
def pick(rows, kind):
    m = {}
    for k, p, l, c, now in rows:
        if k == kind and c and (z := re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)', c)): m.setdefault(p, (l, [round(float(z[1]), 2), round(float(z[2]), 2)]))
    return m
for q, n in N.items():
    if n['n'] in hand: out[q] = hand[n['n']]; continue
    b = pick(raw.get(q, []), 'born')
    if b:
        if len(b) > 1: multi.append((n['n'], [v[0] for v in b.values()]))
        l, c = b[min(b, key=lambda x: int(x[1:]))]; out[q] = dict(p=l, c=c, b='town')
    else: none.append((n['n'], n['t'], n['k'], [r[2] for r in raw.get(q, [])]))
(R/'data/places.json').write_text(json.dumps(out, ensure_ascii=False, indent=0))
print(len(N), 'people;', len(out), 'placed;', collections.Counter(v['b'] for v in out.values()))
print('MULTI', multi); print('NONE', len(none)); [print(' ', x) for x in none]
