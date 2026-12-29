# The Nobel Network

Which writers do Nobel laureates in Literature name in their lectures and banquet speeches?

Open `site/index.html` in a browser. It is a static site with no build step, so the `site/` folder can go on GitHub Pages or Vercel as it is.

- `site/` map, methodology and facts pages. `method.html` and `facts.html` are written by `pipeline/11_pages.py`; edit them there.
- `data/` hand-made tables: which writers each laureate names, how, one-line paraphrases (no longer shown on the site), and Wikidata corrections.
- `pipeline/` numbered scripts, run in order from this folder. After editing `data/`, run 04, 07, 08, 10, 11 and 12.
- `pipeline/08_places.py` adds birthplaces for the Map view (Wikidata, with hand corrections in `data/places_overrides.txt`). It reads `site/data.js`, so run 10, then it, then 10 again. `pipeline/08_world.py` makes the outline in `site/world.js` from Natural Earth (public domain).
- `pipeline/12_check.py` checks the main findings against the data, and that no lecture sentences are copied onto the site.
- `corpus/` downloaded lectures, not committed: the texts are © The Nobel Foundation. Rebuild with 01 and 02.

    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
    .venv/bin/python pipeline/10_analyze.py
- `nobel-network.html` is the whole site (map, methodology and facts) in one file, made by `pipeline/13_standalone.py`. Rerun it after any change to `site/`.
