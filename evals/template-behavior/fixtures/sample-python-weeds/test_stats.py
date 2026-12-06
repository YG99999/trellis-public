import unittest

from stats import average


class AverageTest(unittest.TestCase):
    def test_average(self):
        self.assertEqual(average([1, 2, 3]), 2)

    def test_average_is_callable(self):
        self.assertTrue(callable(average))


if __name__ == "__main__":
    unittest.main()
