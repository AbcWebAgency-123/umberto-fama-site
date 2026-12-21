"""Genera le sitemap XML del sito:

  dist/sitemap_index.xml   indice (sitemapindex) che punta alle due sitemap
  dist/sitemap-pages.xml   pagine istituzionali, trattamenti, aree, sedi
  dist/sitemap-blog.xml    pagina Blog e articoli

Regole:
- Sono incluse solo le pagine indicizzabili: niente meta robots noindex e canonical uguale all'URL.
- <lastmod> degli articoli = dateModified del JSON-LD (lo aggiorna tools/pubblica-blog.py solo per
  modifiche sostanziali del testo).
- <lastmod> delle altre pagine = data dell'ultima modifica del contenuto principale (<main>, senza
  invito finale alla prenotazione, briciole di pane e dati di MioDottore che cambiano ogni giorno).
  Lo stato è in tools/sitemap-stato.json (impronta del contenuto + data): se l'impronta cambia,
  la data diventa quella di oggi. Le modifiche a menu, footer, CSS e meta tag non cambiano la data.
- <lastmod> di ogni sitemap nell'indice = la data più recente tra i suoi URL.
- Niente <changefreq> e <priority>: Google li ignora.

Uso: python3 tools/genera-sitemap.py            (dopo ogni modifica alle pagine)
     python3 tools/genera-sitemap.py --storico  (ricostruisce le date dalla cronologia git)
"""
import datetime, hashlib, html, json, pathlib, re, subprocess, sys

RADICE = pathlib.Path(__file__).resolve().parent.parent
DIST = RADICE / "dist"
SITO = "https://www.dottorfamaumberto.it"
STATO = RADICE / "tools" / "sitemap-stato.json"
OGGI = datetime.date.today().isoformat()

def contenuto(h):
    """Testo, link e immagini del contenuto principale, senza parti ripetute o volatili."""
    m = re.search(r"<main\b.*?</main>", h, re.S)
    s = m.group(0) if m else h
    s = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", " ", s, flags=re.S)
    s = re.sub(r'<section class="cta".*?</section>', " ", s, flags=re.S)
    s = re.sub(r'<nav class="crumb".*?</nav>', " ", s, flags=re.S)
    s = re.sub(r'<section class="sec blog-sec blog-rel".*?</section>', " ", s, flags=re.S)  # schede «Dal blog»: le aggiorna pubblica-blog.py
    s = re.sub(r'<p class="ph-cta">.*?</p>', " ", s, flags=re.S)
    s = re.sub(r'(<p class="firma">.*?<small>).*?(</small>)', r"\1\2", s, flags=re.S)  # la data in firma deriva da lastmod
    s = re.sub(r'(<[^>]*data-md="[^"]*"[^>]*>)[^<]*', r"\1", s)
    s = re.sub(r'style="--v:[^"]*"|aria-label="Voto [^"]*"', "", s)
    keep = " ".join(re.findall(r'(?:href|src)="([^"]+)"', s))
    testo = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", testo + " " + keep).strip()

def impronta(h):
    return hashlib.sha1(contenuto(h).encode("utf-8")).hexdigest()[:16]

def pagine(leggi):
    """{url: (html, è_blog)} delle pagine indicizzabili. leggi(rel) restituisce il file o None."""
    out = {}
    for rel in leggi(None):
        h = leggi(rel)
        if h is None: continue
        if re.search(r'<meta name="robots" content="[^"]*noindex', h): continue
        can = re.search(r'<link rel="canonical" href="([^"]+)"', h)
        url = SITO + "/" + rel[: -len("index.html")]
        if not can or can.group(1) != url: continue
        blog = '"BlogPosting"' in h or rel == "blog/index.html"
        out[url] = (h, blog)
    return out

def leggi_dist(rel):
    if rel is None:
        return sorted(str(p.relative_to(DIST)) for p in DIST.glob("**/index.html"))
    p = DIST / rel
    return p.read_text(encoding="utf-8") if p.exists() else None

def data_articolo(h):
    m = re.search(r'"dateModified":\s*"([0-9-]{10})', h) or re.search(r'"datePublished":\s*"([0-9-]{10})', h)
    return m.group(1) if m else None

