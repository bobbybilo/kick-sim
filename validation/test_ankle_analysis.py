import math
import unittest
from ankle_analysis import Sample, detect, synthetic_samples


class DetectorTests(unittest.TestCase):
    def test_two_excursions(self):
        result = detect(synthetic_samples())
        self.assertEqual(len(result), 2)
        self.assertAlmostEqual(result[0].t, 0.1)
        self.assertAlmostEqual(result[1].t, 0.3)
        self.assertAlmostEqual(result[0].speed_px_s, 1200)

    def test_stationary(self):
        self.assertEqual(detect([Sample(0, 0, 0), Sample(.1, 0, 0)]), [])

    def test_vertical_motion(self):
        result = detect([Sample(0, 0, 0), Sample(.1, 0, 120)])
        self.assertAlmostEqual(result[0].speed_px_s, 1200)

    def test_gap_does_not_create_event(self):
        self.assertEqual(detect([Sample(0, 0, 0), Sample(1, 2000, 0)]), [])

    def test_low_confidence_resets_tracking(self):
        samples = [Sample(0, 0, 0), Sample(.05, 500, 0, .2), Sample(.1, 1000, 0)]
        self.assertEqual(detect(samples), [])

    def test_duplicate_timestamp_rejected(self):
        with self.assertRaises(ValueError):
            detect([Sample(0, 0, 0), Sample(0, 1, 0)])

    def test_nonfinite_position_rejected(self):
        with self.assertRaises(ValueError):
            detect([Sample(0, math.nan, 0)])

    def test_invalid_thresholds(self):
        with self.assertRaises(ValueError):
            detect([], high=400, low=1000)


if __name__ == "__main__":
    unittest.main()
