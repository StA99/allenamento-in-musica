"""Misura che cosa decide davvero il brano scelto.

Uso: python -m tests.diagnosi_scelta
Stampa, sulle 100 attività dei due corpus: quanti tag chiede il racconto, quanti
ne condivide il brano scelto, quanti punti porta il testo e quanti lo sforzo, e
quanti brani diversi escono. Serve a controllare che la scelta non dipenda solo
dall'intensità o da una parola sola.
"""
import json
from collections import Counter
from pathlib import Path

from backend.motore import Raccomandatore, carica_catalogo, parole_per_tag

QUI = Path(__file__).parent


def main():
    attivita = []
    for nome in ("corpus_attivita.json", "corpus_prova.json"):
        attivita += json.loads((QUI / nome).read_text(encoding="utf-8"))
    catalogo, _ = carica_catalogo()
    motore = Raccomandatore(catalogo)
    posizioni = {brano["id"]: indice for indice, brano in enumerate(catalogo)}

    chiesti, comuni, testo, sforzo, titoli = [], [], [], [], Counter()
    for voce in attivita:
        richiesti = set(parole_per_tag(voce["titolo"])) | set(parole_per_tag(voce["descrizione"]))
        if not richiesti:
            continue
        esito = motore.raccomanda(voce["titolo"], voce["descrizione"], 6)
        indice = posizioni[esito["id"]]
        chiesti.append(len(richiesti))
        comuni.append(len(motore.tag[indice] & richiesti))
        testo.append(sum(campo["punti"] for campo in esito["spiegazione"]["campi"]))
        sforzo.append(esito["spiegazione"]["bonus"])
        titoli[esito["titolo"]] += 1

    n = len(chiesti)
    massimo = []
    for voce in attivita:
        richiesti = set(parole_per_tag(voce["titolo"])) | set(parole_per_tag(voce["descrizione"]))
        if richiesti:
            massimo.append(max(len(tag & richiesti) for tag in motore.tag))
    print("attività considerate:", n)
    print("tag chiesti per attività: media", round(sum(chiesti) / n, 2))
    print("tag in comune col brano scelto: media", round(sum(comuni) / n, 2))
    print("miglior sovrapposizione possibile nel catalogo: media", round(sum(massimo) / len(massimo), 2))
    print("punti del testo sul brano scelto: media", round(sum(testo) / n, 2), "su 70")
    print("casi in cui lo sforzo pesa più di tutto il testo:", sum(1 for s, t in zip(sforzo, testo) if s > t), "su", n)
    print("brani diversi scelti:", len(titoli), "su", n, "attività")
    print("i più ripetuti:", titoli.most_common(5))


if __name__ == "__main__":
    main()
