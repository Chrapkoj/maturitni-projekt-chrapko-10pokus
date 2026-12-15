import unittest

from Chrapko.src.game import zjisti_achievementy


class TestAchievementy(unittest.TestCase):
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
