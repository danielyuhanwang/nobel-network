# The Republic of Letters

Which writers do Nobel laureates in Literature name in their lectures and banquet speeches?

Open `site/index.html` in a browser. It is a static site with no build step, so the `site/` folder can go on GitHub Pages or Vercel as it is.

- `site/` map and method page. `method.html` is written by `pipeline/11_pages.py`; edit it there.
- `data/` hand-made tables: which writers each laureate names, how, one-line paraphrases (no longer shown on the site), and Wikidata corrections.
- `pipeline/` numbered scripts, run in order from this folder. After editing `data/`, run 04, 07, 08, 10, 11 and 12.
- `pipeline/12_check.py` checks the main findings against the data, and that the only sentences quoted come from texts the Nobel site marks as out of copyright.
- `corpus/` downloaded lectures, not committed: the texts are © The Nobel Foundation. Rebuild with 01 and 02.

    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
    .venv/bin/python pipeline/10_analyze.py
- `republic-of-letters.html` is the whole site (map and method) in one file, made by `pipeline/13_standalone.py`. Rerun it after any change to `site/`.
