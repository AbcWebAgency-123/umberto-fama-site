#!/usr/bin/env python3
"""Avvisa Bing (e gli altri motori che usano IndexNow) delle pagine cambiate in una pubblicazione.

Confronta le sitemap (sitemap-pages.xml e sitemap-blog.xml) tra il commit pubblicato in precedenza e quello
attuale: invia gli URL nuovi, quelli con <lastmod> cambiato e quelli tolti dalla sitemap (pagine eliminate o
reindirizzate). Le modifiche che non cambiano lastmod (menu, CSS, numeri di MioDottore aggiornati ogni giorno)
non generano avvisi.

La chiave è il file dist/<chiave>.txt (32 caratteri esadecimali) pubblicato nella radice del sito.
Uso: python3 tools/indexnow.py <commit precedente> [--prova]
Richiamato dal workflow .github/workflows/deploy-aruba.yml dopo il caricamento su Aruba.
"""
import json, pathlib, re, subprocess, sys, urllib.request

RADICE = pathlib.Path(__file__).resolve().parent.parent
HOST = "www.dottorfamaumberto.it"
SITEMAP = ("dist/sitemap-pages.xml", "dist/sitemap-blog.xml")

def voci(testo):
    return dict(re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", testo or ""))

def leggi(commit, percorso):
    if commit is None:
        return (RADICE / percorso).read_text(encoding="utf-8")
    r = subprocess.run(["git", "show", f"{commit}:{percorso}"], cwd=RADICE, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    prova = "--prova" in sys.argv
    if not args or re.fullmatch(r"0+", args[0]):
        print("IndexNow: nessun commit precedente, niente da inviare"); return
    prima, dopo = {}, {}
    for f in SITEMAP:
        prima.update(voci(leggi(args[0], f))); dopo.update(voci(leggi(None, f)))
    if not prima:
        print("IndexNow: sitemap precedente non trovata, niente da inviare"); return
    urls = sorted([u for u, d in dopo.items() if prima.get(u) != d] + [u for u in prima if u not in dopo])
    chiavi = [p for p in (RADICE / "dist").glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem)]
    if not chiavi:
        print("IndexNow: file della chiave mancante"); return
    chiave = chiavi[0].stem
    print(f"IndexNow: {len(urls)} URL", *urls, sep="\n  ")
    if not urls or prova:
        return
    corpo = json.dumps({"host": HOST, "key": chiave, "keyLocation": f"https://{HOST}/{chiave}.txt",
                        "urlList": urls[:10000]}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=corpo,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print("IndexNow: risposta", r.status)
    except Exception as e:  # un errore di IndexNow non deve far fallire la pubblicazione
        print("::warning::IndexNow non riuscito:", e)

if __name__ == "__main__":
    main()
