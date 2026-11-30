"""Sezioni «Dal blog» delle pagine (classe blog-rel): ricostruisce le schede degli articoli
dalle schede della pagina Blog, con l'estratto, in ordine dal più recente. Toglie la categoria
quando tutte le schede della sezione hanno la stessa (ripeterebbe il titolo della sezione) e
aggiunge alla griglia una classe n1…n5 con il numero di articoli, per l'impaginazione.
Mantiene gli articoli già scelti per ogni pagina. Rilanciabile."""
import pathlib, re
DIST = pathlib.Path(__file__).resolve().parent.parent / "dist"
blog = (DIST / "blog/index.html").read_text(encoding="utf-8")
SCHEDE = {}
for a in re.findall(r'<article class="art[^"]*">.*?</article>', blog, re.S):
    slug = re.search(r'<h3><a href="/([^/]+)/"', a).group(1)
    a = re.sub(r'<article class="art[^"]*">', '<article class="art">', a, count=1)
    SCHEDE[slug] = a
def data(a): return re.search(r'<time datetime="([^"]+)"', a).group(1)
def cat(a): return re.search(r'<span class="c">(.*?)</span>', a).group(1)
cambiate = 0
for p in sorted(DIST.glob("*/index.html")):
    h = p.read_text(encoding="utf-8")
    i = h.find('class="sec blog-sec blog-rel"')
    if i < 0: continue
    g = h.index('<div class="arts-grid', i); ga = h.index(">", g) + 1
    fine = h.index("</section>", i); gz = h.rindex("</div>", ga, h.rindex("</div></section>", ga, fine + 10))
    slugs = re.findall(r'<h3><a href="/([^/]+)/"', h[ga:gz])
    schede = sorted((SCHEDE[s] for s in dict.fromkeys(slugs) if s in SCHEDE), key=data, reverse=True)
    if not schede: continue
    if len({cat(a) for a in schede}) == 1:
        schede = [re.sub(r'<span class="c">.*?</span>', "", a, count=1) for a in schede]
    n = min(len(schede), 5)
    nuova = h[:g] + f'<div class="arts-grid rel-n{n}">' + "\n" + "\n".join(schede) + "\n" + h[gz:]
    if nuova != h: p.write_text(nuova, encoding="utf-8"); cambiate += 1
print("sezioni aggiornate:", cambiate)
