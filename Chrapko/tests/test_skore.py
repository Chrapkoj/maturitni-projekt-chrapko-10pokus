# automatizovany test pro kontrolu pricitani skore
import unittest

from Chrapko.src.game import aktualizuj_skore


# trida testujici pocitani bodu za projetou trubku
class TestSkore(unittest.TestCase):
    # overi ze se za jednu trubku pricte bod jen jednou
    def test_bod_za_trubku_pouze_jednou(self):
        trubka = {"x": 199, "projeta": False}

        skore = aktualizuj_skore(0, trubka, 200)
        skore = aktualizuj_skore(skore, trubka, 200)

        self.assertEqual(skore, 1)


if __name__ == "__main__":
    unittest.main()
