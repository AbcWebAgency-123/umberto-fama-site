"""Home, sezione «Dal blog»: mostra sempre i 3 articoli più recenti (per data di pubblicazione),
presi dalle schede di dist/blog/index.html. La prima scheda è grande con l'estratto, le altre due
compatte. Aggiorna anche dist/index.md. Rilanciabile; da eseguire dopo aver aggiunto un articolo."""
import html, pathlib, re
DIST = pathlib.Path(__file__).resolve().parent.parent / "dist"
SITO = "https://www.dottorfamaumberto.it"
N = 3

blog = (DIST / "blog/index.html").read_text(encoding="utf-8")
schede = re.findall(r'<article class="art[^"]*">.*?</article>', blog, re.S)
def data(a): return re.search(r'<time datetime="([^"]+)"', a).group(1)
recenti = sorted(schede, key=data, reverse=True)[:N]

def per_home(a, prima):
    a = re.sub(r'<article class="art[^"]*">', '<article class="art lead">' if prima else '<article class="art">', a, count=1)
    if not prima:
        a = re.sub(r'\n?<p class="art-x">.*?</p>', "", a, flags=re.S)
    return a

p = DIST / "index.html"; h = p.read_text(encoding="utf-8")
i = h.index('id="blog"'); a = h.index('<div class="arts">', i) + len('<div class="arts">'); z = h.index("</div>", h.rindex("</article>", a, h.index("</section>", i)))
nuovo = "\n" + "\n".join(per_home(x, k == 0) for k, x in enumerate(recenti)) + "\n"
h2 = h[:a] + nuovo + h[z:]
if h2 != h: p.write_text(h2, encoding="utf-8")

def md_scheda(x, prima):
    cat = html.unescape(re.search(r'<span class="c">(.*?)</span>', x).group(1))
    dt = re.search(r"<time[^>]*>(.*?)</time>", x).group(1)
    url = re.search(r'<h3><a href="([^"]+)"', x).group(1)
    tit = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h3><a [^>]*>(.*?)</a>", x, re.S).group(1)))
    out = f"{cat} {dt}\n\n### [{tit}]({SITO}{url})\n\n"
    if prima:
        ex = re.search(r'<p class="art-x">(.*?)</p>', x, re.S)
        if ex: out += html.unescape(re.sub(r"<[^>]+>", "", ex.group(1))).strip() + "\n\n"
    return out + "di **Dott. Umberto Fama**\n\n"
pm = DIST / "index.md"; m = pm.read_text(encoding="utf-8")
a = m.index("articoli\n\n", m.index("## Capire bene, prima di decidere")) + len("articoli\n\n")
z = m.index("[Tutti gli articoli]", a)
m2 = m[:a] + "".join(md_scheda(x, k == 0) for k, x in enumerate(recenti)) + m[z:]
if m2 != m: pm.write_text(m2, encoding="utf-8")
print("home:", ", ".join(f"{data(x)} {re.search(r'<h3><a href=\"/([^/]+)/', x).group(1)[:40]}" for x in recenti),
      "| html", "aggiornato" if h2 != h else "invariato", "| md", "aggiornato" if m2 != m else "invariato")
