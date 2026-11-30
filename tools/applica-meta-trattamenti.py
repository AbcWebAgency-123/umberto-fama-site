"""Aggiorna title, meta description ed eventualmente H1 delle pagine trattamento
(HTML, .md, Open Graph, Twitter, JSON-LD, llms.txt, ai-catalog.json). Idempotente.
Uso: python3 tools/applica-meta-trattamenti.py, poi tools/genera-indice-ricerca.py"""
import html, json, re, sys, importlib.util, pathlib
spec = importlib.util.spec_from_file_location("ab", pathlib.Path(__file__).with_name("applica-blog.py"))
ab = importlib.util.module_from_spec(spec); spec.loader.exec_module(ab)
DIST, SITO, FIRMA = ab.DIST, ab.SITO, ab.FIRMA
R = "Visita a Roma e Aprilia."
PAGINE = {
 "lifting-delle-braccia": dict(breve="Brachioplastica a Roma e Aprilia", h1="Brachioplastica (lifting delle braccia) a Roma e Aprilia", h1_html="Brachioplastica (lifting delle braccia) <em>a&nbsp;Roma&nbsp;e&nbsp;Aprilia</em>",
   meta=f"Brachioplastica o lifting delle braccia: indicazioni dopo un dimagrimento o in caso di rilassamento cutaneo, cicatrici, decorso e rischi. {R}"),
 "lifting-cosce-braccia-aprilia-roma": dict(meta=f"Lifting delle cosce: quando può essere indicato in caso di cute in eccesso dopo un dimagrimento, cicatrici, decorso e possibili complicanze. {R}"),
 "chirurgia-micrografica-di-mohs": dict(meta=f"Chirurgia micrografica di Mohs per selezionati tumori cutanei del volto: asportazione con controllo istologico dei margini e ricostruzione. {R}"),
 "trattamento-prp-roma-cuoio-capelluto-terapia-alopecia": dict(breve="PRP per l’alopecia a Roma e Aprilia", h1="PRP del cuoio capelluto per l’alopecia a Roma e Aprilia",
   meta=f"PRP del cuoio capelluto nell’alopecia androgenetica: indicazioni, svolgimento delle sedute, risultati attesi e limiti. {R}"),
 "couperose-rosacea-roma-aprilia": dict(meta=f"Couperose e rosacea: valutazione e trattamento con laser vascolare e luce pulsata, numero di sedute, limiti e cautele. {R}"),
 "trattamento-iperidrosi-roma-sudorazione-eccessiva": dict(breve="Trattamento dell’iperidrosi a Roma e Aprilia",
   meta=f"Iperidrosi: valutazione della sudorazione eccessiva e opzioni di trattamento, tra cui la tossina botulinica, durata ed effetti indesiderati. {R}"),
 "rughe-ringiovanimento-cutaneo-laser-skin-resurfacing-roma-aprilia": dict(breve="Resurfacing laser a Roma e Aprilia",
   meta=f"Resurfacing laser per rughe e qualità della pelle: sistemi ablativi e frazionati, indicazioni, tempi di recupero e rischi. {R}"),
 "cicatrici-cheloidi-esiti-acne-roma-aprilia": dict(breve="Cicatrici e cheloidi: laser a Roma e Aprilia",
   meta="Cicatrici atrofiche, ipertrofiche, cheloidi ed esiti di acne: valutazione e trattamenti laser o combinati, con limiti e tempi di recupero. Roma e Aprilia."),
 "nevi-verruche-cisti-fibromi-condilomi-roma-aprilia": dict(breve="Nevi, verruche e fibromi a Roma e Aprilia",
   meta=f"Nevi, verruche, cisti, fibromi e condilomi: diagnosi prima del trattamento e scelta tra laser, chirurgia ed esame istologico. {R}"),
 "asportazione-nevi-roma-aprilia": dict(meta=f"Asportazione dei nevi: quando è indicata, tecnica chirurgica che consente l’esame istologico, cicatrice e controlli. {R}"),
 "asportazione-tumori-cutanei-roma-aprilia": dict(breve="Asportazione tumori cutanei a Roma e Aprilia",
   meta=f"Carcinoma basocellulare, squamocellulare e melanoma: diagnosi, asportazione chirurgica con controllo dei margini e ricostruzione. {R}"),
 "liposcultura-non-chirurgica-roma-aprilia": dict(breve="Liposcultura non chirurgica a Roma e Aprilia",
   meta="Adiposità localizzate e intralipoterapia: per chi può essere indicata, numero di sedute, effetti indesiderati e limiti rispetto alla liposuzione. Roma e Aprilia."),
 "laser-frazionato-roma-aprilia": dict(meta=f"Laser frazionato ablativo e non ablativo: indicazioni per rughe, cicatrici e qualità della pelle, decorso e rischi. {R}"),
 "medicina-rigenerativa": dict(breve="Medicina rigenerativa e PRP a Roma e Aprilia",
   meta=f"PRP e medicina rigenerativa in estetica: indicazioni con evidenze, preparazione, svolgimento e limiti del trattamento. {R}"),
 "chirurgia-del-melanoma": dict(meta=f"Chirurgia del melanoma: asportazione, allargamento dei margini, linfonodo sentinella e percorso multidisciplinare. {R}"),
 "specialista-trattamento-cellulite-roma-aprilia": dict(meta="Cellulite: valutazione del tipo e del grado e possibili trattamenti, come onde d’urto e intralipoterapia, con risultati attesi e limiti. Roma e Aprilia."),
 "trattamento-biostimolazione-biorivitalizzazione-roma-aprilia": dict(breve="Biostimolazione cutanea a Roma e Aprilia",
   meta="Biostimolazione e biorivitalizzazione cutanea: prodotti e tecniche, come la bioristrutturazione con acido ialuronico, indicazioni e limiti. Roma e Aprilia."),
 "blefaroplastica-roma-aprilia": dict(meta=f"Blefaroplastica superiore e inferiore: indicazioni, tecnica, decorso, rischi e alternative come il laser resurfacing. {R}"),
 "angiomi-capillari-roma-aprilia": dict(meta="Angiomi e capillari cutanei: diagnosi e scelta tra osservazione, laser vascolare o asportazione, con numero di sedute e limiti. Roma e Aprilia."),
 "mastoplastica-additiva-roma-parioli-aprilia": dict(meta="Mastoplastica additiva: scelta delle protesi e della sede di inserimento, decorso, rischi come la contrattura capsulare e controlli nel tempo. Roma e Aprilia."),
 "tossina-botulinica-roma-aprilia": dict(meta="Tossina botulinica per le rughe d’espressione: zone trattate, durata dell’effetto, effetti indesiderati e limiti. Visita a Roma e Aprilia."),
 # Pagine con meta description in seconda persona («Sei alla ricerca…? Contattami!»)
 "asportazione-cisti-roma-aprilia": dict(meta=f"Cisti cutanee: valutazione clinica, quando è indicata l’asportazione chirurgica, esame istologico, cicatrice e decorso. {R}"),
 "depilazione-laser-roma-aprilia": dict(meta=f"Epilazione laser: valutazione di fototipo e tipo di pelo, numero di sedute, riduzione duratura dei peli, limiti ed effetti indesiderati. {R}"),
 "dietologia-percorsi-detox-roma-aprilia": dict(meta="Valutazione nutrizionale e percorsi alimentari personalizzati, nel rispetto delle condizioni cliniche individuali. Roma e Aprilia."),
 "fotoringiovanimento-roma-aprilia": dict(meta=f"Fotoringiovanimento con luce pulsata: macchie solari, capillari superficiali e qualità della pelle, numero di sedute, limiti e cautele. {R}"),
 "rimozione-laser-tatuaggi-roma-aprilia": dict(meta=f"Rimozione laser dei tatuaggi: fattori che influenzano il risultato, numero di sedute, limiti ed effetti indesiderati. {R}"),
 "specialista-mastopessi-roma-aprilia": dict(meta=f"Mastopessi: indicazioni nel seno ptosico, tecniche, eventuale associazione con protesi, cicatrici, decorso e rischi. {R}"),
 "specialista-otoplastica-roma-aprilia": dict(meta=f"Otoplastica per orecchie prominenti o asimmetriche: indicazioni, tecnica, anestesia, decorso e possibili complicanze. {R}"),
 "teleangectasie-varici-roma-aprilia": dict(meta=f"Teleangectasie e vene superficiali: valutazione delle cause e opzioni come scleroterapia e laser, con limiti e cautele. {R}"),
 "trattamento-laser-iperpigmentazioni-macchie-pelle-roma-aprilia": dict(meta=f"Macchie della pelle: diagnosi prima del trattamento, scelta tra laser e luce pulsata, limiti nel melasma e cautele. {R}"),
 "trattamento-laser-smagliature-roma-aprilia": dict(meta=f"Laser per smagliature: indicazioni per smagliature rosse e bianche, numero di sedute, recupero, risultati attesi e limiti. {R}"),
 "liposuzione-specialista-trattamento-liposcultura-roma-aprilia": dict(meta=f"Liposuzione e liposcultura per depositi adiposi localizzati: indicazioni, anestesia, decorso, rischi e limiti. {R}"),
 "miniaddominoplastica-roma": dict(meta=f"Miniaddominoplastica: quando può essere indicata per l’eccesso cutaneo dell’addome inferiore, cicatrice, decorso e rischi. {R}"),
}
def sostituisci_meta(slug, url, vecchia, nuova):
    """Solo nei contesti di descrizione (meta, og, twitter, JSON-LD, front matter, llms, ai-catalog):
    lo stesso testo può comparire nel corpo di altre pagine, che non va toccato."""
    n = 0
    e_v, e_n = html.escape(vecchia), html.escape(nuova)
    ph, pm = DIST / slug / "index.html", DIST / slug / "index.md"
    h = ab.leggi(ph); o = h
    h = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")([^"]*)"',
               lambda m: m.group(1) + (e_n if html.unescape(m.group(2)) == vecchia else m.group(2)) + '"', h)
    jv, jn = json.dumps(vecchia, ensure_ascii=False)[1:-1], json.dumps(nuova, ensure_ascii=False)[1:-1]
    h = h.replace(f'"description": "{jv}"', f'"description": "{jn}"')
    if h != o: ab.scrivi(ph, h); n += 1
    m = ab.leggi(pm); o = m; m = m.replace(f'description: "{vecchia}"', f'description: "{nuova}"', 1)
    if m != o: ab.scrivi(pm, m); n += 1
    p = DIST / "llms.txt"; t = ab.leggi(p); o = t
    t = re.sub(r"(\]\(" + re.escape(url) + r"\): )" + re.escape(vecchia), lambda m: m.group(1) + nuova, t)
    if t != o: ab.scrivi(p, t); n += 1
    p = DIST / "ai-catalog.json"; t = ab.leggi(p); o = t
    t = re.sub(r'("url": "' + re.escape(url) + r'",\s*"description": )"' + re.escape(jv) + '"', lambda m: m.group(1) + '"' + jn + '"', t)
    if t != o: ab.scrivi(p, t); n += 1
    return n

