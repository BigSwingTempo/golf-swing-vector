import unittest
from golf_swing_vector.similarity import weighted_distance


class SimilarityTests(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(weighted_distance([1, 2], [1, 2]), 0)

    def test_distance(self):
        self.assertAlmostEqual(weighted_distance([0, 0], [3, 4]), (25 / 2) ** 0.5)

    def test_weights(self):
        self.assertEqual(weighted_distance([0, 0], [3, 4], [1, 0]), 3)

    def test_invalid_inputs(self):
        for a, b, w in [([], [], None), ([1], [1, 2], None), ([1], [2], [0]), ([float('nan')], [1], None)]:
            with self.subTest(a=a, b=b, w=w), self.assertRaises(ValueError):
                weighted_distance(a, b, w)
