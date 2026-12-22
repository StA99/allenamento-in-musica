"""Interfaccia web locale per provare il motore di raccomandazione."""
import re
from datetime import date, time
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn

from .motore import Raccomandatore, carica_catalogo


FRONTEND = Path(__file__).resolve().parent.parent / "frontend"


def valore_temporale(valore, formato, converti):
    if not re.fullmatch(formato, valore):
        return None
    try:
        return converti(valore)
    except ValueError:
        return None


def dati_numerici(dati):
    ore, minuti = dati.ore or "0", dati.minuti or "0"
    durata = None
    if re.fullmatch(r"[0-9]{1,3}", ore) and re.fullmatch(r"[0-9]{1,2}", minuti):
        if int(minuti) <= 59:
            durata = int(ore) * 60 + int(minuti)
    try:
        distanza = float(dati.distanza)
    except ValueError:
        distanza = None
    if distanza is not None and not 0 <= distanza < 1_000_000:
        distanza = None
    return distanza, durata


class RichiestaConsiglio(BaseModel):
    titolo: str = ""
    descrizione: str = ""
    sforzo: str = ""
    data: str = ""
    ora: str = ""
    distanza: str = ""
    ore: str = ""
    minuti: str = ""
    battiti: str = ""


class RispostaConsiglio(BaseModel):
    brano: dict | None = None
    errore: str = ""
    attivita: str = ""
    valori: dict | None = None


def prepara_riepilogo(dati, distanza, durata):
    parti = []
    if distanza is not None:
        parti.append(str(round(distanza, 2)).replace(".", ",") + " km")
    if durata:
        tempi = []
        if durata // 60:
            tempi.append(f"{durata // 60} h")
        if durata % 60:
            tempi.append(f"{durata % 60} min")
        parti.append(" ".join(tempi))
    try:
        battiti = int(dati.battiti)
    except ValueError:
        battiti = 0
    if 1 <= battiti <= 250:
        parti.append(f"{battiti} bpm")
    return " · ".join(parti)


def punti_a_schermo(quota):
    return f"{quota * 100:.2f}".replace(".", ",")


def genera_risposta(dati, motore):
    titolo = dati.titolo.strip()
    descrizione = dati.descrizione.strip()
    if len(titolo) > 100 or len(descrizione) > 500:
        return RispostaConsiglio(errore="Usa al massimo 100 caratteri per il titolo e 500 per la descrizione.")
    if dati.sforzo not in [str(numero) for numero in range(1, 11)]:
        return RispostaConsiglio(errore="Indica uno sforzo da 1 a 10.")

    data = valore_temporale(dati.data, r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date.fromisoformat)
    orario = valore_temporale(dati.ora, r"[0-9]{2}:[0-9]{2}", time.fromisoformat)
    distanza, durata = dati_numerici(dati)
    brano = motore.raccomanda(titolo, descrizione, int(dati.sforzo), data=data, orario=orario,
                              distanza_km=distanza, durata_min=durata)
    if brano is None:
        return RispostaConsiglio(errore="Non ho trovato un brano compatibile. Prova a cambiare il racconto o lo sforzo.")
    spiegazione = brano["spiegazione"]
    media = spiegazione["ritmo"]["velocita"]
    valori = {
        "totale": punti_a_schermo(brano["punteggio"]),
        "campi": [punti_a_schermo(campo["punti"]) for campo in spiegazione["campi"]],
        "sforzo": punti_a_schermo(spiegazione["bonus"]),
        "velocita": f"{media:.1f}".replace(".", ",") if media is not None else "",
    }
    return RispostaConsiglio(brano=brano, attivita=prepara_riepilogo(dati, distanza, durata), valori=valori)


def crea_app(catalogo):
    app = FastAPI(title="Ritmo")
    motore = Raccomandatore(catalogo)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/consiglio", response_model=RispostaConsiglio)
    def consiglio(dati: RichiestaConsiglio) -> RispostaConsiglio:
        return genera_risposta(dati, motore)

    app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
    return app


def avvia():
    try:
        catalogo, _ = carica_catalogo()
    except FileNotFoundError:
        raise SystemExit("Prima scarica i metadati con: python scarica_dati.py")
    except ValueError as errore:
        raise SystemExit(str(errore))
    uvicorn.run(crea_app(catalogo), host="127.0.0.1", port=5000)
