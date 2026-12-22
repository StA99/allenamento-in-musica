"""Importazione dei metadati e raccomandazione, senza dipendenze web."""
import csv
import re
from urllib.parse import urlsplit

from sklearn.metrics.pairwise import cosine_similarity

from .scarica_dati import CARTELLA

PREFISSO = "mood/theme---"
TAG_TESTO = {
    "bosco": "nature", "boschi": "nature", "natura": "nature",
    "epico": "epic", "epica": "epic", "epiche": "epic",
    "tranquillo": "calm", "tranquilla": "calm", "relax": "relaxing",
    "ripetute": "motivational", "motivazione": "motivational",
}
NOMI_TAG = {
    "nature": "natura", "epic": "epico", "calm": "calmo",
    "relaxing": "rilassante", "motivational": "motivante",
    "positive": "positivo", "energetic": "energico",
}


def leggi_tsv(percorso):
    with percorso.open(encoding="utf-8", newline="") as archivio:
        righe = csv.reader(archivio, delimiter="\t", quoting=csv.QUOTE_NONE)
        next(righe, None)
        yield from righe


def link_jamendo(url):
    parti = urlsplit(url)
    if parti.netloc not in ("www.jamendo.com", "jamendo.com"):
        return ""
    if parti.scheme not in ("http", "https"):
        return ""
    return parti._replace(scheme="https").geturl()


def carica_catalogo(cartella=CARTELLA):
    nomi = {}
    for riga in leggi_tsv(cartella / "raw.meta.tsv"):
        if len(riga) == 8 and riga[3].strip() and riga[4].strip():
            nomi[riga[0]] = (riga[3], riga[4], link_jamendo(riga[7]))

    catalogo = []
    totale = 0
    for riga in leggi_tsv(cartella / "raw_30s_cleantags_50artists.tsv"):
        if len(riga) < 5 or not riga[0].startswith("track_"):
            continue
        totale += 1
        tag = sorted({valore[len(PREFISSO):] for valore in riga[5:]
                      if valore.startswith(PREFISSO) and len(valore) > len(PREFISSO)})
        if tag and riga[0] in nomi:
            titolo, artista, url = nomi[riga[0]]
            catalogo.append({"id": riga[0], "titolo": titolo, "artista": artista,
                             "url": url, "tag": tag})
    if not catalogo:
        raise ValueError("Non ci sono brani con titolo, artista e tag di atmosfera.")
    return catalogo, totale


PESO_CAMPO = 0.275
PESO_SFORZO = 0.30
MESI = (
    ("gennaio", "january"), ("febbraio", "february"), ("marzo",),
    ("aprile", "april"), ("maggio",), ("giugno", "june"),
    ("luglio", "july"), ("agosto", "august"), ("settembre", "september"),
    ("ottobre", "october"), ("novembre", "november"), ("dicembre", "december"),
)
# Fasce dell'orologio locale, non orari astronomici di alba e tramonto.
FASCE = (
    (5, "notte", {"notte", "night", "midnight", "mezzanotte"}),
    (12, "mattina", {"mattina", "mattino", "morning", "alba", "dawn", "sunrise"}),
    (18, "pomeriggio", {"pomeriggio", "afternoon"}),
    (22, "sera", {"sera", "evening", "tramonto", "sunset"}),
    (24, "notte", {"notte", "night", "midnight", "mezzanotte"}),
)
SPORT = {
    "corsa": {"corsa", "correre", "jogging", "running"},
    "ciclismo": {"bici", "bicicletta", "ciclismo", "mtb", "cycling"},
    "camminata": {"camminata", "camminare", "trekking", "escursione", "hiking"},
    "nuoto": {"nuoto", "nuotare", "swimming"},
}


def parole(testo):
    # La lezione 1 usa re.findall; qui il pattern conserva il dizionario del prototipo.
    return re.findall(r"[^\W\d_]+", testo.casefold())


def parole_per_tag(testo):
    gruppi = {}
    for parola in parole(testo):
        if parola in TAG_TESTO:
            tag = TAG_TESTO[parola]
            if tag not in gruppi:
                gruppi[tag] = set()
            gruppi[tag].add(parola)
    return gruppi


def estrai_tag(testo):
    return set(parole_per_tag(testo))


def tag_dello_sforzo(sforzo):
    if not 1 <= sforzo <= 10:
        raise ValueError("Indica uno sforzo da 1 a 10.")
    if sforzo <= 4:
        return "calm"
    if sforzo <= 6:
        return "positive"
    return "energetic"


def dati_ritmo(titolo, descrizione, distanza_km, durata_min):
    token = set(parole(titolo) + parole(descrizione))
    sport = [nome for nome, indizi in SPORT.items() if token & indizi]
    velocita = None
    if distanza_km is not None and durata_min and distanza_km > 0 and durata_min > 0:
        velocita = distanza_km * 60 / durata_min
    return {"sport": sport[0] if len(sport) == 1 else "", "velocita": velocita,
            "sport_ambiguo": len(sport) > 1}