def main():
    tutti = ab.file_testo()
    for slug, d in PAGINE.items():
        ph, pm = DIST / slug / "index.html", DIST / slug / "index.md"
        h = ab.leggi(ph); url = f"{SITO}/{slug}/"
        vb = html.unescape(re.search(r"<title>(.*?)</title>", h).group(1)).replace(FIRMA, "").strip()
        vm = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', h).group(1))
        if vm != d["meta"] and html.unescape(vm) == d["meta"]: vm = d["meta"]
        vh = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S).group(1))).replace("\xa0", " ").strip()
        out = []
        if "breve" in d and d["breve"] != vb:
            out.append(f"title {ab.sostituisci_ovunque(vb + FIRMA, d['breve'] + FIRMA, tutti)}")
            s = ab.leggi(pm).replace(f'title: "{vb}"', f'title: "{d["breve"]}"'); ab.scrivi(pm, s)
            p = DIST / "llms.txt"; s = ab.leggi(p).replace(f"[{vb}]({url})", f"[{d['breve']}]({url})"); ab.scrivi(p, s)
            p = DIST / "ai-catalog.json"; s = ab.leggi(p)
            s = re.sub(r'"title": "' + re.escape(json.dumps(vb, ensure_ascii=False)[1:-1]) + r'"(\s*,\s*"url": "' + re.escape(url) + '")',
                       lambda m: '"title": ' + json.dumps(d["breve"], ensure_ascii=False) + m.group(1), s); ab.scrivi(p, s)
        if d["meta"] != vm:
            out.append(f"meta {sostituisci_meta(slug, url, vm, d['meta'])}")
        if "h1" in d:
            h = ab.leggi(ph); o = h
            interno = d.get("h1_html", html.escape(d["h1"], quote=False))
            h = re.sub(r"(<h1[^>]*>)(.*?)(</h1>)", lambda m: m.group(1) + interno + m.group(3), h, count=1, flags=re.S)
            if h != o: ab.scrivi(ph, h); out.append("h1")
            s = ab.leggi(pm); o = s
            s = re.sub(r"\n# [^\n]*\n", lambda m: f"\n# {d['h1']}\n", s, count=1)
            if s != o: ab.scrivi(pm, s); out.append("h1 md")
        print(slug, ", ".join(out) or "invariata")
if __name__ == "__main__":
    for s, d in PAGINE.items():
        n = len(d["meta"]); assert n <= 165, (s, n)
        if "breve" in d: assert len(d["breve"] + FIRMA) <= 66, (s, len(d["breve"] + FIRMA))
    main()
