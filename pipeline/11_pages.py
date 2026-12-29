import json
d=json.loads(open('site/data.js').read()[12:-1]);id={n['n']:n['id'] for n in d['nodes']}
A=lambda n,t=None:f'<a href="index.html#{id[n]}">{t or n}</a>'
head=lambda t,cur,desc:f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><meta name="description" content="{desc}">
<link rel="icon" href="data:,"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter+Tight:wght@300;400;500&display=swap"><link rel="stylesheet" href="style.css"></head>
<body>
<header><div class="brand"><h1><a href="index.html">The Nobel Network</a></h1></div>
<nav aria-label="Pages"><a href="method.html"{' aria-current="page"' if cur=='m' else ''}>Methodology</a></nav></header>
<article>
'''
foot='\n</article>\n</body></html>\n'
method=head("Methodology",'m',"How the map was made.")+"""<h1>Methodology</h1>
<p>Visualizations are created from speeches and lectures taken from the Nobel Prize website, which includes transcriptions for 101 out of 123 winners in literature. Any writer’s name in a lecture or banquet speech at least once was considered a mention. A line connects a laureate to each writer named. In both networks, the area of each circle is proportional to the number of laureates who have mentioned that writer. Writers whom no laureate has mentioned appear as small dots. Blue lines indicate laureates who have named one another.</p>
<p>The Similarity network was built through comparing cosine similarity of text embeddings (all-mpnet-base-v2) on the Nobel lectures. Then, groupings were conducted through the Leiden community detection algorithm that analyzed a network linking each lecture with its five most similar lectures.</p>
<p>Authors are placed at their approximate birthplaces from Wikidata on The Map.</p>"""+foot
open('site/method.html','w').write(method)
