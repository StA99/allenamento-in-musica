"""Parole delle attività e tag del catalogo, con i nomi italiani per il pannello.

Ogni tag è uno di quelli presenti nei metadati di MTG-Jamendo: atmosfere e temi
(`mood/theme`), generi e strumenti. Le parole sono scritte senza accenti e in
minuscolo; `motore.parole` toglie gli accenti prima di cercarle. Le forme
plurali non elencate sono coperte dalla regola sulle desinenze in `motore.py`.
"""

PAROLE = {
    # --- atmosfere e temi ---
    "sport": (        "corsa", "corse", "correre", "corro", "running", "runner", "maratona", "maratone",
        "gara", "gare", "garetta", "agonismo", "agonistico", "allenamento", "allenamenti",
        "allenarsi", "training", "workout", "atletica", "triathlon", "duathlon", "ironman",
        "trail", "ultratrail", "cross", "crosscountry", "ripetute", "ripetuta", "allunghi",
        "allungo", "scatti", "scatto", "sprint", "fartlek", "progressivo", "defaticamento",
        "riscaldamento", "recupero", "scarico", "rigenerante", "tapis", "roulant",
        "treadmill", "spinning", "cyclette", "circuito", "chilometri", "chilometro", "giro",
        "giri", "serie", "cronometrata", "tempo", "passo", "andatura", "test", "lunga",
        "lungo", "lunghissimo", "lunghissima", "ultra", "mtb", "gravel", "mountainbike",
        "nuoto", "nuotare", "nuotata", "piscina", "vasca", "vasche", "corsetta", "sci",
        "sciare", "sciistico", "sciistica", "cronoscalata", "maratoneta", "fondista",
        "ciclista", "bici", "bicicletta", "ciclismo", "pedalata", "pedalare", "uscita",
        "uscitone", "pista", "piste"
    ),
    "energetic": (        "energia", "energico", "energica", "energici", "energiche", "intenso", "intensa",
        "intensi", "intense", "intensita", "forte", "forti", "duro", "dura", "duri", "dure",
        "durissimo", "durissima", "faticoso", "faticosa", "faticosi", "fatica",
        "sfiancante", "esplosivo", "esplosiva", "grinta", "cattiveria", "fuoco", "fiamme",
        "bruciare", "bruciante", "massimale", "soglia", "cardio", "cuore", "fiato",
        "fiatone", "polmoni", "sudore", "sudato", "sudata", "affannoso", "affannosa",
        "tosta", "tosto", "bestiale"
    ),
    "motivational": (        "motivazione", "motivante", "motivazionale", "determinazione", "determinato",
        "determinata", "obiettivo", "obiettivi", "sfida", "sfide", "superare",
        "superamento", "superarsi", "costanza", "disciplina", "impegno", "impegnativo",
        "grind", "testa", "mentalita", "mentale", "focus", "concentrazione", "concentrato",
        "concentrata", "vincere", "vittoria", "record", "primato", "migliorare",
        "miglioramento", "tenacia", "resistere", "resistenza", "nonmollare", "battaglia",
        "lotta", "istinto", "istintivo", "istintiva"
    ),
    "positive": (        "positivo", "positiva", "positivi", "positive", "ottimismo", "ottimista",
        "buonumore", "bene", "bella", "bello", "bellissimo", "bellissima", "splendido",
        "splendida", "fantastico", "fantastica", "ottimo", "ottima", "perfetto", "perfetta",
        "riuscito", "riuscita", "soddisfacente", "buona", "buono", "amici", "amico",
        "amica", "compagnia", "gruppo", "insieme"
    ),
    "happy": (        "felice", "felici", "felicita", "gioia", "gioioso", "gioiosa", "allegro", "allegra",
        "allegria", "ridere", "risate", "rido", "sorriso", "sorridere", "spensierato",
        "spensierata", "contento", "contenta", "entusiasta", "entusiasmo", "raggiante"
    ),
    "fun": (        "divertente", "divertenti", "divertimento", "divertito", "divertita", "gioco",
        "giocare", "scherzo", "scherzare", "cazzeggio", "birra", "battute", "barzellette"
    ),
    "upbeat": (        "brioso", "briosa", "vivace", "vivaci", "frizzante", "vivacita", "brio", "frizz",
        "frizzantezza", "scattante", "brillante"
    ),
    "uplifting": (        "incoraggiante", "esaltante", "gratificante", "soddisfazione", "soddisfatto",
        "soddisfatta", "orgoglio", "orgoglioso", "orgogliosa", "rinascita", "ripartenza",
        "ripartire", "riprendersi", "ripresa", "rinascere", "riparto", "rinnovato",
        "liberta", "libero", "libera", "liberatorio", "liberatoria"
    ),
    "inspiring": (        "ispirazione", "ispirante", "ispirato", "ispirata", "stimolante", "stimolo",
        "spunto", "idea", "idee", "creativo", "creativa", "creativita", "visione"
    ),
    "hopeful": (        "speranza", "speranzoso", "speranzosa", "fiducia", "fiducioso", "fiduciosa",
        "futuro", "prospettiva", "possibilita", "domani"
    ),
    "powerful": (        "potente", "potenti", "potenza", "forza", "forze", "muscoli", "muscolare",
        "palestra", "pesi", "squat", "panca", "stacco", "bilanciere", "manubri",
        "kettlebell", "crossfit", "functional", "addominali", "flessioni", "trazioni",
        "plank", "sollevamento", "bodybuilding", "massa", "braccia", "spalle", "core",
        "esplosivita", "salita", "salite", "salitona", "pendenza", "dislivello", "strappo",
        "strappi", "rampa", "rampe", "tornante", "tornanti"
    ),
    "epic": (        "epico", "epica", "epici", "epiche", "leggendario", "leggendaria", "mitico",
        "mitica", "eroico", "eroica", "impresa", "imprese", "vetta", "cima", "cime",
        "conquista", "storico", "storica", "memorabile", "indimenticabile", "colossale"
    ),
    "action": (        "azione", "adrenalina", "combattimento", "discesa", "discese", "discesone", "fango",
        "fangoso", "fangosa", "singletrack", "salto", "salti", "curve", "drift", "moto",
        "enduro", "freeride", "parkour", "tecnico", "tecnica", "pozzanghere"
    ),
    "nature": (        "natura", "naturale", "bosco", "boschi", "albero", "alberi", "foresta", "foreste",
        "prato", "prati", "campo", "campi", "campagna", "campagnolo", "campagnola", "fiume",
        "fiumi", "ruscello", "lago", "laghi", "mare", "montagna", "montagne", "collina",
        "colline", "collinare", "sentiero", "sentieri", "sterrato", "terra", "neve",
        "pioggia", "vento", "sole", "alba", "tramonto", "cielo", "nuvola", "nuvole",
        "nebbia", "roccia", "rocce", "valle", "valli", "parco", "giardino", "verde",
        "foglie", "erba", "sabbia", "onde", "onda", "acqua", "sorgente", "rifugio",
        "dolomiti", "alpi", "pineta", "abete", "abeti", "castagno", "uliveto", "vigneto",
        "vigne", "orto", "animali", "cane", "cani", "cavallo", "cavalli", "uccelli", "lupo",
        "cervi", "caprioli", "farfalle", "freddo", "gelo", "temporale", "tuoni", "fulmini",
        "grandine", "bagnato", "bagnata", "fradicio", "fradicia", "autunno", "inverno",
        "primavera"
    ),
    "adventure": (        "avventura", "avventure", "avventuroso", "avventurosa", "esplorazione", "esplorare",
        "esploro", "scoperta", "scoprire", "trekking", "escursione", "escursioni",
        "cammino", "camminata", "camminare", "ciaspolata", "ciaspole", "bivacco",
        "orientamento", "mappa", "bussola", "selvaggio", "selvaggia", "orizzonte",
        "sconosciuto", "wild"
    ),
    "travel": (        "viaggio", "viaggi", "viaggiare", "viaggiatore", "turismo", "turistico",
        "turistica", "gita", "gite", "tour", "strada", "strade", "paese", "paesi", "borgo",
        "borghi", "citta", "centro", "quartiere", "stazione", "aeroporto", "treno",
        "pullman", "camper", "estero", "confine", "lungomare", "viale", "viali", "piazza",
        "traffico", "semaforo", "semafori", "marciapiede", "marciapiedi", "asfalto",
        "incrocio", "rotonda", "tangenziale", "parcheggio"
    ),
    "summer": (        "estate", "estivo", "estiva", "estivi", "estive", "caldo", "calda", "caldi", "afa",
        "afoso", "afosa", "spiaggia", "spiagge", "abbronzatura", "gelato", "solstizio",
        "giugno", "luglio", "agosto", "tropicale"
    ),
    "holiday": (        "festa", "feste", "festivo", "festiva", "ferie", "vacanze", "capodanno", "pasqua",
        "compleanno", "anniversario", "celebrazione", "brindisi"
    ),
    "christmas": (        "natale", "natalizio", "natalizia", "natalizi", "natalizie", "befana", "panettone",
        "pandoro", "babbo", "renne", "slitta", "regali", "nevicata"
    ),
    "retro": (        "vintage", "retro", "vecchio", "vecchia", "vecchi", "vecchie", "ottanta", "novanta",
        "settanta", "vinile", "giradischi", "cassetta", "dannata"
    ),
    "funny": (        "buffo", "buffa", "comico", "comica", "ridicolo", "ridicola", "barzelletta",
        "papera", "papere", "ironia", "ironico", "ironica", "scemo", "scema"
    ),
    "heavy": (        "pesante", "pesanti", "distorsione", "distorsioni", "muro", "massiccio",
        "massiccia", "titanico", "titani", "osceno"
    ),
    "space": (        "spazio", "spaziale", "galassia", "universo", "cosmo", "luna", "pianeta", "pianeti",
        "stelle", "stellato", "stellata", "astronauta", "orbita", "infinito", "infiniti"
    ),
    "film": (        "cinema", "film", "cinematografico", "cinematografica", "soundtrack", "colonna",
        "trailer", "documentario", "scena", "scene", "regia", "attore", "attrice"
    ),
    "party": (        "ballare", "ballo", "discoteca", "club", "aperitivo", "spritz", "concerto", "dj",
        "musica", "cassa", "stereo", "cuffie"
    ),
    "melodic": (        "melodia", "melodie", "melodico", "melodica", "armonia", "armonioso", "armoniosa",
        "orecchiabile", "cantabile", "note", "accordi", "accordo"
    ),
    "ballad": (        "ballata", "ballate", "romanza", "serenata"
    ),
    "dream": (        "sogno", "sogni", "sognare", "sognante", "onirico", "onirica", "fantasia",
        "immaginazione", "favola", "fiaba", "magia", "magico", "magica", "irreale",
        "etereo"
    ),
    "emotional": (        "emozione", "emozioni", "emozionante", "emozionato", "emozionata", "commovente",
        "commosso", "commossa", "lacrime", "sentimento", "sentimenti", "profondo",
        "profonda", "dentro", "intensoemozione", "brividi", "brivido"
    ),
    "melancholic": (        "malinconia", "malinconico", "malinconica", "nostalgia", "nostalgico", "nostalgica",
        "ricordi", "ricordo", "ricordare", "passato", "memoria", "memorie", "rimpianto",
        "rimpianti", "solitudine", "solitario", "addio"
    ),
    "sad": (        "triste", "tristi", "tristezza", "dolore", "dolori", "sofferenza", "lutto",
        "delusione", "deluso", "delusa", "sconfitta", "pianto", "piangere", "soffrire"
    ),
    "dark": (        "buio", "buia", "oscuro", "oscura", "oscurita", "notte", "notturno", "notturna",
        "notturne", "notturni", "tenebre", "paura", "paure", "inquietante", "mistero",
        "misterioso", "misteriosa", "ombra", "ombre", "tenebra", "incubo", "angoscia",
        "ansia"
    ),
    "dramatic": (        "drammatico", "drammatica", "dramma", "tensione", "teso", "tesa", "suspense",
        "conflitto", "epilogo", "resa", "straziante"
    ),
    "romantic": (        "amore", "innamorato", "innamorata", "romantico", "romantica", "romantici", "bacio",
        "baci", "passione", "appassionato", "appassionata", "coppia", "fidanzata",
        "fidanzato", "moglie", "marito", "matrimonio", "dedica", "dedicato", "dedicata"
    ),
    "cool": (        "figo", "figa", "stiloso", "stilosa", "eleganza", "elegante", "classe", "moderno",
        "moderna", "hipster", "stile", "sofisticato", "sofisticata", "chic"
    ),
    "groovy": (        "groove", "ritmato", "ritmata", "ritmati", "ballabile", "ballabili", "ondeggiare",
        "ondeggio", "funkeggiante"
    ),
    "fast": (        "veloce", "veloci", "velocita", "rapido", "rapida", "rapidi", "rapide", "galoppo",
        "galoppata", "tirata", "volata", "cronometro", "crono", "accelerazione",
        "accelerare", "accelerata", "allout"
    ),
    "slow": (        "lento", "lenta", "lenti", "lente", "lentamente", "piano", "comodo", "comoda",
        "tranquillamente", "passeggiata", "passeggiare", "passeggio", "jogging", "jog",
        "blando", "blanda"
    ),
    "calm": (        "calmo", "calma", "calme", "calmi", "tranquillo", "tranquilla", "tranquilli",
        "tranquille", "tranquillita", "sereno", "serena", "sereni", "serenita", "quieto",
        "quieta", "quiete", "silenzio", "silenzioso", "silenziosa", "silenziosi", "pace",
        "pacato", "pacata", "pacifico", "respiro", "respirare", "riposo", "mite", "fresco",
        "fresca", "aria"
    ),
    "relaxing": (        "rilassante", "rilassanti", "rilassato", "rilassata", "relax", "distensivo",
        "distensiva", "leggero", "leggera", "leggeri", "leggere", "godersi", "goduto",
        "piacere", "delizia", "coccole", "benessere"
    ),
    "meditative": (        "meditazione", "meditativo", "meditativa", "meditare", "yoga", "pilates",
        "respirazione", "mindfulness", "consapevolezza", "zen", "spirituale",
        "spiritualita", "preghiera", "preghiere", "mantra", "raccoglimento",
        "introspezione", "santuario", "santuari", "eremo", "chiostro"
    ),
    "mellow": (        "morbido", "morbida", "morbidi", "dolce", "dolci", "dolcezza", "velluto", "soffice",
        "intimo", "intima", "raccolto", "raccolta", "calduccio", "stanco", "stanca",
        "stanchi", "stanche", "stanchezza", "spossato", "spossata"
    ),
    "soft": (        "delicato", "delicata", "delicati", "delicate", "tenue", "tenui", "lieve", "lievi",
        "sussurro", "sussurri", "carezza", "carezze", "morbidezza", "gentile"
    ),
    # --- generi ---
    "electronic": (        "elettronica", "elettronico", "elettronici", "elettroniche", "digitale", "edm",
        "sintetico", "sintetica", "loop", "bassline", "computer", "daw"
    ),
    "rock": (        "rock", "rockeggiante", "rockettaro", "rockettara", "riff", "assolo", "palco",
        "amplificatore"
    ),
    "pop": (        "pop", "commerciale", "hit", "radio", "tormentone", "orecchiabilepop", "mainstream"
    ),
    "classical": (        "classica", "classico", "classici", "classiche", "sinfonia", "sinfonico",
        "sinfonica", "opera", "operistica", "barocco", "barocca", "mozart", "beethoven",
        "bach", "vivaldi", "chopin"
    ),
    "ambient": (        "ambient", "ambientale", "ambientali", "atmosfera", "atmosfere", "atmosferico",
        "atmosferica", "paesaggio", "paesaggi", "drone", "etere"
    ),
    "jazz": (        "jazz", "jazzistico", "jazzistica", "improvvisazione", "improvvisare", "swing",
        "jazzato", "jazzata"
    ),
    "metal": (        "metal", "metallo", "metallica", "hardcore", "distorto", "distorti", "urlo", "urla",
        "doppiacassa", "blastbeat"
    ),
    "hiphop": (        "hiphop", "rap", "trap", "freestyle", "rime", "rima", "beatmaker", "scratch", "mc",
        "hip", "hop"
    ),
    "dance": (        "dance", "balera", "rave", "dancefloor", "hitdance", "eurodance"
    ),
    "house": (        "house", "deephouse", "clubhouse"
    ),
    "techno": (        "techno", "tecno", "industriale", "berlino", "bpm"
    ),
    "trance": (        "trance", "ipnotico", "ipnotica", "ipnosi"
    ),
    "psychedelic": (        "psichedelico", "psichedelica", "psichedelia", "acido", "allucinante", "trip"
    ),
    "reggae": (        "reggae", "ska", "dub", "giamaica", "caraibi", "riddim", "rasta"
    ),
    "blues": (        "blues", "delta", "bluesy"
    ),
    "soul": (        "soul", "rnb", "rhythm", "gospel", "anima"
    ),
    "funk": (        "funk", "funky", "slap", "funkeggia"
    ),
    "latin": (        "latino", "latina", "latini", "latine", "salsa", "samba", "bossa", "bossanova",
        "reggaeton", "tango", "merengue", "cumbia", "flamenco", "spagnolo", "spagnola",
        "cuba", "brasile", "brasiliano", "brasiliana"
    ),
    "world": (        "etnico", "etnica", "etnici", "etniche", "tribale", "tribali", "africano",
        "africana", "orientale", "orientali", "indiano", "indiana", "folkloristico"
    ),
    "folk": (        "folk", "popolare", "popolari", "tradizionale", "tradizionali", "tradizione",
        "stornello", "balfolk", "villaggio"
    ),
    "country": (        "country", "western", "banjo", "cowboy", "nashville", "americana", "prateria"
    ),
    "orchestral": (        "orchestrale", "orchestrali", "orchestra", "filarmonica", "ottone"
    ),
    "soundtrack": (        "colonnasonora", "score"
    ),
    "chillout": (        "chillout", "chill", "lounge", "hotel", "spa", "cocktail", "champagne"
    ),
    "downtempo": (        "downtempo", "sottovoce", "sottopelle"
    ),
    "newage": (        "newage", "chakra", "aura", "cristalli", "olistica"
    ),
    "indie": (        "indie", "indipendente", "indipendenti", "underground"
    ),
    "alternative": (        "alternativa", "alternativo", "alternative", "alternativi"
    ),
    "experimental": (        "sperimentale", "sperimentali", "sperimentazione", "rumore", "rumori", "caos",
        "ricerca"
    ),
    "progressive": (        "progressiva", "progressive", "prog"
    ),
    "punkrock": (        "punk", "punkrock", "grunge", "riot", "sporco", "sporca", "sudicio", "sudicia"
    ),
    "disco": (        "disco", "discomusic", "palladisco"
    ),
    "fusion": (        "fusion", "fusione", "contaminazione", "contaminato"
    ),
    "minimal": (        "minimal", "minimale", "essenziale", "essenzialita", "minimalismo"
    ),
    "choir": (        "coro", "cori", "corale", "coristi"
    ),
    # --- strumenti ---
    "piano": (        "pianoforte", "pianoforti", "pianista", "pianistico", "pianistica"
    ),
    "electricpiano": (        "rhodes", "wurlitzer"
    ),
    "keyboard": (        "tastiera", "tastiere", "hammond", "tastierista"
    ),
    "synthesizer": (        "sintetizzatore", "sintetizzatori", "synth"
    ),
    "guitar": (        "chitarra", "chitarre", "chitarrista", "guitar"
    ),
    "acousticguitar": (        "acustica", "acustico", "acustiche", "acustici"
    ),
    "bass": (        "basso", "bassi", "bassista", "basslinebasso"
    ),
    "doublebass": (        "contrabbasso", "contrabbassi"
    ),
    "drums": (        "batteria", "batterie", "batterista", "tamburo", "tamburi", "rullante"
    ),
    "percussion": (        "percussioni", "bongo", "bongos", "conga", "tamburello", "maracas", "shaker",
        "timpani", "percussionista"
    ),
    "violin": (        "violino", "violini", "violinista"
    ),
    "viola": (        "viola", "viole", "violista"
    ),
    "cello": (        "violoncello", "violoncelli", "cellista"
    ),
    "strings": (        "archi", "corde", "quartetto", "quartetti", "archiensemble"
    ),
    "harp": (        "arpa", "arpe", "arpista"
    ),
    "flute": (        "flauto", "flauti", "flautista", "ottavino"
    ),
    "saxophone": (        "sassofono", "sassofoni", "sax", "sassofonista"
    ),
    "trumpet": (        "tromba", "trombe", "trombettista"
    ),
    "trombone": (        "trombone", "tromboni", "trombonista"
    ),
    "brass": (        "ottoni", "fiati", "banda", "fanfara", "brass"
    ),
    "horn": (        "corno", "corni", "cornista"
    ),
    "clarinet": (        "clarinetto", "clarinetti", "clarinetista"
    ),
    "oboe": (        "oboe", "oboista"
    ),
    "organ": (        "organo", "organi", "organista", "canne"
    ),
    "voice": (        "voce", "voci", "cantato", "cantata", "cantante", "cantanti", "canto", "cantare",
        "vocale", "vocal", "vocals"
    ),
    "ukulele": (        "ukulele", "ukelele"
    ),
    "harmonica": (        "armonica", "armoniche", "armonicista"
    ),
    "accordion": (        "fisarmonica", "fisarmoniche", "organetto"
    ),
    "bell": (        "campana", "campane", "campanelli", "campanile", "campanaccio"
    ),
    "sampler": (        "sampler", "campionatore"
    ),
    "beat": (        "beat", "beats"
    ),
}

