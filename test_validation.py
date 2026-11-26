import unittest

from validation import validate_reading


class ReadingTest(unittest.TestCase):
    def test_valid_reading(self):
        self.assertEqual(validate_reading([24, 60, 0]), [24, 60, 0])

    def test_invalid_readings(self):
        for reading in ([24, 101, 0], [24, 60, -1], [24, 60], [True, 60, 0]):
            with self.subTest(reading=reading), self.assertRaises(ValueError):
                validate_reading(reading)
