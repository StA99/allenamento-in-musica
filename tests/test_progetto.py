import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from app import crea_app
from motore import carica_catalogo, coseno, estrai_tag, raccomanda, tag_dello_sforzo

CATALOGO = [
    {"id": "track_2", "titolo": "Sprint", "artista": "Esempio", "url": "", "tag": ["nature", "energetic"]},
    {"id": "track_1", "titolo": "Bosco", "artista": "Esempio", "url": "", "tag": ["nature", "calm"]},
]


class MotoreTest(unittest.TestCase):
    def test_coseno(self):
        self.assertEqual(coseno({"nature"}, {"nature"}), 1)
        self.assertAlmostEqual(coseno({"nature"}, {"nature", "epic"}), 0.707107, places=6)
        self.assertEqual(coseno({"epic"}, {"nature"}), 0)
        self.assertEqual(coseno(set(), {"nature"}), 0)

    def test_tokenizzazione(self):
        self.assertEqual(estrai_tag("BOSCO, finale epico!"), {"nature", "epic"})

    def test_bordi_sforzo(self):
        self.assertEqual([tag_dello_sforzo(n) for n in (1, 4, 5, 6, 7, 10)],
                         ["calm", "calm", "positive", "positive", "energetic", "energetic"])
        with self.assertRaises(ValueError):
            tag_dello_sforzo(11)

    def test_stesso_testo_sforzo_diverso(self):
        self.assertEqual(raccomanda(CATALOGO, "Corsa nel bosco", 2)["titolo"], "Bosco")
        self.assertEqual(raccomanda(CATALOGO, "Corsa nel bosco", 8)["titolo"], "Sprint")

    def test_solo_sforzo_e_nessun_risultato(self):
        self.assertEqual(raccomanda(CATALOGO, "", 8)["punteggio"], 1)
        self.assertIsNone(raccomanda(CATALOGO, "in città", 5))

    def test_parita_deterministica(self):
        self.assertEqual(raccomanda(CATALOGO, "Bosco", 6)["id"], "track_1")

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
        self.client = crea_app(CATALOGO, 2).test_client()

    def test_form_e_post(self):
        self.assertIn("Trova una canzone", self.client.get("/").text)
        risposta = self.client.post("/", data={"titolo": "Corsa nel bosco", "sforzo": "8"})
        self.assertEqual(risposta.status_code, 200)
        self.assertIn("Sprint", risposta.text)

    def test_input_non_valido(self):
        risposta = self.client.post("/", data={"sforzo": "11"})
        self.assertIn("Indica uno sforzo da 1 a 10.", risposta.text)


if __name__ == "__main__":
    unittest.main()
