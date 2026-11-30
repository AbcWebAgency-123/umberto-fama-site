#!/usr/bin/env python3
"""Applica le revisioni degli articoli del blog scritte in tools/blog-revisione/<slug>.txt.

Formato del file:
    titolo: titolo completo (H1, schede, link interni, dati strutturati)
    breve: titolo breve per <title>, anteprime social, llms.txt e ai-catalog (senza « | Dott. Umberto Fama»)
    meta: meta description
    estratto: testo dell'anteprima nelle schede di home e blog
    ---
    corpo dell'articolo: paragrafi separati da una riga vuota, «## » sottotitolo, «- » elenco,
    **grassetto**, [testo](/indirizzo/)

Per ogni articolo: sostituisce il corpo (HTML e .md) e aggiorna titolo, titolo breve, meta description
ed estratto in tutto il sito (schede, articoli correlati, pagine dei trattamenti, mappa del sito, llms.txt,
ai-catalog.json, dati strutturati). Gli indirizzi (URL) non cambiano. Rilanciabile: se un articolo è già
aggiornato non cambia nulla.
Uso: python3 tools/applica-blog.py [slug ...]     poi: python3 tools/genera-indice-ricerca.py
"""
import html, json, pathlib, re, sys

RADICE = pathlib.Path(__file__).resolve().parent.parent
DIST = RADICE / "dist"
REV = RADICE / "tools/blog-revisione"
SITO = "https://www.dottorfamaumberto.it"
OGGI = "2026-11-30"
FIRMA = " | Dott. Umberto Fama"

def leggi(p): return p.read_text(encoding="utf-8")
def scrivi(p, s): p.write_text(s, encoding="utf-8")

def parse(path):
    testa, corpo = leggi(path).split("\n---\n", 1)
    d = {}
    for riga in testa.strip().splitlines():
        k, v = riga.split(":", 1)
        d[k.strip()] = v.strip()
    d["corpo"] = corpo.strip()
    return d

