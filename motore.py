"""Importazione dei metadati e raccomandazione, senza dipendenze web."""
import csv
import re
from math import sqrt
from urllib.parse import urlsplit

from scarica_dati import CARTELLA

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


def parole_per_tag(testo):
    gruppi = {}
    for parola in re.findall(r"[^\W\d_]+", testo.casefold()):
        if parola in TAG_TESTO:
            gruppi.setdefault(TAG_TESTO[parola], set()).add(parola)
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


def coseno(tag_a, tag_b):
    if not tag_a or not tag_b:
        return 0.0
    return len(tag_a & tag_b) / sqrt(len(tag_a) * len(tag_b))


def raccomanda(catalogo, testo, sforzo):
    gruppi = parole_per_tag(testo)
    richiesti = set(gruppi)
    atmosfera = tag_dello_sforzo(sforzo)
    migliore = None
    for brano in catalogo:
        tag_brano = set(brano["tag"])
        somiglianza = coseno(richiesti, tag_brano)
        compatibile = atmosfera in tag_brano
        punteggio = 0.6 * somiglianza + 0.4 * compatibile if richiesti else float(compatibile)
        if punteggio <= 0:
            continue
        # In caso di parità, restituiamo sempre lo stesso brano.
        if migliore is None or (-punteggio, brano["id"]) < (-migliore["punteggio"], migliore["id"]):
            migliore = {**brano, "punteggio": punteggio, "coseno": somiglianza,
                        "tag_in_comune": [NOMI_TAG[tag] for tag in sorted(richiesti & tag_brano)],
                        "atmosfera": NOMI_TAG[atmosfera] if compatibile else ""}
    if migliore is not None:
        tag_brano = set(migliore["tag"])
        quota = 0.6 / sqrt(len(richiesti) * len(tag_brano)) if richiesti and tag_brano else 0.0
        peso_sforzo = 0.4 if richiesti else 1.0
        migliore["spiegazione"] = {
            "righe": [{"parole": sorted(gruppi[tag]), "tag": NOMI_TAG[tag],
                       "punti": quota if tag in tag_brano else 0.0}
                      for tag in sorted(richiesti)],
            "tag_brano": [NOMI_TAG.get(tag, tag) for tag in sorted(tag_brano)],
            "sforzo": sforzo,
            "tag_sforzo": NOMI_TAG[atmosfera],
            "testo": 0.6 * migliore["coseno"],
            "bonus": peso_sforzo if atmosfera in tag_brano else 0.0,
        }
    return migliore
