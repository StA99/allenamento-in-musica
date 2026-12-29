# Allenamento in musica

Inserisci titolo o descrizione di un allenamento e indica lo sforzo percepito. Il form chiama un backend Python che suggerisce un brano di MTG-Jamendo e mostra il motivo dell'abbinamento. È una prima versione per il Laboratorio di interfacce linguistiche, non il progetto finale.

Il modulo è un percorso in tre passi: il racconto, quando, i numeri (durata, distanza, battiti, sforzo). Si vede una scheda alla volta: «Avanti» porta al passo successivo e si attiva solo quando il passo è completo, «Indietro» torna al precedente senza perdere quello che hai scritto. La barra «Il tuo percorso» in alto dice a che punto sei e permette di tornare ai passi già completati.

## Avvio

Servono Python 3.10 o successivo e una connessione per installare FastAPI, Uvicorn, scikit-learn e numpy e scaricare i metadati. Dopo il primo avvio non serve internet per calcolare il risultato; serve per aprire il brano su Jamendo.

```sh
python -m venv .venv
```

Attiva l'ambiente: `source .venv/bin/activate` su macOS/Linux oppure `.venv\Scripts\Activate.ps1` su PowerShell. Se il comando sul tuo sistema si chiama `python3` o `py`, usalo al posto di `python`.

```sh
python -m pip install -r backend/requirements.txt
python scarica_dati.py
python -m unittest discover -s tests -v
python app.py
```

Apri <http://127.0.0.1:5000>. I test automatici usano dati fittizi e funzionano anche senza scaricare il catalogo. Per contare quante attività restano senza parole del dizionario (prima e dopo un ampliamento) c'è lo stesso corpus di prova:

```sh
python -m tests.misura_dizionario
```

Scorciatoia da terminale per controllare l'importazione dei dati veri:

```sh
python -c "from backend.motore import carica_catalogo; brani, totale = carica_catalogo(); print(len(brani), 'su', totale)"
```

## Struttura e collegamenti al corso

