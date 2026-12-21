#!/usr/bin/env python3
"""Pubblica il blog a partire dai testi in contenuti/blog/<slug>.md.

È l'unico modo di creare o modificare un articolo: lo usano sia il pannello /admin/ (Decap CMS, che salva i
file in contenuti/blog/ su GitHub; il workflow «Blog» lancia questo script e pubblica) sia chi lavora sul
repository. Il risultato è lo stesso nei due casi.

Formato di contenuti/blog/<slug>.md:
    ---
    titolo: titolo completo (H1, dati strutturati, briciole di pane, schede)
    titolo_breve: titolo breve per <title>, anteprime social, llms.txt, ai-catalog (senza « | Dott. Umberto Fama»)
    descrizione: meta description
    estratto: testo delle schede in Blog, home e pagine
    data: AAAA-MM-GG (data di pubblicazione)
    categoria: chirurgia-estetica | medicina-estetica | laser | chirurgia-dermatologica | medicina-rigenerativa
    immagine: immagine principale (URL assoluto oppure immagini/<file> caricato dal pannello)
    miniatura: (facoltativa) miniatura 400×250 già esistente; per le immagini caricate la genera lo script
    trattamenti: [slug delle pagine trattamento di cui si parla]
    correlati: [slug di 3 articoli da proporre in fondo]; vuoto = i 3 più recenti della stessa categoria
    bozza: true = non pubblicato (se l'articolo era online, viene tolto)
    ---
    testo: paragrafi separati da una riga vuota, «## » e «### » sottotitoli, «- » elenchi, «1. » elenchi
    numerati, **grassetto**, *corsivo*, [testo](/indirizzo/) o link esterni, tabelle con «|».

Per ogni articolo pubblicato: crea o aggiorna pagina HTML e .md (title, meta, Open Graph, JSON-LD, briciole,
categoria, data, trattamenti, immagine, testo, firma, schede trattamento, invito alla visita, articoli
correlati); poi aggiorna pagina Blog (schede e filtri), home («Dal blog»), sezioni «Per approfondire» delle
pagine trattamento, mappa del sito, sitemap, llms.txt, ai-catalog.json, llms-full.txt e indice della ricerca.
La data «aggiornato il» cambia solo se cambia il testo dell'articolo. Rilanciabile: senza modifiche non
cambia nulla. Dopo la pubblicazione IndexNow avvisa Bing delle pagine cambiate (workflow di deploy).

Uso: python3 tools/pubblica-blog.py            (tutti gli articoli)
     python3 tools/pubblica-blog.py --verifica (controlla senza scrivere: esce con 1 se qualcosa cambierebbe)
"""
import datetime, html, json, pathlib, re, subprocess, sys

RADICE = pathlib.Path(__file__).resolve().parent.parent
DIST = RADICE / "dist"
FONTI = RADICE / "contenuti" / "blog"
SITO = "https://www.dottorfamaumberto.it"
FIRMA = " | Dott. Umberto Fama"
OGGI = datetime.date.today().isoformat()
MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
CATEGORIE = {  # ordine dei filtri nella pagina Blog
    "chirurgia-estetica": "Chirurgia estetica",
    "medicina-estetica": "Medicina estetica",
    "laser": "Trattamenti laser",
    "chirurgia-dermatologica": "Chirurgia dermatologica ricostruttiva",
    "medicina-rigenerativa": "Medicina rigenerativa",
}
AREE = ["chirurgia-estetica-roma-aprilia", "medicina-estetica-roma-aprilia", "trattamenti-laser-roma-aprilia",
        "chirurgia-dermatologica-roma-aprilia", "medicina-rigenerativa"]
MODELLO = "fraxel-laser-cura-pelle"   # pagina usata come base per gli articoli nuovi
SR = '<span class="sr-only"> (si apre in una nuova scheda)</span>'

def leggi(p): return pathlib.Path(p).read_text(encoding="utf-8")
def data_it(iso):
    a, m, g = iso.split("-"); return f"{int(g)} {MESI[int(m)-1]} {a}"
def esc(t): return html.escape(t, quote=False)
def attr(t): return html.escape(t, quote=True)
def testo(x): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()

# ---------------------------------------------------------------- fonti

def yaml_semplice(t):
    """Front matter: usa PyYAML se c'è (il pannello scrive YAML standard), altrimenti un lettore minimo."""
    try:
        import yaml
        d = yaml.safe_load(t) or {}
    except ImportError:
        d, k = {}, None
        for r in t.splitlines():
            if not r.strip(): continue
            m = re.match(r"^\s+-\s*(.*)$", r)
            if m and k:
                d.setdefault(k, []).append(json.loads(m.group(1)) if m.group(1).startswith('"') else m.group(1)); continue
            k, v = r.split(":", 1); k = k.strip(); v = v.strip()
            d[k] = [] if v in ("", "[]") else json.loads(v) if v.startswith('"') else {"true": True, "false": False}.get(v, v)
    for k, v in list(d.items()):
        if isinstance(v, (datetime.date, datetime.datetime)): d[k] = v.isoformat()[:10]
    return d

