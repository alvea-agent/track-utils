#!/usr/bin/env python3
"""Convert a 5000 m time to a per-kilometre pace.

Usage: python3 pace.py 15:30.00
Prints e.g. 3:06.0/km
"""

import re
import sys
from decimal import Decimal, ROUND_HALF_UP

# Minutes: integer. Seconds: integer part, optionally a fractional part.
_PATTERN = re.compile(r"^(\d+):(\d+(?:\.\d+)?)$")


def parse_time(text: str) -> Decimal:
    """Parse 'minutes:seconds[.fraction]' into total seconds."""
    match = _PATTERN.match(text)
    if not match:
        raise ValueError(f"invalid time format: {text!r} (expected 'minutes:seconds' or 'minutes:seconds.fraction')")
    minutes_str, seconds_str = match.groups()
    seconds = Decimal(seconds_str)
    if seconds >= Decimal(60):
        raise ValueError(f"seconds must be less than 60: {text!r}")
    return Decimal(minutes_str) * 60 + seconds


def format_pace(total_seconds: Decimal) -> str:
    """Format total seconds as 'minutes:seconds.1/km', rounding half-up to 1 decimal."""
    pace = (total_seconds / Decimal(5)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    minutes = int(pace // 60)
    seconds = pace - Decimal(minutes * 60)
    sec_int = int(seconds)
    sec_frac = int((seconds - sec_int) * 10)
    return f"{minutes}:{sec_int:02d}.{sec_frac}/km"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python3 pace.py <time>  (e.g. 15:30.00)", file=sys.stderr)
        return 2
    try:
        total_seconds = parse_time(argv[1])
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    print(format_pace(total_seconds))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
