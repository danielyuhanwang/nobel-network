"""HTML -> clean paragraphs, language per page, and the raw notes used to log missing lectures."""
import json, re, pathlib
from bs4 import BeautifulSoup
from langdetect import detect, DetectorFactory
DetectorFactory.seed = 0
ROOT = pathlib.Path(__file__).resolve().parent.parent
def path(u): return ROOT/'corpus/html'/(re.sub(r'\W+', '_', u.split('nobelprize.org/')[1]).strip('_')+'.html')
def paras(u):
    a = BeautifulSoup(path(u).read_text(), 'lxml').select_one('article')
    for x in a.select('header,select,nav,script,style,aside,form,figure,.aside-navigation,footer'): x.decompose()
    for br in a.select('br'): br.replace_with(' ')
    out = []
    for p in a.select('p,blockquote,li,h3,h4'):
        if p.find_parent(['p', 'blockquote', 'li']): continue
        t = re.sub(r'\s+', ' ', p.get_text('')).strip()
        if t: out.append(t)
    cut = next((i for i, t in enumerate(out) if re.match(r'(To cite this|Back to top|Nobel Prizes and laureates|Copyright ©)', t) and i > 0), len(out))
    return out[:cut]
if __name__ == '__main__':
    docs = []
    for l in json.loads((ROOT/'corpus/index.json').read_text()):
        for kind in ('lecture', 'speech'):
            if kind in l['pages']:
                P = paras(l['pages'][kind][0]); t = ' '.join(P)
                docs.append(dict(year=l['year'], slug=l['slug'], kind=kind, url=l['pages'][kind][0], words=len(t.split()),
                                 lang=detect(t[len(t)//3:len(t)//3+3000]) if len(t) > 200 else '?', paras=P))
    (ROOT/'corpus/docs.json').write_text(json.dumps(docs, ensure_ascii=False, indent=0))