def leggi_fonte(p):
    t = leggi(p)
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", t, re.S)
    if not m: raise SystemExit(f"{p.name}: manca l'intestazione tra le righe ---")
    try:
        d = yaml_semplice(m.group(1))
    except Exception as e:
        raise SystemExit(f"{p.name}: intestazione non valida ({str(e).splitlines()[0]})")
    d["corpo"] = m.group(2).strip()
    d["slug"] = p.stem
    for k in ("trattamenti", "correlati"):
        d[k] = [s.strip("/").split("/")[-1] for s in (d.get(k) or []) if s]
    d["bozza"] = bool(d.get("bozza"))
    for k in ("titolo", "titolo_breve", "descrizione", "estratto", "data", "categoria", "immagine"):
        if not d.get(k) and not d["bozza"]: raise SystemExit(f"{p.name}: manca «{k}»")
        d[k] = re.sub(r"\s+", " ", str(d.get(k) or "")).strip()
    if not d["bozza"] and d["categoria"] not in CATEGORIE: raise SystemExit(f"{p.name}: categoria «{d['categoria']}» sconosciuta")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", d["slug"]): raise SystemExit(f"{p.name}: nome file non valido (solo minuscole, numeri e trattini)")
    return d

def scrivi_fonte(p, d):
    """Scrive un file fonte nel formato che usa anche il pannello (stringhe tra virgolette, liste a trattini)."""
    r = ["---"]
    for k in ("titolo", "titolo_breve", "descrizione", "estratto", "data", "categoria", "immagine", "miniatura", "immagine_social"):
        if d.get(k): r.append(f"{k}: {json.dumps(d[k], ensure_ascii=False)}")
    for k in ("trattamenti", "correlati"):
        r.append(f"{k}:" + ("" if d.get(k) else " []"))
        r += [f"  - {s}" for s in d.get(k) or []]
    r.append(f"bozza: {'true' if d.get('bozza') else 'false'}")
    r += ["---", "", d["corpo"].strip(), ""]
    pathlib.Path(p).write_text("\n".join(r), encoding="utf-8")

# ---------------------------------------------------------------- testo dell'articolo (Markdown -> HTML)

def inline_html(t):
    imm = []
    def img(m):
        imm.append(f'<img src="{attr(url_imm(m.group(2)))}" alt="{attr(m.group(1))}" loading="lazy" decoding="async">'); return f"\0{len(imm)-1}\0"
    t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", img, t)
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*|__(.+?)__", lambda m: f"<strong>{m.group(1) or m.group(2)}</strong>", t)
    t = re.sub(r"(?<![*\w])\*([^*\n]+?)\*(?![*\w])", r"<em>\1</em>", t)
    t = re.sub(r"(?<![\w/])_([^_\n]+?)_(?![\w])", r"<em>\1</em>", t)
    def link(m):
        tx, url = m.group(1), m.group(2)
        if url.startswith(SITO + "/"): url = url[len(SITO):]
        if url.startswith("http"):
            return f'<a href="{url}" target="_blank" rel="noopener">{tx}{SR}</a>'
        return f'<a href="{url}">{tx}</a>'
    t = re.sub(r"\[(.+?)\]\((\S+?)\)", link, t)
    t = re.sub(r"\0(\d+)\0", lambda m: imm[int(m.group(1))], t)
    return t

def corpo_html(corpo):
    out = []
    corpo = re.sub(r"\r\n?", "\n", corpo).replace("\\\n", "\n")
    for blocco in re.split(r"\n\s*\n", corpo):
        b = blocco.strip()
        if not b: continue
        if b.startswith("|"):
            righe = [[c.strip() for c in r.strip().strip("|").split("|")] for r in b.splitlines() if r.strip() and not re.match(r"^\|[\s:|-]+\|$", r.strip())]
            th = "".join(f'<th scope="col">{inline_html(c)}</th>' for c in righe[0])
            tr = "".join("<tr>" + "".join((f'<th scope="row">{inline_html(c)}</th>' if k == 0 else f"<td>{inline_html(c)}</td>") for k, c in enumerate(r)) + "</tr>\n" for r in righe[1:])
            out.append(f'<div class="tab-wrap"><table>\n<thead><tr>{th}</tr></thead>\n<tbody>\n{tr}</tbody>\n</table></div>')
        elif re.match(r"^#{1,2} ", b):
            out.append(f"<h2>{inline_html(re.sub(r'^#+ ', '', b))}</h2>")
        elif re.match(r"^#{3,6} ", b):
            out.append(f"<h3>{inline_html(re.sub(r'^#+ ', '', b))}</h3>")
        elif re.match(r"^[-*+] ", b):
            voci = re.split(r"\n(?=[-*+] )", b)
            out.append("<ul>\n" + "\n".join(f"<li>{inline_html(' '.join(re.sub(r'^[-*+] ', '', v).split()))}</li>" for v in voci) + "\n</ul>")
        elif re.match(r"^\d+[.)] ", b):
            voci = re.split(r"\n(?=\d+[.)] )", b)
            out.append("<ol>\n" + "\n".join(f"<li>{inline_html(' '.join(re.sub(r'^\d+[.)] ', '', v).split()))}</li>" for v in voci) + "\n</ol>")
        elif b.startswith("> "):
            out.append(f"<blockquote><p>{inline_html(' '.join(re.sub(r'(?m)^> ?', '', b).split()))}</p></blockquote>")
        else:
            p = inline_html(' '.join(b.split()))
            p = re.sub(r'^<a href="(http[^"]+)" target="_blank"', r'<a class="link ext" href="\1" target="_blank"', p) if re.fullmatch(r'<a href="http[^"]+" target="_blank" rel="noopener">[^<]*<span class="sr-only">[^<]*</span></a>', p) else p
            out.append(f"<p>{p}</p>")
    return "\n".join(out)

def corpo_md(corpo):
    c = re.sub(r"\r\n?", "\n", corpo.strip())
    c = re.sub(r"\]\((/[^)]*)\)", lambda m: f"]({SITO}{m.group(1)})", c)
    return re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", lambda m: f"![{m.group(1)}]({url_imm(m.group(2))})", c)

