"""Fetch every literature laureate's speech pages (cached, 5 parallel requests).
Raw pages stay in corpus/, which is git-ignored: the texts are (c) The Nobel Foundation."""
import json, re, pathlib, time
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup
ROOT = pathlib.Path(__file__).resolve().parent.parent
H = ROOT/'corpus/html'; H.mkdir(parents=True, exist_ok=True)
S = requests.Session(); S.headers['User-Agent'] = 'Mozilla/5.0 (compatible; research-script)'
def get(url):
    f = H/(re.sub(r'\W+', '_', url.split('nobelprize.org/')[1]).strip('_')+'.html')
    if f.exists(): return f.read_text()
    for k in range(4):
        r = S.get(url, timeout=30)
        if r.status_code == 200: f.write_text(r.text); time.sleep(.2); return r.text
        if r.status_code == 404: return None
        time.sleep(2*(k+1))
    raise RuntimeError(f'{url} {r.status_code}')
def main():
    pf = ROOT/'corpus/prizes.json'
    if not pf.exists():
        pf.write_text(S.get('https://api.nobelprize.org/2.1/nobelPrizes?nobelPrizeCategory=lit&limit=200', timeout=30).text)
    prizes = json.loads(pf.read_text())['nobelPrizes']
    lf = ROOT/'corpus/laureates.json'
    if not lf.exists():
        lf.write_text(S.get('https://api.nobelprize.org/2.1/laureates?nobelPrizeCategory=lit&limit=200', timeout=30).text)
    def year(p):
        y = p['awardYear']
        if not p.get('laureates'): return []
        soup = BeautifulSoup(get(f'https://www.nobelprize.org/prizes/literature/{y}/summary/'), 'lxml')
        out, cur = {}, None
        for o in soup.select('select.js-aside-navigation--mobile option[value]'):
            m = re.search(rf'/literature/{y}/([^/]+)/([^/]+)/$', o['value'])
            if m: out.setdefault(m[1], {})[m[2]] = [o['value'], o.get_text(' ', strip=True).lstrip('- ')]
        for s in out:  # the full menu for a laureate is on their facts page
            fs = BeautifulSoup(get(f'https://www.nobelprize.org/prizes/literature/{y}/{s}/facts/'), 'lxml')
            for o in fs.select('select.js-aside-navigation--mobile option[value]'):
                m = re.search(rf'/literature/{y}/{s}/([^/]+)/$', o['value'])
                if m: out[s][m[1]] = [o['value'], o.get_text(' ', strip=True).lstrip('- ')]
        return [{'year': int(y), 'slug': s, 'pages': v} for s, v in out.items()]
    with ThreadPoolExecutor(5) as ex:
        L = [l for r in ex.map(year, prizes) for l in r]
        urls = [v[0] for l in L for k, v in l['pages'].items() if re.search('lecture|speech|presentation', k+v[1], re.I)]
        list(ex.map(get, urls))
    (ROOT/'corpus/index.json').write_text(json.dumps(L, indent=1, ensure_ascii=False))
    n = sum(len(p.get('laureates', [])) for p in prizes)
    print(len(L), 'laureates with pages of', n, 'laureates;', len(urls), 'speech pages')
main()
