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
import networkx as nx,warnings;warnings.filterwarnings('ignore',message='Some eigenvector')
fx=re.sub(r'\s+',' ',re.sub('<[^>]+>','',unescape(open('site/facts.html').read())));U=nx.Graph(list(set(pr)));U.add_nodes_from(N);z=lambda f:sum(U.degree(q)==0 for q in N if N[q]['y'] and f(N[q]['h']))
T['facts page: totals']=f'{len(U)} writers and {U.number_of_edges():,} connections. {len(of)} of the {len(la)} laureates' in fx
T['facts page: triads']=f'There are {sum(nx.triangles(U).values())//3}.' in fx
FD=json.loads(re.search(r'const D=(\{.*?\}),W=',open('site/facts.html').read())[1]);rk=lambda v,i:{q:x for _,q,x in FD[v][i]['r']}
SG=nx.Graph([(e['s'],e['t']) for e in d['sim']]);dc={(x['year'],x['slug'],x['kind']):len(' '.join(x['paras']).split()) for x in docs}
T['facts page: ranked connections and names']=rk('r',0)=={q:str(U.degree(q)) for q in N} and all(int(x)==len(by[q]) for q,x in rk('r',2).items()) and all(int(x)==len(of[q]) for q,x in rk('r',1).items()) and len(rk('r',1))==101
T['facts page: triads per writer add up']=all(sum(int(x) for x in rk(v,i).values())==sum(nx.triangles(H).values()) for v,i,H in(('r',3,U),('s',1,SG)))
T['facts page: word counts']=len(rk('r',4))==63 and all(int(x.replace(',',''))==dc[N[q]['y'],N[q]['lk'].split('/')[1],k] for i,k in((4,'lecture'),(5,'speech')) for q,x in rk('r',i).items())
import igraph as ig
def cent(H,v,i):
    n=list(H);g=ig.Graph(n=len(n),edges=[(n.index(a),n.index(b)) for a,b in H.edges()]);bt,ev=g.betweenness(),g.eigenvector_centrality();m=(len(n)-1)*(len(n)-2)/2
    return all(abs(float(rk(v,i)[q][:-1])-100*bt[j]/m)<.006 and abs(float(rk(v,i+1)[q])-ev[j])<.002 for j,q in enumerate(n))
T['facts page: centralities agree with igraph']=cent(U,'r',6) and cent(SG,'s',3)
T['facts page: similarity triads']=f'There are {sum(nx.triangles(SG).values())//3}. The most similar' in fx
nid=lambda x:B[x]['id']
T['facts page: distances']=all(f'{x} and {y} are the furthest apart{z}, at {nx.shortest_path_length(U,nid(x),nid(y))} connections' in fx for x,y,z in(('Georg Trakl','Maurice Maeterlinck',''),('Elfriede Jelinek','Maurice Maeterlinck',' of the laureates'))) and nx.diameter(U.subgraph(max(nx.connected_components(U),key=len)))==12 and nx.diameter(SG)==5
T['facts page: routes are real']=[(len(r),all(U.has_edge(nid(x),nid(y)) for x,y in zip(r,r[1:]))) for r in (m.split(', ') for m in re.findall(r'A shortest route is (.*?)\.(?= [A-Z][a-z]+ )',fx))]==[(13,True),(12,True)]
T['facts page: regions add up']=[sum(int(re.findall(r'<td class="num">(\d+)',r)[0]) for r in re.search(f'id="regions-{v}".*?</table>',open('site/facts.html').read(),re.S)[0].split('<tr>')[2:]) for v in 'rs']==[123,63]
T['no lecture sentences on the site']=not any('qt' in e for e in E)
for n,v in T.items(): print('ok  ' if v else 'FAIL',n)
raise SystemExit(not all(T.values()))