Come nel [template della docente](https://github.com/ca-milla/interfacce-linguistiche-26/tree/main/template-progetto), `backend/main.py` fa da ponte con la pagina e `frontend/index.html` contiene l'interfaccia. Il CSS e lo script del modulo sono in `frontend/assets/`. Come nell'esempio, FastAPI serve i file statici e riceve JSON dal form con `fetch`. Il percorso locale `/api/consiglio` e i campi di input/output del form sono specifici di Ritmo. Tutto il calcolo resta in Python.

| Parte di Ritmo | Da dove viene |
| --- | --- |
| `parole` | `re.findall` per trovare le parole, come nei notebook 1 (n-grammi) e 2 (valutazione dei modelli). Il pattern di Ritmo è diverso: toglie anche gli accenti con `unicodedata`. Il notebook introduttivo sulla tokenizzazione mostra `casefold()` per ignorare le maiuscole. |
| `parola_tag`, `parole_per_tag`, `tag_dello_sforzo`, `vettore` | Regole scritte a mano e vettori costruiti a partire da un vocabolario, come nel notebook 3 (classificazione). Qui contano presenza o assenza dei tag, non il numero di ripetizioni. `parola_tag` prova anche le desinenze dei plurali: è una regola di Ritmo. |
| `raccomanda` | Stessa funzione `cosine_similarity` del notebook 4 (embedding), applicata ai vettori dei tag. L'ordinamento per punteggio riprende un'operazione mostrata nel notebook 2, senza usare beam search né campionamento. |
| Pesi, filtri, soglie e spareggio per data/orario | Regole di Ritmo, scritte con dizionari, insiemi, cicli e condizioni. Non sono un modello addestrato e non vengono dai notebook. |
| `dizionario.py` | Il vocabolario delle parole delle attività: 1.306 forme italiane e inglesi collegate a 109 tag del catalogo. È un elenco scritto a mano, non un modello. |
| `genera_risposta`, `prepara_riepilogo`, `punti_a_schermo` | Il punto d’ingresso `genera_risposta` segue il template; i campi del modulo, il riepilogo e la formattazione dei punti appartengono a Ritmo. Non cambiano come viene scelto il brano. |
| Date, TSV e preparazione dati | La lettura e la validazione dei dati, l'import del catalogo e il download con controllo d'integrità erano già parti tecniche di Ritmo. Non vengono dagli esempi del corso. |

I notebook sugli n-grammi, sul sampling e sui Transformer non sono usati per generare testo o predire il brano. Il progetto usa i tag del catalogo e il coseno, senza modelli neurali, testi delle canzoni o chiamate esterne durante la raccomandazione.

## Da dove arrivano i brani

Lo script scarica due TSV da una revisione precisa del [repository MTG-Jamendo](https://github.com/MTG/mtg-jamendo-dataset), controlla l'integrità dei file e li mette in `data/`. `backend/motore.py` legge le 55.609 righe dei brani nel catalogo e unisce le tre categorie di tag con la tabella di titoli, artisti, date di uscita e URL per `TRACK_ID`. Restano 55.607 brani con metadati completi. Non si raggruppano i brani per titolo perché possono esistere omonimi.

Ogni brano porta con sé cinque parametri:

| Parametro | Da dove viene | Quanti brani lo hanno |
| --- | --- | --- |
| Atmosfere e temi (`mood/theme`) | tag caricati dagli artisti | 18.486 |
| Generi (`genre`) | tag caricati dagli artisti | 55.215 |
| Strumenti (`instrument`) | tag caricati dagli artisti | 25.135 |
| Durata in secondi | colonna `DURATION` dei tag | 55.609 |
| Anno e mese di uscita | colonna `RELEASEDATE` dei metadati | 55.609 |

Fonte: Bogdanov, Won, Tovstogan, Porter e Serra (2019), [*The MTG-Jamendo Dataset for Automatic Music Tagging*](https://mtg.github.io/mtg-jamendo-dataset/). I metadati sono [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/); l'uso in questo progetto è didattico e non commerciale. I tag sono assegnati da chi ha caricato i brani, non misure di energia. Non si scaricano MP3 e i TSV non vengono inclusi nei commit. Non serve alcun account o API Strava/Spotify.

## Il dizionario delle attività

`backend/dizionario.py` collega 1.301 forme (italiane e inglesi, senza accenti) a 109 tag del catalogo: 944 parole per 43 atmosfere, 238 per 35 generi, 119 per 31 strumenti. Le forme non elencate vengono provate togliendo la vocale finale e sostituendo la desinenza, così «boschi» trova «bosco» e «colline» trova «collina». Gli accenti non contano: «città» e «citta» sono la stessa parola.

Prima di questo ampliamento il dizionario aveva 11 parole per 5 tag, e la maggior parte delle descrizioni finiva con «Non valutato: nessuna parola del dizionario». La misura si rifà sullo stesso corpus con `python -m tests.misura_dizionario`:

| Corpus | Campi con parole del dizionario | Attività senza nessuna parola | Attività senza brani pertinenti (solo sforzo) |
| --- | --- | --- | --- |
| 60 attività, dizionario da 11 parole | 8 su 120 (6,7%) | 52 su 60 (86,7%) | 52 su 60 (86,7%) |
| 60 attività, dizionario attuale | 120 su 120 (100%) | 0 su 60 | 0 su 60 |
| 40 attività scritte dopo (controllo) | 78 su 80 (97,5%) | 0 su 40 | 0 su 40 |

Il terzo corpus è stato scritto dopo aver chiuso il dizionario, per controllare che le parole nuove non fossero state scelte solo per far tornare i conti. I tre campi rimasti scoperti sono il titolo «Mattina nebbiosa» e due descrizioni con «noiosa»: il dizionario non conosce ancora queste parole.

Sulle stesse 100 attività si può misurare che cosa decide davvero il brano (`python -m tests.diagnosi_scelta`, se lo script è presente nella cartella):

| Misura | Prima | Adesso |
| --- | --- | --- |
| Casi in cui lo sforzo pesa più di tutto il testo | 66 su 100 | 5 su 100 |
| Punti che il testo porta al brano scelto (su 70) | 30 | 47 |
| Tag chiesti dal racconto, in media | 2,9 | 2,9 |
| Tag in comune fra racconto e brano scelto, in media | 1,5 | 1,3 |

L'ultima riga è il limite del catalogo, non del codice: su 100 attività il brano che condivide più tag con il racconto ne ha 2,1 in media, perché i tag di atmosfera sono radi (59 valori su 18.486 brani). Per questo due brani molto ricchi di tag, come «The Winner» e «Ancient Forest», tornano spesso: sono fra i pochi che coprono due richieste diverse. Con più tag per brano, o con un catalogo con tag più fitti, la scelta diventerebbe più varia.

## Come sceglie la canzone

1. `backend/motore.py` legge titolo e descrizione separatamente. `re.findall` (come nella lezione 1, con un pattern adattato) estrae le parole, senza accenti. Il dizionario associa per esempio «bosco» a `nature`, «salite» a `powerful`, «chitarra» a `guitar`. Ripetere un tag nel campo non dà punti extra. Il sistema non interpreta negazioni.
2. La pertinenza viene prima: se c'è almeno un brano con un tag in comune con titolo o descrizione, tutti i brani senza tag in comune sono esclusi. I due campi valgono fino a 35 punti ciascuno. Le similarità sono calcolate separatamente con `cosine_similarity` di scikit-learn (lezione 4), ma solo sulle colonne dei tag che il racconto ha chiesto: così conta quanti di quei tag il brano ha davvero, non quanti tag possiede in tutto. Senza questo accorgimento un brano con un solo tag in comune poteva battere un brano che ne condivideva tre. I pesi sono: atmosfere 1, generi e strumenti 0,6 (parametri più deboli), tema `sport` 0,25 (lo condividono quasi tutti gli allenamenti, quindi da solo non distingue). Un campo senza parole note è «non valutato» e la sua quota non viene trasferita.
3. Lo sforzo vale 30 punti se il brano ha il tag `calm` (1–4), `positive` (5–6) o `energetic` (7–10) richiesto; altrimenti vale 0. Sono tag descrittivi, non misure audio. Se nessun brano è pertinente al testo, si prova con i soli brani con il tag dello sforzo; se non ci sono, il form spiega che non ha risultati.
4. Durata, distanza e frequenza cardiaca non danno punti: compaiono nel riepilogo dell'attività e servono a descriverla. Il criterio del ritmo, che nella prima versione valeva 15 punti su 100 senza mai essere calcolato, è stato tolto il 30 dicembre 2025 e i suoi punti sono passati a titolo e descrizione: la scala ora è davvero su 100 (35 + 35 + 30).
5. Solo a parità di punteggio, il motore cerca un riscontro nel titolo del brano, nei suoi tag di atmosfera o nella data di uscita: un indizio per il mese e uno per la fascia oraria. Vince chi ha più riscontri; se restano pari, il brano più vicino nel suo insieme; se sono ancora pari, si sceglie in base al testo scritto, così due racconti diversi non danno sempre lo stesso brano mentre lo stesso racconto dà sempre lo stesso risultato. Le fasce convenzionali sono notte (22:00–04:59), mattina (05:00–11:59), pomeriggio (12:00–17:59) e sera (18:00–21:59). Non sono orari astronomici. Date e orari mancanti o non validi sono ignorati. Non si cercano testi di canzoni e questi indizi non aggiungono punti al punteggio base.

**Esempio da spiegare all'orale:** titolo «Corsa nel bosco», descrizione «Finale epico», sforzo 3. Il titolo dà i tag `sport` e `nature`, la descrizione dà `epic`. Per un brano ipotetico con `[nature, epic, calm]`, tutti e tre di atmosfera, il titolo ha coseno `1 / sqrt(2 × 3) ≈ 0,408` (circa 14,29 punti) e la descrizione `1 / sqrt(1 × 3) ≈ 0,577` (circa 20,21 punti), più 30 per `calm`: circa 64,50 punti su 100 (il totale è calcolato prima degli arrotondamenti a schermo). Anche se un altro brano è uscito a novembre, può superarlo solo in caso di parità di punteggio base.

## Cosa provare

| Titolo | Descrizione | Sforzo | Risultato da controllare |
| --- | --- | --- | --- |
| Corsa nel bosco | Finale epico | 3 | Due contributi testuali separati e ricerca del tag calmo. |
| Corsa nel bosco | Finale epico | 8 | Il tema resta pertinente, ma si cerca il tag energico. |
| Allenamento | Parole a caso | 5 | Dizionario senza corrispondenze: ripiego sul tag positivo (30 punti). |
| Ripetute in pista | Fiato corto e cuore a mille | 9 | Parole delle ripetute e dello sforzo, brani energici. |

Il pannello «Come ha scelto il brano» espone i punti effettivi, le parole riconosciute, gli eventuali spareggi e i parametri del brano scelto (genere, strumenti, durata, anno). Le schede del modulo si vedono una alla volta: «Avanti» si attiva quando il passo è completo, il pulsante finale compare solo nel terzo passo, e tornando indietro i valori restano scritti. `backend/main.py` collega il form HTML al motore tramite FastAPI; il calcolo avviene in locale, senza inviare i dati dell'attività a servizi esterni.
