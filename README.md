# Sito Dott. Umberto Fama

Sito statico pronto per l'hosting Aruba (Apache + PHP), esportato dalla preview Railway
(https://sito-production-fc43.up.railway.app).

## Struttura

| Cartella | Contenuto |
|---|---|
| `dist/` | **Il sito da pubblicare**: pagine HTML, versioni Markdown (`index.md`), CSS, JS, font, immagini, `.htaccess`, `robots.txt`, `sitemap_index.xml` (+ `sitemap-pages.xml`, `sitemap-blog.xml`), `llms.txt`, `ai-catalog.json`, `webmcp.js`, `.well-known/mcp/server-card.json`, `mcp.php` |
| `tools/esporta_preview.py` | Script che rigenera `dist/` scaricando la preview Railway e sostituendo gli indirizzi con `https://www.dottorfamaumberto.it` |
| `preview-railway/` | Solo riferimento: codice del server Bun della preview e registro delle modifiche. Non viene pubblicato su Aruba |

Non serve nessuna build: `dist/` va caricata così com'è tramite il workflow `.github/workflows/deploy-aruba.yml` (FTP verso Aruba; segreti `FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD`).

## Equivalenze preview → Aruba

- Markdown per agenti (`Accept: text/markdown`) → regola in `dist/.htaccess` che serve `index.md`
- Intestazioni `Link` e `Vary` sulla home → `dist/.htaccess` (mod_headers)
- Endpoint MCP `/mcp` → `dist/mcp.php` (PHP 8.1 o superiore)
- `X-Robots-Tag: noindex` e robots.txt della preview → **non** presenti: in produzione il sito è indicizzabile
- 301 dai vecchi indirizzi WordPress (`/chi-siamo/`, `/category/...`, `/author/wp-backend/...`, `/servizi/`, `/project/`, ecc.) e barra finale → `dist/.htaccess`

## Configurazione di produzione

- **Ricerca interna** (header e «Da dove desidera partire?» in home): motore in `static/js/cerca.js`, indice
  `static/js/cerca-indice.json` scaricato al primo uso. L'indice si rigenera con `python3 tools/genera-indice-ricerca.py`
  dopo ogni modifica alle pagine o al dizionario dei sinonimi `tools/ricerca/dizionario.json` (espressioni dei pazienti →
  pagine in ordine di pertinenza); poi `node tools/ricerca/verifica.js` controlla i 12 esempi della home e le altre
  ricerche di prova. Riconosce plurali, piccoli refusi, inizio di parola e sinonimi.
- **Blog** (dal 21 dicembre 2026): ogni articolo è un file `contenuti/blog/<slug>.md` (intestazione YAML con
  `titolo`, `titolo_breve`, `descrizione`, `estratto`, `data`, `categoria`, `immagine`, `trattamenti`, `correlati`,
  `bozza`; poi il testo in Markdown: `##`, `###`, `- `, `1. `, `**grassetto**`, `*corsivo*`, link, tabelle, immagini).
  **Un solo modo di pubblicare**: `python3 tools/pubblica-blog.py` crea o aggiorna pagina HTML e .md (title, meta,
  Open Graph, JSON-LD, briciole, categoria, trattamenti, immagine, testo, firma, schede trattamento, invito alla visita,
  articoli correlati), pagina Blog e filtri, «Dal blog» in home, «Per approfondire» nelle pagine trattamento, mappa del
  sito, sitemap, `llms.txt`, `ai-catalog.json`, `llms-full.txt`, indice della ricerca e `dist/admin/config.yml`.
  Rilanciabile; `--verifica` controlla su una copia che non cambi nulla. La data «aggiornato il» cambia solo se cambia
  il testo. `bozza: true` o file cancellato = l'articolo esce dal sito. Le immagini caricate (`contenuti/blog/immagini/`)
  diventano `dist/static/img/blog/<nome>.jpg` (max 1600 px) e `<nome>-400x250.jpg`.
  - **Pannello** `/admin/` (Decap CMS 3.20, ospitato in `dist/admin/decap/`): scrive i file in `contenuti/blog/` su
    GitHub; il workflow **Blog** (`.github/workflows/blog.yml`) lancia `pubblica-blog.py`, salva `dist/` e richiama
    «Deploy su Aruba» (con IndexNow). Accesso con email e password tramite `dist/admin/accesso.php`, che dopo il login
    consegna al pannello il token del repository; blocco di 15 minuti dopo 5 tentativi sbagliati.
    Segreti GitHub: `BLOG_GITHUB_TOKEN` (token fine-grained solo su questo repository, *Contents: read and write*,
    da rinnovare alla scadenza) e `BLOG_UTENTI` (una riga per persona `email:password`, minimo 10 caratteri).
    Il deploy li trasforma in `dist/admin/segreti.php` (password come hash bcrypt), che non è nel repository e non è
    leggibile dal web.
  - **Da qui (repository)**: modificare o creare `contenuti/blog/<slug>.md`, lanciare `tools/pubblica-blog.py`,
    fare commit e push. Il risultato è identico a quello del pannello (stesso script); se `dist/` è già aggiornato il
    workflow Blog non ripubblica.
  - Regole di contenuto: forma di cortesia o impersonale, niente toni promozionali né promesse di risultato
    (Legge 145/2018, art. 1, comma 525); in fondo una sezione «Fonti». Sostituisce `tools/blog-revisione/` e
    `applica-blog.py` (resta solo come libreria per `applica-meta-trattamenti.py`).
- **Forma di cortesia** (30 novembre 2026): il sito si rivolge al visitatore con il «Lei» o con etichette neutre, mai con
  il «tu». `tools/forma-lei.py` contiene tutte le sostituzioni delle etichette (pulsanti, barra mobile, ricerca, menu,
  banner dei cookie: «Rifiuto · Accetto tutti · Preferenze») ed è rilanciabile dopo qualunque script che rigeneri pagine.
  Nessuna eccezione, pulsanti compresi (header, home, Sedi, pagine delle sedi): indicazione del Dottore del 2 dicembre 2026.
  `tools/applica-meta-trattamenti.py` gestisce title e meta description delle pagine trattamento.
- **Blog in home**: la sezione «Dal blog» mostra i 3 articoli più recenti per data di pubblicazione (il primo grande,
  con l'estratto). Dopo aver aggiunto un articolo alla pagina Blog: `python3 tools/home-blog.py`.
- **Schede «Dal blog» nelle pagine** (sezioni `blog-rel`): `tools/correlati-schede.py` ricostruisce le schede dalla
  pagina Blog (con estratto, dalla più recente, senza la categoria se è la stessa per tutte); il CSS le mostra come
  indice numerato (01, 02, 03…) con foto ad arco (come in home), titolo, estratto e freccia. Da rilanciare dopo `tools/correlati-trattamenti.py` o dopo
  aver cambiato titoli ed estratti degli articoli.
- **Schede sintetiche** (1° dicembre 2026): dati nella testata delle pagine trattamento. `tools/schede-sintetiche.py`
  contiene i dati delle 5 pagine che ne erano prive (Mohs, lobo, labioplastica, smagliature, dietologia, forniti dal
  Dottore) e aggiunge a tutte le schede la nota sui dati indicativi. Fascicoli PDF: solo dove esiste il documento.
- **IndexNow** (21 dicembre 2026): dopo ogni pubblicazione il workflow avvisa Bing (e gli altri motori IndexNow)
  degli URL con `lastmod` cambiato o tolti dalla sitemap (`tools/indexnow.py`, chiave in `dist/<chiave>.txt`).
  Gli aggiornamenti giornalieri delle recensioni non cambiano `lastmod`, quindi non generano avvisi.
- **Sitemap** (1° dicembre 2026): `sitemap_index.xml` → `sitemap-pages.xml` (pagine) e `sitemap-blog.xml` (Blog e
  articoli), dichiarata in `robots.txt`; la vecchia `sitemap.xml` e le sitemap Yoast fanno redirect 301. Generate da
  `python3 tools/genera-sitemap.py`, da lanciare dopo ogni modifica alle pagine (`pubblica-blog.py` lo fa da solo).
  Lo stesso comando aggiorna anche `llms.txt` e `ai-catalog.json` (`tools/genera-indici-ai.py`: stesse pagine della
  sitemap, titolo e descrizione dal front matter di `index.md`; una pagina nuova va in fondo alla sezione della sua
  pagina madre nel percorso di navigazione, un articolo in Blog, le pagine tolte spariscono) e rigenera
  `llms-full.txt` (`tools/genera-llms-full.py`): testo completo delle pagine elencate
  in `llms.txt`, dalle versioni `index.md`, senza briciole di pane e senza il riquadro «Prenotazione» ripetuto.
  `lastmod`: per gli articoli il `dateModified`; per le altre pagine la data dell'ultima modifica del contenuto
  principale, riconosciuta da un'impronta salvata in `tools/sitemap-stato.json` (menu, footer, CSS, meta tag e dati
  giornalieri di MioDottore non la cambiano). `--storico` ricostruisce le date dalla cronologia git. Niente
  `changefreq`/`priority`.
- **Collegamenti interni del blog**: `tools/collega-blog.py` inserisce nei testi di `contenuti/blog/` i link
  contestuali verso le pagine trattamento e gli articoli affini (prima occorrenza della frase indicata);
  `tools/correlati-trattamenti.py` aggiunge le schede degli articoli nella sezione «Per approfondire» delle pagine
  trattamento. Entrambi si possono rilanciare.
- **Visita gratuita** (novembre 2026, `tools/prenota-gratuita.py`, rilanciabile): i pulsanti dicono «Prenoti una visita
  gratuita» tranne nella pagina Dietologia (la visita nutrizionale non è gratuita); Contatti è la pagina di arrivo
  («Prenoti una visita gratuita», blocco «Come desidera contattarmi?» con agenda, WhatsApp e telefono); lo stesso blocco
  è nella sezione prenotazioni della home; barra mobile Prenotazione · WhatsApp · Telefono. Moduli di contatto tolti:
  copia in `tools/modulo-contatti-backup.html`.
- **Pagina Contatti**: a destra di «Chieda una visita» c'è il widget ufficiale di MioDottore (`umberto-fama-2`),
  trattato come «Contenuto esterno»: si carica se il visitatore ha accettato i contenuti esterni o se preme
  «Mostra l'agenda di MioDottore». Il modulo non ha più i menu Trattamento e Sede e si intitola «Scrivi al Dottore».
- **AICPE e stelle**: in home il logo «Socio ordinario AICPE» (`static/img/aicpe-*.webp`) e sotto le stelle con voto e
  numero di recensioni MioDottore; stesso riepilogo a stelle nella sezione recensioni e in /recensioni/.
- **Recensioni MioDottore** (numero nelle versioni .md): ogni giorno `.github/workflows/aggiorna-recensioni.yml` esegue
  `tools/aggiorna-miodottore.php`, che legge voto e numero di recensioni (`aggregateRating`) dal profilo
  MioDottore e scrive `dist/data/miodottore.json` solo se sono cambiati; poi `tools/applica-recensioni.py` riporta
  voto, stelle, numero e data nelle pagine HTML (elementi `data-md="voto|stelle|recensioni|data"`) e in `index.md` e
  `recensioni/index.md`. Se qualcosa cambia, il workflow fa il commit e pubblica con il deploy.
  `static/js/site.js` legge comunque il JSON, per le pagine rimaste in cache nel browser.
- **Modulo contatti**: rimosso (3 dicembre 2026) insieme a `invia.php`, alla pagina `/grazie/` (ora 301 verso `/contatti/`)
  e al relativo codice in `site.js`. I contatti passano da MioDottore, WhatsApp, telefono ed e-mail; l'informativa privacy è stata aggiornata di conseguenza.
- **Immagini del vecchio WordPress** (`/wp-content/uploads/...`): la cartella viene caricata a parte sul server;
  il deploy non la tocca.
- **https e www**: `dist/.htaccess` reindirizza `http://` e `dottorfamaumberto.it` a `https://www.dottorfamaumberto.it`.
- **Google Analytics** (snippet di Google `gtm.js?id=GTM-NCCVDKGP`, invariato): in ogni pagina, subito dopo i valori predefiniti di Consent Mode v2,
  con `type="text/plain" data-cc="statistiche"`. Il banner lo attiva solo dopo il consenso alle Statistiche
  (anche senza ricaricare la pagina); al dataLayer arriva anche l'evento `fama_consenso` con le scelte del visitatore.
  La cookie policy (`web-policy-privacy/`) elenca Google Analytics.
- **PHP**: su Aruba è attivo PHP 8.3 (servono almeno 8.1 per `mcp.php`).

## Rigenerare dist/

```bash
python3 tools/esporta_preview.py https://sito-production-fc43.up.railway.app dist
```
Dopo l'esportazione vanno ripristinati i file specifici di produzione (`.htaccess`, `robots.txt`, `mcp.php`, immagini in `static/img/`)
lo snippet GTM in tutte le pagine con il testo aggiornato del banner e della cookie policy,
gli attributi `data-md` sui numeri delle recensioni, e la pagina `contatti/index.html` con il widget di MioDottore e senza la nota «Versione di anteprima».
