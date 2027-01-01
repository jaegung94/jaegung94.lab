import unittest

from capacity import estimate


class CapacityTest(unittest.TestCase):
    def test_reference_design(self):
        baseline = estimate()
        self.assertAlmostEqual(baseline["초당 고유 샘플"], 2_000_000 / 15)
        self.assertAlmostEqual(baseline["하루 원본 로그 (GiB)"], 659.18, places=2)
        self.assertAlmostEqual(baseline["보관 기간의 압축 로그 (TiB)"], 4.83, places=2)
        self.assertAlmostEqual(baseline["하루 트레이스 입력 (GiB)"], 12.87, places=2)

    def test_faster_scrapes_do_not_change_logs(self):
        fast = estimate(interval=5)
        self.assertEqual(fast["중복 제거 전 초당 샘플"], 800_000)
        self.assertEqual(fast["하루 원본 로그 (GiB)"], estimate()["하루 원본 로그 (GiB)"])

    def test_sampling_bounds(self):
        self.assertEqual(estimate(sampling=0)["하루 트레이스 입력 (GiB)"], 0)
        for inputs in ({"interval": 0}, {"sampling": 1.1}, {"sampling": -1},
                       {"log_kib": -1}, {"compression": 0}):
            with self.subTest(inputs=inputs), self.assertRaises(ValueError):
                estimate(**inputs)
