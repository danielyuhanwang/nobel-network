"""Assign each author and laureate a literary tradition (country rule + hand overrides), role and birth/death."""
import json, re, pathlib, unicodedata, collections
R = pathlib.Path(__file__).resolve().parent.parent
W = json.loads((R/'corpus/wikidata.json').read_text())
T = {'British & Irish': 'United Kingdom|Kingdom of England|Great Britain|Ireland|Irish Free State|Wales|Scotland', 'North American': 'United States|Canada', 'French': 'France|Belgium|Republic of Geneva',
 'German-language': 'German|Prussia|Austria|Switzerland|Württemberg|Saxony|Holy Roman|Saxe|Brunswick|Cisleithania', 'Nordic': 'Sweden|Norway|Denmark|Iceland|Finland|Schleswig',
 'Russian & East European': 'Soviet|Russia|Poland|Polish|Hungary|Czech|Romania|Belarus|Lithuania|Yugoslavia|Habsburg|Bulgaria', 'Classical antiquity': 'Ancient Rome|Athens|Ephesus|Halicarnassus|Ionian|Boeotian|Mytilene|Sparta|Byzantine',
 'Southern European': 'Spain|Castile|Valencia|Portugal|Ital|Venice|Florence|Siena|Naples|Sardinia|Greece',
 'Latin American & Caribbean': 'Mexico|Argentina|Chile|Colombia|Peru|Venezuela|Guatemala|Brazil|Nicaragua|El Salvador|Uruguay|Paraguay|Bolivia|Ecuador|Honduras|Dominican|Dominica|Cuba|Haiti|Trinidad|Saint Lucia|Spanish Empire',
 'Asian': 'Japan|China|dynasty|Chu|India|British Raj|Korea|Ashikaga|Taiwan|Tibet', 'African & Middle Eastern': 'South Africa|Nigeria|Kenya|Malawi|Lesotho|Cameroon|Ivory|Morocco|Mauritius|Somalia|Djibouti|Lebanon|Egypt|Turkey|Israel|Ottoman|Zimbabwe|Tanzania|Zanzibar'}
OV = {'Classical antiquity': "Aesop;Archilochus;Aristotle;Democritus;Protagoras;Augustine of Hippo;Plotinus;Plutarch;Homer;Romanos the Melodist",
 'Southern European': "C. P. Cavafy;Adamantios Korais;Yannis Makriyannis;Rigas Feraios;Andreas Kalvos;Giovanni della Casa;Giuseppe Parini;Ludovico Ariosto;Thomas Aquinas;Fernando Arrabal;George Seferis;Odysseas Elytis;Dante Alighieri",
 'Latin American & Caribbean': "Bernal Díaz del Castillo;Aimé Césaire;Édouard Glissant;Patrick Chamoiseau;René Depestre;Guillermo Cabrera Infante;José Martí;Alejo Carpentier;José María Heredia;Juan Carlos Onetti;Jorge Edwards;Mario Vargas Llosa;Rafael Landívar;Julio Cortázar;V. S. Naipaul;Jean Rhys;Manuel Fabri;Andrés de Guevara;Octavio Paz",
 'African & Middle Eastern': "Abdourahman Waberi;Mongo Beti;Breyten Breytenbach;Al-Ma'arri;Kahlil Gibran;Rumi;Vénus Khoury-Ghata;Malcolm de Chazal;J. M. Coetzee;Doris Lessing;Abdulrazak Gurnah;Jaki Seroke;Shmuel Agnon;Danyèl Waro;Maimonides;Albert Camus-no",
 'Russian & East European': "Joseph Brodsky;Czesław Miłosz;Israel Joshua Singer;Aaron Zeitlin;Roman Jakobson;Milan Kundera;Mikhail Bakunin;Nachman of Breslov;Attila József;Ernő Szabó;Imre Simonyi;Péter Hajnóczy;Max Nordau;John Amos Comenius;Isaac Bashevis Singer;Imre Kertész;László Krasznahorkai;Svetlana Alexievich;Ivan Bunin;Wisława Szymborska",
 'French': "Emil Cioran;Eugène Ionesco;Jean-Jacques Rousseau;Germaine de Staël;Oscar Milosz;Claude Lévi-Strauss;Paul Verlaine;Rashi;Sebastian Castellio;Jean Meyer;Déwé Gorodey;Gao Xingjian-no;Henri Martineau;Claude Simon",
 'German-language': "Franz Kafka;Rainer Maria Rilke;Paul Celan;Thomas Mann;Hermann Broch;Hermann Hesse;Lion Feuchtwanger;Alfred Döblin;Theodor Adorno;Karl Bühler;Friedrich Schelling;Nelly Sachs;Vicki Baum;Erich Maria Remarque;Johannes R. Becher;Elias Canetti;Oskar Pastior;Herta Müller;Rosa Luxemburg;Brothers Grimm;Martin Buber;Baruch Spinoza-no;Karl Marx;Friedrich Engels;Sigmund Freud;Edgar Wind;Ernst Gombrich;Günter Grass;Carl Friedrich von Weizsäcker",
 'North American': "T. S. Eliot;Elizabeth Bishop;Mark Strand;John Reed;Pearl S. Buck;Saul Bellow",
 'British & Irish': "Percy Bysshe Shelley;Joseph Conrad;Oscar Wilde;Samuel Beckett;James Joyce;W. H. Auden;E. F. Schumacher;Karl Popper;Isaiah Berlin;George Watson;Salman Rushdie;A. S. Diamond;Kazuo Ishiguro;Iris Murdoch;Rudyard Kipling",
 'Nordic': "Kristoffer Nyrop;Johan Ludvig Runeberg", 'Asian': "Hu Shih;Empress Eifuku;Gao Xingjian;Liu Xiaobo"}
