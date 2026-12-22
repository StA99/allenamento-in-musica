"""Scarica la versione dei soli metadati usata nei test."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

VERSIONE = "cafd8e20c265ed84f1e61f1c875327971f43a62f"
BASE = f"https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/{VERSIONE}/data/"
FILE = {
    "raw_30s_cleantags_50artists.tsv": "a30655f45f4a7b4f9dba2d6b51d78733be33687eae3e8b9795e2234d54ef4e56",
    "raw.meta.tsv": "bb1efa2876536cbe1a8b67db5dda15249ca144f0cff69e481b638803cbdc9aca",
}
CARTELLA = Path(__file__).resolve().parent.parent / "data"


def scarica():
    CARTELLA.mkdir(exist_ok=True)
    for nome, atteso in FILE.items():
        percorso = CARTELLA / nome
        if percorso.exists() and sha256(percorso.read_bytes()).hexdigest() == atteso:
            print(f"Già presente: {nome}")
            continue
        with urlopen(BASE + nome, timeout=45) as risposta:
            dati = risposta.read()
        if sha256(dati).hexdigest() != atteso:
            raise ValueError(f"Il file {nome} non corrisponde alla versione attesa.")
        temporaneo = percorso.with_suffix(".part")
        temporaneo.write_bytes(dati)
        temporaneo.replace(percorso)
        print(f"Scaricato: {nome}")


if __name__ == "__main__":
    scarica()
