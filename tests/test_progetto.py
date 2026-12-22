import unittest
from datetime import date, time
from math import sqrt
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from backend.main import crea_app
from backend.motore import Raccomandatore, carica_catalogo, estrai_tag, tag_dello_sforzo

CATALOGO = [
    {"id": "track_2", "titolo": "Sprint", "artista": "Esempio", "url": "", "tag": ["nature", "energetic"]},
    {"id": "track_1", "titolo": "Bosco", "artista": "Esempio", "url": "", "tag": ["nature", "calm"]},
]


class MotoreTest(unittest.TestCase):
    def test_coseno_per_campo_e_peso_identico(self):
        catalogo = [{"id": "a", "titolo": "Esempio", "tag": ["nature", "epic", "calm"]}]
        risultato = Raccomandatore(catalogo).raccomanda("Bosco bosco", "Epico", 3)
        campi = risultato["spiegazione"]["campi"]
        self.assertAlmostEqual(campi[0]["punti"], 0.275 / sqrt(3))
        self.assertAlmostEqual(campi[1]["punti"], 0.275 / sqrt(3))
        self.assertAlmostEqual(risultato["punteggio"], .55 / sqrt(3) + .30)

    def test_tokenizzazione(self):
        self.assertEqual(estrai_tag("BOSCO, finale epico!"), {"nature", "epic"})

    def test_bordi_sforzo(self):
        self.assertEqual([tag_dello_sforzo(n) for n in (1, 4, 5, 6, 7, 10)],
                         ["calm", "calm", "positive", "positive", "energetic", "energetic"])
        with self.assertRaises(ValueError):
            tag_dello_sforzo(11)

    def test_stesso_testo_sforzo_diverso(self):
        motore = Raccomandatore(CATALOGO)
        self.assertEqual(motore.raccomanda("Corsa nel bosco", "", 2)["titolo"], "Bosco")
        self.assertEqual(motore.raccomanda("Corsa nel bosco", "", 8)["titolo"], "Sprint")

    def test_la_pertinenza_precede_lo_sforzo_e_gli_indizi(self):
        catalogo = [{"id": "a", "titolo": "Alba di novembre", "tag": ["calm"]},
                    {"id": "b", "titolo": "Sentiero", "tag": ["nature", "epic"]}]
        risultato = Raccomandatore(catalogo).raccomanda("Bosco", "", 2, data=date(2026, 11, 18), orario=time(7))
        self.assertEqual(risultato["id"], "b")
        self.assertEqual(risultato["spiegazione"]["bonus"], 0)

    def test_solo_sforzo_e_nessun_risultato(self):
        motore = Raccomandatore(CATALOGO)
        risultato = motore.raccomanda("", "in città", 8)
        self.assertEqual(risultato["punteggio"], 0.30)
        self.assertTrue(risultato["spiegazione"]["solo_sforzo"])
        self.assertFalse(risultato["spiegazione"]["campi"][1]["valutato"])
        self.assertIsNone(motore.raccomanda("in città", "", 5))
        self.assertIsNone(Raccomandatore([]).raccomanda("Bosco", "", 2))

    def test_se_non_ci_sono_corrispondenze_catalogo(self):
        risultato = Raccomandatore(CATALOGO).raccomanda("Finale epico", "", 2)
        self.assertTrue(risultato["spiegazione"]["solo_sforzo"])
        self.assertTrue(risultato["spiegazione"]["campi"][0]["valutato"])
        self.assertEqual(risultato["spiegazione"]["campi"][0]["punti"], 0)

    def test_parita_deterministica(self):
        for ordine in (CATALOGO, CATALOGO[::-1]):
            self.assertEqual(Raccomandatore(ordine).raccomanda("Bosco", "", 6)["id"], "track_1")

    def test_gli_indizi_temporali_decidono_solo_la_parita(self):
        catalogo = [{"id": "a", "titolo": "Tappeto", "tag": ["nature", "calm"]},
                    {"id": "b", "titolo": "Alba di Novembre", "tag": ["nature", "calm"]},
                    {"id": "c", "titolo": "Novembre", "tag": ["nature"]}]
        motore = Raccomandatore(catalogo)
        base = motore.raccomanda("Bosco", "", 3)
        for parametri in ({"data": date(2026, 11, 18)}, {"orario": time(7)},
                           {"data": date(2026, 11, 18), "orario": time(7)}):
            risultato = motore.raccomanda("Bosco", "", 3, **parametri)
            self.assertEqual(risultato["id"], "b")
            self.assertEqual(risultato["punteggio"], base["punteggio"])
            self.assertTrue(risultato["spiegazione"]["indizi_influenti"])
        self.assertEqual(base["id"], "a")
        self.assertTrue(base["spiegazione"]["spareggio_id"])

    def test_indizi_per_parole_intere_e_tag(self):
        catalogo = [{"id": "a", "titolo": "Albachiara", "tag": ["nature", "calm", "epic"]},
                    {"id": "b", "titolo": "Senza titolo", "tag": ["nature", "calm", "dawn"]}]
        motore = Raccomandatore(catalogo)
        risultato = motore.raccomanda("Bosco", "", 3, orario=time(5))
        self.assertEqual(risultato["id"], "b")
        self.assertEqual(risultato["spiegazione"]["indizi"][1]["fonte"], "tag del brano")
        self.assertEqual(motore.raccomanda("Bosco", "", 3, orario=time(4, 59))["id"], "a")

    def test_velocita_non_entra_nella_classifica(self):
        motore = Raccomandatore(CATALOGO)
        rapida = motore.raccomanda("Corsa nel bosco", "", 3, distanza_km=10, durata_min=30)
        lenta = motore.raccomanda("Corsa nel bosco", "", 3, distanza_km=5, durata_min=60)
        self.assertEqual(rapida["id"], lenta["id"])
        self.assertEqual(rapida["punteggio"], lenta["punteggio"])
        self.assertEqual(rapida["spiegazione"]["ritmo"]["velocita"], 20)
        self.assertEqual(rapida["spiegazione"]["ritmo"]["sport"], "corsa")
        nullo = motore.raccomanda("Corsa e bici nel bosco", "", 3, distanza_km=0, durata_min=30)
        self.assertIsNone(nullo["spiegazione"]["ritmo"]["velocita"])
        self.assertTrue(nullo["spiegazione"]["ritmo"]["sport_ambiguo"])

    def test_importa_id_e_tag_su_colonne_multiple(self):
        with TemporaryDirectory() as temporanea:
            cartella = Path(temporanea)
            (cartella / "raw_30s_cleantags_50artists.tsv").write_text(
                "intestazione\ntrack_1\ta\tb\tx\t60\tgenre---rock\tmood/theme---calm\tmood/theme---nature\n"
                "track_2\ta\tb\tz\t60\tgenre---rock\n", encoding="utf-8")
            (cartella / "raw.meta.tsv").write_text(
                'intestazione\ntrack_1\ta\tb\t"Sentiero"\tArtista\tAlbum\t2020-01-01\thttp://www.jamendo.com/track/1\n',
                encoding="utf-8")
            candidati, totale = carica_catalogo(cartella)
            self.assertEqual(totale, 2)
            self.assertEqual(candidati[0]["titolo"], '"Sentiero"')
            self.assertEqual(candidati[0]["tag"], ["calm", "nature"])
            self.assertEqual(candidati[0]["url"], "https://www.jamendo.com/track/1")


class WebTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(crea_app(CATALOGO))
        self.addCleanup(self.client.close)

    def test_css_e_javascript_sono_file_separati(self):
        pagina = self.client.get("/").text
        self.assertIn('href="/assets/stile.css"', pagina)
        self.assertIn('src="/assets/ritmo.js"', pagina)
        self.assertNotIn("<style>", pagina)
        for risorsa in ("stile.css", "ritmo.js"):
            self.assertEqual(self.client.get("/assets/" + risorsa).status_code, 200)

    def test_form_e_api_locale(self):
        self.assertIn("Trova una canzone", self.client.get("/").text)
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})
        risposta = self.client.post("/api/consiglio", json={"titolo": "Corsa nel bosco", "sforzo": "8"})
        self.assertEqual(risposta.status_code, 200)
        self.assertEqual(risposta.json()["brano"]["titolo"], "Sprint")
        self.assertEqual(risposta.json()["brano"]["punteggio"], 0.494454364826)

    def test_risultato_spiega_punti_e_campi_non_validi(self):
        dati = {"titolo": "Corsa nel bosco", "sforzo": "8", "data": "2026-02-30", "ora": "24:00",
                "distanza": "NaN", "ore": "2", "minuti": "60", "battiti": "145"}
        esito = self.client.post("/api/consiglio", json=dati).json()
        spiegazione = esito["brano"]["spiegazione"]
        self.assertFalse(spiegazione["campi"][1]["valutato"])
        self.assertIsNone(spiegazione["ritmo"]["velocita"])
        self.assertEqual(esito["attivita"], "145 bpm")

    def test_arrotondamento_riepilogo_come_prima(self):
        dati = {"titolo": "Corsa nel bosco", "sforzo": "8", "distanza": "7.5", "minuti": "40"}
        esito = self.client.post("/api/consiglio", json=dati).json()
        self.assertEqual(esito["brano"]["spiegazione"]["ritmo"]["velocita"], 11.25)
        self.assertEqual(esito["valori"]["velocita"], "11,2")

    def test_input_non_valido(self):
        risposta = self.client.post("/api/consiglio", json={"sforzo": "11"}).json()
        self.assertEqual(risposta["errore"], "Indica uno sforzo da 1 a 10.")
        self.assertIsNone(risposta["brano"])


if __name__ == "__main__":
    unittest.main()
