"""High-recall name candidates: spaCy PERSON/WORK/NORP entities plus every capitalised run that is not
sentence-initial. Output is read by a human/LLM reviewer, who writes data/references.tsv."""
import json, re, pathlib, collections, spacy
ROOT = pathlib.Path(__file__).resolve().parent.parent
BOIL = re.compile(r"^(\* ?Disclaimer|Every effort|Translat|English|Nobel Lecture|©|Copyright|\*? ?Manuscript|Listen to|The interview text|The 20\d\d Nobel Lecture)|(delivered|held|recorded) (his|her|on)\b.{0,40}(Nobel|lecture)|was pre-recorded|speech at the Nobel Banquet", re.I)
def clean(d):
    return [(i, p) for i, p in enumerate(d['paras']) if not (BOIL.search(p) and (i < 4 or i > len(d['paras'])-6) and len(p) < 900)]
if __name__ == '__main__':
    docs = [d for d in json.loads((ROOT/'corpus/docs.json').read_text())
            if not re.search(r'did not (deliver|submit)|No lecture was', ' '.join(d['paras'])[:200])]
    nlp = spacy.load('en_core_web_lg', disable=['lemmatizer'])
    CAP = re.compile(r"(?<![.!?:“\"‘'’—–] )(?<!^)\b[A-ZÀ-ÞŁŚŻČŠŽ][\w’'\-]+(?:[ ](?:(?:de|la|von|van|der|di|da|del|du|le|of|the|ibn|al)[ ])*[A-ZÀ-ÞŁŚŻČŠŽ][\w’'\-\.]*)*")
    out = []
    for d in docs:
        c = collections.Counter(); ps = clean(d)
        for (i, p), doc in zip(ps, nlp.pipe([p for _, p in ps])):
            seen = {e.text for e in doc.ents if e.label_ in ('PERSON', 'WORK_OF_ART')}
            seen |= {m[0] for m in CAP.finditer(p)} if d['lang'] == 'en' else set()
            drop = {e.text.replace('the ', '') for e in doc.ents if e.label_ in ('GPE', 'DATE', 'LANGUAGE', 'TIME', 'ORDINAL', 'CARDINAL', 'LOC')}
            for s in seen - drop: c[re.sub(r"[’']s$", '', s.strip(' .,“”"'))] += 1
        out.append(dict(year=d['year'], slug=d['slug'], kind=d['kind'], names=c.most_common()))
    (ROOT/'corpus/candidates.json').write_text(json.dumps(out, ensure_ascii=False))
    print(len(docs), 'texts', collections.Counter(d['kind'] for d in docs))
