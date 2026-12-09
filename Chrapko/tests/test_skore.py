import unittest

from Chrapko.src.game import aktualizuj_skore


class TestSkore(unittest.TestCase):
    def test_bod_za_trubku_pouze_jednou(self):
        trubka = {"x": 199, "projeta": False}

        skore = aktualizuj_skore(0, trubka, 200)
        skore = aktualizuj_skore(skore, trubka, 200)

        self.assertEqual(skore, 1)


if __name__ == "__main__":
    unittest.main()
