import unittest

from model import predict


class ModelTest(unittest.TestCase):
    def test_constant_weather(self):
        readings = [[25, 60, 0]] * 31
        for actual, expected in zip(predict(readings[0], readings), readings[0]):
            self.assertAlmostEqual(actual, expected)

    def test_similar_readings_use_the_following_day(self):
        readings = [[30, 80, 0], [24, 60, 12]] * 16
        for actual, expected in zip(predict(readings[0], readings), readings[1]):
            self.assertAlmostEqual(actual, expected)