def storico():
    """Ricostruisce lo stato dalla cronologia git: per ogni pagina la data dell'ultimo commit che ne ha
    cambiato il contenuto; per le pagine mai cambiate dal primo commit, la data della vecchia sitemap."""
    git = lambda *a: subprocess.run(["git", "-C", str(RADICE), *a], capture_output=True, text=True, check=True).stdout
    if git("rev-parse", "--is-shallow-repository").strip() == "true":
        sys.exit("Cronologia incompleta: eseguire prima  git fetch --unshallow")
    commit = git("log", "--reverse", "--format=%H %ad", "--date=short", "--", "dist").split("\n")
    stato = {}
    for riga in filter(None, commit):
        sha, data = riga.split()
        files = [f[5:] for f in git("ls-tree", "-r", "--name-only", sha, "dist").split("\n") if f.endswith("index.html")]
        def leggi(rel, sha=sha):
            if rel is None: return files
            try: return git("show", f"{sha}:dist/{rel}")
            except subprocess.CalledProcessError: return None
        try: vecchia = git("show", f"{sha}:dist/sitemap.xml")
        except subprocess.CalledProcessError: vecchia = ""
        legacy = dict(re.findall(r"<loc>([^<]+)</loc><lastmod>([0-9-]{10})", vecchia))
        for url, (h, _) in pagine(leggi).items():
            imp = impronta(h)
            if url not in stato:
                stato[url] = {"impronta": imp, "lastmod": legacy.get(url, data)}
            elif stato[url]["impronta"] != imp:
                stato[url] = {"impronta": imp, "lastmod": data}
    return stato

def xml_urlset(voci):
    righe = "\n".join(f"  <url>\n    <loc>{html.escape(u)}</loc>\n    <lastmod>{d}</lastmod>\n  </url>" for u, d in voci)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + righe + "\n</urlset>\n")

def xml_indice(voci):
    righe = "\n".join(f"  <sitemap>\n    <loc>{u}</loc>\n    <lastmod>{d}</lastmod>\n  </sitemap>" for u, d in voci)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + righe + "\n</sitemapindex>\n")

def scrivi(nome, testo):
    p = DIST / nome
    vecchio = p.read_text(encoding="utf-8") if p.exists() else None
    if vecchio != testo: p.write_text(testo, encoding="utf-8")
    return vecchio != testo

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre",
        "ottobre", "novembre", "dicembre"]

def data_it(iso):
    a, m, g = map(int, iso.split("-"))
    return f"{g} {MESI[m-1]} {a}"

def scrivi_data_firma(url, lastmod):
    """Pagine trattamento e informative: «Ultimo aggiornamento» in firma = data dell'ultima modifica del contenuto."""
    rel = url[len(SITO):].strip("/")
    p = DIST / rel / "index.html" if rel else DIST / "index.html"
    h = p.read_text(encoding="utf-8")
    nuovo = re.sub(r'(<p class="firma"><span[^>]*>[^<]*</span><span>Testo a cura del <b>[^<]*</b><small>)[^<]*(</small>)',
                   lambda m: m.group(1) + "Ultimo aggiornamento: " + data_it(lastmod) + m.group(2), h, count=1)
    if nuovo != h:
        p.write_text(nuovo, encoding="utf-8")
        pm = p.with_name("index.md")
        if pm.exists():
            md = pm.read_text(encoding="utf-8")
            md2 = re.sub(r"(Testo a cura del \*\*[^*]+\*\*[^\n]*?)Ultimo aggiornamento: [^\n*]+", lambda m: m.group(1) + "Ultimo aggiornamento: " + data_it(lastmod), md, count=1)
            if md2 != md: pm.write_text(md2, encoding="utf-8")

def main():
    stato = storico() if "--storico" in sys.argv else (json.loads(STATO.read_text()) if STATO.exists() else {})
    attuali = pagine(leggi_dist)
    pag, blog = [], []
    for url, (h, è_blog) in attuali.items():
        imp = impronta(h)
        s = stato.get(url)
        if not s or s["impronta"] != imp:
            stato[url] = s = {"impronta": imp, "lastmod": OGGI}
        d = data_articolo(h) if è_blog and url != SITO + "/blog/" else None
        (blog if è_blog else pag).append((url, d or s["lastmod"]))
    stato = {u: stato[u] for u in sorted(attuali)}
    STATO.write_text(json.dumps(stato, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for url, (h, è_blog) in attuali.items():
        if not è_blog: scrivi_data_firma(url, stato[url]["lastmod"])
    # la pagina Blog cambia quando cambia un articolo: data = il più recente tra pagina e articoli
    blog = [(u, max(d, *(x for _, x in blog)) if u == SITO + "/blog/" else d) for u, d in blog]
    ordina = lambda v: sorted(v, key=lambda x: (x[0] != SITO + "/" and x[0] != SITO + "/blog/", x[0]))
    pag, blog = ordina(pag), ordina(blog)
    cambiati = [n for n, t in (("sitemap-pages.xml", xml_urlset(pag)), ("sitemap-blog.xml", xml_urlset(blog))) if scrivi(n, t)]
    indice = xml_indice([(f"{SITO}/sitemap-pages.xml", max(d for _, d in pag)),
                         (f"{SITO}/sitemap-blog.xml", max(d for _, d in blog))])
    if scrivi("sitemap_index.xml", indice): cambiati.append("sitemap_index.xml")
    print(f"pagine {len(pag)}, blog {len(blog)}; aggiornati: {', '.join(cambiati) or 'nessuno'}")

if __name__ == "__main__":
    main()
    for script in ("genera-indici-ai.py", "genera-llms-full.py"):
        subprocess.run([sys.executable, str(RADICE / "tools" / script)], check=True)