def indizio(criterio, nome, indizi, parole_titolo, parole_tag):
    corrispondenze = sorted(indizi & parole_titolo)
    fonte = "titolo del brano"
    if not corrispondenze:
        corrispondenze = sorted(indizi & parole_tag)
        fonte = "tag del brano"
    return {"criterio": criterio, "nome": nome,
            "parola": corrispondenze[0] if corrispondenze else "", "fonte": fonte}


def temporalita(brano, data, orario):
    titolo_brano = set(parole(brano["titolo"]))
    tag_brano = {parola for tag in brano["tag"] for parola in parole(tag)}
    if data is None:
        mese = indizio("Data", "", set(), titolo_brano, tag_brano)
    else:
        nomi = MESI[data.month - 1]
        mese = indizio("Data", nomi[0], set(nomi), titolo_brano, tag_brano)
    if orario is None:
        fascia = indizio("Orario", "", set(), titolo_brano, tag_brano)
    else:
        for limite, nome, indizi in FASCE:
            if orario.hour < limite:
                fascia = indizio("Orario", nome, indizi, titolo_brano, tag_brano)
                break
    return [mese, fascia]


class Raccomandatore:
    def __init__(self, catalogo):
        self.catalogo = catalogo
        self.tag = [set(brano["tag"]) for brano in catalogo]
        self.vocabolario = sorted({tag for lista in self.tag for tag in lista} | set(TAG_TESTO.values()))
        self.matrice = [self.vettore(lista) for lista in self.tag]

    def vettore(self, tag):
        return [int(nome in tag) for nome in self.vocabolario]

    def raccomanda(self, titolo, descrizione, sforzo, *, data=None, orario=None,
                  distanza_km=None, durata_min=None):
        atmosfera = tag_dello_sforzo(sforzo)
        if not self.catalogo:
            return None
        campi = [("Titolo", parole_per_tag(titolo)), ("Descrizione", parole_per_tag(descrizione))]
        tag_richiesti = set(campi[0][1]) | set(campi[1][1])
        # Lezione 4: stesso coseno, una riga per campo e una colonna per brano.
        vettori_testo = [self.vettore(gruppi) for nome, gruppi in campi]
        coseni = cosine_similarity(vettori_testo, self.matrice)

        contestuali = []
        per_sforzo = []
        punteggi = []
        energie = []
        for indice, tag in enumerate(self.tag):
            if tag & tag_richiesti:
                contestuali.append(indice)
            energia = 0.0
            if atmosfera in tag:
                per_sforzo.append(indice)
                energia = PESO_SFORZO
            energie.append(energia)
            testo = PESO_CAMPO * (coseni[0, indice] + coseni[1, indice])
            punteggi.append(round(testo + energia, 12))

        candidati = contestuali or per_sforzo
        if not candidati:
            return None
        massimo = max(punteggi[indice] for indice in candidati)
        pari = [indice for indice in candidati if punteggi[indice] == massimo]
        spareggi = {}
        priorita = {}
        ordinamento = []
        for indice in pari:
            brano = self.catalogo[indice]
            indizi = temporalita(brano, data, orario)
            spareggi[indice] = indizi
            riscontri = sum(bool(indizio["parola"]) for indizio in indizi)
            priorita[indice] = riscontri
            ordinamento.append((-riscontri, brano["id"], indice))
        # La lezione 2 ordina candidati per punteggio: qui si ordinano solo i pari.
        _, _, indice = sorted(ordinamento)[0]
        tag_brano = self.tag[indice]
        campi_spiegati = [{
            "nome": nome, "punti": PESO_CAMPO * coseni[riga, indice],
            "valutato": bool(gruppi),
            "righe": [{"parole": sorted(parole_tag), "tag": NOMI_TAG[tag],
                       "presente": tag in tag_brano} for tag, parole_tag in sorted(gruppi.items())],
        } for riga, (nome, gruppi) in enumerate(campi)]
        stesse_priorita = sum(n == priorita[indice] for n in priorita.values())
        risultato = {}
        for chiave, valore in self.catalogo[indice].items():
            risultato[chiave] = valore
        risultato["punteggio"] = massimo
        risultato["tag_in_comune"] = [NOMI_TAG[tag] for tag in sorted(tag_brano & tag_richiesti)]
        risultato["atmosfera"] = NOMI_TAG[atmosfera] if energie[indice] else ""
        risultato["spiegazione"] = {
            "campi": campi_spiegati, "sforzo": sforzo, "bonus": energie[indice],
            "tag_sforzo": NOMI_TAG[atmosfera], "solo_sforzo": not contestuali,
            "tag_brano": [NOMI_TAG.get(tag, tag) for tag in sorted(tag_brano)],
            "ritmo": dati_ritmo(titolo, descrizione, distanza_km, durata_min),
            "pari": len(pari), "indizi": spareggi[indice],
            "indizi_influenti": len(pari) > stesse_priorita, "spareggio_id": stesse_priorita > 1,
        }
        return risultato
