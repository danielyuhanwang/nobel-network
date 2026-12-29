"""Reverse check: known author surnames and famous titles that appear in a text but are not in the table."""
import re, collections, importlib.util, pathlib, unicodedata
R = pathlib.Path(__file__).resolve().parent
def imp(n):
    s = importlib.util.spec_from_file_location('m', R/n); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
M = imp('04_match.py'); docs, out, miss = M.run()
fold = lambda t: ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c))
have = collections.defaultdict(set)
for o in out: have[o['year'], o['slug'], o['kind']].add(o['author'])
names = {o['author'] for o in out} | {m['author'] for m in miss}
EXTRA = {'Homer': 'Ulysses|Achilles|Iliad|Odyssey', 'Miguel de Cervantes': 'Qui[xj]ote|Cervantes', 'William Shakespeare': 'Hamlet|Lear\\b|Macbeth|Othello|Prospero|Caliban', 'Leo Tolstoy': 'War and Peace|Karenin', 'Sophocles': 'Oedipus|Antigone', 'Virgil': 'Aeneid|Vergil|Virgil', 'Daniel Defoe': 'Crusoe|Moll Flanders', 'Dante Alighieri': 'Dante|Divine Comedy|Inferno', 'Johann Wolfgang von Goethe': 'Faust|Goethe|Werther', 'Franz Kafka': 'Kafka', 'Cao Xueqin': 'Red Chamber|Red Mansions', 'Murasaki Shikibu':'Genji|Murasaki','X-missing':'Euripides|Aeschylus|Hesiod|Cicero|Catullus|Sartre|Beauvoir|Pushkin|Gogol|Turgenev|Pasternak|Bulgakov|Gorky|Heine\\b|Nerval|Apollinaire|Verlaine|Lautr|Boccaccio|Milton|Donne|Byron|Coleridge|Whitman|Emerson|Hawthorne|Plath|Pound|Bishop|Akutagawa|Tanizaki|Mishima|Basho|Bash[oō]|Confucius|Laozi|Mencius|Zhuangzi|Li Bai|Li Po|Scheherazade|Arabian Nights|Thousand and One|Hafiz|Ferdowsi|Tagore|Gorki|Benjamin|Arendt|Bachmann|Bernhard\\b|Musil|Svevo|Calvino|Pavese|Pirandello|Leopardi|Carducci|Unamuno|Darwin|Einstein|Pascal|Bergson|Kierkegaard|Schopenhauer|Lucretius|Epictetus|Marcus Aurelius|Gide\\b|Claudel|Aragon\\b|[EÉ]luard|Char\\b|Kipling|Woolf|Lawrence|Hardy|Austen|Bront|Verne|Dumas|Stevenson|Twain|Steinbeck|Carver|Bellow|Roth\\b|Salinger|Lorca|Neruda|Mistral|Carroll|Alice in|Collodi|Pinocchio|Saint-Exup|Tolkien|Orwell|Huxley|Zola'}
for (y, s, k), P in docs.items():
    t = fold(' '.join(p for _, p in P)); add = []
    for n in names:
        if n in have[y, s, k] or n.split()[-1].lower() == s: continue
        rx = r'\b'+re.escape(fold(n.split()[-1]))+r'\b'
        if n in EXTRA: rx += '|'+EXTRA[n]
        m = re.search(rx, t)
        if m: add.append(f"{n} «{t[max(0,m.start()-45):m.end()+30]}»")
    listed = ' '.join(fold(o['rx']+o['author']) for o in out if (o['year'], o['slug'], o['kind']) == (y, s, k))
    for m in {m[0]: m for m in re.finditer(r'\b(?:'+EXTRA['X-missing']+')', t)}.values():
        if m[0] not in listed: add.append(f"?{m[0]} «{t[max(0,m.start()-45):m.end()+30]}»")
    if add: print(y, s, k[0], ' | '.join(add))
