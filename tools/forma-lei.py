"""Etichette dell'interfaccia in forma di cortesia («Lei») o neutra, al posto del «tu».
Rilanciabile: sostituzioni esatte su dist/ (html, md, js, txt, json) e sugli script che generano le pagine."""
import pathlib, re
RADICE = pathlib.Path(__file__).resolve().parent.parent
S = [  # (vecchio, nuovo) in ordine: le frasi più lunghe prima
 # Prenotazione
 # il pulsante in alto (header) resta «Prenota una visita gratuita», su richiesta (1° dicembre 2026)
 ('<a class="btn sm" href="/contatti/">Prenota una visita gratuita', '<a class="btn sm" href="/contatti/">\x00PVG'),
 # pulsanti del primo blocco della home in seconda persona, su richiesta (1° dicembre 2026)
 ('<a class="btn" href="/contatti/">Prenota una visita gratuita</a>\n      <a class="btn ghost" href="#percorso">Trova il trattamento', '\x00HERO'),
 ('[Prenota una visita gratuita](https://www.dottorfamaumberto.it/contatti/)\nTrova il trattamento', '\x00HEROMD'),
 ("Prenota una visita gratuita", "Prenoti una visita gratuita"),
 ("Prenota una visita", "Prenoti una visita"),
 ("Prenota su MioDottore", "Prenoti su MioDottore"),
 ('<p class="eye">Prenota</p>', '<p class="eye">Prenotazione</p>'),
 ("\nPrenota\n\n## Chieda una", "\nPrenotazione\n\n## Chieda una"),
 ("</svg>Prenota</a>", "</svg>Prenotazione</a>"),
 ("</svg>Chiama</a>", "</svg>Telefono</a>"),
 ("Scrivi al Dottore", "Scriva al Dottore"),
 ("Trova il trattamento", "Trovi il trattamento"),
 # Ricerca e navigazione
 ("<span>Cerca</span>", "<span>Ricerca</span>"),
 ('aria-label="Cerca nel sito"', 'aria-label="Ricerca nel sito"'),
 ("Cerca un trattamento, un disturbo o una zona", "Un trattamento, un disturbo o una zona"),
 ('aria-label="Chiudi la ricerca"', 'aria-label="Chiuda la ricerca"'),
 ("Vedi tutti i ", "Tutti i "),
 ('aria-label="Apri il menu"', 'aria-label="Menu principale"'),
 ('"Chiudi il menu":"Apri il menu"', '"Menu principale":"Menu principale"'),
 ('aria-label="Apri la sezione ', 'aria-label="Sottomenu '),
 ("Vai al contenuto", "Contenuto principale"),
 ('aria-label="Filtra per argomento"', 'aria-label="Filtro per argomento"'),
 ("Apri tutte le sezioni", "Apra tutte le sezioni"),
 (">Chiudi tutte<", ">Chiuda tutte<"),
 ("Torna alla home", "Pagina iniziale"),
 # Collegamenti
 ("Leggi la scheda", "Scheda del trattamento"),
 ("Leggi le recensioni su MioDottore", "Recensioni su MioDottore"),
 ("Leggi le recensioni", "Tutte le recensioni"),
 ("Scopri l’area", "Trattamenti dell’area"),
 ("Scopri dove ricevo", "Tutte le sedi"),
 ('Vedi<span class="sr-only"> il certificato ', 'Certificato<span class="sr-only"> '),
 ('<p class="eye">Vedi anche</p>', '<p class="eye">Trattamenti correlati</p>'),
 ("\nVedi anche\n", "\nTrattamenti correlati\n"),
 ('>Apri il profilo<span class="sr-only"> su ', '>Profilo<span class="sr-only"> su '),
 ("Scarica il fascicolo informativo", "Fascicolo informativo"),
 ("Scarica fascicolo informativo", "Fascicolo informativo"),
 # Video, immagini, contenuti esterni
 ("Guarda il video: il Dott. Umberto Fama si presenta", "Video: il Dott. Umberto Fama si presenta"),
 ("Guarda su YouTube", "Video su YouTube"),
 ('aria-label="Chiudi il video"', 'aria-label="Chiuda il video"'),
 ("Mostra le immagini", "Visualizzi le immagini"),
 ("Nascondi le immagini", "Nasconda le immagini"),
 ("Mostra l’agenda di MioDottore", "Visualizzi l’agenda di MioDottore"),
 ("Mostra la mappa", "Visualizzi la mappa"),
 # Banner dei cookie (pulsanti in prima persona, come una scelta del visitatore)
 ('data-a="no">Rifiuta</button>', 'data-a="no">Rifiuto</button>'),
 (">Accetta tutti</button>", ">Accetto tutti</button>"),
 ('data-a="pers">Personalizza</button>', 'data-a="pers">Preferenze</button>'),
 ('p.textContent="Personalizza"', 'p.textContent="Preferenze"'),
 ('"Salva le scelte"', '"Confermo le scelte"'),
 ("Chiudi e rifiuta i cookie non necessari", "Chiuda e rifiuti i cookie non necessari"),
 ("«Rifiuta»", "«Rifiuto»"), ("«Accetta tutti»", "«Accetto tutti»"), ("«Personalizza»", "«Preferenze»"), ("«Salva le scelte»", "«Confermo le scelte»"),
 ("Prenota in questa sede", "Prenoti in questa sede"),
 ("Apri in Google Maps", "Scheda su Google Maps"),
 ("\nPrenota\n\n## ", "\nPrenotazione\n\n## "),
 ('<span class="chiudi">Mostra meno</span>', '<span class="chiudi">Meno trattamenti</span>'),
 ('<button type="submit" class="hc-go">Cerca</button>', '<button type="submit" class="hc-go">Ricerca</button>'),
 ('Vedi<span class="sr-only"> il profilo ', 'Scheda<span class="sr-only"> del profilo '),
 ('"title": "Leggi una pagina"', '"title": "Lettura di una pagina"'),
 ("\nPrenota\n\n# Prenoti una visita gratuita", "\nContatti e prenotazioni\n\n# Prenoti una visita gratuita"),
 # Testo della home
 ("Sono qui per guidarti con professionalità nel tuo percorso estetico.",
  "Il mio obiettivo è accompagnare ogni paziente con professionalità nel suo percorso."),
 # ripristino del pulsante in alto (deve restare l’ultima sostituzione)
 ("\x00PVG", "Prenota una visita gratuita"),
 ("\x00HEROMD", '[Prenota una visita gratuita](https://www.dottorfamaumberto.it/contatti/)\nTrova il trattamento'),
 ("\x00HERO", '<a class="btn" href="/contatti/">Prenota una visita gratuita</a>\n      <a class="btn ghost" href="#percorso">Trova il trattamento'),
]
def file():
    for p in (RADICE / "dist").rglob("*"):
        if p.parent.name == "dove-siamo" or p.parent.parent.name == "sedi" or p.parent.name == "dist" and p.stem == "index":  # anche la home: pulsanti in seconda persona (1° dicembre 2026)
             # pulsanti in seconda persona su richiesta (1° dicembre 2026)
            continue
        if p.is_file() and p.suffix in (".html", ".md", ".js", ".txt", ".json") and p.name not in ("cerca-indice.json", "llms-full.txt"):
            yield p
    for n in ("prenota-gratuita.py", "correlati-trattamenti.py"):
        yield RADICE / "tools" / n
tot = {}
for p in file():
    s = p.read_text(encoding="utf-8"); o = s
    for a, b in S:
        if a in s: tot[a] = tot.get(a, 0) + s.count(a); s = s.replace(a, b)
    if s != o: p.write_text(s, encoding="utf-8")
for a, b in S:
    if a in tot: print(f"{tot[a]:4d}  {a[:45]!r} → {b[:45]!r}")
mancanti = [a for a, b in S if a not in tot]
print("non trovate:", mancanti)
