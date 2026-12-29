"""Resolve authors to Wikidata through English Wikipedia titles (redirects followed), then fetch facts in bulk."""
import json, re, pathlib, requests, importlib.util, time
R = pathlib.Path(__file__).resolve().parent.parent
S = requests.Session(); S.headers['User-Agent'] = 'literary-network-research/1.0 (python-requests)'
s = importlib.util.spec_from_file_location('m', R/'pipeline/04_match.py'); M = importlib.util.module_from_spec(s); s.loader.exec_module(M)
ov = {}
f = R/'data/wikidata_overrides.txt'
if f.exists():
    for l in f.read_text().splitlines():
        if '=' in l and l[0] != '#': a, b = l.split('=', 1); ov[a.strip()] = b.strip()
def api(host, **p):
    for k in range(5):
        r = S.get(f'https://{host}/w/api.php', params=dict(p, format='json', formatversion=2), timeout=40)
        if r.status_code == 200: return r.json()
        h = r.headers.get('Retry-After', ''); time.sleep(min(30, int(h)) if h.isdigit() else 4*(k+1))
    r.raise_for_status()
laur = json.loads((R/'corpus/laureates.json').read_text())['laureates']
names = sorted({x[3] for x in M.table()})
title = {n: ov.get(n, n) for n in names}
names = [n for n in names if title[n] != '-']
qid = {n: title[n] for n in names if re.fullmatch(r'Q\d+', title[n])}
for l in laur: qid['@'+l['id']] = l['wikidata']['id']
T = [n for n in names if n not in qid]
def look(ch):
    q = api('en.wikipedia.org', action='query', prop='pageprops', redirects=1, titles='|'.join(title[n] for n in ch))['query']
    m = {}
    for k in ('normalized', 'redirects'):
        for x in q.get(k, []): m[x['from']] = x['to']
    P = {p['title']: p for p in q['pages']}
    for n in ch:
        t = title[n]
        while t in m and m[t] != t: t = m[t]
        pp = P.get(t, {}).get('pageprops', {})
        if 'disambiguation' not in pp and pp.get('wikibase_item'): qid[n] = pp['wikibase_item']
tc = R/'corpus/titles.json'
known = json.loads(tc.read_text()) if tc.exists() else {}
for n in T:
    if title[n] in known: qid[n] = known[title[n]]
T = [n for n in T if n not in qid]
def sparql(q):
    for k in range(4):
        r = S.post('https://query.wikidata.org/sparql', data={'query': q}, headers={'Accept': 'application/sparql-results+json'}, timeout=70)
        if r.status_code == 200: return r.json()['results']['bindings']
        time.sleep(min(30, int(r.headers.get('Retry-After', '5')) if r.headers.get('Retry-After', '5').isdigit() else 5))
    r.raise_for_status()
if T:   # exact article titles in one query; dates/humans keep disambiguation pages out
    got = {b['t']['value']: b['i']['value'].rsplit('/', 1)[1] for b in sparql('SELECT ?t ?i WHERE { VALUES ?t { %s } ?a schema:name ?t ; schema:isPartOf <https://en.wikipedia.org/> ; schema:about ?i . ?i wdt:P31 wd:Q5 }' % ' '.join(json.dumps(title[n], ensure_ascii=False)+'@en' for n in T))}
    for n in T:
        if title[n] in got: qid[n] = got[title[n]]
    save = lambda: tc.write_text(json.dumps(known | {title[n]: qid[n] for n in names if n in qid}, ensure_ascii=False))
    save(); T = [n for n in T if n not in qid]; print(len(T), 'need redirect lookup')
    for i in range(0, len(T), 40): look(T[i:i+40]); save(); time.sleep(1)
tc.write_text(json.dumps(known | {title[n]: qid[n] for n in names if n in qid}, ensure_ascii=False))
cache = R/'corpus/wikidata_raw.json'
raw = json.loads(cache.read_text()) if cache.exists() else {}
missing = sorted(set(qid.values()) - set(raw))
for k0 in range(0, len(missing), 130):   # a few bulk SPARQL queries, each cached as it lands
    todo = missing[k0:k0+130]
    q = """SELECT ?i ?p ?v ?l ?d WHERE { VALUES ?i { %s }
      { VALUES (?p ?pp) { ("P27" wdt:P27) ("P106" wdt:P106) ("P6886" wdt:P6886) ("P1412" wdt:P1412) ("P21" wdt:P21) ("P31" wdt:P31) } ?i ?pp ?v . ?v rdfs:label ?l . FILTER(LANG(?l)="en") }
      UNION { VALUES (?p ?pp) { ("P569" wdt:P569) ("P570" wdt:P570) } ?i ?pp ?v }
      UNION { ?i rdfs:label ?l . FILTER(LANG(?l) IN ("en","mul")) BIND("label" AS ?p) }
      UNION { ?i schema:description ?l . FILTER(LANG(?l)="en") BIND("desc" AS ?p) } }""" % ' '.join('wd:'+x for x in todo)
    rows = sparql(q)
    for x in todo: raw[x] = {}
    for b in rows:
        v = b['l']['value'] if 'l' in b else b['v']['value']
        L = raw[b['i']['value'].rsplit('/', 1)[1]].setdefault(b['p']['value'], [])
        if v not in L: L.append(v)
    cache.write_text(json.dumps(raw, ensure_ascii=False))
yr = lambda e, p: next((int(m[1]) for v in e.get(p, []) if (m := re.match(r'(-?\d+)-', v))), None)
out = {}
for n, q in qid.items():
    e = raw[q]
    out[n] = dict(qid=q, label=(e.get('label') or [None])[0], desc=(e.get('desc') or [''])[0], born=yr(e, 'P569'), died=yr(e, 'P570'), gender=e.get('P21', []),
        country=e.get('P27', []), lang=e.get('P6886', []) + e.get('P1412', []), occ=e.get('P106', []), human='human' in e.get('P31', []))
(R/'corpus/wikidata.json').write_text(json.dumps(out, ensure_ascii=False, indent=0))
print(len(names), 'authors; unresolved:', [n for n in names if n not in out])
W = re.compile('writer|poet|novelist|philosoph|essay|playwright|critic|author|journalist|histor|theolog|scholar|linguist|dramat|lyric|translator|diarist|econom|sociolog|naturalist|psycho|explorer|mystic|prosaist', re.I)
print('CHECK:', [(n, o['label'], o['desc']) for n, o in out.items() if n[0] != '@' and (not o['human'] or not any(W.search(x) for x in o['occ']))])
