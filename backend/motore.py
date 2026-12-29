"""Importazione dei metadati e raccomandazione, senza dipendenze web."""
import csv
import re
import unicodedata
from urllib.parse import urlsplit

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from .dizionario import NOMI_TAG, TAG_TESTO
from .scarica_dati import CARTELLA

PREFISSO = "mood/theme---"
CATEGORIE = {"mood/theme": "atmosfere", "genre": "generi", "instrument": "strumenti"}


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


def anno_e_mese(testo):
    """Estrae anno e mese da una data di uscita come 2004-12-28 o 2004."""
    parti = testo.split("-")
    if len(parti) >= 2 and parti[0].isdigit() and parti[1].isdigit():
        mese = int(parti[1])
        if 1 <= mese <= 12:
            return int(parti[0]), mese
    if parti and parti[0].isdigit() and len(parti[0]) == 4:
        return int(parti[0]), None
    return None, None


def carica_catalogo(cartella=CARTELLA):
    nomi = {}
    for riga in leggi_tsv(cartella / "raw.meta.tsv"):
        if len(riga) == 8 and riga[3].strip() and riga[4].strip():
            anno, mese = anno_e_mese(riga[6].strip())
            nomi[riga[0]] = (riga[3], riga[4], link_jamendo(riga[7]), anno, mese)

    catalogo = []
    totale = 0
    for riga in leggi_tsv(cartella / "raw_30s_cleantags_50artists.tsv"):
        if len(riga) < 5 or not riga[0].startswith("track_"):
            continue
        totale += 1
        categorie = {"atmosfere": set(), "generi": set(), "strumenti": set()}
        for valore in riga[5:]:
            categoria, _, nome_tag = valore.partition("---")
            if nome_tag and categoria in CATEGORIE:
                categorie[CATEGORIE[categoria]].add(nome_tag)
        tag = sorted(set().union(*categorie.values()))
        if tag and riga[0] in nomi:
            titolo, artista, url, anno, mese = nomi[riga[0]]
            try:
                durata = round(float(riga[4]))
            except ValueError:
                durata = None
            catalogo.append({"id": riga[0], "titolo": titolo, "artista": artista,
                             "url": url, "tag": tag,
                             "atmosfere": sorted(categorie["atmosfere"]),
                             "generi": sorted(categorie["generi"]),
                             "strumenti": sorted(categorie["strumenti"]),
                             "durata": durata, "anno": anno, "mese": mese})
    if not catalogo:
        raise ValueError("Non ci sono brani con titolo, artista e tag di atmosfera.")
    return catalogo, totale


PESO_CAMPO = 0.35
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
DESINENZE = ("o", "a", "e", "i")


def parole(testo):
    # La lezione 1 usa re.findall; qui il pattern conserva il dizionario del prototipo
    # e toglie gli accenti, così «città» e «citta» trovano la stessa parola.
    senza_accenti = "".join(carattere for carattere in unicodedata.normalize("NFD", testo)
                            if unicodedata.category(carattere) != "Mn")
    return re.findall(r"[^\W\d_]+", senza_accenti.casefold())


def parola_tag(parola):
    """Cerca la parola nel dizionario; se manca prova le desinenze dei plurali."""
    if parola in TAG_TESTO:
        return TAG_TESTO[parola]
    if len(parola) >= 5:
        radice = parola[:-1]
        for desinenza in DESINENZE:
            candidata = radice + desinenza
            if candidata in TAG_TESTO:
                return TAG_TESTO[candidata]
    return None


def parole_per_tag(testo):
    gruppi = {}
    for parola in parole(testo):
        tag = parola_tag(parola)
        if tag:
            gruppi.setdefault(tag, set()).add(parola)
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
        if not mese["parola"] and brano.get("mese") == data.month:
            anno = f" {brano['anno']}" if brano.get("anno") else ""
            mese = {"criterio": "Data", "nome": nomi[0],
                    "parola": f"uscita a {nomi[0]}{anno}", "fonte": "data di uscita del brano"}
    if orario is None:
        fascia = indizio("Orario", "", set(), titolo_brano, tag_brano)
    else:
        for limite, nome, indizi in FASCE:
            if orario.hour < limite:
                fascia = indizio("Orario", nome, indizi, titolo_brano, tag_brano)
                break
    return [mese, fascia]


# "sport" è un tema che quasi ogni allenamento condivide: da solo non distingue un
# brano dall'altro, quindi pesa meno delle altre atmosfere.
PESI_TAG = {"sport": 0.25}


def peso_tag(tag, atmosfere):
    """Atmosfere contano 1, generi e strumenti 0,6, il tema sport 0,25."""
    if tag in PESI_TAG:
        return PESI_TAG[tag]
    return 1.0 if tag in atmosfere else 0.6


