"""Schede sintetiche nella testata delle pagine trattamento.

1. Aggiunge la scheda alle pagine che non l'avevano (dati forniti dal Dott. Fama, 1° dicembre 2026):
   al posto dell'immagine nella testata oppure sopra l'indice «In questa pagina».
2. Aggiunge in calce a tutte le schede sintetiche la nota sui dati indicativi.
Aggiorna HTML e .md. Rilanciabile: non duplica nulla.
"""
import html, pathlib, re

DIST = pathlib.Path(__file__).resolve().parent.parent / "dist"
NOTA = ("I dati riportati sono indicativi e possono variare in relazione alle caratteristiche individuali "
        "del paziente, alla tecnica utilizzata e alla valutazione clinica specialistica.")

DATI = {
 "chirurgia-micrografica-di-mohs": [
  ("Anestesia", "Locale, eventualmente associata a sedazione"),
  ("Durata intervento", "Indicativamente 2–6 ore, talvolta di più, in base al numero di fasi di escissione, all’esame istologico dei margini e alla complessità della ricostruzione"),
  ("Ricovero", "Generalmente ambulatoriale, senza pernottamento"),
  ("Ripresa attività", "2–7 giorni; fino a 10–14 giorni nelle ricostruzioni più complesse"),
  ("Numero di interventi", "Generalmente uno, salvo ricostruzioni in più tempi")],
 "chirurgia-riparativa-lobo-auricolare-roma-aprilia": [
  ("Anestesia", "Locale"),
  ("Durata intervento", "20–30 minuti per lobo"),
  ("Ricovero", "Non necessario: regime ambulatoriale"),
  ("Ripresa attività", "Immediata o entro 24 ore, evitando traumi e trazioni sul lobo"),
  ("Numero di interventi", "Generalmente uno")],
 "chirurgia-genitali-esterni-femminili-roma-aprilia": [
  ("Anestesia", "Locale, eventualmente associata a sedazione"),
  ("Durata intervento", "60–120 minuti"),
  ("Ricovero", "Generalmente dimissione in giornata"),
  ("Ripresa attività quotidiane e lavorative leggere", "7–14 giorni"),
  ("Ripresa attività sportiva e sessuale", "4–6 settimane, previa valutazione clinica"),
  ("Numero di interventi", "Generalmente uno")],
 "trattamento-smagliature-roma": [
  ("Anestesia", "Topica con crema anestetica, quando necessaria"),
  ("Durata seduta", "20–60 minuti, in base all’estensione dell’area"),
  ("Ricovero", "Non necessario: trattamento ambulatoriale"),
  ("Ripresa attività", "Immediata o entro 24–72 ore, in base alla tecnologia e all’intensità del trattamento"),
  ("Numero di sedute", "Indicativamente 3–6"),
  ("Intervallo tra le sedute", "Generalmente 4–8 settimane")],
 "dietologia-percorsi-detox-roma-aprilia": [
  ("Prima visita", "Indicativamente 30–60 minuti"),
  ("Visite di controllo", "15–30 minuti"),
  ("Prestazione", "Consulenza ambulatoriale"),
  ("Numero di incontri", "Variabile, in base agli obiettivi e alle esigenze individuali"),
  ("Frequenza dei controlli", "Generalmente ogni 2–4 settimane, secondo il programma concordato"),
  ("Durata del percorso", "Personalizzata")],
}

def e(t): return html.escape(t, quote=False)

def scheda_html(voci):
    righe = "".join(f'<div class="col"><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in voci)
    return f'<p class="eye">Scheda sintetica</p> <dl class="brief">{righe}</dl>'

def scheda_md(voci):
    return "Scheda sintetica\n\n" + "".join(f"{k}\n\n{v}\n\n" for k, v in voci)

NOTA_HTML = f'<p class="brief-n">{e(NOTA)}</p>'

for slug, voci in DATI.items():
    ph, pm = DIST / slug / "index.html", DIST / slug / "index.md"
    h, m = ph.read_text(encoding="utf-8"), pm.read_text(encoding="utf-8")
    if 'class="brief"' in h:
        continue
    a = h.index('<aside class="ph-tr-s"'); z = h.index("</aside>", a)
    interno = h[h.index(">", a) + 1:z]
    if "toc-l" in interno:      # scheda sopra l'indice della pagina
        nuovo = f'<aside class="ph-tr-s" aria-label="Scheda sintetica e indice della pagina"> {scheda_html(voci)} <div class="toc-b">{interno.strip()}</div> '
        m = m.replace("\n\nIn questa pagina\n\n", "\n\n" + scheda_md(voci) + "In questa pagina\n\n", 1)
    else:                       # scheda al posto dell'immagine
        nuovo = f'<aside class="ph-tr-s" aria-label="Scheda sintetica"> {scheda_html(voci)} '
        m = re.sub(r"\n\n!\[[^\]]*\]\([^)]*\)\n\n", "\n\n" + scheda_md(voci).rstrip("\n") + "\n\n", m, count=1)
    h = h[:a] + nuovo + h[z:]
    ph.write_text(h, encoding="utf-8"); pm.write_text(m, encoding="utf-8")
    print("scheda aggiunta:", slug)

# Nota in calce a tutte le schede sintetiche
n = 0
for ph in sorted(DIST.glob("*/index.html")):
    h = ph.read_text(encoding="utf-8")
    if 'class="brief"' not in h or 'class="brief-n"' in h:
        continue
    a = h.index('<aside class="ph-tr-s"'); z = h.index("</aside>", a)
    blocco = h[a:z]
    if "toc-b" in blocco:
        k = a + blocco.index("</dl>") + 5
    elif '<ul class="pdfs">' in blocco:
        k = a + blocco.index("</ul>", blocco.index('<ul class="pdfs">')) + 5
    else:
        k = a + blocco.index("</dl>") + 5
    h = h[:k] + " " + NOTA_HTML + h[k:]
    ph.write_text(h, encoding="utf-8")
    pm = ph.with_suffix(".md"); m = pm.read_text(encoding="utf-8")
    i = m.index("Scheda sintetica\n\n")
    fine = min(x for x in (m.find("\n\nIn questa pagina\n\n", i), m.find("\n\n01\n\n", i), m.find("\n\n## ", i)) if x > 0)
    if NOTA not in m:
        m = m[:fine] + "\n\n*" + NOTA + "*" + m[fine:]
        pm.write_text(m, encoding="utf-8")
    n += 1
print("nota aggiunta in", n, "schede")
