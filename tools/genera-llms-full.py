#!/usr/bin/env python3
"""Genera dist/llms-full.txt: il testo completo del sito in un solo file Markdown, per gli assistenti AI.

Segue l'ordine e le sezioni di dist/llms.txt (stesse 93 pagine indicizzabili della sitemap) e, per ogni
pagina, riporta la versione Markdown (dist/<pagina>/index.md) senza front matter, senza briciole di pane e
senza il riquadro «Prenotazione» ripetuto in ogni pagina (i contatti sono indicati una volta in testa).

Uso: python3 tools/genera-llms-full.py
Viene lanciato anche da tools/genera-sitemap.py, quindi si aggiorna da solo dopo ogni modifica alle pagine.
"""
import pathlib, re

RADICE = pathlib.Path(__file__).resolve().parent.parent
DIST = RADICE / "dist"
SITO = "https://www.dottorfamaumberto.it"


def leggi(p):
    return p.read_text(encoding="utf-8")


def pulisci(md):
    # front matter
    if md.startswith("---\n"):
        md = md[md.index("\n---\n", 4) + 5:]
    righe = md.strip("\n").split("\n")
    # briciole di pane iniziali
    if righe and righe[0].startswith("- [Home]("):
        i = 0
        while i < len(righe) and righe[i].startswith("- "):
            i += 1
        righe = righe[i:]
    # riquadro «Prenotazione»: dalla riga «Prenotazione» fino al titolo successivo (escluso il suo)
    out, salta = [], False
    for i, r in enumerate(righe):
        if r == "Prenotazione" and i + 2 < len(righe) and righe[i + 2].startswith("## "):
            salta, titolo_cta = True, i + 2
            continue
        if salta:
            if r.startswith("## ") and i != titolo_cta:
                salta = False
            else:
                continue
        out.append(r)
    testo = "\n".join(out).strip()
    return re.sub(r"\n{3,}", "\n\n", testo)


def main():
    llms = leggi(DIST / "llms.txt")
    testa, *_ = llms.split("\n## ", 1)
    titolo = testa.split("\n", 1)[0]
    sommario = re.search(r"^> .*$", testa, re.M).group(0)
    parti = [
        f"{titolo} – testo completo del sito",
        "",
        sommario,
        "",
        f"Testo integrale delle pagine di {SITO}/, nello stesso ordine di {SITO}/llms.txt. "
        "Ogni pagina è separata da una riga «---» e indica il proprio indirizzo. "
        "Prenotazioni: agenda online MioDottore, telefono e WhatsApp 320 5676353, "
        f"e-mail segreteria@dottorfamaumberto.it ({SITO}/contatti/). "
        "Sedi: Roma (Flaminio/Parioli, Centocelle, EUR) e Aprilia. "
        "Comunicazione informativa ai sensi della Legge 145/2018: nessuna promessa di risultato.",
    ]
    n = 0
    for blocco in re.split(r"\n(?=## )", llms[len(testa):].strip()):
        sezione = blocco.split("\n", 1)[0][3:].strip()
        if sezione == "Optional":
            sezione = "Altre pagine"
        parti += ["", "", f"# Sezione: {sezione}"]
        for titolo_p, url in re.findall(r"^- \[([^\]]+)\]\((https://[^)]+)\)", blocco, re.M):
            percorso = url[len(SITO):].strip("/")
            md = DIST / percorso / "index.md" if percorso else DIST / "index.md"
            if not md.exists():
                raise SystemExit(f"manca {md}")
            parti += ["", "---", "", f"Pagina: {titolo_p}", f"URL: {url}", "", pulisci(leggi(md))]
            n += 1
    testo = "\n".join(parti).rstrip() + "\n"
    p = DIST / "llms-full.txt"
    cambiato = not p.exists() or leggi(p) != testo
    if cambiato:
        p.write_text(testo, encoding="utf-8")
    print(f"llms-full.txt: {n} pagine, {len(testo.encode())} byte; {'aggiornato' if cambiato else 'invariato'}")


if __name__ == "__main__":
    main()