class Raccomandatore:
    def __init__(self, catalogo):
        self.catalogo = catalogo
        self.tag = [set(brano["tag"]) for brano in catalogo]
        self.vocabolario = sorted({tag for lista in self.tag for tag in lista} | set(TAG_TESTO.values()))
        self.indice = {nome: posizione for posizione, nome in enumerate(self.vocabolario)}
        self.atmosfere = {tag for brano in catalogo for tag in brano.get("atmosfere", brano["tag"])}
        self.matrice = np.zeros((len(catalogo), len(self.vocabolario)), dtype=np.float32)
        for riga, brano in enumerate(catalogo):
            atmosfere = set(brano.get("atmosfere", brano["tag"]))
            for tag in brano["tag"]:
                self.matrice[riga, self.indice[tag]] = peso_tag(tag, atmosfere)

    def vettore(self, tag, colonne):
        """Vettore del testo sulle sole colonne chieste, con i pesi delle categorie."""
        vettore = np.zeros(len(colonne), dtype=np.float32)
        for posizione, nome in enumerate(colonne):
            if nome in tag:
                vettore[posizione] = peso_tag(nome, self.atmosfere)
        return vettore

    def raccomanda(self, titolo, descrizione, sforzo, *, data=None, orario=None):
        atmosfera = tag_dello_sforzo(sforzo)
        if not self.catalogo:
            return None
        campi = [("Titolo", parole_per_tag(titolo)), ("Descrizione", parole_per_tag(descrizione))]
        tag_richiesti = set(campi[0][1]) | set(campi[1][1])
        # Lezione 4: stesso coseno, una riga per campo e una colonna per brano, ma solo
        # sulle colonne dei tag che il racconto ha chiesto: così conta quanti di quei tag
        # il brano ha davvero, non quanti tag in tutto possiede.
        colonne = [nome for nome in sorted(tag_richiesti) if nome in self.indice]
        if colonne:
            vettori_testo = [self.vettore(gruppi, colonne) for nome, gruppi in campi]
            coseni = cosine_similarity(vettori_testo, self.matrice[:, [self.indice[n] for n in colonne]])
        else:
            coseni = np.zeros((len(campi), len(self.catalogo)), dtype=np.float32)
        # Somiglianza sull'intero profilo del brano: non dà punti, serve solo a scegliere
        # fra i pari merito, così non vince sempre il primo ID.
        vettori_pieni = [self.vettore(gruppi, self.vocabolario) for nome, gruppi in campi]
        coseni_pieni = cosine_similarity(vettori_pieni, self.matrice)

        contestuali = []
        per_sforzo = []
        punteggi = []
        energie = []
        somiglianze = []
        for indice, tag in enumerate(self.tag):
            if tag & tag_richiesti:
                contestuali.append(indice)
            energia = 0.0
            if atmosfera in tag:
                per_sforzo.append(indice)
                energia = PESO_SFORZO
            energie.append(energia)
            testo = PESO_CAMPO * (coseni[0, indice] + coseni[1, indice])
            punteggi.append(round(float(testo) + energia, 12))
            somiglianze.append(round(float(coseni_pieni[0, indice] + coseni_pieni[1, indice]), 9))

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
            ordinamento.append((-riscontri, -somiglianze[indice], brano["id"], indice))
        # La lezione 2 ordina candidati per punteggio: qui si ordinano solo i pari.
        # Restano pari merito anche dopo gli indizi: si sceglie in base al testo scritto,
        # così racconti diversi non danno sempre lo stesso brano ma lo stesso racconto sì.
        ordinati = sorted(ordinamento)
        if len(ordinati) > 1 and ordinati[0][0] == ordinati[1][0] and ordinati[0][1] == ordinati[1][1]:
            pari_merito = [riga for riga in ordinati if riga[0] == ordinati[0][0] and riga[1] == ordinati[0][1]]
            scelta = sum(ord(carattere) for carattere in titolo + descrizione) % len(pari_merito)
            indice = pari_merito[scelta][3]
        else:
            indice = ordinati[0][3]
        tag_brano = self.tag[indice]
        campi_spiegati = [{
            "nome": nome, "punti": PESO_CAMPO * float(coseni[riga, indice]),
            "valutato": bool(gruppi),
            "righe": [{"parole": sorted(parole_tag), "tag": NOMI_TAG.get(tag, tag),
                       "presente": tag in tag_brano} for tag, parole_tag in sorted(gruppi.items())],
        } for riga, (nome, gruppi) in enumerate(campi)]
        stesse_priorita = sum(n == priorita[indice] for n in priorita.values())
        risultato = {}
        for chiave, valore in self.catalogo[indice].items():
            risultato[chiave] = valore
        risultato["punteggio"] = massimo
        risultato["tag_in_comune"] = [NOMI_TAG.get(tag, tag) for tag in sorted(tag_brano & tag_richiesti)]
        risultato["atmosfera"] = NOMI_TAG.get(atmosfera, atmosfera) if energie[indice] else ""
        durata = self.catalogo[indice].get("durata")
        risultato["parametri"] = {
            "generi": [NOMI_TAG.get(tag, tag) for tag in self.catalogo[indice].get("generi", [])],
            "strumenti": [NOMI_TAG.get(tag, tag) for tag in self.catalogo[indice].get("strumenti", [])],
            "durata": f"{durata // 60}:{durata % 60:02d}" if durata else "",
            "anno": self.catalogo[indice].get("anno") or "",
        }
        risultato["spiegazione"] = {
            "campi": campi_spiegati, "sforzo": sforzo, "bonus": energie[indice],
            "tag_sforzo": NOMI_TAG.get(atmosfera, atmosfera), "solo_sforzo": not contestuali,
            "tag_brano": [NOMI_TAG.get(tag, tag) for tag in sorted(tag_brano)],
            "pari": len(pari), "indizi": spareggi[indice],
            "indizi_influenti": len(pari) > stesse_priorita, "spareggio_id": stesse_priorita > 1,
        }
        return risultato
