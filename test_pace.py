import subprocess
import sys
import unittest

PACE_PY = "pace.py"


def run(args):
    return subprocess.run(
        [sys.executable, PACE_PY, *args],
        capture_output=True,
        text=True,
    )


class TestPace(unittest.TestCase):
    def assert_pace(self, arg, expected):
        result = run([arg])
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), expected)
        self.assertEqual(result.stderr, "")

    def assert_invalid(self, args):
        result = run(args)
        self.assertEqual(result.returncode, 2, msg=f"args={args} stdout={result.stdout}")
        self.assertNotEqual(result.stderr.strip(), "")

    def test_example(self):
        self.assert_pace("15:30.00", "3:06.0/km")

    def test_without_fraction(self):
        self.assert_pace("15:30", "3:06.0/km")

    def test_fractional_seconds(self):
        # 15:30.5 = 930.5s / 5 = 186.1s
        self.assert_pace("15:30.5", "3:06.1/km")

    def test_rounding_half_up(self):
        # 15:30.25 = 930.25 / 5 = 186.05 -> 186.1 (half-up, not banker's)
        self.assert_pace("15:30.25", "3:06.1/km")
        # 15:30.24 = 930.24 / 5 = 186.048 -> 186.0
        self.assert_pace("15:30.24", "3:06.0/km")

    def test_zero(self):
        self.assert_pace("0:00", "0:00.0/km")

    def test_seconds_carry_on_rounding(self):
        # 19:59.99 = 1199.99 / 5 = 239.998 -> 240.0 -> 4:00.0
        self.assert_pace("19:59.99", "4:00.0/km")

    def test_seconds_59_999_valid(self):
        # 0:59.999 = 59.999 / 5 = 11.9998 -> 12.0
        self.assert_pace("0:59.999", "0:12.0/km")

    def test_invalid_seconds_60(self):
        self.assert_invalid(["15:60"])
        self.assert_invalid(["15:60.0"])
        self.assert_invalid(["15:61.5"])

    def test_invalid_formats(self):
        for bad in ["", "1530", "15", ":30", "15:", "15:30.", "15:.30",
                    "15:30.5.5", "-1:30", "15:-30", "ab:cd", "15:30x",
                    "15:30:00", " 15:30", "15:30 "]:
            self.assert_invalid([bad])

    def test_missing_and_extra_args(self):
        self.assert_invalid([])
        self.assert_invalid(["15:30", "extra"])


if __name__ == "__main__":
    unittest.main()
