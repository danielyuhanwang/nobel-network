"""Ties the published pages to the data. Run after 10 and 11."""
import json,re,collections
from html import unescape
d=json.loads(open('site/data.js').read()[12:-1]);N={n['id']:n for n in d['nodes']};E=d['edges'];B={n['n']:n for n in d['nodes']}
W={'British & Irish','North American','French','German-language','Nordic','Russian & East European','Southern European','Classical antiquity'}
by=collections.defaultdict(set);of=collections.defaultdict(set);yr={}
for e in E: by[e['t']].add(e['s']);of[e['s']].add(e['t']);yr[e['s']]=e['y']
k=lambda n:len(by[B[n]['id']]);la=[n for n in N.values() if n['y']];pr=[(s,t) for s in of for t in of[s]];p90=[p for p in pr if yr[p[0]]>=1990];l90=[n for n in la if n['y']>=1990]
top={n['n'] for n in N.values() if len(by[n['id']])>=11}
T={
'eight named by 11+':top=={'Fyodor Dostoevsky','William Shakespeare','Homer','Honoré de Balzac','Charles Dickens','Marcel Proust','Leo Tolstoy','Franz Kafka'},
'everyone named has a place':all(n.get('p') and -180<=n['xy'][0]<=180 and -60<n['xy'][1]<84 for n in N.values() if by[n['id']]),
'counts':[k(x) for x in('Marcel Proust','Leo Tolstoy','Franz Kafka','James Joyce','August Strindberg','Jorge Luis Borges','Virginia Woolf','Selma Lagerlöf','Thomas Mann','Albert Camus')]==[12,11,11,8,7,3,1,10,9,9],
'no other never-winner above 6':all(len(by[n['id']])<=6 for n in N.values() if not n['y'] and (n['d'] or 9999)>1901 and n['n'] not in('Marcel Proust','Leo Tolstoy','Franz Kafka','James Joyce','August Strindberg')),
'Böll first 1972':all(min(yr[s] for s in by[B[x]['id']])==1972 for x in('Marcel Proust','Franz Kafka')),
'77 name someone':len(of)==77,'54 named, 69 not':sum(bool(by[n['id']]) for n in la)==54 and len(la)==123,
'Lagerlöf six speech-only':10-len({e['s'] for e in E if e['t']==B['Selma Lagerlöf']['id'] and e['k']=='L'})==6,
'Lewis foretold four':{N[t]['n'] for t in of[B['Sinclair Lewis']['id']] if (N[t]['y'] or 0)>1930}=={'John Galsworthy',"Eugene O'Neill",'William Faulkner','Ernest Hemingway'},
'49 of 58':(sum(all(N[t]['t'] in W for t in of[s]) for s in of if N[s]['t'] in W),sum(N[s]['t'] in W for s in of))==(49,58),
'Le Clézio 28 of 82':(sum(N[t]['t'] not in W for t in of[B['Jean-Marie Gustave Le Clézio']['id']]),len(of[B['Jean-Marie Gustave Le Clézio']['id']]))==(28,82),
'women 7% and 7%':all(round(100*sum(N[t]['g']=='female' for _,t in p)/len(p))==7 for p in(pr,p90)),
'13 of 37 women; 13 of 37 non-West':(sum(n['g']=='female' for n in l90),sum(n['t'] not in W for n in l90),len(l90))==(13,13,37),
'19% named non-West since 1990':round(100*sum(N[t]['t'] not in W for _,t in p90)/len(p90))==19,
'four in five dead':.78<sum((N[t]['d'] or 9999)<=yr[s] for s,t in pr)/len(pr)<.83,
'only Lagerlöf >3 among women':[n['n'] for n in N.values() if n['g']=='female' and len(by[n['id']])>3]==['Selma Lagerlöf'],
'101 of 123 have a text':(sum(bool(n['h']) for n in la),len(la))==(101,123),
'no relationship labels published':all('r' not in e for e in E),
'no summaries published':all('nt' not in e for e in E),
'one mutual pair':{frozenset((N[s]['n'],N[t]['n'])) for s,t in pr if (t,s) in set(pr)}=={frozenset(('Aleksandr Solzhenitsyn','Heinrich Böll'))},
'edges resolve':all(e['s'] in N and e['t'] in N and e['u'].startswith('https://www.nobelprize.org/') for e in E),
'six similarity groups':{n['sc'] for n in N.values() if 'sc' in n}==set(range(6)),
'page links resolve':all(h in N for p in('method','facts') for h in re.findall(r'index\.html#([^"]+)"',open(f'site/{p}.html').read())),
}
# no run of 12+ words from any lecture may appear in what we publish
docs=json.load(open('corpus/docs.json'));wd=lambda s:re.findall(r"\w+",s.lower())
src=set()
for x in docs:
    w=wd(' '.join(x['paras']));src|={tuple(w[i:i+12]) for i in range(len(w)-11)}
pub=[re.sub('<[^>]+>',' ',unescape(open(f'site/{p}.html').read())) for p in('method','facts')]
T['no copied passages']=not any(tuple(w[i:i+12]) in src for w in map(wd,pub) for i in range(len(w)-11))
import networkx as nx
fx=re.sub(r'\s+',' ',re.sub('<[^>]+>','',unescape(open('site/facts.html').read())));U=nx.Graph(list(set(pr)));U.add_nodes_from(N);z=lambda f:sum(U.degree(q)==0 for q in N if N[q]['y'] and f(N[q]['h']))
T['facts page: totals']=f'{len(U)} writers and {U.number_of_edges():,} connections. {len(of)} of the {len(la)} laureates' in fx
T['facts page: triads']=f'There are {sum(nx.triangles(U).values())//3}.' in fx
T['facts page: no connections']=(z(lambda h:'L' in h),z(lambda h:h=='S'),z(lambda h:not h))==(2,10,13) and all(s in fx for s in('Toni Morrison and Han Kang have no connections','10 have no connections','13 have no connections'))
T['no lecture sentences on the site']=not any('qt' in e for e in E)
for n,v in T.items(): print('ok  ' if v else 'FAIL',n)
raise SystemExit(not all(T.values()))
