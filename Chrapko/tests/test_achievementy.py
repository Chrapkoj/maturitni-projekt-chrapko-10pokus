# automatizovany test pro kontrolu ziskavani achievementu podle skore
import unittest

from Chrapko.src.game import zjisti_achievementy


# trida testujici prideleni medaili za 20, 50, 60 a 100 trubek
class TestAchievementy(unittest.TestCase):
    # overi ze hrac dostane jen ty achievementy, na ktere staci jeho skore
    def test_achievementy_podle_skore(self):
        self.assertEqual(zjisti_achievementy(10), [])
        self.assertEqual(zjisti_achievementy(20), [("20 trubek", "20.png")])
        self.assertEqual(
            zjisti_achievementy(60),
            [
                ("20 trubek", "20.png"),
                ("50 trubek", "50.png"),
                ("60 trubek", "60.png"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
