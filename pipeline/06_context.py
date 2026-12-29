"""Print each reference in context for the relationship review (local only: the texts are copyrighted)."""
import importlib.util, pathlib, sys
R = pathlib.Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('m', R/'04_match.py'); M = importlib.util.module_from_spec(s); s.loader.exec_module(M)
docs, out, _ = M.run(); W = int(sys.argv[3]) if len(sys.argv) > 3 else 95; cur = None
for o in out:
    if not int(sys.argv[1]) <= o['year'] <= int(sys.argv[2]): continue
    k = (o['year'], o['slug'], o['kind'])
    if k != cur: print(f"\n## {k[0]} {k[1]} {k[2][0].upper()}"); cur = k
    P = dict(docs[k]); i, a, m = o['hits'][0]
    print(f"{o['author']} x{len(o['hits'])}: {P[i][max(0,a-W):a+len(m)+W]}")
