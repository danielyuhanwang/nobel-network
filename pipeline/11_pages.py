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

# ---- facts: everything below is counted from site/data.js, corpus/docs.json (word counts) and corpus/pairs.json (similarity of every two lectures)
import collections,itertools,networkx as nx
from statistics import mean,median
N={n['id']:n for n in d['nodes']};P={(e['s'],e['t']) for e in d['edges']};nm=lambda q:N[q]['n']
out,inn={q:set() for q in N},{q:set() for q in N}
for s,t in P: out[s].add(t);inn[t].add(s)
G=nx.Graph();G.add_nodes_from(N);G.add_edges_from(sorted(P))
S=nx.Graph();S.add_edges_from((e['s'],e['t']) for e in d['sim'])
La=[q for q in N if N[q]['y']]
lk={N[q]['lk']:q for q in La};words={'L':{},'S':{}}
for x in json.load(open('corpus/docs.json')):
    q,k=lk[f"{x['year']}/{x['slug']}"],x['kind'][0].upper()
    if k in N[q]['h']: words[k][q]=x['words']        # skips the pages that only say no lecture was given
def measures(H):
    ev=nx.eigenvector_centrality(H,max_iter=10000,tol=1e-10);m=max(ev.values())
    return dict(deg=dict(H.degree()),tri=nx.triangles(H),bt={q:round(100*v,2) for q,v in nx.betweenness_centrality(H).items()},ev={q:round(v/m,3) for q,v in ev.items()})
M,MS=measures(G),measures(S)
BT='The share of shortest routes between other writers that pass through this one.';EV='High when a writer is connected to others who are themselves well connected. The highest is set to 1.'
sorts={'r':[('Most connections','Connections','Writers this one names or is named by.',M['deg']),
 ('Names the most writers','Writers named','Laureates with a lecture or banquet speech.',{q:len(out[q]) for q in La if N[q]['h']}),
 ('Named by the most laureates','Laureates','',{q:len(inn[q]) for q in N}),
 ('Most triads','Triads','Triads that include this writer.',M['tri']),
 ('Longest lecture','Words','Words in the English text.',words['L']),
 ('Longest banquet speech','Words','Words in the English text.',words['S']),
 ('Betweenness centrality','Betweenness',BT,M['bt']),('Eigenvector centrality','Eigenvector',EV,M['ev'])],
's':[('Most connections','Connections','Lectures linked to this one.',MS['deg']),
 ('Most triads','Triads','Triads that include this lecture.',MS['tri']),
 ('Longest lecture','Words','Words in the English text.',words['L']),
 ('Betweenness centrality','Betweenness',BT.replace('writers','lectures'),MS['bt']),('Eigenvector centrality','Eigenvector',EV.replace('a writer','a lecture').replace('others who','others that'),MS['ev'])]}
fmt=lambda h,v:f'{v:.2f}%' if h=='Betweenness' else f'{v:.3f}' if h=='Eigenvector' else f'{v:,}'
def ranked(h,V):
    r=sorted(V,key=lambda q:(-V[q],nm(q)));k=0;o=[]
    for i,q in enumerate(r):
        if not i or V[q]!=V[r[i-1]]: k=i+1
        o.append([k,q,fmt(h,V[q])])
    return o
data={v:[dict(h=h,x=x,r=ranked(h,V)) for _,h,x,V in L] for v,L in sorts.items()}
a=lambda q:A(nm(q));b=lambda q:f'<a href="index.html?view=similarity#{q}">{nm(q)}</a>'
def table(h,rows,num=(),show=None,id=''):
    c=lambda i:' class="num"' if i in num else ''
    t=f'<div class="tw"><table{id and f""" id="{id}" """}><thead><tr>'+''.join(f'<th{c(i)}>{x}</th>' for i,x in enumerate(h))+'</tr></thead><tbody>'+''.join(f'<tr{" hidden" if show and j>=show else ""}>'+''.join(f'<td{c(i)}>{x}</td>' for i,x in enumerate(r))+'</tr>' for j,r in enumerate(rows))+'</tbody></table></div>'
    return t+(f'<button type="button" class="more" data-all="{len(rows)}">Show all {len(rows)}</button>' if show and len(rows)>show else '')
pick=lambda id,o:f'<p class="pick"><label>Sort by <select id="{id}">'+''.join(f'<option value="{i}">{x}</option>' for i,x in enumerate(o))+'</select></label></p>'
rank=lambda v:pick('sort-'+v,[x[0] for x in sorts[v]])+f'<p class="note" id="note-{v}"></p><div class="tw"><table><thead><tr><th class="rk"></th><th>Writer</th><th class="num" id="head-{v}"></th></tr></thead><tbody id="rank-{v}"></tbody></table></div><button type="button" class="more" id="more-{v}"></button>'
minus=lambda v:f'{v:.2f}'.replace('-','−')
# triads: in References, x names y and both name z; in Similarity, three lectures all linked
tri={}
for x,y in sorted(P,key=lambda p:(N[p[0]]['y'],N[p[1]]['y'] or 0,p)):
    if N[y]['y']:
        for z in sorted(out[y]&out[x]): tri.setdefault(frozenset((x,y,z)),(x,y,z))
