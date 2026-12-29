"""Embed each laureate's principal address (lecture, else an English banquet speech of 250+ words) in ~180-word chunks."""
import json, re, sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import textutil as U
from sentence_transformers import SentenceTransformer
R = U.ROOT; docs = U.load()
lect = {(d['year'], d['slug']) for d in docs if d['kind'] == 'lecture'}
sel, chunks, owner = [], [], []
for d in docs:
    if d['lang'] != 'en' or (d['kind'] == 'speech' and (d['year'], d['slug']) in lect): continue
    P = [p for _, p in U.clean(d)]; w = sum(len(p.split()) for p in P)
    if w < 250: continue
    sel.append(dict(year=d['year'], slug=d['slug'], kind=d['kind'], words=w)); cur = []
    for s in re.split(r'(?<=[.!?…»”])\s+', ' '.join(P)):
        cur += s.split()
        if len(cur) >= 180: chunks.append(' '.join(cur[:320])); owner.append(len(sel)-1); cur = []
    if len(cur) > 40 or owner[-1:] != [len(sel)-1]: chunks.append(' '.join(cur)); owner.append(len(sel)-1)
m = SentenceTransformer('sentence-transformers/all-mpnet-base-v2')
E = m.encode(chunks, batch_size=32, normalize_embeddings=True, show_progress_bar=False)
np.savez(R/'corpus/emb.npz', E=E, owner=np.array(owner)); (R/'corpus/emb_docs.json').write_text(json.dumps(sel)); (R/'corpus/chunks.json').write_text(json.dumps(chunks, ensure_ascii=False))
print(len(sel), 'addresses,', len(chunks), 'chunks', E.shape, m.device)