# ---------------------------------------------------------------- immagini

def url_imm(v):
    """immagini/foto.jpg (caricata dal pannello) -> URL pubblico della versione per il web."""
    if v.startswith("http"): return v
    nome = pathlib.Path(v).stem
    return f"{SITO}/static/img/blog/{nome}.jpg"

def prepara_immagine(d):
    """Per le immagini caricate dal pannello crea in dist/static/img/blog/ la versione web (max 1600 px)
    e la miniatura 400×250. Restituisce (url, larghezza, altezza, url_miniatura)."""
    v = d["immagine"]
    if v.startswith("http"):
        return v, None, None, d.get("miniatura") or re.sub(r"(-scaled)?(\.[a-z]+)$", r"-400x250\2", v)
    # anche le immagini inserite nel testo
    for x in re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", d["corpo"]):
        if not x.startswith("http"): versione_web(x, d["slug"])
    return versione_web(v, d["slug"])

def versione_web(v, slug):
    from PIL import Image, ImageOps
    src = FONTI / v if (FONTI / v).exists() else RADICE / v.lstrip("/")
    if not src.exists(): raise SystemExit(f"{slug}: immagine {v} non trovata")
    out = DIST / "static/img/blog"; out.mkdir(parents=True, exist_ok=True)
    nome = pathlib.Path(v).stem
    grande, mini = out / f"{nome}.jpg", out / f"{nome}-400x250.jpg"
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if not grande.exists() or grande.stat().st_mtime < src.stat().st_mtime:
        g = im.copy(); g.thumbnail((1600, 1600)); g.save(grande, quality=82, progressive=True)
        ImageOps.fit(im, (400, 250)).save(mini, quality=80, progressive=True)
    with Image.open(grande) as g: w, h = g.size
    return url_imm(v), w, h, f"{SITO}/static/img/blog/{nome}-400x250.jpg"

# ---------------------------------------------------------------- trattamenti

def catalogo_trattamenti():
    """Dalle pagine di area: slug -> nome, area, immagine 400×250, durata · ripresa (come le schede del sito)."""
    cat = {}
    for a in AREE:
        h = leggi(DIST / a / "index.html")
        m = re.search(r"<main.*?</main>", h, re.S).group(0)
        area = None
        for t in re.finditer(r"<h[23][^>]*>(.*?)</h[23]>|<details><summary>(.*?)</summary>.*?<a class=\"link\" href=\"/([^/]+)/\">Scheda del trattamento", m, re.S):
            if t.group(1) is not None: area = testo(t.group(1)); continue
            s = t.group(3)
            if s in cat: continue
            su = t.group(2)
            img = re.search(r'<img src="([^"]+)"', su)
            cat[s] = {"nome": html.unescape(re.search(r"<b>(.*?)</b>", su).group(1)), "area": area,
                      "img": img.group(1) if img else None,
                      "durata": html.unescape(re.search(r"<small>(.*?)</small>", su).group(1)) if "<small>" in su else None}
    return cat

def scheda_trattamento(s, t):
    img = f'<span class="card-img"><img src="{t["img"]}" alt="{attr(t["nome"])}" width="400" height="250" loading="lazy" decoding="async"></span>' if t["img"] else ""
    dur = f'<span class="card-s num">{esc(t["durata"])}</span>' if t["durata"] else ""
    return (f'<a class="card" href="/{s}/">\n{img}  <span class="card-t">\n    <span class="card-k">{esc(t["area"])}</span>\n'
            f'    <strong>{esc(t["nome"])}</strong>\n{dur}    <span class="link">Scheda del trattamento</span>\n  </span>\n</a>\n')

def scheda_trattamento_md(s, t):
    img = f'![{t["nome"]}]({t["img"]}) ' if t["img"] else ""
    dur = f'{t["durata"]} ' if t["durata"] else ""
    return f'[{img}{t["area"]} {t["nome"]} {dur}Scheda del trattamento]({SITO}/{s}/)'

def scheda_md_da_html(s, c):
    alt = re.search(r'alt="([^"]*)"', c); img = re.search(r'<img src="([^"]+)"', c)
    k = re.search(r'<span class="card-k">(.*?)</span>', c).group(1); n = re.search(r"<strong>(.*?)</strong>", c).group(1)
    dur = re.search(r'<span class="card-s[^"]*">(.*?)</span>', c)
    testa = f"![{html.unescape(alt.group(1))}]({img.group(1)}) " if img else ""
    return f"[{testa}{html.unescape(k)} {html.unescape(n)} " + (html.unescape(dur.group(1)) + " " if dur else "") + f"Scheda del trattamento]({SITO}/{s}/)"

def cta(slug_tratt):
    """Invito alla visita (HTML e .md): quello della pagina del trattamento, o quello generico della pagina Blog."""
    sorg = slug_tratt or "blog"
    h = leggi(DIST / sorg / "index.html"); md = leggi(DIST / sorg / "index.md")
    ch = re.search(r'<section class="cta".*?</section>', h, re.S).group(0)
    fine = "Comunicazione informativa ai sensi della Legge 145/2018: nessuna promessa di risultato."
    j = md.rindex(fine) + len(fine); cm = md[md.rindex("Prenotazione\n", 0, j):j]
    return ch, cm

# ---------------------------------------------------------------- schede articolo

