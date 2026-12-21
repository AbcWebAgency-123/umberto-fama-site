"""Aggiunge link interni contestuali nei testi del blog (contenuti/blog/*.md, solo nel testo, non nell'intestazione).
Per ogni articolo collega la PRIMA occorrenza della frase indicata (fuori dai titoli e
dai link già presenti) alla pagina di destinazione. Idempotente: se il link a quella
destinazione esiste già, non fa nulla. Poi lanciare tools/pubblica-blog.py."""
import re, sys, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "contenuti" / "blog"
L = {
 "brachioplastica-rimodellare-braccia-dopo-dimagrimento": [
   (r"lifting delle braccia", "/lifting-delle-braccia/"),
   (r"liposuzione", "/liposuzione-specialista-trattamento-liposcultura-roma-aprilia/")],
 "chirurgia-mohs-soluzione-tumori-cutanei-roma": [
   (r"tumori cutanei del volto", "/asportazione-tumori-cutanei-roma-aprilia/"),
   (r"chirurgia di Mohs", "/chirurgia-micrografica-di-mohs/"),
   (r"melanoma", "/melanoma-riconoscerlo-curarlo-in-tempo/")],
 "come-avere-pelle-perfetta-laser-erbium-ablativo": [
   (r"rughe", "/rughe-ringiovanimento-cutaneo-laser-skin-resurfacing-roma-aprilia/"),
   (r"laser frazionat\w*|frazionat\w*", "/laser-frazionato-roma-aprilia/"),
   (r"cicatrici", "/cicatrici-cheloidi-esiti-acne-roma-aprilia/")],
 "come-curare-cicatrici-patologiche": [
   (r"cheloid\w*", "/cicatrici-cheloidi-esiti-acne-roma-aprilia/"),
   (r"cicatrici da acne", "/come-eliminare-cicatrici-acne-laser-ultrapulse-lumenis/")],
 "come-eliminare-capillari-macchie-rosse-viso-laser-ktp": [
   (r"couperose", "/couperose-rosacea-roma-aprilia/"),
   (r"angiomi", "/angiomi-capillari-roma-aprilia/"),
   (r"luce pulsata", "/luce-pulsata-alta-intensita-soluzione-per-acne-rosacea/")],
 "come-eliminare-cicatrici-acne-laser-ultrapulse-lumenis": [
   (r"cicatrici da acne|esiti cicatriziali dell’acne", "/cicatrici-cheloidi-esiti-acne-roma-aprilia/"),
   (r"resurfacing frazionato|frazionat\w*", "/laser-frazionato-roma-aprilia/"),
   (r"PRP", "/medicina-rigenerativa/")],
 "come-eliminare-imperfezioni-pelle-laser-chirurgici": [
   (r"fibromi", "/nevi-verruche-cisti-fibromi-condilomi-roma-aprilia/"),
   (r"nevi|nei", "/asportazione-nevi-roma-aprilia/"),
   (r"esame istologico", "/melanoma-riconoscerlo-curarlo-in-tempo/")],
 "come-prendersi-cura-del-seno-dopo-mastoplastica-additiva": [
   (r"mastoplastica additiva", "/mastoplastica-additiva-roma-parioli-aprilia/"),
   (r"contrattura capsulare", "/prevenire-curare-contrattura-capsulare-dopo-mastoplastica-additiva/"),
   (r"BIA-ALCL", "/come-proteggere-seno-dalle-protesi-bia-alcl/")],
 "come-proteggere-seno-dalle-protesi-bia-alcl": [
   (r"mastoplastica additiva|protesi mammarie", "/mastoplastica-additiva-roma-parioli-aprilia/"),
   (r"contrattura capsulare", "/prevenire-curare-contrattura-capsulare-dopo-mastoplastica-additiva/")],
 "come-scegliere-centro-giusto-trattamento-prp-calvizie": [
   (r"alopecia androgenetica|calvizie", "/trattamento-prp-roma-cuoio-capelluto-terapia-alopecia/"),
   (r"forme di alopecia|alopecia areata", "/trattamento-prp-roma-soluzione-alopecia/"),
   (r"medicina rigenerativa", "/medicina-rigenerativa/")],
 "dismorfofobia-corpo-ossessione": [
   (r"chirurgia estetica", "/chirurgia-estetica-roma-aprilia/"),
   (r"medicina estetica", "/medicina-estetica-roma-aprilia/"),
   (r"armonia|proporzion\w*", "/equilibrio-armonia-principi-chirurgia-medicina-estetica/")],
 "equilibrio-armonia-principi-chirurgia-medicina-estetica": [
   (r"filler", "/specialista-trattamento-fillers-riassorbibili-roma-aprilia/"),
   (r"rinoplastica", "/rinoplastica-aprilia-roma/"),
   (r"tossina botulinica", "/tossina-botulinica-roma-aprilia/"),
   (r"dismorfofobia|aspettative", "/dismorfofobia-corpo-ossessione/")],
 "fosfatidilcolina-alleato-naturale-contro-cellulite-grasso-localizzato": [
   (r"accumuli di grasso localizzato|adiposità localizzate", "/liposcultura-non-chirurgica-roma-aprilia/"),
   (r"cellulite", "/specialista-trattamento-cellulite-roma-aprilia/"),
   (r"liposuzione", "/liposuzione-specialista-trattamento-liposcultura-roma-aprilia/")],
 "fraxel-laser-cura-pelle": [
   (r"fototermolisi frazionata", "/laser-frazionato-roma-aprilia/"),
   (r"laser ablativi tradizionali|laser ablativi", "/come-avere-pelle-perfetta-laser-erbium-ablativo/"),
   (r"smagliature", "/trattamento-laser-smagliature-roma-aprilia/"),
   (r"macchie solari", "/trattamento-laser-iperpigmentazioni-macchie-pelle-roma-aprilia/")],
 "gaspare-tagliacozzi-il-genio-italiano-della-chirurgia-plastica-e-le-prospettive-future-della-sua-disciplina": [
   (r"rinoplastica ricostruttiva|rinoplastica", "/rinoplastica-aprilia-roma/"),
   (r"orecchie", "/specialista-otoplastica-roma-aprilia/")],
 "luce-pulsata-alta-intensita-soluzione-per-acne-rosacea": [
   (r"rosacea", "/couperose-rosacea-roma-aprilia/"),
   (r"capillari dilatati visibili|teleangectasie", "/come-eliminare-capillari-macchie-rosse-viso-laser-ktp/"),
   (r"laser vascolare", "/luce-pulsata-laser-quale-scegliere-per-bellezza/")],
 "luce-pulsata-laser-quale-scegliere-per-bellezza": [
   (r"riduzione dei peli", "/depilazione-laser-roma-aprilia/"),
   (r"fotoinvecchiamento", "/fotoringiovanimento-roma-aprilia/"),
   (r"tatuaggi", "/rimozione-laser-tatuaggi-roma-aprilia/"),
   (r"capillari sottili|capillari superficiali", "/couperose-rosacea-roma-aprilia/"),
   (r"laser ablativi e frazionati", "/laser-frazionato-roma-aprilia/")],
 "medicina-rigenerativa-prp-cellule-staminali-ringiovanire-corpo": [
   (r"plasma ricco di piastrine \(PRP\)", "/medicina-rigenerativa/"),
   (r"alopecia androgenetica", "/trattamento-prp-roma-soluzione-alopecia/"),
   (r"fotoinvecchiamento", "/prp-per-la-prevenzione-e-il-trattamento-del-crono-e-fotoaging/"),
   (r"lipofilling", "/lipofilling/")],
 "melanoma-come-prevenirlo-e-curarlo": [
   (r"nei atipici", "/asportazione-nevi-roma-aprilia/"),
   (r"Chirurgia", "/chirurgia-del-melanoma/"),
   (r"cambiamenti di forma, colore e dimensioni", "/melanoma-riconoscerlo-curarlo-in-tempo/")],
 "melanoma-riconoscerlo-curarlo-in-tempo": [
   (r"asportazione per l’esame istologico", "/asportazione-nevi-roma-aprilia/"),
   (r"allargamento dei margini", "/chirurgia-del-melanoma/"),
   (r"fattori di rischio", "/melanoma-come-prevenirlo-e-curarlo/"),
   (r"asportazione chirurgica dei tumori cutanei", "/asportazione-tumori-cutanei-roma-aprilia/")],
 "onde-durto-soluzione-eliminare-cellulite": [
   (r"cellulite", "/specialista-trattamento-cellulite-roma-aprilia/"),
   (r"intralipoterapia", "/liposcultura-non-chirurgica-roma-aprilia/")],
 "prevenire-curare-contrattura-capsulare-dopo-mastoplastica-additiva": [
   (r"mastoplastica additiva", "/mastoplastica-additiva-roma-parioli-aprilia/"),
   (r"dati di sicurezza", "/come-proteggere-seno-dalle-protesi-bia-alcl/"),
   (r"indicazioni su medicazioni, reggiseno e ripresa delle attività", "/come-prendersi-cura-del-seno-dopo-mastoplastica-additiva/")],
 "profhilo-ringiovanire-viso-naturale-duraturo": [
   (r"bioristrutturazione con acido ialuronico", "/trattamento-biostimolazione-biorivitalizzazione-roma-aprilia/"),
   (r"filler", "/specialista-trattamento-fillers-riassorbibili-roma-aprilia/")],
 "ringiovanire-sguardo-senza-bisturi-il-laser-resurfacing-palpebra-inferiore": [
   (r"blefaroplastica inferiore", "/blefaroplastica-roma-aprilia/"),
   (r"CO₂ frazionato", "/rughe-ringiovanimento-cutaneo-laser-skin-resurfacing-roma-aprilia/")],
 "trattamento-iperidrosi-roma-cura-tossina-botulinica": [
   (r"iperidrosi è una condizione", "/trattamento-iperidrosi-roma-sudorazione-eccessiva/"),
   (r"tossina botulinica, prodotta", "/tossina-botulinica-roma-aprilia/")],
 "trattamento-prp-roma-soluzione-alopecia": [
   (r"Il PRP \(plasma ricco di piastrine\)", "/trattamento-prp-roma-cuoio-capelluto-terapia-alopecia/"),
   (r"requisiti|protocolli non sono ancora standardizzati", "/come-scegliere-centro-giusto-trattamento-prp-calvizie/"),
   (r"medicina rigenerativa|fattori di crescita", "/medicina-rigenerativa-prp-cellule-staminali-ringiovanire-corpo/")],
}
# frasi che devono restare intatte: per l'iperidrosi il link va su "iperidrosi", non su tutta la frase
ANCORA = {"iperidrosi è una condizione": "iperidrosi", "tossina botulinica, prodotta": "tossina botulinica",
          "Il PRP (plasma ricco di piastrine)": "PRP (plasma ricco di piastrine)",
          "asportazione per l’esame istologico": "asportazione per l’esame istologico"}
