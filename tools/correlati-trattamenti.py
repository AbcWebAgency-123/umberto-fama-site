"""Aggiunge schede articolo nella sezione «Per approfondire» delle pagine trattamento
(HTML e .md). Crea la sezione se manca. Idempotente."""
import re, pathlib, html
D = pathlib.Path(__file__).resolve().parent.parent / "dist"
SITO = "https://www.dottorfamaumberto.it"
AGGIUNTE = {
 "asportazione-tumori-cutanei-roma-aprilia": ["carcinoma-basocellulare-metatipico-revisione-clinica", "melanoma-riconoscerlo-curarlo-in-tempo"],
 "chirurgia-micrografica-di-mohs": ["carcinoma-basocellulare-metatipico-revisione-clinica"],
 "chirurgia-dermatologica-roma-aprilia": ["carcinoma-basocellulare-metatipico-revisione-clinica"],
 "asportazione-nevi-roma-aprilia": ["melanoma-riconoscerlo-curarlo-in-tempo", "come-eliminare-imperfezioni-pelle-laser-chirurgici"],
 "chirurgia-estetica-roma-aprilia": ["equilibrio-armonia-principi-chirurgia-medicina-estetica", "dismorfofobia-corpo-ossessione"],
 "lipofilling": ["medicina-rigenerativa-prp-cellule-staminali-ringiovanire-corpo"],
 "liposcultura-non-chirurgica-roma-aprilia": ["onde-durto-soluzione-eliminare-cellulite"],
 "couperose-rosacea-roma-aprilia": ["luce-pulsata-laser-quale-scegliere-per-bellezza"],
 "rughe-ringiovanimento-cutaneo-laser-skin-resurfacing-roma-aprilia": ["fraxel-laser-cura-pelle"],
}
blog = (D / "blog/index.html").read_text(encoding="utf-8")
def scheda(slug):
    i = blog.find(f'href="/{slug}/"'); a = blog.rfind("<article", 0, i); b = blog.find("</article>", i) + 10
    return re.sub(r'<p class="art-x">.*?</p>', "", blog[a:b], flags=re.S).replace("</h3>\n    <p", "</h3>\n    <p")
def md_scheda(slug):
    s = scheda(slug)
    cat = re.search(r'<span class="c">(.*?)</span>', s).group(1); data = re.search(r"<time[^>]*>(.*?)</time>", s).group(1)
    tit = html.unescape(re.search(r"<h3><a [^>]*>(.*?)</a>", s).group(1))
    return f"{cat} {data}\n\n### [{tit}]({SITO}/{slug}/)\n\ndi **Dott. Umberto Fama**\n\n"
SEZ = ('<section class="sec blog-sec blog-rel" aria-labelledby="h-art"><div class="wrap">\n'
       '  <div class="h h-split"><div><p class="eye">Dal blog</p><h2 id="h-art">Per <em>approfondire</em></h2></div>'
       '<p>Gli articoli del Dottore collegati a questo trattamento.</p></div>\n  <div class="arts-grid"></div>\n</div></section>\n\n')
for pag, slugs in AGGIUNTE.items():
    ph = D / pag / "index.html"; h = ph.read_text(encoding="utf-8")
    pm = D / pag / "index.md"; m = pm.read_text(encoding="utf-8")
    if 'class="sec blog-sec blog-rel"' not in h:
        h = h.replace('<section class="cta"', SEZ + '<section class="cta"', 1)
        m = m.replace("Prenota\n\n## Chieda una", "Dal blog\n\n## Per approfondire\n\nGli articoli del Dottore collegati a questo trattamento.\n\nPrenota\n\n## Chieda una", 1)
    for s in slugs:
        i = h.find('class="sec blog-sec blog-rel"'); fine = h.find("</section>", i)
        if f'href="/{s}/"' in h[i:fine]: continue
        g = h.rfind("</div>\n</div></section>", i, fine + 10)
        h = h[:g] + scheda(s) + "\n" + h[g:]
        k = m.find("## Per approfondire"); c = m.find("Prenota\n\n## Chieda una", k)
        m = m[:c] + md_scheda(s) + m[c:]
        print(pag, "+", s)
    ph.write_text(h, encoding="utf-8"); pm.write_text(m, encoding="utf-8")
