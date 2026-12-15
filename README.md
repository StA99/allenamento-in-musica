# Allenamento in musica

Inserisci titolo o descrizione di un allenamento e indica lo sforzo percepito. Il form chiama un backend Python che suggerisce un brano di MTG-Jamendo e mostra il motivo dell'abbinamento. È una prima versione per il Laboratorio di interfacce linguistiche, non il progetto finale.

## Avvio

Servono Python 3.10 o successivo e una connessione per installare Flask e scaricare i metadati. Dopo il primo avvio non serve internet per calcolare il risultato; serve per aprire il brano su Jamendo.

```sh
python -m venv .venv
```

Attiva l'ambiente: `source .venv/bin/activate` su macOS/Linux oppure `.venv\Scripts\Activate.ps1` su PowerShell. Se il comando sul tuo sistema si chiama `python3` o `py`, usalo al posto di `python`.

```sh
python -m pip install -r requirements.txt
python scarica_dati.py
python -m unittest discover -s tests -v
python app.py
```

Apri <http://127.0.0.1:5000>. I test automatici usano dati fittizi e funzionano anche senza scaricare il catalogo. Scorciatoia da terminale per controllare l'importazione dei dati veri:

```sh
python -c "from motore import carica_catalogo; brani, totale = carica_catalogo(); print(len(brani), 'su', totale)"
```

## Da dove arrivano i brani

Lo script scarica due TSV da una revisione precisa del [repository MTG-Jamendo](https://github.com/MTG/mtg-jamendo-dataset), controlla l'integrità dei file e li mette in `data/`. `motore.py` legge le 55.609 righe dei brani nel catalogo e aggrega i tag `mood/theme`. Unisce con la tabella di titoli, artisti e URL per `TRACK_ID`. I 18.486 brani con tag di atmosfera e metadati completi sono i candidati per questa ricerca. Non si raggruppano i brani per titolo perché possono esistere omonimi.

Fonte: Bogdanov, Won, Tovstogan, Porter e Serra (2019), [*The MTG-Jamendo Dataset for Automatic Music Tagging*](https://mtg.github.io/mtg-jamendo-dataset/). I metadati sono [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/); l'uso in questo progetto è didattico e non commerciale. I tag sono assegnati da chi ha caricato i brani, non misure di energia. Non si scaricano MP3 e i TSV non vengono inclusi nei commit. Non serve alcun account o API Strava/Spotify.

## Come sceglie la canzone

1. `motore.py` separa le parole del testo, ignora maiuscole e punteggiatura e traduce poche parole note nei tag del catalogo. Per esempio «bosco» → `nature` e «ripetute» → `motivational`. Non riconosce negazioni o sinonimi fuori dal dizionario.
2. Usa la scala di sforzo 1–10 prevista negli appunti del progetto. Per questa prova, 1–4 → `calm`, 5–6 → `positive`, 7–10 → `energetic`. Sono soglie scelte per il prototipo, non una misura fisiologica.
3. Calcola la similarità coseno fra i vettori binari dei tag: `tag in comune / sqrt(n. tag cercati × n. tag del brano)`. Se trova tag nel testo, il punteggio è `0,60 × coseno + 0,40 × compatibilità con lo sforzo` (1 se presente il tag, altrimenti 0). Se nessuna parola è riconosciuta usa solo lo sforzo. In caso di parità vince l'ID più piccolo; se nessun candidato fa punti, il form lo spiega.

**Esempio da spiegare all'orale:** «Corsa nel bosco», sforzo 3. Il testo dà `[nature]`; un brano con `[nature, calm]` ha coseno `1 / sqrt(2) ≈ 0,71` e prende il bonus per `calm`, per un totale di circa `0,82`. A parità di testo, con sforzo 8 conta `energetic` al posto di `calm`. Il punteggio non è una probabilità e non usa l'audio.

## Cosa provare

| Titolo | Sforzo | Risultato da controllare |
| --- | --- | --- |
| Corsa nel bosco | 3 | L'interfaccia spiega i tag natura e calmo. |
| Corsa nel bosco | 8 | Il brano cambia; compaiono natura ed energico. |
| Ripetute in pista | 8 | Tag motivante ed energico. |
| (vuoto) | 5 | Decide solo lo sforzo: tag positivo. |

`app.py` collega il form HTML al motore tramite Flask. Il form serve a capire se il risultato cambia in modo sensato prima di aggiungere sport, orario, durata, distanza, ritmo o playlist. La prossima scelta del gruppo è quali di questi campi modifichino il punteggio in modo spiegabile. Il template Moodle è un punto di partenza facoltativo; questo prototipo non lo incorpora.
