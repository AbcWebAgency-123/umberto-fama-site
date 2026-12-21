#!/usr/bin/env python3
"""Tiene allineati dist/llms.txt e dist/ai-catalog.json con le pagine del sito.

- Pagine incluse: le stesse della sitemap (indicizzabili: niente noindex, canonical uguale all'URL).
- Titolo e descrizione di ogni voce: `title` e `description` del front matter di dist/<pagina>/index.md
  (sono gli stessi del <title> breve e della meta description della pagina).
- Ordine e sezioni esistenti restano come sono. Una pagina nuova va in fondo alla sezione della pagina
  «madre» indicata dal percorso di navigazione (es. un trattamento sotto Medicina estetica va nella sezione
  Medicina estetica); un articolo va in Blog; una pagina senza madre in «Pagine principali».
- Le pagine che non esistono più o non sono più indicizzabili vengono tolte.
- Intestazione di llms.txt e campi generali di ai-catalog.json non vengono toccati.

Uso: python3 tools/genera-indici-ai.py
Viene lanciato da tools/genera-sitemap.py (quindi anche da pubblica-blog.py) prima di genera-llms-full.py.
"""
import importlib.util, json, pathlib, re

RADICE = pathlib.Path(__file__).resolve().parent.parent
DIST = RADICE / "dist"
SITO = "https://www.dottorfamaumberto.it"
PRINCIPALI, BLOG = "Pagine principali", "Blog"

spec = importlib.util.spec_from_file_location("gs", RADICE / "tools" / "genera-sitemap.py")
gs = importlib.util.module_from_spec(spec); spec.loader.exec_module(gs)


def md_di(url):
    rel = url[len(SITO):].strip("/")
    return (DIST / rel / "index.md") if rel else (DIST / "index.md")


def front_matter(url):
    p = md_di(url)
    if not p.exists():
        raise SystemExit(f"manca la versione Markdown di {url} ({p.relative_to(RADICE)})")
    t = p.read_text(encoding="utf-8")
    if not t.startswith("---\n"):
        raise SystemExit(f"{p.relative_to(RADICE)}: front matter mancante")
    testa = t[4:t.index("\n---\n", 4)]
    d = {k: json.loads(v) for k, v in re.findall(r'^(\w+): (".*")$', testa, re.M)}
    return d["title"], d["description"]


def madre(url):
    """URL della pagina madre dal percorso di navigazione in cima all'index.md (None se manca)."""
    t = md_di(url).read_text(encoding="utf-8")
    corpo = t[t.index("\n---\n", 4) + 5:].lstrip("\n")
    if not corpo.startswith("- [Home]("):
        return None
    voci = re.findall(r"^- \[[^\]]*\]\(([^)]+)\)", corpo.split("\n\n", 1)[0], re.M)
    return voci[1] if len(voci) > 1 else None


def main():
    pag = gs.pagine(gs.leggi_dist)                     # {url: (html, è_blog)}
    llms_p, cat_p = DIST / "llms.txt", DIST / "ai-catalog.json"
    llms = llms_p.read_text(encoding="utf-8")
    testa = llms[:llms.index("\n## ") + 1]

    # sezioni esistenti, nell'ordine di llms.txt
    sezioni, dove = [], {}
    for blocco in re.split(r"\n(?=## )", llms[len(testa):].strip()):
        nome = blocco.split("\n", 1)[0][3:].strip()
        urls = [u for u in re.findall(r"^- \[[^\]]*\]\((https://[^)]+)\)", blocco, re.M) if u in pag]
        sezioni.append([nome, urls])
        for u in urls: dove[u] = nome
    tolte = sorted(set(re.findall(r"^- \[[^\]]*\]\((https://[^)]+)\)", llms, re.M)) - set(pag))

    # pagine nuove
    nuove = []
    for url, (_, è_blog) in sorted(pag.items()):
        if url in dove: continue
        m = madre(url)
        nome = BLOG if è_blog else (dove.get(m) if m in dove else PRINCIPALI)
        if nome not in [s[0] for s in sezioni]:
            sezioni.append([nome, []])
        next(s for s in sezioni if s[0] == nome)[1].append(url)
        dove[url] = nome; nuove.append(f"{url} → {nome}")

    # llms.txt
    righe = [testa.rstrip("\n")]
    for nome, urls in sezioni:
        if not urls: continue
        righe += ["", f"## {nome}", ""]
        for u in urls:
            t, d = front_matter(u)
            righe.append(f"- [{t}]({u}): {d}")
    nuovo_llms = "\n".join(righe) + "\n"

    # ai-catalog.json: stessi campi generali, sezioni ricostruite
    cat = json.loads(cat_p.read_text(encoding="utf-8"))
    vecchie = {s["name"]: s for s in cat.get("sections", [])}
    cat["sections"] = []
    for nome, urls in sezioni:
        if not urls: continue
        s = {k: v for k, v in vecchie.get(nome, {}).items() if k not in ("name", "pages")}
        pagine = []
        for u in urls:
            t, d = front_matter(u)
            pagine.append({"title": t, "url": u, "description": d})
        cat["sections"].append({"name": nome, **s, "pages": pagine})
    nuovo_cat = json.dumps(cat, ensure_ascii=False, indent=2) + "\n"

    cambiati = []
    for p, testo in ((llms_p, nuovo_llms), (cat_p, nuovo_cat)):
        if p.read_text(encoding="utf-8") != testo:
            p.write_text(testo, encoding="utf-8"); cambiati.append(p.name)
    print(f"llms.txt / ai-catalog.json: {len(pag)} pagine; aggiornati: {', '.join(cambiati) or 'nessuno'}")
    for n in nuove: print("  aggiunta:", n)
    for u in tolte: print("  tolta:", u)


if __name__ == "__main__":
    main()
