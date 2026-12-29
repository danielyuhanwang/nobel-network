"""Networks, themes, similarity and headline statistics -> site/data.js and corpus/stats.json"""
import json, os, re, itertools, collections, urllib.parse, numpy as np, networkx as nx
from statistics import mean
os.environ.setdefault('HF_HUB_OFFLINE','1')
import refs, simlib
A,L,docs,out,dd=refs.load()
Lq=list(L.values()) if isinstance(L,dict) else L
key=lambda y,s:f'{y}/{s}'
WEST={'British & Irish','North American','French','German-language','Nordic','Russian & East European','Southern European','Classical antiquity'}
# ---- nodes: laureates and authors merged on Wikidata id
nodes,ix={}, {}
q2l={l['qid']:l for l in Lq}
for l in Lq:
    nodes[l['qid']]=dict(id=l['qid'],n=l['name'],b=l['born'],d=l['died'],t=l['trad'],g=l['gender'],y=l['year'],u=l['facts'],r='literary',lk=key(l['year'],l['slug']))
def nid(a):
    x=A[a]; q=x['qid'] or 'x:'+a
    if q not in nodes: nodes[q]=dict(id=q,n=a,b=x['born'],d=x['died'],t=x['trad'],g=x['gender'],y=None,r=x['role'])
    return q
for l in Lq: ix[l['year'],l['slug']]=l['qid']
edges=[]
for o in out:
    k=o['kind'][0].upper(); e=dict(s=ix[o['year'],o['slug']],t=nid(o['author']),y=o['year'],k=k,r=o['rel'],w=len(o['paras']),u=o['url'],f=o['frag'])
    if o['quote']: e['qt']=o['quote']
    edges.append(e)
assert all((nodes[e['t']]['y'] is not None)==bool(A[o['author']]['laureate']) for e,o in zip(edges,out)), 'laureate merge'
# ---- coverage
have=collections.defaultdict(set)
for d in docs: have[ix[d[0],d[1]]].add(d[2][0].upper())
for q,n in nodes.items():
    if n['y']: n['h']=''.join(sorted(have.get(q,'')))