def scheda_blog(d, mini):
    c = d["categoria"]
    return (f'<div class="art-w" data-cat="{c}"><article class="art">\n'
            f'  <a class="art-img" href="/{d["slug"]}/" tabindex="-1" aria-hidden="true"><img src="{mini}" alt="" width="400" height="250" loading="lazy" decoding="async"></a>\n'
            f'  <div class="art-t">\n    <p class="art-k"><span class="c">{CATEGORIE[c]}</span><time datetime="{d["data"]}">{data_it(d["data"])}</time></p>\n'
            f'    <h3><a href="/{d["slug"]}/">{esc(d["titolo"])}</a></h3>\n'
            f'<p class="art-x">{esc(d["estratto"])}</p>    <p class="by"><span class="mono" aria-hidden="true">F</span><span>di <b>Dott. Umberto Fama</b></span></p>\n'
            f'  </div>\n</article></div>')

def scheda_blog_md(d):
    return (f'{CATEGORIE[d["categoria"]]} {data_it(d["data"])}\n\n### [{d["titolo"]}]({SITO}/{d["slug"]}/)\n\n'
            f'{d["estratto"]}\n\ndi **Dott. Umberto Fama**\n\n')

# ---------------------------------------------------------------- pagina articolo

def sostituisci(h, pat, nuovo, flags=re.S, conta=1, nome=""):
    h2, n = re.subn(pat, lambda m: nuovo(m) if callable(nuovo) else nuovo, h, count=conta, flags=flags)
    if n == 0: raise SystemExit(f"Parte della pagina non trovata: {nome or pat[:60]}")
    return h2

