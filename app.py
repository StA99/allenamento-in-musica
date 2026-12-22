"""Interfaccia web locale per provare il motore di raccomandazione."""
import re
from datetime import date, time

from flask import Flask, render_template, request

from motore import Raccomandatore, carica_catalogo


def valore_temporale(valore, formato, converti):
    if not re.fullmatch(formato, valore):
        return None
    try:
        return converti(valore)
    except ValueError:
        return None


def dati_numerici(form):
    ore, minuti = form.get("ore", "") or "0", form.get("minuti", "") or "0"
    durata = None
    if re.fullmatch(r"[0-9]{1,3}", ore) and re.fullmatch(r"[0-9]{1,2}", minuti):
        if int(minuti) <= 59:
            durata = int(ore) * 60 + int(minuti)
    try:
        distanza = float(form.get("distanza", ""))
    except ValueError:
        distanza = None
    if distanza is not None and not 0 <= distanza < 1_000_000:
        distanza = None
    return distanza, durata


def crea_app(catalogo, totale):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    motore = Raccomandatore(catalogo)

    @app.route("/", methods=["GET", "POST"])
    def index():
        titolo, descrizione, sforzo = "", "", ""
        brano, errore = None, ""
        distanza_km, durata_min = None, None
        if request.method == "POST":
            titolo = request.form.get("titolo", "").strip()
            descrizione = request.form.get("descrizione", "").strip()
            sforzo = request.form.get("sforzo", "")
            if len(titolo) > 100 or len(descrizione) > 500:
                errore = "Usa al massimo 100 caratteri per il titolo e 500 per la descrizione."
            elif sforzo not in [str(numero) for numero in range(1, 11)]:
                errore = "Indica uno sforzo da 1 a 10."
            else:
                data = valore_temporale(request.form.get("data", ""), r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date.fromisoformat)
                orario = valore_temporale(request.form.get("ora", ""), r"[0-9]{2}:[0-9]{2}", time.fromisoformat)
                distanza_km, durata_min = dati_numerici(request.form)
                brano = motore.raccomanda(titolo, descrizione, int(sforzo), data=data, orario=orario,
                                         distanza_km=distanza_km, durata_min=durata_min)
                if brano is None:
                    errore = "Non ho trovato un brano compatibile. Prova a cambiare il racconto o lo sforzo."
        return render_template("index.html", titolo=titolo, descrizione=descrizione,
                               sforzo=sforzo, brano=brano, errore=errore,
                               distanza_km=distanza_km, durata_min=durata_min,
                               candidati=len(catalogo), totale=totale)

    return app


if __name__ == "__main__":
    try:
        catalogo, totale = carica_catalogo()
    except FileNotFoundError:
        raise SystemExit("Prima scarica i metadati con: python scarica_dati.py")
    except ValueError as errore:
        raise SystemExit(str(errore))
    crea_app(catalogo, totale).run(host="127.0.0.1", port=5000)