# ---- reference graph: communities, betweenness, bridging
G=nx.Graph()
for e in edges: G.add_edge(e['s'],e['t'])
import igraph as ig, leidenalg as la
names=list(G); pos={n:i for i,n in enumerate(names)}
g=ig.Graph(n=len(names),edges=[(pos[a],pos[b]) for a,b in G.edges()])
best=max((la.find_partition(g,la.ModularityVertexPartition,seed=s) for s in range(30)),key=lambda p:p.modularity)
for n,c in zip(names,best.membership): nodes[n]['c']=c
bt=nx.betweenness_centrality(G)
refd=collections.defaultdict(set)
for e in edges: refd[e['t']].add(e['s'])
for q,n in nodes.items(): n['k']=len(refd.get(q,())); n['bt']=round(bt.get(q,0),4)
S={}; S['quoted']=sum('qt' in e for e in edges); S['exact']=sum(o['exact'] for o in out)
S['counts']=dict(refs=len(edges),authors=len(refd),laureates=len(Lq),citing=len({e['s'] for e in edges}),pairs=len({(e['s'],e['t']) for e in edges}),lectures=sum(d[2]=='lecture' for d in docs),speeches=sum(d[2]=='speech' for d in docs),once=sum(len(v)==1 for v in refd.values()),mod=round(best.modularity,3))
# Rank by traditions reached
S['bridges']=[(nodes[q]['n'],len(v),len({nodes[s]['t'] for s in v}),nodes[q]['bt'],bool(nodes[q]['y'])) for q,v in sorted(refd.items(),key=lambda x:(-len({nodes[s]['t'] for s in x[1]}),-nodes[x[0]]['bt']))[:16]]
# ---- West / non-West, by laureate and origin
PER=[(1901,1945),(1946,1969),(1970,1989),(1990,2009),(2010,2026)]
by=collections.defaultdict(set)
for e in edges: by[e['s'],e['y']].add(e['t'])
def nonw(ts): return mean(nodes[t]['t'] not in WEST for t in ts)
rows=[(y,nodes[s]['t'] in WEST,len(ts),nonw(ts),mean(nodes[t]['t']==nodes[s]['t'] for t in ts),mean(nodes[t]['g']=='female' for t in ts),nodes[s]['g'],nodes[s]['n']) for (s,y),ts in by.items()]
from scipy.stats import spearmanr, mannwhitneyu
S['nonwest_period']=[(a,b,sum(a<=r[0]<=b for r in rows),*[round(mean([r[3] for r in rows if a<=r[0]<=b and r[1]==w] or [0]),3) for w in (True,False)],sum(a<=r[0]<=b and not r[1] for r in rows),round(mean(r[3] for r in rows if a<=r[0]<=b),3)) for a,b in PER]
S['nonwest_trend_all']=[round(float(x),3) for x in spearmanr([r[0] for r in rows],[r[3] for r in rows])]
R5=[r for r in rows if r[2]>=5]; S['nonwest_trend_5plus']=[len(R5)]+[round(float(x),3) for x in spearmanr([r[0] for r in R5],[r[3] for r in R5])]
RW=[r for r in rows if r[1]]; S['nonwest_trend_western']=[len(RW)]+[round(float(x),3) for x in spearmanr([r[0] for r in RW],[r[3] for r in RW])]
S['western_never_cite_nonwest']=(sum(r[3]==0 for r in RW),len(RW))
S['women']=dict(pooled=round(mean(nodes[t]['g']=='female' for ts in by.values() for t in ts),3),by_female=round(mean(r[5] for r in rows if r[6]=='female'),3),by_male=round(mean(r[5] for r in rows if r[6]=='male'),3),n_f=sum(r[6]=='female' for r in rows),p=round(float(mannwhitneyu([r[5] for r in rows if r[6]=='female'],[r[5] for r in rows if r[6]=='male']).pvalue),3),top=[(n['n'],n['k']) for n in sorted((n for n in nodes.values() if n['g']=='female'),key=lambda n:-n['k'])[:8]])
S['own_tradition']=round(mean(r[4] for r in rows),3)
# ---- laureates as subjects
S['foretold']=sorted({(e['y'],nodes[e['s']]['n'],nodes[e['t']]['n'],nodes[e['t']]['y']) for e in edges if nodes[e['t']]['y'] and nodes[e['t']]['y']>=e['y']})
st=collections.Counter()
for (s,y),ts in by.items():
    for t in ts:
        n=nodes[t]; st['already' if n['y'] and n['y']<y else 'later' if n['y'] else 'eligible_never' if (n['d'] or 9999)>1901 else 'before_prize']+=1
S['status_pairs']=dict(st)
lit=[n for q,n in nodes.items() if n['k'] and n['r']=='literary' and (n['d'] or 9999)>1901]
S['laureate_vs_never']={k:(len(v),round(mean(n['k'] for n in v),2),sum(n['k']>=3 for n in v)) for k,v in (('laureate',[n for n in lit if n['y']]),('never',[n for n in lit if not n['y']]))}
S['laureates_mentioned']=sum(1 for n in nodes.values() if n['y'] and n['k'])
S['never']=[(n['n'],n['k'],n['b'],n['d']) for n in sorted((n for n in nodes.values() if n['k'] and not n['y'] and (n['d'] or 9999)>1901),key=lambda n:-n['k'])[:16]]
lec=collections.defaultdict(set); strong=collections.defaultdict(set)
for e in edges:
    if e['k']=='L': lec[e['t']].add(e['s'])
    if e['r']!='mention': strong[e['t']].add(e['s'])
