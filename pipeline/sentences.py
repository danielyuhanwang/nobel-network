"""The sentence around a name, a link that highlights it, and which texts may be quoted."""
import re, functools
from urllib.parse import quote as q
from bs4 import BeautifulSoup
ABBR=re.compile(r'(?:\b(?:Mr|Mrs|Ms|Dr|St|Prof|vs|etc|No|Vol|cf|ca|M|Mme|Jr|Sr|i\.e|e\.g)|\b[A-ZÀ-Þ])\.$')
END=re.compile(r'[.!?…]+["”’»)\]]*\d{0,2}\s+(?=["“‘«(\[]*[A-ZÀ-Þ0-9])')
def bounds(p,a,b):
    cuts=[0]+[m.end() for m in END.finditer(p) if not ABBR.search(p[:m.start()+1])]+[len(p)]
    s=max(c for c in cuts if c<=a); e=min(c for c in cuts if c>=b); return s,e
norm=lambda s:re.sub(r'\s+',' ',s).strip()
@functools.lru_cache(None)
def page(url):
    slug='_'.join(url.split('nobelprize.org/')[1].strip('/').split('/'))
    h=open(f'corpus/html/{slug}.html',encoding='utf8').read(); s=BeautifulSoup(h,'lxml')
    for t in s(['script','style','noscript']): t.decompose()
    return norm(s.body.get_text()), "copyright has expired" in h
def quotable(url): return page(url)[1]
def fragment(sent,url,name):
    """start,end text fragment whose start is the first match on the page, else the plain name"""
    enc=lambda s:q(s,safe='').replace('-','%2D'); t=page(url)[0]; low=t.lower(); w=norm(sent).split(' '); full=' '.join(w).lower()
    at=low.find(full)
    if at<0: return enc(name),False
    trim=lambda s:s.strip(' "“”‘’«»()[].,;:!?…')
    if len(w)<=8: return enc(trim(' '.join(w))),low.find(trim(' '.join(w)).lower())<=at+4
    for n in range(4,len(w)-2):
        s=trim(' '.join(w[:n]))
        if low.find(s.lower())>=at: break
    e=next((trim(' '.join(w[-m:])) for m in range(3,len(w)-n+1) if low.find(trim(' '.join(w[-m:])).lower(),at+len(s))>=at+len(full)-len(' '.join(w[-m:]))-1),None)
    if not e: return enc(name),False
    return f'{enc(s)},{enc(e)}',True
def clip(p,s,e,a,b,cap=70):
    """whole sentence, or a window around the name when it runs very long"""
    t=p[s:e].strip()
    if len(t.split())<=cap: return norm(t)
    pre=p[s:a].split(); post=p[b:e].split(); L=' '.join(pre[-30:]); R=' '.join(post[:30])
    return norm(('… ' if len(pre)>30 else '')+L+(' ' if p[a-1:a].isspace() else '')+p[a:b]+(' ' if p[b:b+1].isspace() else '')+R+(' …' if len(post)>30 else ''))
