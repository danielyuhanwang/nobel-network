import json
d=json.loads(open('site/data.js').read()[12:-1]);id={n['n']:n['id'] for n in d['nodes']}
A=lambda n,t=None:f'<a href="index.html#{id[n]}">{t or n}</a>'
head=lambda t,cur,desc:f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><meta name="description" content="{desc}">
<link rel="icon" href="data:,"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter+Tight:wght@300;400;500&display=swap"><link rel="stylesheet" href="style.css"></head>
<body>
<header><div class="brand"><h1><a href="index.html">The Nobel Network</a></h1></div>
<nav aria-label="Pages"><a href="method.html"{' aria-current="page"' if cur=='m' else ''}>Methodology</a><a href="facts.html"{' aria-current="page"' if cur=='f' else ''}>Facts</a></nav></header>
<article>
'''
foot='\n</article>\n</body></html>\n'
method=head("Methodology",'m',"How the map was made.")+"""<h1>Methodology</h1>
<p>Visualizations are created from speeches and lectures taken from the Nobel Prize website, which includes transcriptions for 101 out of 123 winners in literature. Any writer’s name in a lecture or banquet speech at least once was considered a mention. A line connects a laureate to each writer named. In both networks, the area of each circle is proportional to the number of laureates who have mentioned that writer. In References, circles can also be sized by the number of writers each laureate names. Writers whom no laureate has mentioned appear as small dots. Blue lines indicate laureates who have named one another.</p>
<p>The Similarity network was built through comparing cosine similarity of text embeddings (all-mpnet-base-v2) on the Nobel lectures. Then, groupings were conducted through the Leiden community detection algorithm that analyzed a network linking each lecture with its five most similar lectures.</p>
<p>Authors are placed at their approximate birthplaces from Wikidata on The Map.</p>"""+foot
open('site/method.html','w').write(method)

# ---- facts: everything below is counted from site/data.js
import collections
N={n['id']:n for n in d['nodes']};P={(e['s'],e['t']) for e in d['edges']}
out,inn=collections.defaultdict(set),collections.defaultdict(set)
for s,t in P: out[s].add(t);inn[t].add(s)
deg=lambda q:len(out[q]|inn[q]);La=sorted((q for q in N if N[q]['y']),key=lambda q:(N[q]['y'],N[q]['n']))
a=lambda q:A(N[q]['n']);many=lambda S:(lambda x:x[0] if len(x)==1 else ', '.join(x[:-1])+' and '+x[-1])([a(q) for q in S])
def top(f,k=10):
    r=sorted(N,key=lambda q:(-f(q),N[q]['n']));cut=f(r[k-1]);return [(q,f(q)) for q in r if f(q)>=cut]
table=lambda h,rows,c='':f'<table class="{c}"><thead><tr>'+''.join(f'<th>{x}</th>' for x in h)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table>'
lec=[q for q in La if 'L' in N[q]['h']];sp=[q for q in La if N[q]['h']=='S'];no=[q for q in La if not N[q]['h']]
low=lambda S,k:[q for q in S if deg(q)==k]
tri={}
for x,y in sorted(P,key=lambda p:(N[p[0]]['y'],N[p[1]]['y'] or 0)):
    if N[y]['y']:
        for z in out[y]&out[x]: tri.setdefault(frozenset((x,y,z)),(x,y,z))
full=sorted((t for t in tri.values() if N[t[2]]['y']),key=lambda t:(N[t[0]]['y'],N[t[1]]['n'],N[t[2]]['n']))
third=collections.Counter(t[2] for t in tri.values());(d1,n1),(d2,n2)=third.most_common(2);assert n1>n2
co=collections.Counter(frozenset((x,y)) for s in out for x in out[s] for y in out[s] if x<y);(pair,np),(_,np2)=co.most_common(2);assert np>np2
first=max(N,key=deg);assert not inn[first]
facts=head("Facts",'f',"Counts from the network.")+f"""<h1>Facts</h1>
<p>Two writers are connected when one names the other in a Nobel lecture or banquet speech. The network has {len(N)} writers and {len({frozenset(p) for p in P}):,} connections. {len({s for s,_ in P})} of the {len(La)} laureates name at least one writer.</p>
<h2>Most connections</h2>
<p>{a(first)} has the most, with {deg(first)}. All of them are writers named in the {N[first]['y']} lecture.</p>
{table(('Named by the most laureates','Laureates'),[(a(q),k) for q,k in top(lambda q:len(inn[q]))],'n')}
{table(('Name the most writers','Writers named'),[(a(q),k) for q,k in top(lambda q:len(out[q]))],'n')}
<h2>Fewest connections</h2>
<p>{len(lec)} laureates gave a lecture. {many(low(lec,0))} have no connections. {many(low(lec,1))} have one each.</p>
<p>{len(sp)} laureates gave only a banquet speech. {len(low(sp,0))} have no connections: {many(low(sp,0))}.</p>
<p>The other {len(no)} laureates have no lecture or speech available, so they can only be named by others. {len(low(no,0))} have no connections: {many(low(no,0))}.</p>
<h2>Triads</h2>
<p>In a triad, one laureate names a second, and both name the same third writer. There are {len(tri)}. In {len(full)} of them, all three are laureates:</p>
{table(('Laureate','Names','Both name'),[tuple(map(a,t)) for t in full])}
<p>{a(d1)} is the third writer in {n1} triads, more than anyone else.</p>
<p>{many(sorted(pair,key=lambda q:N[q]['n']))} are named together most often, by {np} of the same laureates.</p>"""+foot
open('site/facts.html','w').write(facts)