trir=sorted(tri.values(),key=lambda t:(not N[t[2]]['y'],N[t[0]]['y'],nm(t[1]),nm(t[2])));full=sum(bool(N[t[2]]['y']) for t in trir)
sc={frozenset(x[:2]):x[2] for x in json.load(open('corpus/pairs.json'))}
tris=[sorted(t,key=lambda q:N[q]['y']) for t in itertools.combinations(sorted(S),3) if all(S.has_edge(*p) for p in itertools.combinations(t,2))]
avg=lambda t:mean(sc[frozenset(p)] for p in itertools.combinations(t,2));tris.sort(key=avg,reverse=True)
# regions and languages
T=sorted({n['t'] for n in N.values()});inT=lambda t,Q:[q for q in Q if N[q]['t']==t];one=lambda v:f'{v:.1f}'
rr,rs=[],[]
for t in T:
    l=inT(t,La);k=[len(out[q]) for q in l if N[q]['h']];s=inT(t,S)
    rr.append((t,len(l),one(mean(k)) if k else '–',f'{median(k):g}' if k else '–',sum(bool(inn[q]) for q in inT(t,N))))
    if s: rs.append((t,len(s),f"{round(mean(words['L'][q] for q in s)):,}",one(mean(S.degree(q) for q in s)),f'{100*sum(N[x]["t"]==t for q in s for x in S[q])/sum(S.degree(q) for q in s):.0f}%'))
rr.sort(key=lambda r:(-r[1],r[0]));rs.sort(key=lambda r:(-r[1],r[0]))
# near and far
def far(H,Q):
    L=dict(nx.all_pairs_shortest_path_length(H));p=[(L[x][y],x,y) for x,y in itertools.combinations(sorted(Q),2) if y in L[x]];m=max(p)[0]
    return m,sorted((sorted(t[1:],key=nm) for t in p if t[0]==m),key=lambda t:(nm(t[0]),nm(t[1])))
