import json, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
BOIL = re.compile(r"^(\* ?Disclaimer|Every effort|Translat|English|Nobel Lecture|©|Copyright|\*? ?Manuscript|Listen to|The interview text|The 20\d\d Nobel Lecture|\(Translation\)|As the Laureate was unable)|(delivered|held|recorded) (his|her|on)\b.{0,60}(Nobel|lecture)|was pre-recorded|speech at the Nobel Banquet", re.I)
# Banquet pages often close with an academician's remarks ABOUT the laureate. Those are not the laureate's words.
OTHER = re.compile(r"^(Prior to the (two )?speech|The speech of the laureate was preceded|Prior to Mr\. Yeats)")
def load():
    return [d for d in json.loads((ROOT/'corpus/docs.json').read_text())
            if not re.search(r'did not (deliver|submit)|No lecture was', ' '.join(d['paras'])[:200])]
def clean(d):
    """[(paragraph index, text)] in the laureate's own voice"""
    P = list(enumerate(d['paras']))
    if d['slug'] == 'maeterlinck': return []          # spoken by the Belgian minister, not the laureate
    if d['slug'] == 'yeats' and d['kind'] == 'speech': return P[1:2]   # the academician's remarks follow and quote Yeats himself
    cut = next((i for i, p in P if OTHER.match(p)), len(P))
    return [(i, p) for i, p in P[:cut] if not (BOIL.search(p) and (i < 4 or i > len(P)-6) and len(p) < 900)]
