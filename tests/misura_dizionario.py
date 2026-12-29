"""Misura quante attività del corpus restano senza parole del dizionario.

Uso: python -m tests.misura_dizionario
Stampa, per ogni corpus di prova, i campi valutati, le attività senza alcuna
parola nota e quelle che finiscono sul solo sforzo o senza risultato. Serve a
confrontare prima e dopo un ampliamento del dizionario sullo stesso corpus:
`tests/corpus_attivita.json` (60 attività) e `tests/corpus_prova.json`
(40 attività scritte dopo, come controllo).
"""
import json
from pathlib import Path

from backend.motore import Raccomandatore, carica_catalogo, parole_per_tag

CORPORA = ("corpus_attivita.json", "corpus_prova.json")
QUI = Path(__file__).parent


def misura(attivita, motore):
    esiti = []
    for voce in attivita:
        titolo, descrizione = voce["titolo"], voce["descrizione"]
        valutati = [bool(parole_per_tag(titolo)), bool(parole_per_tag(descrizione))]
        brano = motore.raccomanda(titolo, descrizione, 6)
        esiti.append({
            "titolo": titolo,
            "campi_valutati": sum(valutati),
            "esito": "nessuno" if brano is None else ("solo_sforzo" if brano["spiegazione"]["solo_sforzo"] else "tema"),
        })
    return esiti


def riepilogo(esiti):
    campi = len(esiti) * 2
    valutati = sum(e["campi_valutati"] for e in esiti)
    senza_parole = sum(1 for e in esiti if e["campi_valutati"] == 0)
    solo_sforzo = sum(1 for e in esiti if e["esito"] == "solo_sforzo")
    nessuno = sum(1 for e in esiti if e["esito"] == "nessuno")
    return {
        "attivita": len(esiti),
        "campi_valutati": f"{valutati}/{campi}",
        "quota_campi_valutati": f"{100 * valutati / campi:.1f}%",
        "attivita_senza_parole": f"{senza_parole}/{len(esiti)}",
        "quota_attivita_senza_parole": f"{100 * senza_parole / len(esiti):.1f}%",
        "solo_sforzo": f"{solo_sforzo}/{len(esiti)}",
        "quota_solo_sforzo": f"{100 * solo_sforzo / len(esiti):.1f}%",
        "nessun_risultato": f"{nessuno}/{len(esiti)}",
    }


def main():
    motore = None
    for nome in CORPORA:
        attivita = json.loads((QUI / nome).read_text(encoding="utf-8"))
        if motore is None:
            catalogo, _ = carica_catalogo()
            motore = Raccomandatore(catalogo)
        esiti = misura(attivita, motore)
        print(f"== {nome}")
        print(json.dumps(riepilogo(esiti), ensure_ascii=False, indent=2))
        for esito in esiti:
            if esito["campi_valutati"] < 2 or esito["esito"] != "tema":
                print(f'   {esito["campi_valutati"]}/2  {esito["esito"]:12s} {esito["titolo"]}')


if __name__ == "__main__":
    main()