ov = {n: t for t, s in OV.items() for n in s.split(';')}
ov |= {'Desiderius Erasmus': 'Other', 'Baruch Spinoza': 'Other', 'Patrick White': 'Other', 'Theodor Mommsen': 'German-language'}
LITERARY = set("Albert Camus;Jean-Paul Sartre;Ludvig Holberg;Iris Murdoch;Jean-Jacques Rousseau;Voltaire;Denis Diderot;Gotthold Ephraim Lessing;François-René de Chateaubriand;Robert Musil;Georges Bataille;Michel de Montaigne;Joanot Martorell;Can Themba;Julian of Norwich;Nachman of Breslov;José Mancisidor;Ralph Waldo Emerson;Romanos the Melodist;Dōgen;Todd Matshikiza;Yannis Makriyannis;Gao E".split(';'))
THINKER = set("Winston Churchill;Tommaso Campanella;Arthur de Gobineau;Giovanni Villani;James Anthony Froude;John Ruskin;Jacques Lacan;Charles-Augustin Sainte-Beuve;Hippolyte Taine;Jules Dumont d'Urville;Robert Morss Lovett;Malachi Martin;Erich Auerbach;Walter Pater;Henri Martineau".split(';'))
HAND = {'A. S. Diamond': (None, None, 'British legal historian', 'male'), 'Andrés de Guevara': (1748, 1801, 'Mexican Jesuit scholar', 'male'), 'Empress Eifuku': (1271, 1342, 'Japanese court poet', 'female'), 'Jaki Seroke': (None, None, 'South African poet and activist', 'male'),
 'Kristoffer Nyrop': (1858, 1931, 'Danish philologist', 'male'), 'Manuel Fabri': (1737, 1805, 'Mexican Jesuit writer', 'male'), 'Péter Hajnóczy': (1942, 1981, 'Hungarian short-story writer', 'male'), 'Ernő Szabó': (None, None, 'poet of Gyula, Hungary', 'male')}
LIT = re.compile('poet|novelist|playwright|dramat|short story|prosaist|fabulist|children|lyricist|science fiction|storytell|screenwriter|haiku', re.I)
def trad(n, o):
    if n in ov: return ov[n]
    for c in o['country']:
        for t, rx in T.items():
            if re.search(rx, c): return t
fold = lambda t: re.sub('[^a-z]', '', ''.join(c for c in unicodedata.normalize('NFD', t.lower().replace('ø', 'o').replace('ł', 'l')) if not unicodedata.combining(c)))
NL = re.compile("philosoph|historian|critic|scientist|physicist|econom|theolog|linguist|psycho|explor|navy officer|cartograph|politician|statesman|monk|anthropolog|sociolog|scholar|priest|activist|reformer|philolog|chronicler", re.I)
def main():
    A = {}
    names = sorted({l for l in W if l[0] != '@'} | set(HAND))
    for n in names:
        o = W.get(n)
        if n in HAND: b, d, desc, g = HAND[n]; o = dict(qid=None, born=b, died=d, desc=desc, gender=[g], country=[], occ=[])
        lit = any(LIT.search(x) for x in o['occ']) or bool(re.search('poet|novelist|playwright|writer|author|dramatist|storyteller', o['desc']))
        if re.search('philosoph|economist|physicist|psychiat|explorer|officer|president|general|botanist|theologian|linguist|historian|sociolog|anthropolog', o['desc'][:60], re.I) and not re.search('poet|novelist|playwright|dramatist|fiction', o['desc'], re.I): lit = False
        A[n] = dict(name=n, qid=o['qid'], born=o['born'], died=o['died'], desc=o['desc'], gender=(o['gender'] or ['?'])[0], trad=trad(n, o), role='literary' if (lit or n in LITERARY) and n not in THINKER else 'thinker')
    P = json.loads((R/'corpus/prizes.json').read_text())['nobelPrizes']; I = json.loads((R/'corpus/index.json').read_text()); L = []
    for l in I:
        c = [x for p in P if int(p['awardYear']) == l['year'] for x in p.get('laureates', [])]
        x = next((x for x in c if fold(l['slug']) in fold(x['knownName']['en'])), None) or next(x for x in c if 'Echegaray' in x['knownName']['en'])
        o = W['@'+x['id']]; nm = x['knownName']['en']
        L.append(dict(year=l['year'], slug=l['slug'], name=nm, qid=o['qid'], born=o['born'], died=o['died'], gender=(o['gender'] or ['?'])[0], trad=trad(nm, o), motivation=x['motivation']['en'], facts=l['pages']['facts'][0]))
    (R/'corpus/authors.json').write_text(json.dumps(A, ensure_ascii=False)); (R/'corpus/laureate_table.json').write_text(json.dumps(L, ensure_ascii=False))
    return A, L
if __name__ == '__main__':
    A, L = main(); g = collections.defaultdict(list)
    for a in A.values(): g[a['trad']].append(a['name']+('*' if a['role'] == 'thinker' else ''))
    for t, x in g.items(): print(f'\n## {t} {len(x)}:', '; '.join(x))
    g = collections.defaultdict(list)
    for a in L: g[a['trad']].append(a['name'])
    print('\nLAUREATES'); [print('##', t, '; '.join(x)) for t, x in g.items()]
