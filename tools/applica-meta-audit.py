"""Titoli e meta description dall'audit SEO del 15 dicembre 2026:
- riscrive le 10 descrizioni rimaste dal vecchio sito (generiche o centrate sull'anestesia);
- porta i titoli entro 60 caratteri e le descrizioni entro 158.
Usa le funzioni di applica-meta-trattamenti.py (HTML, Open Graph, Twitter, JSON-LD, .md, llms.txt, ai-catalog.json).
Idempotente. Uso: python3 tools/applica-meta-audit.py, poi tools/genera-sitemap.py e tools/genera-indice-ricerca.py"""
import importlib.util, pathlib
spec = importlib.util.spec_from_file_location("amt", pathlib.Path(__file__).with_name("applica-meta-trattamenti.py"))
amt = importlib.util.module_from_spec(spec); spec.loader.exec_module(amt)
R = "Visita a Roma e Aprilia."
RA = "Roma e Aprilia."

PAGINE = {
 # --- descrizioni deboli (audit, punto 2) ---
 "rinoplastica-aprilia-roma": dict(meta=f"Rinoplastica: obiettivi estetici e funzionali, pianificazione, tecniche, decorso, stabilizzazione del risultato e possibili rischi. {R}"),
 "lipofilling": dict(meta=f"Lipofilling: aree trattabili, prelievo e trasferimento del grasso, decorso, limiti, eventuali sedute aggiuntive e rischi. {R}"),
 "lifting-facciale-roma": dict(meta=f"Lifting facciale: quali problemi affronta, scelta della tecnica, alternative non chirurgiche, recupero, risultato e rischi. {R}"),
 "specialista-addominoplastica-roma-aprilia": dict(meta=f"Addominoplastica: quando è indicata, diastasi dei retti, pianificazione, decorso, risultati, limiti e possibili complicanze. {R}"),
 "mastoplastica-riduttiva-aprilia-roma": dict(meta=f"Mastoplastica riduttiva: quando valutarla, in cosa consiste, cicatrici e sensibilità, preparazione, decorso e rischi. {R}"),
 "ginecomastia-roma-aprilia": dict(meta=f"Ginecomastia: distinguerla dall’adiposità, inquadramento, trattamenti possibili, cicatrici, recupero e quando non operare. {R}"),
 "cheiloplastica-roma": dict(meta=f"Cheiloplastica, la chirurgia del labbro: quando valutarla, valutazione funzionale, tecnica, cicatrici, decorso e rischi. {R}"),
 "chirurgia-estetica-roma-aprilia": dict(meta=f"Chirurgia estetica del seno, del viso, del corpo e dei genitali esterni femminili: interventi, indicazioni e domande frequenti. {RA}"),
 "medicina-estetica-roma-aprilia": dict(meta=f"Medicina estetica per viso e corpo: tossina botulinica, filler, labbra, biostimolazione, cellulite, adiposità localizzate e iperidrosi. {RA}"),
 "trattamenti-laser-roma-aprilia": dict(meta=f"Trattamenti laser per macchie, capillari, cicatrici, rughe, smagliature, tatuaggi ed epilazione: indicazioni e limiti. {RA}"),
 # --- titoli oltre 60 caratteri e/o descrizioni oltre 158 (audit, punto 3) ---
 "asportazione-tumori-cutanei-roma-aprilia": dict(breve="Asportazione tumori cutanei Roma Aprilia"),
 "carcinoma-basocellulare-metatipico-revisione-clinica": dict(breve="Carcinoma basocellulare metatipico",
   meta="Sintesi della revisione clinica sul carcinoma basocellulare metatipico pubblicata nel 2008, tra i cui autori figura il Dott. Umberto Fama."),
 "chi-sono": dict(breve="Chi sono: chirurgo plastico a Roma",
   meta="Il Dott. Umberto Fama, specialista in Chirurgia Plastica, Ricostruttiva ed Estetica: formazione, attività e ambiti di cura a Roma e Aprilia."),
 "chirurgia-dermatologica-roma-aprilia": dict(breve="Chirurgia dermatologica a Roma e Aprilia",
   meta=f"Nei, cisti, tumori cutanei e melanoma: valutazione clinica, asportazione con esame istologico, controllo dei margini e ricostruzione. {RA}"),
 "chirurgia-genitali-esterni-femminili-roma-aprilia": dict(breve="Labioplastica a Roma e Aprilia",
   meta="Labioplastica riduttiva delle piccole labbra: variabilità anatomica, visita, alternative, intervento, recupero e rischi. Roma e Aprilia."),
 "chirurgia-micrografica-di-mohs": dict(meta=f"Chirurgia di Mohs per selezionati tumori cutanei del volto: asportazione con controllo istologico dei margini e ricostruzione. {R}"),
 "chirurgia-riparativa-lobo-auricolare-roma-aprilia": dict(breve="Riparazione lobo orecchio Roma Aprilia"),
 "cicatrici-cheloidi-esiti-acne-roma-aprilia": dict(breve="Cicatrici e cheloidi a Roma e Aprilia"),
 "come-curare-cicatrici-patologiche": dict(breve="Cicatrici patologiche e trattamento",
   meta="Cicatrici cheloidee, ipertrofiche, atrofiche e retraenti: come si formano, quali disturbi danno e quali trattamenti medici, laser e chirurgici esistono."),
 "come-eliminare-cicatrici-acne-laser-ultrapulse-lumenis": dict(breve="Cicatrici da acne e laser CO₂"),
 "come-eliminare-imperfezioni-pelle-laser-chirurgici": dict(breve="Neoformazioni benigne e laser"),
 "come-scegliere-centro-giusto-trattamento-prp-calvizie": dict(breve="PRP per la calvizie: requisiti"),
 "contatti": dict(meta="Prima visita gratuita, ad eccezione della visita nutrizionale e dei percorsi clinici specifici per la cellulite. Prenoti su MioDottore, WhatsApp o telefono."),
 "depilazione-laser-roma-aprilia": dict(meta=f"Epilazione laser: fototipo e tipo di pelo, numero di sedute, riduzione duratura dei peli, limiti ed effetti indesiderati. {R}"),
 "dismorfofobia-corpo-ossessione": dict(breve="Dismorfofobia: come riconoscerla",
   meta="La dismorfofobia, quando un difetto lieve o inesistente diventa un’ossessione: come si riconosce, cause, cure e ruolo del chirurgo plastico."),
 "fraxel-laser-cura-pelle": dict(breve="Fraxel: laser frazionato non ablativo",
   meta="La fototermolisi frazionata: come agisce il laser Fraxel, per quali problemi della pelle è indicato e quali sono i suoi limiti."),
 "lifting-cosce-braccia-aprilia-roma": dict(meta=f"Lifting delle cosce: quando è indicato per la cute in eccesso dopo un dimagrimento, cicatrici, decorso e possibili complicanze. {RA}"),
 "lifting-delle-braccia": dict(meta=f"Brachioplastica o lifting delle braccia: indicazioni dopo un dimagrimento o per rilassamento cutaneo, cicatrici, decorso e rischi. {RA}"),
 "liposcultura-non-chirurgica-roma-aprilia": dict(breve="Liposcultura non chirurgica Roma Aprilia",
   meta=f"Adiposità localizzate e intralipoterapia: per chi è indicata, numero di sedute, effetti indesiderati e limiti rispetto alla liposuzione. {RA}"),
 "medicina-rigenerativa": dict(breve="Medicina rigenerativa e PRP Roma Aprilia"),
 "medicina-rigenerativa-prp-cellule-staminali-ringiovanire-corpo": dict(breve="PRP e cellule staminali in estetica",
   meta="PRP, innesto di tessuto adiposo e cellule staminali in medicina estetica: che cosa sono, applicazioni con evidenze, limiti e ruolo del medico."),
 "melanoma-come-prevenirlo-e-curarlo": dict(meta="Fattori di rischio del melanoma, protezione dal sole, controlli della pelle e principali opzioni di cura: chirurgia, immunoterapia e terapie mirate."),
 "melanoma-riconoscerlo-curarlo-in-tempo": dict(meta="Come riconoscere un neo sospetto con la regola ABCDE, quando rivolgersi al medico e come si tratta il melanoma: margini, linfonodo sentinella."),
 "nevi-verruche-cisti-fibromi-condilomi-roma-aprilia": dict(breve="Nevi, verruche e fibromi Roma Aprilia"),
 "prevenire-curare-contrattura-capsulare-dopo-mastoplastica-additiva": dict(breve="Contrattura capsulare: cause e cura",
   meta="Contrattura capsulare dopo mastoplastica additiva: come si manifesta, classificazione di Baker, fattori di rischio, esami, prevenzione e trattamento."),
 "profhilo-ringiovanire-viso-naturale-duraturo": dict(breve="Profhilo® e bioristrutturazione"),
 "prp-per-la-prevenzione-e-il-trattamento-del-crono-e-fotoaging": dict(breve="PRP per crono e fotoaging Roma Aprilia",
   meta=f"PRP, plasma ricco di piastrine, per prevenire e trattare il crono e fotoaging: come funziona, durata della seduta e ripresa. {R}"),
 "ringiovanire-sguardo-senza-bisturi-il-laser-resurfacing-palpebra-inferiore": dict(breve="Laser resurfacing palpebra inferiore",
   meta="Laser resurfacing della palpebra inferiore per rughe sottili e qualità della pelle: come agisce, indicazioni, limiti e differenze con la blefaroplastica."),
 "sedi/centocelle": dict(breve="Chirurgo plastico Roma Centocelle"),
 "sedi/eur": dict(meta="Prima visita con il Dott. Umberto Fama presso FisioEuropa, Viale dell’Umanesimo 308, Roma EUR: chirurgia plastica, medicina estetica, laser e PRP."),
 "sedi/parioli": dict(breve="Chirurgo plastico Roma Flaminio Parioli",
   meta="Prima visita con il Dott. Umberto Fama all’ambulatorio Skin Laser, Piazzale delle Belle Arti 2, Roma: chirurgia plastica, medicina estetica, laser e PRP."),
 "trattamento-iperidrosi-roma-cura-tossina-botulinica": dict(meta="Iperidrosi primaria e secondaria: cause, opzioni di trattamento e tossina botulinica per la sudorazione eccessiva, con durata, effetti indesiderati e limiti."),
 "trattamento-iperidrosi-roma-sudorazione-eccessiva": dict(breve="Cura dell’iperidrosi a Roma e Aprilia",
   meta=f"Iperidrosi: valutazione della sudorazione eccessiva e opzioni di trattamento, tra cui la tossina botulinica, durata ed effetti indesiderati. {RA}"),
 "trattamento-prp-roma-soluzione-alopecia": dict(breve="PRP e alopecia: indicazioni e limiti",
   meta="Il plasma ricco di piastrine (PRP) nella caduta dei capelli: per quali forme di alopecia può essere indicato, protocollo, risultati attesi e limiti."),
 "blog": dict(breve="Blog: chirurgia e medicina estetica"),
}

if __name__ == "__main__":
    import html, re
    for slug, d in PAGINE.items():
        h = amt.ab.leggi(amt.DIST / slug / "index.html")
        if "meta" not in d:  # la funzione principale richiede sempre la descrizione: si conserva quella attuale
            d["meta"] = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', h).group(1))
        assert len(d["meta"]) <= 158, (slug, len(d["meta"]))
        if "breve" in d: assert len(d["breve"] + amt.FIRMA) <= 61, (slug, len(d["breve"] + amt.FIRMA))
    amt.PAGINE = PAGINE
    amt.main()