mancanti = []
for slug, voci in L.items():
    p = D / f"{slug}.md"; testo = p.read_text(encoding="utf-8")
    testa, corpo = testo.split("\n---\n", 1)
    righe = corpo.split("\n")
    for rx, dest in voci:
        if f"]({dest})" in corpo: continue
        fatto = False
        for i, r in enumerate(righe):
            if r.startswith("#") or not r.strip() or r.lstrip().startswith("|"): continue
            if r.startswith("Il Dott. Umberto Fama") and "melanoma" not in slug: continue
            # non dentro link esistenti
            spans = [(m.start(), m.end()) for m in re.finditer(r"\[[^\]]*\]\([^)]*\)", r)]
            for m in re.finditer(rx, r, re.I):
                if any(a <= m.start() < b for a, b in spans): continue
                frase = m.group(0)
                anc = ANCORA.get(frase, frase)
                k = m.start() + frase.find(anc)
                righe[i] = r[:k] + f"[{anc}]({dest})" + r[k+len(anc):]
                fatto = True; break
            if fatto: break
        if not fatto: mancanti.append((slug, rx, dest))
    nuovo = testa + "\n---\n" + "\n".join(righe)
    if nuovo != testo: p.write_text(nuovo, encoding="utf-8"); print("ok", slug)
for m in mancanti: print("NON TROVATO", *m)