NOMI_TAG = {
    "sport": "sport", "energetic": "energico", "motivational": "motivante",
    "positive": "positivo", "happy": "felice", "fun": "divertente", "upbeat": "brioso",
    "uplifting": "esaltante", "inspiring": "ispirante", "hopeful": "speranzoso",
    "powerful": "potente", "epic": "epico", "action": "azione", "nature": "natura",
    "adventure": "avventura", "travel": "viaggio", "summer": "estate", "holiday": "festa",
    "christmas": "Natale", "retro": "retro", "funny": "comico", "heavy": "pesante",
    "space": "spazio", "film": "cinema", "party": "festa danzante", "melodic": "melodico",
    "ballad": "ballata", "dream": "sogno", "emotional": "emozionante",
    "melancholic": "malinconico", "sad": "triste", "dark": "oscuro",
    "dramatic": "drammatico", "romantic": "romantico", "cool": "elegante",
    "groovy": "ritmato", "fast": "veloce", "slow": "lento", "calm": "calmo",
    "relaxing": "rilassante", "meditative": "meditativo", "mellow": "morbido",
    "soft": "delicato", "electronic": "elettronica", "rock": "rock", "pop": "pop",
    "classical": "classica", "ambient": "ambient", "jazz": "jazz", "metal": "metal",
    "hiphop": "hip hop", "dance": "dance", "house": "house", "techno": "techno",
    "trance": "trance", "psychedelic": "psichedelico", "reggae": "reggae", "blues": "blues",
    "soul": "soul", "funk": "funk", "latin": "latino", "world": "world", "folk": "folk",
    "country": "country", "orchestral": "orchestrale", "soundtrack": "colonna sonora",
    "chillout": "chillout", "downtempo": "downtempo", "newage": "new age", "indie": "indie",
    "alternative": "alternativa", "experimental": "sperimentale",
    "progressive": "progressive", "punkrock": "punk", "disco": "disco", "fusion": "fusion",
    "minimal": "minimal", "piano": "pianoforte", "electricpiano": "piano elettrico",
    "keyboard": "tastiera", "synthesizer": "sintetizzatore", "guitar": "chitarra",
    "acousticguitar": "chitarra acustica", "bass": "basso", "doublebass": "contrabbasso",
    "drums": "batteria", "percussion": "percussioni", "violin": "violino", "viola": "viola",
    "cello": "violoncello", "strings": "archi", "harp": "arpa", "flute": "flauto",
    "saxophone": "sassofono", "trumpet": "tromba", "trombone": "trombone",
    "brass": "ottoni", "horn": "corno", "clarinet": "clarinetto", "oboe": "oboe",
    "organ": "organo", "choir": "coro", "voice": "voce", "ukulele": "ukulele",
    "harmonica": "armonica", "accordion": "fisarmonica", "bell": "campane",
    "sampler": "campionatore", "beat": "beat"
}

TAG_TESTO = {parola: tag for tag, forme in PAROLE.items() for parola in forme}