def pagina_html(h, d, ctx):
    s, url, tit, breve = d["slug"], f'{SITO}/{d["slug"]}/', d["titolo"], d["titolo_breve"]
    img, iw, ih = ctx["img"], ctx["iw"], ctx["ih"]
    h = sostituisci(h, r"<title>.*?</title>", f"<title>{esc(breve + FIRMA)}</title>", nome="title")
    h = sostituisci(h, r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{attr(d["descrizione"])}">')
    h = sostituisci(h, r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">')
    h = sostituisci(h, r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{attr(breve + FIRMA)}">')
    h = sostituisci(h, r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{attr(d["descrizione"])}">')
    h = sostituisci(h, r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">')
    h = sostituisci(h, r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{d.get("immagine_social") or img}">')
    h = sostituisci(h, r'<meta property="article:published_time" content="[^"]*">', f'<meta property="article:published_time" content="{d["data"]}">')
    vecchio = re.search(r'"@type": "BlogPosting".*?"dateModified": "([0-9-]+)"', h)
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": tit, "url": url, "datePublished": d["data"],
          "dateModified": ctx["modificato"], "inLanguage": "it", "image": img,
          "author": {"@type": "Person", "name": "Dott. Umberto Fama", "url": f"{SITO}/chi-sono/"},
          "publisher": {"@id": f"{SITO}/#physician"}, "description": d["descrizione"], "mainEntityOfPage": url}
    h = sostituisci(h, r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "BlogPosting".*?</script>',
                    '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>", nome="BlogPosting")
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Blog", "item": f"{SITO}/blog/"},
        {"@type": "ListItem", "position": 2, "name": tit, "item": url}]}
    h = sostituisci(h, r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "BreadcrumbList".*?</script>',
                    '<script type="application/ld+json">' + json.dumps(bc, ensure_ascii=False) + "</script>", nome="BreadcrumbList")
    # intestazione
    h = sostituisci(h, r'(<li><a href="/blog/">Blog</a></li><li aria-current="page">).*?(</li>)', lambda m: m.group(1) + esc(tit) + m.group(2))
    c = d["categoria"]
    h = sostituisci(h, r'(<header class="ph ph-post">.*?)<p class="eye"><a href="/blog/#[^"]*">.*?</a></p>',
                    lambda m: m.group(1) + f'<p class="eye"><a href="/blog/#{c}">{CATEGORIE[c]}</a></p>', nome="categoria")
    h = sostituisci(h, r"(<header class=\"ph ph-post\">.*?)<h1>.*?</h1>", lambda m: m.group(1) + f"<h1>{esc(tit)}</h1>", nome="h1")
    tr = "".join(f' <a class="link" href="/{t}/">Trattamento di cui si parla: {esc(ctx["cat"][t]["nome"])}</a>' for t in d["trattamenti"]).strip()
    h = sostituisci(h, r'(<p class="by"><span class="mono" aria-hidden="true">F</span><span>di <b>Dott\. Umberto Fama</b><small>)<time datetime="[^"]*">.*?</time>(</small></span></p>\n).*?(</div></header>)',
                    lambda m: m.group(1) + f'<time datetime="{d["data"]}">{data_it(d["data"])}</time>' + m.group(2) + (f"<p>{tr}</p>" if tr else "") + m.group(3), nome="data e trattamenti")
    dim = f' width="{iw}" height="{ih}"' if iw else ""
    def fig(m):
        dd = dim or (m.group(2) if m.group(1) == img else "")
        return f'<figure class="post-img arch-wide"><img src="{img}" alt="{attr(tit)}"{dd}></figure>'
    h = sostituisci(h, r'<figure class="post-img arch-wide"><img src="([^"]*)" alt="[^"]*"((?: width="\d+" height="\d+")?)></figure>', fig, nome="immagine")
    # testo e firma
    a = h.index('<article class="prose post-text">') + len('<article class="prose post-text">')
    z = h.index('    <p class="firma">', a)
    h = h[:a] + "\n" + ctx["corpo_html"] + "\n" + h[z:]
    firma = f"Pubblicato il {data_it(d['data'])}" + (f" · aggiornato il {data_it(ctx['modificato'])}" if ctx["modificato"] > d["data"] else "")
    h = sostituisci(h, r'(<p class="firma">.*?<small>)[^<]*(</small>)', lambda m: m.group(1) + firma + m.group(2))
    # schede trattamento
    aside = ""
    if d["trattamenti"]:
        n = len(d["trattamenti"])
        aside = ('  <aside class="post-rel" aria-labelledby="h-rel">\n    <p class="eye" id="h-rel">' +
                 "Il trattamento di cui si parla" +
                 f'</p>\n    <div class="cards cards-2">' + "".join(ctx["schede_tratt"][t] for t in d["trattamenti"]) + "</div>\n  </aside>\n")
    h = sostituisci(h, r'(    <p class="firma">.*?</p>\n  </article>\n)(?:  <aside class="post-rel".*?</aside>\n)?', lambda m: m.group(1) + aside, nome="schede trattamento")
    h = sostituisci(h, r'<section class="cta".*?</section>', ctx["cta_html"], nome="invito alla visita")
    # articoli correlati (le schede vere le mette correlati-schede.py)
    griglia = "\n".join(f'<article class="art"><h3><a href="/{r}/">{r}</a></h3></article>' for r in ctx["correlati"])
    h = sostituisci(h, r'(<section class="sec blog-sec blog-rel".*?<div class="arts-grid[^"]*">).*?(</div>\n</div></section>)',
                    lambda m: m.group(1) + "\n" + griglia + "\n" + m.group(2), nome="articoli correlati")
    return h

def pagina_md(md, d, ctx, h_finale):
    s, url, tit = d["slug"], f'{SITO}/{d["slug"]}/', d["titolo"]
    fm = (f'---\ntitle: {json.dumps(d["titolo_breve"], ensure_ascii=False)}\ndescription: {json.dumps(d["descrizione"], ensure_ascii=False)}\n'
          f'url: "{url}"\ncanonical: "{url}"\n---\n')
    md = sostituisci(md, r"^---\n.*?\n---\n", fm, nome="front matter md")
    md = sostituisci(md, r"(- \[Blog\]\(https://www\.dottorfamaumberto\.it/blog/\)\n- ).*?\n", lambda m: m.group(1) + tit + "\n")
    c = d["categoria"]
    tr = " ".join(f'[Trattamento di cui si parla: {ctx["cat"][t]["nome"]}]({SITO}/{t}/)' for t in d["trattamenti"])
    testa = (f"[{CATEGORIE[c]}]({SITO}/blog/#{c})\n\n# {tit}\n\ndi **Dott. Umberto Fama** {data_it(d['data'])}\n\n" +
             (tr + "\n\n" if tr else "") + f"![{tit}]({ctx['img']})\n\n")
    md = sostituisci(md, r"\[[^\]]*\]\(https://www\.dottorfamaumberto\.it/blog/#[^)]*\)\n\n# .*?\n\n!\[[^\]]*\]\([^)]*\)\n\n", testa, nome="intestazione md")
    i = md.index("\n", md.index("\n![") + 1) + 1
    j = md.index("Articolo a cura del", i)
    md = md[:i] + "\n" + corpo_md(d["corpo"]) + "\n\n" + md[j:]
    firma = re.search(r"<small>(Pubblicato il [^<]*)</small>", h_finale).group(1)
    md = sostituisci(md, r"(Articolo a cura del \*\*Dott\. Umberto Fama\*\* )Pubblicato il [^\n]*\n", lambda m: m.group(1) + firma + "\n")
    blocco = ""
    if d["trattamenti"]:
        blocco = "Il trattamento di cui si parla\n\n" + \
                 "\n".join(ctx["schede_tratt_md"][t] for t in d["trattamenti"]) + "\n\n"
    md = sostituisci(md, r"(Articolo a cura del [^\n]*\n\n)(?:I?l? ?[Tt]rattament[oi] di cui si parla\n\n.*?\n\n)?Prenotazione\n.*?Comunicazione informativa ai sensi della Legge 145/2018: nessuna promessa di risultato\.",
                     lambda m: m.group(1) + blocco + ctx["cta_md"], nome="trattamenti e invito md")
    # correlati: dalle schede finali della pagina HTML
    sez = re.search(r'class="sec blog-sec blog-rel".*?</section>', h_finale, re.S).group(0)
    righe = []
    for sl in re.findall(r'<h3><a href="/([^/]+)/"', sez):
        x = ctx["tutti"][sl]
        righe.append(f'{CATEGORIE[x["categoria"]]} {data_it(x["data"])}\n\n### [{x["titolo"]}]({SITO}/{sl}/)\n\ndi **Dott. Umberto Fama**')
    md = sostituisci(md, r"(## Continui a leggere\n\n\[Tutti gli articoli\]\(https://www\.dottorfamaumberto\.it/blog/\)\n\n).*$",
                     lambda m: m.group(1) + "\n\n".join(righe) + "\n", nome="correlati md")
    return md

# ---------------------------------------------------------------- pagine comuni

ORDINE = {}
def ordina(articoli):
    """Dal più recente; a parità di data resta l'ordine attuale della pagina Blog (i nuovi prima)."""
    if not ORDINE:
        for i, sl in enumerate(re.findall(r'<div class="art-w"[^>]*><article class="art">.*?<h3><a href="/([^/]+)/"', leggi(DIST / "blog/index.html"), re.S)):
            ORDINE.setdefault(sl, i)
    return sorted(articoli, key=lambda d: (tuple(-int(x) for x in d["data"].split("-")), ORDINE.get(d["slug"], -1)))

def aggiorna_blog_index(articoli, schede):
    p, pm = DIST / "blog/index.html", DIST / "blog/index.md"
    h = leggi(p)
    ordinati = ordina(articoli)
    elenco = "\n".join(schede[d["slug"]] for d in ordinati)
    h = sostituisci(h, r'(<div class="arts-grid arts-all" id="elenco">\n).*?(  </div>\n</div>\n<section class="cta")', lambda m: m.group(1) + elenco + "\n" + m.group(2), nome="elenco blog")
    h = re.sub(r'(<p class="mast">.*?<span>)\d+( articol[oi]</span></p>)', lambda m: f"{m.group(1)}{len(articoli)}{m.group(2)}", h, count=1)
    for c in CATEGORIE:
        n = sum(1 for d in articoli if d["categoria"] == c)
        h = re.sub(r'(<button type="button" class="chip" id="' + c + r'"[^>]*>[^<]*<span class="num">)\d+(</span>)', lambda m: f"{m.group(1)}{n}{m.group(2)}", h)
    h = re.sub(r'(<button type="button" class="chip[^"]*"[^>]*data-cat="tutti"[^>]*>[^<]*<span class="num">)\d+(</span>)', lambda m: f"{m.group(1)}{len(articoli)}{m.group(2)}", h)
    p.write_text(h, encoding="utf-8")
    md = leggi(pm)
    voci = "".join(scheda_blog_md(d) for d in ordinati)
    md = sostituisci(md, r"(## Tutti gli articoli\n\n).*?(Prenotazione\n)", lambda m: m.group(1) + voci + m.group(2), nome="elenco blog md")
    md = re.sub(r"(Laser )\d+( articol[oi])", lambda m: f"{m.group(1)}{len(articoli)}{m.group(2)}", md, count=1)
    pm.write_text(md, encoding="utf-8")

def aggiorna_mappa(articoli):
    p, pm = DIST / "mappa-del-sito/index.html", DIST / "mappa-del-sito/index.md"
    ordinati = ordina(articoli)
    h = leggi(p)
    h = sostituisci(h, r'(<section class="mappa-blog"><h2><a href="/blog/">Blog</a></h2><ul>).*?(</ul></section>)',
                    lambda m: m.group(1) + "".join(f'<li><a href="/{d["slug"]}/">{esc(d["titolo"])}</a> <small>{data_it(d["data"])}</small></li>' for d in ordinati) + m.group(2),
                    nome="mappa del sito")
    p.write_text(h, encoding="utf-8")
    md = leggi(pm)
    righe = "".join(f'- [{d["titolo"]}]({SITO}/{d["slug"]}/) {data_it(d["data"])}\n' for d in ordinati)
    md = re.sub(r"(?:- \[[^\]]*\]\(https://www\.dottorfamaumberto\.it/[^)]*/\) \d{1,2} \w+ \d{4}\n)+", lambda m: righe, md, count=1)
    pm.write_text(md, encoding="utf-8")

SEZ_TRATT = ('<section class="sec blog-sec blog-rel" aria-labelledby="h-art"><div class="wrap">\n'
             '  <div class="h h-split"><div><p class="eye">Dal blog</p><h2 id="h-art">Per <em>approfondire</em></h2></div>'
             '<p>Gli articoli del Dottore collegati a questo trattamento.</p></div>\n  <div class="arts-grid"></div>\n</div></section>\n\n')

def collega_trattamenti(articoli):
    """Ogni articolo compare nella sezione «Per approfondire» delle pagine dei suoi trattamenti (le schede le
    completa correlati-schede.py). Non toglie articoli già presenti: le scelte fatte a mano restano."""
    for d in articoli:
        for t in d["trattamenti"]:
            p = DIST / t / "index.html"; h = leggi(p)
            if f'<h3><a href="/{d["slug"]}/"' in (re.search(r'class="sec blog-sec blog-rel".*?</section>', h, re.S) or [""])[0]: continue
            if 'class="sec blog-sec blog-rel"' not in h:
                h = h.replace('<section class="cta"', SEZ_TRATT + '<section class="cta"', 1)
            h = re.sub(r'(class="sec blog-sec blog-rel".*?<div class="arts-grid[^"]*">)', lambda m: m.group(1) + f'\n<article class="art"><h3><a href="/{d["slug"]}/">{d["slug"]}</a></h3></article>', h, count=1, flags=re.S)
            p.write_text(h, encoding="utf-8")

def togli_articolo(slug):
    """Articolo passato a bozza o cancellato: via la pagina e i riferimenti nelle sezioni di articoli."""
    import shutil
    if (DIST / slug).exists(): shutil.rmtree(DIST / slug)
    for p in DIST.glob("*/index.html"):
        h = leggi(p); h2 = re.sub(r'\n?<article class="art">(?:(?!</article>).)*?<h3><a href="/' + re.escape(slug) + r'/">.*?</article>', "", h, flags=re.S)
        if h2 != h: p.write_text(h2, encoding="utf-8")

def esegui(script, *arg):
    subprocess.run([sys.executable, str(RADICE / "tools" / script), *arg], check=True, cwd=RADICE)

def scrivi_config(cat):
    """dist/admin/config.yml del pannello: campi dell'articolo e scelte (categorie, trattamenti) prese dal sito."""
    import yaml
    opz_tr = [{"label": f'{t["area"]} · {t["nome"]}', "value": s} for s, t in cat.items()]
    c = {
        "backend": {"name": "github", "repo": "AbcWebAgency-123/umberto-fama-site", "branch": "main",
                    "base_url": SITO, "auth_endpoint": "admin/accesso.php",
                    "commit_messages": {"create": "Blog: nuovo articolo «{{slug}}» (dal pannello)",
                                        "update": "Blog: modifica «{{slug}}» (dal pannello)",
                                        "delete": "Blog: eliminato «{{slug}}» (dal pannello)",
                                        "uploadMedia": "Blog: immagine {{path}} (dal pannello)",
                                        "deleteMedia": "Blog: tolta immagine {{path}} (dal pannello)"}},
        "locale": "it", "site_url": SITO, "display_url": SITO, "logo_url": "/static/img/favicon.svg",
        "media_folder": "contenuti/blog/immagini", "public_folder": "immagini",
        "slug": {"encoding": "ascii", "clean_accents": True, "sanitize_replacement": "-"},
        "collections": [{
            "name": "blog", "label": "Articoli", "label_singular": "Articolo", "folder": "contenuti/blog", "extension": "md",
            "format": "frontmatter", "create": True, "delete": True, "slug": "{{slug}}", "identifier_field": "titolo",
            "summary": "{{bozza | ternary('BOZZA · ', '')}}{{titolo}} · {{data | date('DD/MM/YYYY')}}", "preview_path": "{{slug}}/",
            "sortable_fields": ["data", "titolo"],
            "view_filters": [{"label": "Bozze", "field": "bozza", "pattern": True}],
            "description": "Con «Pubblica» l'articolo va online in 2–3 minuti, insieme a Blog, home e ricerca del sito. Per salvare senza pubblicare, attivare «Bozza» prima di premere «Pubblica».",
            "fields": [
                {"name": "titolo", "label": "Titolo", "widget": "string",
                 "hint": "Il titolo completo dell'articolo. Da qui nasce anche l'indirizzo della pagina, che dopo la prima pubblicazione non cambia più."},
                {"name": "bozza", "label": "Bozza: non visibile sul sito", "widget": "boolean", "default": False, "required": False,
                 "hint": "Attivo: «Pubblica» salva il testo ma l'articolo non va online (se lo era, viene tolto). Spento: con «Pubblica» l'articolo va online in 2–3 minuti."},
                {"name": "categoria", "label": "Categoria", "widget": "select", "options": [{"label": v, "value": k} for k, v in CATEGORIE.items()]},
                {"name": "immagine", "label": "Immagine principale", "widget": "image", "choose_url": False,
                 "hint": "Foto orizzontale, larga almeno 1600 px. Il sito prepara da solo la versione per il web e la miniatura."},
                {"name": "body", "label": "Testo dell'articolo", "widget": "markdown", "modes": ["rich_text", "raw"],
                 "buttons": ["bold", "italic", "link", "heading-two", "heading-three", "bulleted-list", "numbered-list", "quote"],
                 "editor_components": ["image"],
                 "hint": "Per i sottotitoli usare il pulsante «H». Collegamenti alle pagine del sito: /nome-pagina/. In fondo, una sezione «Fonti» con le pubblicazioni citate."},
                {"name": "titolo_breve", "label": "Titolo per Google e social", "widget": "contatore", "min": 30, "max": 60,
                 "hint": "Versione breve del titolo, senza «Dott. Umberto Fama» (lo aggiunge il sito)."},
                {"name": "descrizione", "label": "Descrizione per Google", "widget": "contatore", "multiline": True, "min": 120, "max": 160,
                 "hint": "Una o due frasi che riassumono l'articolo: compaiono sotto il titolo nei risultati di Google."},
                {"name": "estratto", "label": "Estratto per le schede", "widget": "contatore", "multiline": True, "min": 120, "max": 240,
                 "hint": "Due o tre righe che compaiono nelle schede del Blog e della home."},
                {"name": "trattamenti", "label": "Trattamenti di cui si parla", "widget": "select", "multiple": True, "required": False, "options": opz_tr,
                 "hint": "Collegano l'articolo alle pagine dei trattamenti. Il primo determina l'invito alla visita in fondo all'articolo."},
                {"name": "correlati", "label": "Articoli correlati", "widget": "relation", "collection": "blog", "multiple": True, "max": 3, "required": False,
                 "search_fields": ["titolo"], "display_fields": ["titolo"], "value_field": "{{slug}}",
                 "hint": "Fino a 3. Se il campo resta vuoto, compaiono i 3 articoli più recenti della stessa categoria."},
                {"name": "data", "label": "Data di pubblicazione", "widget": "datetime", "format": "YYYY-MM-DD", "date_format": "DD/MM/YYYY", "time_format": False, "picker_utc": True, "default": "{{now}}"},
                {"name": "immagine_social", "label": "Immagine per i social (facoltativa)", "widget": "string", "required": False,
                 "hint": "Indirizzo di un'immagine diversa da usare nelle anteprime social. Di norma si lascia vuoto."},
                {"name": "miniatura", "label": "Miniatura", "widget": "hidden", "required": False},
            ]}]}
    testo = "# Generato da tools/pubblica-blog.py: non modificare a mano.\n" + yaml.safe_dump(c, allow_unicode=True, sort_keys=False, width=200)
    dati = "/* Generato da tools/pubblica-blog.py */\nwindow.FAMA = " + json.dumps({"categorie": CATEGORIE, "trattamenti": {k: v["nome"] for k, v in cat.items()}}, ensure_ascii=False) + ";\n"
    pd = DIST / "admin/dati.js"
    if not pd.exists() or leggi(pd) != dati: pd.write_text(dati, encoding="utf-8")
    p = DIST / "admin/config.yml"
    if not p.exists() or leggi(p) != testo: p.write_text(testo, encoding="utf-8")

# ---------------------------------------------------------------- principale

def main():
    verifica = "--verifica" in sys.argv
    if verifica:   # lavora su una copia
        import shutil, tempfile
        tmp = pathlib.Path(tempfile.mkdtemp()); shutil.copytree(RADICE, tmp / "r", ignore=shutil.ignore_patterns(".git"))
        r = subprocess.run([sys.executable, str(tmp / "r/tools/pubblica-blog.py")], cwd=tmp / "r")
        d = subprocess.run(["diff", "-rq", str(RADICE / "dist"), str(tmp / "r/dist")], capture_output=True, text=True).stdout
        print(d or "Nessuna differenza."); sys.exit(1 if d or r.returncode else 0)
    fonti = [leggi_fonte(p) for p in sorted(FONTI.glob("*.md"))]
    pubblicati = [d for d in fonti if not d["bozza"]]
    slugs = {d["slug"] for d in pubblicati}
    # articoli tolti: pagine di articoli (BlogPosting) che non hanno più una fonte pubblicata
    for p in DIST.glob("*/index.html"):
        if p.parent.name not in slugs and '<header class="ph ph-post">' in leggi(p):   # solo pagine articolo
            togli_articolo(p.parent.name); print(f"tolto: {p.parent.name}")
    cat = catalogo_trattamenti()
    scrivi_config(cat)
    for d in pubblicati:
        for t in d["trattamenti"]:
            if t not in cat: raise SystemExit(f"{d['slug']}: trattamento «{t}» sconosciuto")
        for r in d["correlati"]:
            if r not in slugs: raise SystemExit(f"{d['slug']}: articolo correlato «{r}» sconosciuto o non pubblicato")
    # schede dei trattamenti: quella già usata nel sito, se c'è (così le pagine esistenti non cambiano)
    usate = {}
    for p in DIST.glob("*/index.html"):
        for m in re.finditer(r'<a class="card" href="/([^/]+)/">\n.*?</a>\n', leggi(p), re.S): usate.setdefault(m.group(1), m.group(0))
    immagini, schede = {}, {}
    for d in pubblicati:
        immagini[d["slug"]] = prepara_immagine(d)
        schede[d["slug"]] = scheda_blog(d, immagini[d["slug"]][3])
    nuovi = []
    for d in pubblicati:
        s = d["slug"]; ph, pm = DIST / s / "index.html", DIST / s / "index.md"
        esiste = ph.exists()
        h0 = leggi(ph) if esiste else leggi(DIST / MODELLO / "index.html")
        md0 = leggi(pm) if esiste else leggi(DIST / MODELLO / "index.md")
        if not esiste: nuovi.append(s)
        img, iw, ih, _ = immagini[s]
        ch = corpo_html(d["corpo"])
        vecchio_mod = re.search(r'"dateModified": "([0-9-]+)"', h0).group(1)
        if not esiste: modificato = d["data"]
        else:
            a = h0.index('<article class="prose post-text">'); z = h0.index('    <p class="firma">', a)
            modificato = OGGI if testo(h0[a + len('<article class="prose post-text">'):z]) != testo(ch) else vecchio_mod
        modificato = max(modificato, d["data"])
        correlati = d["correlati"] or [x["slug"] for x in sorted((x for x in pubblicati if x["categoria"] == d["categoria"] and x["slug"] != s),
                                                                 key=lambda x: x["data"], reverse=True)][:3]
        if len(correlati) < 3:
            correlati += [x["slug"] for x in sorted((x for x in pubblicati if x["slug"] != s and x["slug"] not in correlati), key=lambda x: x["data"], reverse=True)][:3 - len(correlati)]
        primo = re.search(r'<header class="ph ph-post">.*?</header>', h0, re.S).group(0)
        primo = (re.findall(r'<a class="link" href="/([^/]+)/">Trattament', primo) or [None])[0]
        if esiste and primo == (d["trattamenti"] or [None])[0]:   # stesso trattamento principale: l'invito resta com'è
            cta_h = re.search(r'<section class="cta".*?</section>', h0, re.S).group(0)
            fine = "Comunicazione informativa ai sensi della Legge 145/2018: nessuna promessa di risultato."
            j = md0.rindex(fine) + len(fine); cta_m = md0[md0.rindex("Prenotazione\n", 0, j):j]
        else:
            cta_h, cta_m = cta(d["trattamenti"][0] if d["trattamenti"] else None)
        ctx = {"img": img, "iw": iw, "ih": ih, "modificato": modificato, "corpo_html": ch, "cat": cat, "correlati": correlati,
               "schede_tratt": {t: usate.get(t) or scheda_trattamento(t, cat[t]) for t in d["trattamenti"]},
               "schede_tratt_md": {},
               "cta_html": cta_h, "cta_md": cta_m, "tutti": {x["slug"]: x for x in pubblicati}}
        ctx["schede_tratt_md"] = {t: scheda_md_da_html(t, ctx["schede_tratt"][t]) for t in d["trattamenti"]}
        h = pagina_html(h0, d, ctx)
        ph.parent.mkdir(exist_ok=True); ph.write_text(h, encoding="utf-8")
        d["_ctx"], d["_md0"] = ctx, md0
    aggiorna_blog_index(pubblicati, schede)
    collega_trattamenti(pubblicati)
    esegui("correlati-schede.py")
    for d in pubblicati:   # il .md dopo le schede definitive dei correlati
        ph, pm = DIST / d["slug"] / "index.html", DIST / d["slug"] / "index.md"
        pm.write_text(pagina_md(d["_md0"], d, d["_ctx"], leggi(ph)), encoding="utf-8")
    esegui("home-blog.py")
    aggiorna_mappa(pubblicati)
    esegui("genera-sitemap.py")
    esegui("genera-indice-ricerca.py")
    print(f"Blog: {len(pubblicati)} articoli pubblicati" + (f", nuovi: {', '.join(nuovi)}" if nuovi else ""))

if __name__ == "__main__":
    main()