def inline_html(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', t)
    return t

def corpo_html(corpo):
    out = []
    for blocco in re.split(r"\n\s*\n", corpo):
        b = blocco.strip()
        if b.startswith("|"):
            righe = [[c.strip() for c in r.strip().strip("|").split("|")] for r in b.splitlines() if r.strip() and not re.match(r"^\|[\s:|-]+\|$", r.strip())]
            th = "".join(f'<th scope="col">{inline_html(c)}</th>' for c in righe[0])
            tr = "".join("<tr>" + "".join((f'<th scope="row">{inline_html(c)}</th>' if k == 0 else f"<td>{inline_html(c)}</td>") for k, c in enumerate(r)) + "</tr>\n" for r in righe[1:])
            out.append(f'<div class="tab-wrap"><table>\n<thead><tr>{th}</tr></thead>\n<tbody>\n{tr}</tbody>\n</table></div>')
        elif b.startswith("## "):
            out.append(f"<h2>{inline_html(b[3:])}</h2>")
        elif b.startswith("### "):
            out.append(f"<h3>{inline_html(b[4:])}</h3>")
        elif b.startswith("- "):
            items = [re.sub(r"^- ", "", x).strip() for x in b.splitlines() if x.strip()]
            out.append("<ul>\n" + "\n".join(f"<li>{inline_html(i)}</li>" for i in items) + "\n</ul>")
        else:
            out.append(f"<p>{inline_html(' '.join(b.split()))}</p>")
    return "\n".join(out)

def corpo_md(corpo):
    return re.sub(r"\]\((/[^)]*)\)", lambda m: f"]({SITO}{m.group(1)})", corpo.strip())

def varianti(s):
    """Lo stesso testo come compare in HTML (escape), in JSON e in chiaro."""
    v = {s, html.escape(s, quote=False), html.escape(s, quote=True), s.replace("'", "&#39;"), s.replace("&", "&amp;")}
    return [x for x in v if x]

def sostituisci_ovunque(vecchio, nuovo, file):
    n = 0
    if not vecchio or vecchio == nuovo:
        return 0
    for p in file:
        s = leggi(p); o = s
        for v in sorted(varianti(vecchio), key=len, reverse=True):
            if v in s:
                rep = html.escape(nuovo, quote=False) if v != vecchio and p.suffix == ".html" else nuovo
                if p.suffix == ".json":
                    rep = json.dumps(nuovo, ensure_ascii=False)[1:-1]
                s = s.replace(v, rep)
        if s != o:
            scrivi(p, s); n += 1
    return n

def file_testo():
    return [p for p in DIST.rglob("*") if p.is_file() and p.suffix in (".html", ".md", ".txt", ".json", ".xml")
            and p.name != "cerca-indice.json"]

def applica(slug):
    d = parse(REV / f"{slug}.txt")
    ph, pm = DIST / slug / "index.html", DIST / slug / "index.md"
    h = leggi(ph)
    vecchio_h1 = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S).group(1))).strip()
    vecchio_breve = html.unescape(re.search(r"<title>(.*?)</title>", h).group(1)).replace(FIRMA, "").strip()
    vecchia_meta = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', h).group(1))
    blog = leggi(DIST / "blog/index.html")
    m = re.search(r'<h3><a href="/' + re.escape(slug) + r'/">.*?</a></h3>\s*<p class="art-x">(.*?)</p>', blog, re.S)
    vecchio_estratto = html.unescape(m.group(1)) if m else None

    # 1) corpo dell'articolo
    a = h.index('<article class="prose post-text">') + len('<article class="prose post-text">')
    z = h.index('    <p class="firma">', a)
    h = h[:a] + "\n" + corpo_html(d["corpo"]) + "\n" + h[z:]
    h = re.sub(r'"dateModified": "[0-9-]+"', f'"dateModified": "{OGGI}"', h)
    scrivi(ph, h)
    md = leggi(pm)
    i = md.index("\n", md.index("\n![")+1) + 1          # riga dopo l'immagine
    j = md.index("Articolo a cura del", i)
    md = md[:i] + "\n" + corpo_md(d["corpo"]) + "\n\n" + md[j:]
    scrivi(pm, md)

    # 2) titoli, meta ed estratto in tutto il sito
    tutti = file_testo()
    n_h1 = sostituisci_ovunque(vecchio_h1, d["titolo"], tutti)
    # titolo breve: solo nei contesti del titolo della pagina (title, og, twitter, md, llms, ai-catalog)
    n_br = sostituisci_ovunque(vecchio_breve + FIRMA, d["breve"] + FIRMA, tutti)
    for p in (pm,):
        s = leggi(p); s = s.replace(f'title: "{vecchio_breve}"', f'title: "{d["breve"]}"'); scrivi(p, s)
    url = f"{SITO}/{slug}/"
    p = DIST / "llms.txt"; s = leggi(p); s = s.replace(f"[{vecchio_breve}]({url})", f"[{d['breve']}]({url})"); scrivi(p, s)
    p = DIST / "ai-catalog.json"; s = leggi(p)
    s = re.sub(r'"title": "' + re.escape(json.dumps(vecchio_breve, ensure_ascii=False)[1:-1]) + r'"(\s*,\s*"url": "' + re.escape(url) + '")',
               lambda m: '"title": ' + json.dumps(d["breve"], ensure_ascii=False) + m.group(1), s)
    scrivi(p, s)
    n_me = sostituisci_ovunque(vecchia_meta, d["meta"], tutti)
    n_es = sostituisci_ovunque(vecchio_estratto, d["estratto"], tutti) if vecchio_estratto else 0
    # sitemap: data di ultima modifica
    p = DIST / "sitemap.xml"; s = leggi(p)
    s = re.sub(r"(<loc>" + re.escape(url) + r"</loc>\s*<lastmod>)[0-9-]+", r"\g<1>" + OGGI, s); scrivi(p, s)
    print(f"{slug}: titolo in {n_h1} file, breve {n_br}, meta {n_me}, estratto {n_es}")

if __name__ == "__main__":
    slugs = sys.argv[1:] or sorted(p.stem for p in REV.glob("*.txt"))
    for s in slugs:
        applica(s)