main=max(nx.connected_components(G),key=len)
(f1,w1),(f2,w2)=far(G,N),far(G,La);assert len(w1)==len(w2)==1
way=lambda p:', '.join(map(a,min(nx.all_shortest_paths(G,*p),key=lambda r:[nm(q) for q in r])))
share=sorted(((len(out[x]&out[y]),*sorted((x,y),key=nm)) for x,y in itertools.combinations(sorted(out),2)),key=lambda t:(-t[0],nm(t[1]),nm(t[2])));share=[t for t in share if t[0]>=share[4][0]]
f3,w3=far(S,S);order=sorted(sc,key=sc.get)
pairs=lambda K:[(*map(b,sorted(k,key=nm)),minus(sc[k])) for k in K]
mut={frozenset(p) for p in P if p[::-1] in P};assert len(mut)==1;m1,m2=sorted(*mut,key=lambda q:N[q]['y'])
munro=lk['2013/munro']
facts=head("Facts",'f',"Counts from the network.")+f"""<h1>Facts</h1>
<div class="pills" role="group" aria-label="Network"><button type="button" data-v="r" aria-pressed="true">References</button><button type="button" data-v="s" aria-pressed="false">Similarity</button></div>
<section id="facts-r">
<p>Two writers are connected when one names the other in a Nobel lecture or banquet speech. The network has {len(N)} writers and {G.number_of_edges():,} connections. {sum(map(bool,out.values()))} of the {len(La)} laureates name at least one writer.</p>
<h2>Ranking</h2>
{rank('r')}
<h2>Triads</h2>
<p>In a triad, one laureate names a second, and both name the same third writer. There are {len(trir)}. In {full} of them, all three are laureates, and these are listed first.</p>
{table(('Laureate','Names','Both name'),[tuple(map(a,t)) for t in trir],show=full)}
<h2>Regions and languages</h2>
<p>The average and median count the writers named by each laureate who has a lecture or banquet speech. The last column counts the writers from each region or language whom a laureate names.</p>
{pick('reg-r',['Laureates','Names, average','Names, median','Writers named'])}
{table(('Region or language','Laureates','Names, average','Names, median','Writers named'),rr,(1,2,3,4),id='regions-r')}
<h2>Closest</h2>
<p>These laureates name the most writers in common.</p>
{table(('Laureate','Laureate','Writers in common'),[(a(x),a(y),k) for k,x,y in share],(2,))}
<h2>Furthest apart</h2>
<p>Distance is the smallest number of connections between two writers. It is counted among the {len(main)} writers who are all joined together.</p>
<p>{a(w1[0][0])} and {a(w1[0][1])} are the furthest apart, at {f1} connections. A shortest route is {way(w1[0])}.</p>
<p>{a(w2[0][0])} and {a(w2[0][1])} are the furthest apart of the laureates, at {f2} connections. A shortest route is {way(w2[0])}.</p>
<h2>Naming each other</h2>
<p>The only laureates who name each other are {a(m1)} and {a(m2)}.</p>
</section>
<section id="facts-s" hidden>
<p>Each lecture is linked to the five lectures most similar to it. The network has {len(S)} lectures and {S.number_of_edges()} links. Banquet speeches are not included.</p>
<h2>Ranking</h2>
{rank('s')}
<h2>Triads</h2>
<p>In a triad, three lectures are all linked to one another. There are {len(tris)}. The most similar are listed first.</p>
{table(('Lecture','Lecture','Lecture','Average similarity'),[(*map(b,t),minus(avg(t))) for t in tris],(3,),show=full)}
<h2>Regions and languages</h2>
<p>The last column is the share of links that go to a lecture from the same region or language.</p>
{pick('reg-s',['Lectures','Words, average','Links, average','Same region'])}
{table(('Region or language','Lectures','Words, average','Links, average','Same region'),rs,(1,2,3,4),id='regions-s')}
<h2>Most similar lectures</h2>
<p>Similarity runs from −1 to 1.</p>
{table(('Lecture','Lecture','Similarity'),pairs(order[:-6:-1]),(2,))}
<h2>Most different lectures</h2>
{table(('Lecture','Lecture','Similarity'),pairs(order[:5]),(2,))}
<p>{b(munro)}’s lecture is a recorded conversation, so its text includes the interviewer’s words.</p>
<h2>Furthest apart</h2>
<p>Distance is the smallest number of links between two lectures. The furthest apart are {f3} links from each other. {len(w3)} pairs are at this distance.</p>
{table(('Lecture','Lecture'),[tuple(map(b,p)) for p in w3])}
</section>
<script>(()=>{{const D={json.dumps(data,ensure_ascii=False,separators=(',',':'))},W={json.dumps({q:nm(q) for q in N},ensure_ascii=False,separators=(',',':'))},TOP=15,$=i=>document.getElementById(i);
for(const v of ['r','s']){{
  let all=false;const s=$('sort-'+v),m=$('more-'+v),show=()=>{{const o=D[v][s.value],r=all?o.r:o.r.slice(0,TOP);
    $('note-'+v).textContent=o.x;$('note-'+v).hidden=!o.x;$('head-'+v).textContent=o.h;m.textContent=all?'Show fewer':'Show all '+o.r.length;
    $('rank-'+v).innerHTML=r.map(([k,q,n])=>`<tr><td class="rk">${{k}}</td><td><a href="index.html${{v==='s'?'?view=similarity':''}}#${{encodeURIComponent(q)}}">${{W[q]}}</a></td><td class="num">${{n}}</td></tr>`).join('')}};
  s.onchange=()=>{{all=false;show()}};m.onclick=()=>{{all=!all;show()}};show();
  const g=$('reg-'+v),B=$('regions-'+v).tBodies[0],val=(r,i)=>{{const x=parseFloat(r.cells[i].textContent.replace(',',''));return isNaN(x)?-1:x}},sort=()=>{{const i=+g.value+1;[...B.rows].sort((x,y)=>val(y,i)-val(x,i)||x.cells[0].textContent.localeCompare(y.cells[0].textContent)).forEach(r=>B.append(r))}};
  g.onchange=sort;sort()}}
document.querySelectorAll('.more[data-all]').forEach(b=>{{const R=[...b.previousElementSibling.querySelectorAll('tbody tr')].filter(r=>r.hidden);b.onclick=()=>{{const o=R[0].hidden;R.forEach(r=>r.hidden=!o);b.textContent=o?'Show fewer':'Show all '+b.dataset.all}}}});
/* a writer's name opens their panel here, over the page */
const box=$('facts-r').parentElement,card=document.createElement('aside');card.id='card';card.hidden=true;card.setAttribute('aria-live','polite');box.after(card);let from=null,mode='references';
const show=id=>{{card.innerHTML=writer(N.get(id),{{mode}});card.hidden=false;card.scrollTop=0;card.querySelector('h2').focus({{preventScroll:true}})}},shut=()=>{{if(card.hidden)return;card.hidden=true;from?.isConnected&&from.focus({{preventScroll:true}})}};
box.addEventListener('click',e=>{{const l=e.target.closest('a[href^="index.html"][href*="#"]');if(!l||e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();e.stopPropagation();from=l;mode=l.getAttribute('href').includes('similarity')?'similarity':'references';show(decodeURIComponent(l.getAttribute('href').split('#')[1]))}});
card.addEventListener('click',e=>{{e.stopPropagation();const b=e.target.closest('[data-id]');if(b)show(b.dataset.id);else if(e.target.closest('.close'))shut()}});
document.addEventListener('keydown',e=>{{if(e.key==='Escape')shut()}});
const P=[...document.querySelectorAll('.pills button')],own=!document.body.classList.contains('map'),go=v=>{{card.hidden=true;P.forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===v));$('facts-r').hidden=v!=='r';$('facts-s').hidden=v!=='s'}};
P.forEach(b=>b.onclick=()=>{{go(b.dataset.v);if(own)history.replaceState(null,'',b.dataset.v==='s'?'#similarity':location.pathname)}});if(own&&location.hash==='#similarity')go('s')}})()</script>"""+foot.replace('</body>','<script src="data.js"></script><script src="panel.js"></script></body>')
open('site/facts.html','w').write(facts)
