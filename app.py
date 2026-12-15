"""Interfaccia web locale per provare il motore di raccomandazione."""
from flask import Flask, render_template, request

from motore import carica_catalogo, raccomanda


def crea_app(catalogo, totale):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

    @app.route("/", methods=["GET", "POST"])
    def index():
        titolo, descrizione, sforzo = "", "", ""
        brano, errore = None, ""
        if request.method == "POST":
            titolo = request.form.get("titolo", "").strip()
            descrizione = request.form.get("descrizione", "").strip()
            sforzo = request.form.get("sforzo", "")
            if len(titolo) > 100 or len(descrizione) > 500:
                errore = "Usa al massimo 100 caratteri per il titolo e 500 per la descrizione."
            elif sforzo not in [str(numero) for numero in range(1, 11)]:
                errore = "Indica uno sforzo da 1 a 10."
            else:
                brano = raccomanda(catalogo, titolo + " " + descrizione, int(sforzo))
                if brano is None:
                    errore = "Non ho trovato un brano compatibile. Prova a cambiare descrizione o sforzo."
        return render_template("index.html", titolo=titolo, descrizione=descrizione,
                               sforzo=sforzo, brano=brano, errore=errore,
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