S['rank']=[(n['n'],n['k'],len(lec[q]),len(strong[q]),n['y']) for q,n in sorted(nodes.items(),key=lambda x:-x[1]['k'])[:30]]
cit=collections.Counter(s for (s,y) in by)
S['period_rates']={nodes[q]['n']:[f"{len({s for (s,y),ts in by.items() if a<=y<=b and q in ts})}/{sum(a<=y<=b for _,y in by)}" for a,b in PER] for q in sorted(refd,key=lambda q:-len(refd[q]))[:20]}
# ---- similarity network (lectures only)
D,C,E,o,_=simlib.load(); I=[i for i,d in enumerate(D) if d['kind']=='lecture']
R=np.stack([E[o==i].mean(0) for i in I]); V=R-R.mean(0); V/=np.linalg.norm(V,axis=1,keepdims=True); W=V@V.T
ed=simlib.knn(W,5); mem,q=max((simlib.leiden(len(I),ed,1.0,s) for s in range(50)),key=lambda x:x[1])
order=[c for c,_ in collections.Counter(mem).most_common()]; mem=[order.index(m) for m in mem]
sid=[ix[D[i]['year'],D[i]['slug']] for i in I]
# ---- theme scores: mean of best three passages against two wordings of each theme
from sentence_transformers import SentenceTransformer
M=SentenceTransformer('all-mpnet-base-v2',device='cpu'); T=json.load(open('data/themes.json')); tn=list(T)
AV=np.stack([M.encode(T[t],normalize_embeddings=True) for t in tn])
def score(w): return np.stack([np.sort(E[o==i]@AV[:,w].T,axis=0)[-3:].mean(0) for i in I])
s0,s1=score(0),score(1); Z=lambda x:(x-x.mean(0))/x.std(0)
S['theme_wording_agreement']={t:round(float(np.corrcoef(s0[:,j],s1[:,j])[0,1]),2) for j,t in enumerate(tn)}
TS=Z((Z(s0)+Z(s1))/2); nch=np.log([ (o==i).sum() for i in I])
S['theme_length_corr']={t:round(float(np.corrcoef(nch,TS[:,j])[0,1]),2) for j,t in enumerate(tn)}
X_=np.column_stack([np.ones(len(I)),nch]); TS=Z(TS-X_@np.linalg.lstsq(X_,TS,rcond=None)[0]) # longer lectures get more chances at a high best-three score
yr=np.array([D[i]['year'] for i in I])
S['theme_trend']={t:[round(float(x),3) for x in spearmanr(yr,TS[:,j])] for j,t in enumerate(tn)}
TP=[(1901,1959),(1960,1989),(1990,2009),(2010,2026)]
S['theme_period']={t:[round(float(TS[(yr>=a)&(yr<=b),j].mean()),2) for a,b in TP] for j,t in enumerate(tn)}; S['theme_n']=[int(((yr>=a)&(yr<=b)).sum()) for a,b in TP]
S['theme_top']={t:[f"{D[I[i]]['year']} {D[I[i]]['slug']} {TS[i,j]:.1f}" for i in np.argsort(-TS[:,j])[:7]] for j,t in enumerate(tn)}
for r,q_ in enumerate(sid): nodes[q_].update(sc=mem[r],wd=D[I[r]]['words'],th=[round(float(x),2) for x in TS[r]])
sim=[dict(s=sid[a],t=sid[b],v=round(w,3)) for (a,b),w in ed.items()]
S['sim']=dict(edges=len(sim),Q=round(q,3),groups=[[f"{D[I[i]]['year']} {D[I[i]]['slug']}" for i in range(len(I)) if mem[i]==c] for c in range(max(mem)+1)])
# affinities across languages of tradition and at least 20 years
far=sorted(((float(W[a,b]),a,b) for a,b in itertools.combinations(range(len(I)),2) if abs(yr[a]-yr[b])>=20 and nodes[sid[a]]['t']!=nodes[sid[b]]['t']),reverse=True)[:12]
S['far']=[(round(v,2),*(f"{D[I[i]]['year']} {D[I[i]]['slug']}" for i in (a,b))) for v,a,b in far]
aff=[dict(s=sid[a],t=sid[b],v=round(v,2)) for v,a,b in far]
for e in edges: del e['r'] # relationship labels stay in data/, not on the site
open('site/data.js','w').write('window.DATA='+json.dumps(dict(nodes=list(nodes.values()),edges=edges,sim=sim,aff=aff,themes=tn,stats=S),ensure_ascii=False,separators=(',',':'))+';')
json.dump(S,open('corpus/stats.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__':
    for k,v in S.items(): print(k,':',json.dumps(v,ensure_ascii=False),'\n')
    print(os.path.getsize('site/data.js')//1024,'KB')
